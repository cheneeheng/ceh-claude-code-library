"""The scripts of ceh-git-workflow's skills, run in scratch repositories. No network, no real gh."""

import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from types import SimpleNamespace
import unittest
from unittest import mock

SKILLS = (
    Path(__file__).resolve().parents[3] / "plugins/standalone/ceh-git-workflow/skills"
)
RETRO = SKILLS / "write-period-retro/scripts/collect-period-history.py"
CHANGES = SKILLS / "update-changelog/scripts/collect-changes.py"
MESSAGE = SKILLS / "commit/scripts/check-commit-message.py"

# No user or system git config, so a machine's hooks or signing cannot reach the scratch repos.
ENV = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")} | {
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_TERMINAL_PROMPT": "0",
}


def run(script, *args, cwd):
    return subprocess.run(
        [sys.executable, str(script), *args],
        cwd=cwd,
        env=ENV,
        capture_output=True,
        encoding="utf-8",
    )


def load(script):
    spec = importlib.util.spec_from_file_location(script.stem.replace("-", "_"), script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Repo:
    def __init__(self, path):
        self.path = path
        self.git("init", "-q", "-b", "main")

    def git(self, *args, **env):
        return subprocess.run(
            ["git", "-c", "user.name=Ann", "-c", "user.email=a@example.com", *args],
            cwd=self.path,
            env={**ENV, **env},
            check=True,
            capture_output=True,
            encoding="utf-8",
        ).stdout.strip()

    def commit(self, message, *files, at="2026-11-10T12:00:00", author="Ann"):
        for name in files:
            path = self.path / name
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("a", encoding="utf-8") as f:
                f.write(message + "\n")
        if files:
            self.git("add", *files)
        done = self.git(
            "commit",
            "--allow-empty",
            f"--author={author} <a@example.com>",
            "-m",
            message,
            GIT_AUTHOR_DATE=at,
            GIT_COMMITTER_DATE=at,
        )
        return done.split("]", 1)[0].split()[
            -1
        ]  # "[main (root-commit) 0123abc] subject"


def part(text, heading):
    """The lines of one `## ` part of a script's output."""
    body = text.split(f"## {heading}", 1)
    return body[1].split("\n## ", 1)[0] if len(body) == 2 else ""


class ScratchRepo(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(temp.cleanup)
        self.repo = Repo(Path(temp.name))


class PeriodHistory(ScratchRepo):
    def collect(self, *args):
        return run(RETRO, *(args or ("2026-11-10", "2026-11-12")), cwd=self.repo.path)

    def test_whole_first_and_last_day_and_nothing_outside(self):
        for at in ("2026-11-09T23:59:59", "2026-11-10T00:00:00"):
            self.repo.commit(f"feat: at {at}", at=at)
        for at in ("2026-11-12T23:59:59", "2026-11-13T00:00:00"):
            self.repo.commit(f"feat: at {at}", at=at)
        out = self.collect().stdout
        self.assertIn("at 2026-11-10T00:00:00", out)
        self.assertIn("at 2026-11-12T23:59:59", out)
        self.assertNotIn("at 2026-11-09", out)
        self.assertNotIn("at 2026-11-13", out)

    def test_groups_by_type_and_scope(self):
        first = self.repo.commit("feat(api)!: add orders", "a.py")
        self.repo.commit("feat(api): add refunds", "a.py")
        self.repo.commit("docs: explain orders", "b.md")
        shipped = part(self.collect().stdout, "Commits by group")
        self.assertIn("feat(api): 2", shipped)
        self.assertIn("docs: 1", shipped)
        self.assertIn(f"{first} 2026-11-10 feat(api)!: add orders", shipped)

    def test_groups_by_folder_when_most_commits_have_no_type(self):
        self.repo.commit("add orders", "api/a.py", "api/b.py", "README.md")
        self.repo.commit("tidy", "README.md")
        shipped = part(self.collect().stdout, "Commits by group")
        self.assertIn("api/: 1", shipped)
        self.assertIn("(root): 1", shipped)

    def test_churn_leaves_out_bots_merges_and_generated_files(self):
        self.repo.commit("feat: a", "src/ä.py", "uv.lock", "t/__snapshots__/x.txt")
        self.repo.commit("feat: b", "src/ä.py", "uv.lock")
        self.repo.commit("chore: bump", "deps.txt", author="dependabot[bot]")
        self.repo.git("checkout", "-q", "-b", "side")
        self.repo.commit("feat: c", "side.py")
        self.repo.git("checkout", "-q", "main")
        self.repo.git(
            "merge",
            "-q",
            "--no-ff",
            "-m",
            "Merge side",
            "side",
            GIT_AUTHOR_DATE="2026-11-10T13:00:00",
            GIT_COMMITTER_DATE="2026-11-10T13:00:00",
        )
        out = self.collect().stdout
        churn = part(out, "Churn")
        self.assertIn("2 src/ä.py", churn)
        self.assertIn("1 side.py", churn)
        for name in ("uv.lock", "snapshots", "deps.txt"):
            self.assertNotIn(name, churn)
        self.assertIn("Merge side", part(out, "Merges on main"))

    def test_reverts_in_both_forms_and_no_lookalike(self):
        self.repo.commit('Revert "feat: a"')
        self.repo.commit("revert(api): drop orders")
        self.repo.commit("fix: reverting state on undo")
        reverts = part(self.collect().stdout, "Reverts")
        self.assertIn(": 2", reverts)
        self.assertNotIn("undo", reverts)

    def test_a_fix_names_the_earlier_change_of_its_file(self):
        first = self.repo.commit("feat: add orders", "orders.py")
        self.repo.commit("fix: other", "other.py")
        fix = self.repo.commit("fix(orders): total", "orders.py")
        fixes = part(self.collect().stdout, "Fixes to files")
        self.assertIn(": 1", fixes)
        self.assertIn(f"{fix} fix(orders): total", fixes)
        self.assertIn(f"orders.py (after {first})", fixes)

    def test_names_no_author(self):
        self.repo.commit("feat: a", "a.py", author="Zoltan")
        out = self.collect().stdout
        self.assertIn("feat: a", out)
        self.assertNotIn("Zoltan", out)

    def test_empty_period_and_no_gh_are_said(self):
        self.repo.commit("feat: a", at="2026-01-01T12:00:00")
        done = self.collect()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("Commits by group: 0", done.stdout)
        self.assertIn("No pull request data", done.stdout)

    def test_refuses_dates_it_cannot_use(self):
        for args in (
            ("2026-11-10",),
            ("last week", "2026-11-12"),
            ("2026-11-12", "2026-11-10"),
        ):
            with self.subTest(args):
                self.assertEqual(self.collect(*args).returncode, 2)

    def test_git_failure_is_an_error(self):
        with tempfile.TemporaryDirectory() as empty:
            done = run(RETRO, "2026-11-10", "2026-11-12", cwd=empty)
        self.assertEqual(done.returncode, 1)
        self.assertIn("git", done.stderr)


def pull(number, hours, size, reviews=()):
    day, hour = divmod(hours, 24)
    return {
        "number": number,
        "title": f"feat: pr {number}",
        "createdAt": "2026-11-10T00:00:00Z",
        "mergedAt": f"2026-11-{10 + day:02}T{hour:02}:00:00Z",
        "additions": size,
        "deletions": 1,
        "reviews": list(reviews),
    }


class PullRequests(unittest.TestCase):
    """The gh half, with gh's JSON handed in: the only part that needs a network."""

    def report(self, pulls):
        module = load(RETRO)
        out = io.StringIO()
        with (
            mock.patch.object(module, "gh", return_value=json.dumps(pulls)),
            contextlib.redirect_stdout(out),
        ):
            module.print_pull_requests("2026-11-10", "2026-11-12")
        return out.getvalue()

    def test_median_slowest_largest_and_unreviewed(self):
        out = self.report(
            [pull(1, 2, 10), pull(2, 50, 900, [{"state": "APPROVED"}]), pull(3, 4, 30)]
        )
        self.assertIn("merged: 3", out)
        self.assertIn("Median time to merge: 4.0 h", out)
        self.assertIn("Slowest: 2.1 d #2", out)
        self.assertIn("901 lines #2", out)
        self.assertIn("Merged without a review: 2 (#1, #3)", out)

    def test_even_count_takes_the_middle_of_two(self):
        self.assertIn(
            "Median time to merge: 3.0 h", self.report([pull(1, 2, 1), pull(2, 4, 1)])
        )

    def test_under_an_hour_is_minutes(self):
        fast = {**pull(1, 0, 1), "mergedAt": "2026-11-10T00:02:16Z"}
        self.assertIn("Median time to merge: 2 min", self.report([fast]))

    def test_none_merged(self):
        out = self.report([])
        self.assertIn("merged: 0", out)
        self.assertNotIn("Median", out)

    def test_a_full_page_says_more_may_exist(self):
        self.assertIn("limit", self.report([pull(n, 1, 1) for n in range(200)]))


class Changes(ScratchRepo):
    def collect(self, *args):
        return run(CHANGES, *args, cwd=self.repo.path)

    def tagged(self, *messages, tag="v1.4.2"):
        self.repo.commit("feat: before the tag")
        self.repo.git("tag", tag)
        for message in messages:
            self.repo.commit(message)
        done = self.collect()
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout

    def test_sections_and_only_commits_since_the_tag(self):
        out = self.tagged(
            "feat(api): add b", "fix: c", "perf: d", "docs: e", "ci: f", "no type"
        )
        self.assertIn("feat(api): add b", part(out, "Added"))
        self.assertIn("fix: c", part(out, "Fixed"))
        self.assertIn("perf: d", part(out, "Changed"))
        judgment = part(out, "Your judgment")
        for subject in ("docs: e", "ci: f", "no type"):
            self.assertIn(subject, judgment)
        self.assertNotIn("before the tag", out)

    def test_bump_and_next_version(self):
        for messages, bump, version in (
            (("fix: a", "docs: b"), "PATCH", "v1.4.3"),
            (("fix: a", "feat: b"), "MINOR", "v1.5.0"),
            (("feat: b", "fix(api)!: a"), "MAJOR", "v2.0.0"),
        ):
            with (
                self.subTest(bump),
                tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d,
            ):
                self.repo = Repo(Path(d))
                self.assertIn(f"Bump: {bump}, to {version}", self.tagged(*messages))

    def test_breaking_footer_counts_and_shows_its_note(self):
        out = self.tagged("fix: a\n\nWhy.\n\nBREAKING CHANGE: drop the old flag")
        self.assertIn("Bump: MAJOR", out)
        self.assertIn("drop the old flag", part(out, "Breaking"))

    def test_prerelease_tag_gives_no_next_version(self):
        out = self.tagged("fix: a", tag="v2.0.0-rc.1")
        self.assertIn("Bump: PATCH", out)
        self.assertNotIn("PATCH, to", out)

    def test_no_tag_reads_the_whole_history(self):
        self.repo.commit("feat: first")
        out = self.collect().stdout
        self.assertIn("no tag", out)
        self.assertIn("feat: first", out)

    def test_a_given_start_wins_over_the_tag(self):
        base = self.repo.commit("feat: old")
        self.repo.commit("feat: new")
        out = self.collect(base).stdout
        self.assertIn("feat: new", out)
        self.assertNotIn("feat: old", out)

    def test_nothing_since_the_tag(self):
        out = self.tagged()
        self.assertIn("No commits", out)
        self.assertNotIn("Bump", out)

    def test_web_address_without_the_token(self):
        self.repo.commit("feat: a")
        self.repo.git("remote", "add", "origin", "x")
        for remote in (
            "https://me:s3cret@github.com/o/r.git",
            "git@github.com:o/r.git",
            "ssh://git@github.com/o/r.git",
        ):
            with self.subTest(remote):
                self.repo.git("remote", "set-url", "origin", remote)
                out = self.collect().stdout
                self.assertIn("https://github.com/o/r\n", out)
                self.assertNotIn("s3cret", out)

    def test_unknown_start_is_an_error(self):
        self.repo.commit("feat: a")
        done = self.collect("nope")
        self.assertEqual(done.returncode, 1)
        self.assertIn("nope", done.stderr)


LONG = "word " * 20
GOOD = {
    "subject only": "fix(orders): reject cancel on shipped orders",
    "breaking": "feat(api)!: drop v1",
    "72 characters": "fix: " + "a" * 67,
    "body and trailers": "fix: a\n\nWhy it broke.\n\nCloses #12\nCo-authored-by: "
    + LONG,
    "long link": "docs: a\n\nSee https://example.com/" + "a" * 80,
    "long code line": "docs: a\n\n    " + LONG,
    "one long word": "docs: a\n\n" + "a" * 90,
    "issue reference": "fix: a\n\nRefs #456",
    "fix record time stamp": "fix: a\n\nRefs: fix/20261230-123315",
    "plan time stamp": "feat: a\n\nRefs: plan/20261230-123315",
    "time stamp and a trailing space": "fix: a\n\nRefs: fix/20261230-123315 \n\nx",
    "time stamp after an issue": "fix: a\n\nRefs: #12, fix/20261230-123315",
    "time stamp before an issue": "fix: a\n\nRefs: fix/20261230-123315, #12",
    "two time stamps": "fix: a\n\nRefs: plan/20261230-123315, fix/20261230-123316",
    "git ref at a line start": "fix: a\n\nrefs/heads/fix/login was stale.",
    "folder that ends in fix": "fix: a\n\nRefs: bugfix/login",
    "workspace folder without the slash": "docs: say that .agents_workspace is ignored",
}
# Refused in a source repository, allowed with --workspace.
PRIVATE = {
    "workspace path": ("docs: a\n\nSee .agents_workspace/product/x.yaml", "line 3"),
    "workspace path in the subject": ("docs: add .agents_workspace/x.md", "line 1"),
    "long reference": ("fix: a\n\nRefs: fix/" + "a" * 80, "time stamp"),
    "plan name": ("feat: a\n\nRefs: plan/export-csv", "time stamp"),
    "name after the time stamp": (
        "fix: a\n\nRefs: fix/20261230-123315-export-csv",
        "time stamp",
    ),
    "words after the time stamp": (
        "fix: a\n\nRefs: fix/20261230-123315 export-csv",
        "time stamp",
    ),
    "extension after the time stamp": (
        "fix: a\n\nRefs: fix/20261230-123315.yaml",
        "time stamp",
    ),
    "undated name, indented": ("fix: a\n\n Refs: fix/export-csv", "time stamp"),
    "undated name without a colon": ("fix: a\n\nRefs fix/export-csv", "time stamp"),
    "undated name after an issue": (
        "fix: a\n\nRefs: #12, plan/export-csv",
        "time stamp",
    ),
    "undated name in a bullet": ("fix: a\n\n- Refs: plan/export-csv", "time stamp"),
    "undated name in backticks": ("fix: a\n\nRefs: `plan/export-csv`", "time stamp"),
    "undated name after a word": (
        "fix: a\n\nRefs: #12 and plan/export-csv",
        "time stamp",
    ),
    "words before the time stamp": (
        "fix: a\n\nRefs: export-csv fix/20261230-123315",
        "time stamp",
    ),
    "words between time stamps": (
        "fix: a\n\nRefs: fix/20261230-123315 export-csv plan/20261230-123315",
        "time stamp",
    ),
    "short number for a time stamp": ("fix: a\n\nRefs: fix/2026-1", "time stamp"),
    "branch in the footer": ("fix: a\n\nRefs: branch fix/login", "a branch or a link"),
    "singular footer": ("fix: a\n\nRef : fix/export-csv", "time stamp"),
    "older plural folder": ("fix: a\n\nRefs: fixes/20261230-123315", "time stamp"),
    "older plural plan folder": ("fix: a\n\nRefs: plans/20261230-123315", "time stamp"),
    "capital footer": ("fix: a\n\nREFS: plan/export-csv", "time stamp"),
    "backslash path": ("docs: a\n\nSee .agents_workspace\\product\\x.yaml", "slash"),
    "file name in the body": ("fix: a\n\nSee 20261230-123315-export-csv.", "line 3"),
    "file name without a colon": (
        "fix: a\n\nRefs fix/20261230-123315-export-csv",
        "time stamp",
    ),
    "file name after an issue": (
        "fix: a\n\nRefs: #12, plan/20261230-123315-export-csv",
        "time stamp",
    ),
}
BAD = PRIVATE | {
    "no type": ("fixed bug", "type"),
    "unknown type": ("feature: add b", "type"),
    "capital scope": ("fix(Orders): a", "scope"),
    "no space": ("fix:a", "type"),
    "73 characters": ("fix: " + "a" * 68, "73"),
    "period": ("fix: a.", "period"),
    "no blank line": ("fix: a\nWhy.", "blank"),
    "wide body": ("fix: a\n\n" + LONG, "line 3"),
    "revert without its commit": ("revert: a", "Reverts"),
    "empty": ("\n", "empty"),
}


class CommitMessage(unittest.TestCase):
    """Called in this process, which saves a Python start per message."""

    def main(self, *args):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            code = load(MESSAGE).main(list(args))
        return SimpleNamespace(returncode=code, stderr=err.getvalue())

    def check(self, message):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "msg.txt"
            path.write_text(message, encoding="utf-8")
            return self.main(str(path))

    def test_good_messages_pass(self):
        for name, message in GOOD.items():
            with self.subTest(name):
                done = self.check(message)
                self.assertEqual(done.returncode, 0, done.stderr)

    def test_bad_messages_name_the_rule(self):
        for name, (message, word) in BAD.items():
            with self.subTest(name):
                done = self.check(message)
                self.assertEqual(done.returncode, 1)
                self.assertIn(word, done.stderr)

    def test_the_way_out_for_a_branch_stands_only_where_it_applies(self):
        for name in ("file name in the body", "name after the time stamp"):
            with self.subTest(name):
                self.assertNotIn("a branch", self.check(PRIVATE[name][0]).stderr)

    def test_a_long_run_of_spaces_is_fast(self):
        start = time.perf_counter()
        self.check("fix: a\n\nRefs:" + " " * 40000 + "x")
        self.assertLess(time.perf_counter() - start, 5)

    def test_a_workspace_commit_may_name_its_files(self):
        for name, (message, _) in PRIVATE.items():
            with self.subTest(name):
                done = self.main("--workspace", "-m", message)
                self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.main("--workspace", "-m", "fixed bug").returncode, 1)

    def test_every_error_is_listed_at_once(self):
        self.assertEqual(
            len(self.check("Fixed it.\nWhy.").stderr.strip().splitlines()), 3
        )

    def test_subject_as_an_argument(self):
        self.assertEqual(run(MESSAGE, "-m", "fix: a", cwd=".").returncode, 0)
        self.assertEqual(run(MESSAGE, "-m", "fix: a.", cwd=".").returncode, 1)

    def test_wrong_arguments(self):
        for args in ((), ("missing.txt",), ("-m", "fix: a", "--workspace")):
            with self.subTest(args):
                self.assertEqual(self.main(*args).returncode, 2)


if __name__ == "__main__":
    unittest.main()
