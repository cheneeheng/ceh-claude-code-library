import datetime as dt
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time
import unittest
from unittest.mock import DEFAULT, Mock, patch


SCRIPT = (
    Path(__file__).resolve().parents[3]
    / "plugins/standalone/ceh-git-workflow/scripts/sync-agents-workspace.py"
)
spec = importlib.util.spec_from_file_location("workspace_sync", SCRIPT)
sync = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync)


class WorkspaceCheckpointTests(unittest.TestCase):
    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.top = Path(self.scratch.name)
        self.workspace = self.top / ".agents_workspace"
        self.directory = self.workspace / ".git"
        self.directory.mkdir(parents=True)
        self.pending = self.directory / "ceh-checkpoint-pending"

    def test_quoted_separator_in_subject_preserves_merge(self):
        for separator in (";", "|"):
            with self.subTest(separator=separator):
                sync.record_merge(
                    self.top,
                    self.workspace,
                    f"gh pr merge --subject 'fix{separator} ship' 12 --merge",
                )
                self.assertTrue((self.pending / "pr-12").exists())

    def test_command_without_a_merge_starts_no_git_process(self):
        payload = io.StringIO(
            json.dumps({"cwd": str(self.top), "tool_input": {"command": "ls"}})
        )
        with (
            patch.object(sync, "git") as commands,
            patch.object(sync.sys, "argv", ["sync", "merge"]),
            patch.object(sync.sys, "stdin", payload),
        ):
            sync.main()
        commands.assert_not_called()

    def test_shell_keyword_or_assignment_before_merge_is_recorded(self):
        for command in (
            "if true; then gh pr merge 12 --merge; fi",
            "GH_PAGER= gh pr merge 13 --merge",
        ):
            sync.record_merge(self.top, self.workspace, command)
        self.assertEqual(
            sorted(entry.name for entry in self.pending.iterdir()), ["pr-12", "pr-13"]
        )

    def test_unexpanded_reference_records_the_current_branch(self):
        for command in (
            "N=$(gh pr view --json number -q .number) && gh pr merge $N --merge",
            'gh pr merge "$N" --merge',
            "gh pr merge ${N} --merge",
            "gh pr merge `echo 5` --merge",
            "gh pr merge $(gh pr view --json number -q .number) --merge",
        ):
            with self.subTest(command=command):
                with patch.object(sync, "current_branch", return_value="feat/x"):
                    sync.record_merge(self.top, self.workspace, command)
                (entry,) = self.pending.iterdir()
                self.assertEqual(entry.read_text().splitlines()[1], "feat/x")
                entry.unlink()

    def test_quoted_merge_mention_is_not_a_command(self):
        sync.record_merge(self.top, self.workspace, "printf '%s' '; gh pr merge 12 ;'")
        self.assertFalse(self.pending.exists())

    def test_merge_in_another_repo_records_nothing(self):
        for flag in ("--repo o/r", "--repo=o/r", "-R o/r", "-Ro/r"):
            sync.record_merge(self.top, self.workspace, f"gh pr merge 12 {flag}")
        self.assertFalse(self.pending.exists())

    def test_distinct_branch_references_do_not_overwrite_each_other(self):
        for branch in ("feat/a", "feat_a", "feat/b", "feat_b", "feat/A"):
            sync.record_merge(self.top, self.workspace, f"gh pr merge {branch}")
        self.assertEqual(len(list(self.pending.iterdir())), 5)

    def test_long_branch_reference_fits_a_pending_filename(self):
        branch = "a" * 130 + "/" + "b" * 130
        sync.record_merge(self.top, self.workspace, f"gh pr merge {branch}")
        self.assertEqual(len(list(self.pending.iterdir())), 1)

    def test_repeated_merge_event_does_not_repeat_a_checkpoint(self):
        sync.record_merge(self.top, self.workspace, "gh pr merge 12")
        result = subprocess.CompletedProcess(
            [],
            0,
            json.dumps(
                {
                    "state": "MERGED",
                    "number": 12,
                    "url": "https://github.com/example/project/pull/12",
                    "mergeCommit": {"oid": "merged-12"},
                    "mergedAt": dt.datetime.now(dt.timezone.utc).isoformat(),
                }
            ),
            "",
        )

        def git(repo, *args):
            if args[0] == "rev-parse":
                return 0, str(self.directory)
            if args[0] == "log":
                return 0, "existing-checkpoint-commit"
            return 0, ""

        with (
            patch.object(sync, "git", side_effect=git) as commands,
            patch.object(sync.shutil, "which", return_value="stub-gh"),
            patch.object(sync.subprocess, "run", return_value=result),
        ):
            sync.checkpoints(
                self.top, self.workspace, "main", self.pending, "repeat", False, ""
            )
        self.assertFalse(
            any(call.args[1] == "commit" for call in commands.call_args_list)
        )
        self.assertEqual(list(self.pending.iterdir()), [])

    def test_checkpoint_commit_leaves_uncommitted_workspace_files_alone(self):
        workspace = self.top / "real" / ".agents_workspace"
        workspace.mkdir(parents=True)
        for args in (
            ("init", "-q", "-b", "main"),
            ("config", "user.email", "test@example.com"),
            ("config", "user.name", "test"),
            ("commit", "-q", "--allow-empty", "-m", "root"),
        ):
            subprocess.run(["git", "-C", str(workspace), *args], check=True)
        (workspace / "plan.yaml").write_text("unrelated\n")
        (workspace / "staged.yaml").write_text("unrelated\n")
        sync.git(workspace, "add", "staged.yaml")
        pending = Path(sync.git(workspace, "rev-parse", "--absolute-git-dir")[1])
        pending /= "ceh-checkpoint-pending"
        sync.record_merge(self.top, workspace, "gh pr merge 12")
        view = json.dumps(
            {
                "state": "MERGED",
                "number": 12,
                "url": "https://github.com/example/project/pull/12",
                "mergeCommit": {"oid": "merged-12"},
                "mergedAt": dt.datetime.now(dt.timezone.utc).isoformat(),
            }
        )
        run = subprocess.run

        def fake_run(command, *args, **kwargs):
            if command[0] == "stub-gh":
                return subprocess.CompletedProcess(command, 0, view, "")
            return run(command, *args, **kwargs)

        with (
            patch.object(sync.shutil, "which", return_value="stub-gh"),
            patch.object(sync.subprocess, "run", side_effect=fake_run),
        ):
            sync.checkpoints(self.top, workspace, "main", pending, "s", False, "")
        self.assertEqual(
            sync.git(workspace, "log", "-1", "--format=%s")[1],
            "chore(workspace): checkpoint source pr #12",
        )
        self.assertEqual(
            sync.git(workspace, "show", "--format=", "--name-only", "HEAD"), (0, "")
        )
        self.assertEqual(
            sync.git(workspace, "status", "--porcelain")[1],
            "A  staged.yaml\n?? plan.yaml",
        )

    def test_catch_up_reports_a_merge_that_times_out(self):
        workspace = self.top / "real" / ".agents_workspace"
        workspace.mkdir(parents=True)
        branch = "ceh-ws/main/feature"
        for args in (
            ("init", "-q", "-b", "main"),
            ("config", "user.email", "test@example.com"),
            ("config", "user.name", "test"),
            ("commit", "-q", "--allow-empty", "-m", "root"),
            ("branch", branch),
            ("commit", "-q", "--allow-empty", "-m", "main moves on"),
        ):
            subprocess.run(["git", "-C", str(workspace), *args], check=True)
        sync.git(workspace, "checkout", "-q", branch)
        sync.git(workspace, "commit", "-q", "--allow-empty", "-m", "branch work")
        sync.git(workspace, "checkout", "-q", "main")
        run = subprocess.run

        def slow_merge(command, *args, **kwargs):
            if "merge" in command and "--autostash" in command:
                raise subprocess.TimeoutExpired(command, kwargs.get("timeout"))
            return run(command, *args, **kwargs)

        with patch.object(sync.subprocess, "run", side_effect=slow_merge):
            failed, _ = sync.catch_up(workspace, "main")
        self.assertEqual(failed, [branch])


def run_git(repo, *args):
    return subprocess.run(
        ["git", "-C", str(repo), *args], check=True, capture_output=True, text=True
    ).stdout.strip()


BUILT = {}  # builder -> the folder holding what it made
# Without git's 14 or so sample hooks, which every test would copy for every repository.
NO_SAMPLES = "--template="


def fill(folder, build):
    """Copy what build(root) made into <folder>. Each builder runs once in a folder of its own: a
    git call costs about 0.1 s on Windows, and building for every test took over 400 of them. Git
    keeps absolute paths in a worktree's `.git` file, in its `gitdir` record and in a clone's
    `config`, so those get <folder>'s name. Files are copied without their times, so a copy is
    as fresh as one just built."""
    if build not in BUILT:
        made = tempfile.TemporaryDirectory()
        unittest.addModuleCleanup(made.cleanup)
        build(Path(made.name))
        BUILT[build] = Path(made.name)
    old, new = BUILT[build].name.encode(), Path(folder).name.encode()

    def copy(source, target):
        if Path(source).name in (".git", "gitdir", "config"):
            Path(target).write_bytes(Path(source).read_bytes().replace(old, new))
        # A second fixture copied over the first meets git's objects, which are read-only and
        # never change.
        elif not os.path.exists(target) or os.access(target, os.W_OK):
            shutil.copy(source, target)

    shutil.copytree(BUILT[build], folder, copy_function=copy, dirs_exist_ok=True)


def fixture(test, build):
    """A scratch folder for one test, removed after it, holding what build(root) made."""
    scratch = tempfile.TemporaryDirectory()
    test.addCleanup(scratch.cleanup)
    fill(scratch.name, build)
    return scratch


def identify(repo):
    """Name a committer, in the file two `git config` calls would write."""
    with (repo / ".git" / "config").open("a") as config:
        config.write("[user]\n\temail = test@example.com\n\tname = test\n")


def clone(remote, path):
    run_git(remote.parent, "clone", "-q", NO_SAMPLES, str(remote), str(path))
    identify(path)
    return path


def commit_file(repo, name, text):
    (repo / name).write_text(text)
    run_git(repo, "add", name)
    run_git(repo, "commit", "-q", "-m", f"write {name}")


def pushed_workspace(root):
    """A project whose workspace is a clone of a bare remote, with one commit pushed."""
    remote = root / "remote.git"
    run_git(root, "init", "-q", NO_SAMPLES, "--bare", "-b", "main", str(remote))
    top = root / "project"
    top.mkdir()
    run_git(top, "init", "-q", NO_SAMPLES, "-b", "main")
    workspace = clone(remote, top / ".agents_workspace")
    commit_file(workspace, "root.md", "root\n")
    run_git(workspace, "push", "-q", "-u", "origin", "main")


def project(root):
    """A project and its workspace repo, one commit each, and the project's worktree w1."""
    main = root / "project"
    for repo, branch in ((main, "main"), (main / ".agents_workspace", "project")):
        repo.mkdir()
        run_git(repo, "init", "-q", NO_SAMPLES, "-b", branch)
        identify(repo)
        run_git(repo, "commit", "-q", "--allow-empty", "-m", "root")
    worktree = main / ".claude" / "worktrees" / "w1"
    run_git(main, "worktree", "add", "-q", "-b", "worktree-w1", str(worktree))


def project_with_copy(root):
    """project(), and w1's workspace copy holding one uncommitted file."""
    fill(root, project)
    main = root / "project"
    nested = main / ".claude" / "worktrees" / "w1" / ".agents_workspace"
    run_git(
        main / ".agents_workspace",
        *("worktree", "add", "-q", "-b", "ceh-ws/project/w1", str(nested)),
    )
    (nested / "doc.md").write_text("worker edit\n")


PLANS = ["a.md", "b.md", "c.md"]


def project_with_plans(root):
    """project(), with three plans committed in the main workspace."""
    fill(root, project)
    workspace = root / "project" / ".agents_workspace"
    for name in PLANS:
        (workspace / name).write_text(f"plan {name}\n" * 3)
    run_git(workspace, "add", "-A")
    run_git(workspace, "commit", "-q", "-m", "plans")


def project_started(root):
    """project_with_plans(), and the workspace copy a session start adds to w1."""
    fill(root, project_with_plans)
    top = root / "project" / ".claude" / "worktrees" / "w1"
    run_hook("start", "SessionStart", str(top), str(root))


def copy_in_process(run_in, *worker):
    """Stands in for detach(): runs the copy worker here, and starts no other worker."""
    if worker[0] != "copy-worker":
        return DEFAULT
    with patch.object(sync.sys, "argv", ["sync", *worker]):
        sync.main()
    return Mock(**{"poll.return_value": 0})


def run_hook(event, hook, cwd, session, detach=copy_in_process):
    """(stdout, the detach mock) of one hook event in worktree w1's session."""
    payload = {
        "cwd": cwd,
        "hook_event_name": hook,
        "session_id": session,
        "agent_id": "w1",
    }
    out = io.StringIO()
    with (
        patch.object(sync.sys, "argv", ["sync", event, cwd]),
        patch.object(sync.sys, "stdin", io.StringIO(json.dumps(payload))),
        patch.object(sync.sys, "stdout", out),
        patch.object(sync, "detach", side_effect=detach) as detached,
    ):
        sync.main()
    return out.getvalue(), detached


class WorkspacePushTests(unittest.TestCase):
    """push() and the push triggers in main(), on a real bare remote."""

    def setUp(self):
        self.scratch = fixture(self, pushed_workspace)
        root = Path(self.scratch.name)
        self.remote = root / "remote.git"
        self.top = root / "project"
        self.workspace = self.top / ".agents_workspace"

    def clone(self, path):
        return clone(self.remote, path)

    def commit(self, repo, name, text):
        commit_file(repo, name, text)

    def remote_head(self):
        return run_git(self.remote, "rev-parse", "main")

    def other_clone_pushes(self, name, text):
        other = self.clone(Path(self.scratch.name) / "other")
        self.commit(other, name, text)
        run_git(other, "push", "-q")

    def test_ahead_branch_is_pushed(self):
        self.commit(self.workspace, "plan.md", "plan\n")
        self.assertTrue(sync.push(self.workspace))
        self.assertEqual(
            self.remote_head(), run_git(self.workspace, "rev-parse", "HEAD")
        )

    def test_rejected_push_merges_the_remote_and_pushes_again(self):
        self.other_clone_pushes("other.md", "other\n")
        self.commit(self.workspace, "plan.md", "plan\n")
        self.assertTrue(sync.push(self.workspace))
        self.assertEqual(
            self.remote_head(), run_git(self.workspace, "rev-parse", "HEAD")
        )
        self.assertTrue((self.workspace / "other.md").exists())

    def test_conflicting_remote_is_aborted_and_nothing_is_pushed(self):
        self.other_clone_pushes("plan.md", "theirs\n")
        self.commit(self.workspace, "plan.md", "ours\n")
        before = run_git(self.workspace, "rev-parse", "HEAD")
        remote = self.remote_head()
        self.assertFalse(sync.push(self.workspace))
        self.assertEqual(run_git(self.workspace, "rev-parse", "HEAD"), before)
        self.assertEqual(run_git(self.workspace, "status", "--porcelain"), "")
        self.assertEqual((self.workspace / "plan.md").read_text(), "ours\n")
        self.assertEqual(self.remote_head(), remote)

    def test_uncommitted_files_stop_the_fetch_and_merge(self):
        self.other_clone_pushes("other.md", "other\n")
        self.commit(self.workspace, "plan.md", "plan\n")
        (self.workspace / "draft.md").write_text("editing\n")
        self.assertFalse(sync.push(self.workspace))
        self.assertFalse((self.workspace / "other.md").exists())
        self.assertEqual(
            run_git(self.workspace, "status", "--porcelain"), "?? draft.md"
        )

    def test_unreachable_remote_fails_without_a_merge(self):
        self.commit(self.workspace, "plan.md", "plan\n")
        before = run_git(self.workspace, "rev-parse", "HEAD")
        run_git(
            self.workspace, "fetch", "-q"
        )  # leaves a FETCH_HEAD a later merge could use
        run_git(self.workspace, "remote", "set-url", "origin", str(self.top / "gone"))
        with patch.object(sync, "git", wraps=sync.git) as commands:
            self.assertFalse(sync.push(self.workspace))
        pushes = [call for call in commands.call_args_list if "push" in call.args]
        self.assertEqual(len(pushes), 1)
        self.assertEqual(run_git(self.workspace, "rev-parse", "HEAD"), before)

    def test_a_workspace_another_process_works_in_is_not_pushed(self):
        self.commit(self.workspace, "plan.md", "plan\n")
        (self.workspace / ".git" / "index.lock").touch()
        self.assertFalse(sync.push(self.workspace))

    def test_branch_without_upstream_is_never_pushed(self):
        run_git(self.workspace, "branch", "--unset-upstream")
        self.commit(self.workspace, "plan.md", "plan\n")
        with patch.object(sync, "git", wraps=sync.git) as commands:
            self.assertFalse(sync.push(self.workspace))
        self.assertFalse(any("push" in call.args for call in commands.call_args_list))

    def run_main(self, event, hook):
        payload = io.StringIO(
            json.dumps({"cwd": str(self.top), "hook_event_name": hook})
        )
        out = io.StringIO()
        with (
            patch.object(sync, "detach") as detach,
            patch.object(sync.sys, "argv", ["sync", event]),
            patch.object(sync.sys, "stdin", payload),
            patch.object(sync.sys, "stdout", out),
        ):
            sync.main()
        return detach, out.getvalue()

    def test_stop_starts_a_push_worker_only_when_ahead(self):
        detach, _ = self.run_main("commit", "Stop")
        detach.assert_not_called()
        self.commit(self.workspace, "plan.md", "plan\n")
        detach, _ = self.run_main("commit", "Stop")
        detach.assert_called_once_with(
            self.workspace, "push-worker", str(self.workspace)
        )

    def test_session_start_notes_an_unpushed_branch(self):
        _, out = self.run_main("start", "SessionStart")
        self.assertNotIn("did not go through", out)
        self.commit(self.workspace, "plan.md", "plan\n")
        _, out = self.run_main("start", "SessionStart")
        self.assertIn("is 1 ahead and 0 behind origin/main", out)


class WorktreeCwdInsideWorkspaceTests(unittest.TestCase):
    """A worktree session whose cwd moved into its own nested .agents_workspace
    (fix/20261128-115700-workspace-sync-nested-cwd)."""

    def setUp(self):
        self.scratch = fixture(self, project_with_copy)
        main = Path(self.scratch.name) / "project"
        self.workspace = main / ".agents_workspace"
        self.branch = "ceh-ws/project/w1"
        self.nested = main / ".claude" / "worktrees" / "w1" / ".agents_workspace"

    def run_main(self, event, payload=None):
        argv = ["sync", event] + ([str(self.nested)] if event == "end-worker" else [])
        stdin = io.StringIO(json.dumps(payload or {}))
        with (
            patch.object(sync.sys, "argv", argv),
            patch.object(sync.sys, "stdin", stdin),
            patch.object(sync, "detach"),
        ):
            sync.main()

    def test_session_end_merges_the_branch_when_cwd_is_the_nested_workspace(self):
        run_git(self.nested, "add", "doc.md")
        run_git(self.nested, "commit", "-q", "-m", "worker edit")
        head = run_git(self.nested, "rev-parse", "HEAD")
        self.run_main("end-worker")
        merged = subprocess.run(
            [
                "git",
                "-C",
                str(self.workspace),
                "merge-base",
                "--is-ancestor",
                head,
                "project",
            ]
        )
        self.assertEqual(merged.returncode, 0)

    def test_stop_commits_the_change_when_cwd_is_the_nested_workspace(self):
        self.run_main("commit", {"cwd": str(self.nested), "hook_event_name": "Stop"})
        self.assertEqual(run_git(self.nested, "status", "--porcelain"), "")
        self.assertEqual(
            run_git(self.nested, "log", "-1", "--format=%s"),
            "chore(workspace): sync worktree w1",
        )


class WorktreeCwdInMainCheckoutTests(unittest.TestCase):
    """A worktree session whose cwd moved into the main checkout
    (fix/20261204-104340-workspace-sync-main-workspace-cwd)."""

    setUp = WorktreeCwdInsideWorkspaceTests.setUp

    def run_main(self, argv, project, payload=None):
        stdin = io.StringIO(json.dumps(payload or {}))
        with (
            patch.object(sync.sys, "argv", ["sync", *argv]),
            patch.object(sync.sys, "stdin", stdin),
            patch.object(sync, "detach"),
            patch.dict(sync.os.environ, {"CLAUDE_PROJECT_DIR": str(project)}),
        ):
            sync.main()

    def stop(self, cwd, project):
        self.run_main(["commit"], project, {"cwd": str(cwd), "hook_event_name": "Stop"})
        return run_git(self.nested, "status", "--porcelain")

    def test_stop_commits_the_worker_change_when_cwd_is_in_the_main_checkout(self):
        folder = self.workspace / "product"
        folder.mkdir()
        for cwd in (folder, self.workspace.parent):
            with self.subTest(cwd=cwd.name):
                (self.nested / f"{cwd.name}.md").write_text("worker edit\n")
                self.assertEqual(self.stop(cwd, self.nested.parent), "")

    def test_session_end_commits_and_merges_when_cwd_is_in_the_main_checkout(self):
        self.run_main(["end-worker", str(self.workspace)], self.nested.parent)
        self.assertEqual((self.workspace / "doc.md").read_text(), "worker edit\n")

    def test_stop_leaves_the_worktree_alone_when_the_project_is_the_main_checkout(self):
        self.assertEqual(self.stop(self.workspace, self.workspace.parent), "?? doc.md")

    def test_stop_leaves_the_worktree_alone_when_cwd_is_in_another_repo(self):
        other = self.workspace.parent.parent / "other"
        other.mkdir()
        run_git(other, "init", "-q")
        self.assertEqual(self.stop(other, self.nested.parent), "?? doc.md")


class MissingWorkspaceCopyTests(unittest.TestCase):
    """A worktree session whose workspace worktree could not be added is told so
    (fix/20261218-111946-worker-without-workspace-copy)."""

    def setUp(self):
        self.scratch = fixture(self, project)
        self.top = Path(self.scratch.name) / "project" / ".claude" / "worktrees" / "w1"

    def start(self, hook="SessionStart"):
        payload = {"cwd": str(self.top), "hook_event_name": hook, "agent_id": "w1"}
        out = io.StringIO()
        with (
            patch.object(sync.sys, "argv", ["sync", "start"]),
            patch.object(sync.sys, "stdin", io.StringIO(json.dumps(payload))),
            patch.object(sync.sys, "stdout", out),
            patch.object(sync, "detach", side_effect=copy_in_process),
        ):
            sync.main()
        return out.getvalue()

    def test_start_tells_the_session_when_the_add_left_no_copy(self):
        for hook in ("SessionStart", "PostToolUse", "SubagentStart"):
            with (
                self.subTest(hook=hook),
                patch.object(sync, "add_worktree", return_value=False),
            ):
                context = json.loads(self.start(hook))["hookSpecificOutput"]
                self.assertEqual(context["hookEventName"], hook)
                self.assertIn(
                    "has no .agents_workspace copy", context["additionalContext"]
                )
                self.assertNotIn("commit them in it", context["additionalContext"])

    def test_start_tells_the_session_when_a_plain_folder_holds_the_place(self):
        (self.top / ".agents_workspace").mkdir()
        (self.top / ".agents_workspace" / "plan.md").write_text("worker plan\n")
        self.assertIn("has no .agents_workspace copy", self.start())

    def test_start_with_a_copy_gives_only_the_commit_note(self):
        out = self.start()
        self.assertIn("commit them in it", out)
        self.assertNotIn("has no .agents_workspace copy", out)


class CutOffWorkspaceCopyTests(unittest.TestCase):
    """A workspace copy whose `git worktree add` was stopped partway
    (fix/20261222-142758-cut-off-workspace-copy). Git then shows every file it did not
    check out as deleted."""

    def setUp(self):
        self.scratch = fixture(self, project_with_plans)
        self.workspace = Path(self.scratch.name) / "project" / ".agents_workspace"
        self.top = self.workspace.parent / ".claude" / "worktrees" / "w1"
        self.branch = "ceh-ws/project/w1"
        self.path = self.top / ".agents_workspace"
        self.names = PLANS

    def run_main(self, event, hook, cwd=None):
        out, self.detach = run_hook(
            event, hook, str(cwd or self.top), self.scratch.name
        )
        return out

    def record(self):
        return next((self.workspace / ".git" / "worktrees").glob("*"))

    def cut_off(self, age=-3600):
        """The state the workers were found in, index.lock already deleted by hand: no index, one
        file missing, one cut short, the record locked as initializing. The default age keeps the
        copy too fresh to repair, however slow the test runs. It starts from the copy a session
        start made, which every caller asks for before anything else."""
        fill(self.scratch.name, project_started)
        (self.record() / "index").unlink()
        (self.path / "b.md").write_text("plan")
        (self.path / "c.md").unlink()
        locked = self.record() / "locked"
        locked.write_text("initializing")
        then = locked.stat().st_mtime - age
        for file in (locked, self.path / "b.md"):
            os.utime(file, (then, then))

    def hold(self):
        return self.workspace / ".git" / "ceh-held" / sync.pending_name(self.branch)

    def commit_by_hand(self):
        run_git(self.path, "add", "-A")
        run_git(self.path, "commit", "-q", "-m", "worker commit")

    def assert_main_unchanged(self):
        self.assertEqual(self.main_files(), self.names)
        for name in self.names:
            self.assertEqual((self.workspace / name).read_text(), f"plan {name}\n" * 3)

    def tip(self):
        return run_git(self.workspace, "rev-parse", self.branch)

    def main_files(self):
        return run_git(self.workspace, "ls-files").splitlines()

    def test_a_copy_slower_than_the_hook_is_finished_in_the_background(self):
        # A smudge filter holds the checkout at c.md until the test lets it go on.
        go = Path(self.scratch.name) / "go"
        self.addCleanup(go.touch)
        (self.workspace / ".gitattributes").write_text("c.md filter=slow\n")
        smudge = f"while [ ! -e '{go.as_posix()}' ]; do sleep 0.1; done; cat"
        run_git(self.workspace, "config", "filter.slow.smudge", smudge)
        workers = []
        real = sync.detach

        def detach(*args):
            workers.append(real(*args))
            return workers[-1]

        with patch.object(sync, "HOOK_BUDGET", 0):
            out, _ = run_hook(
                "start", "SessionStart", str(self.top), self.scratch.name, detach
            )
        self.assertIn("still being made", out)
        self.assertIn(self.hold().as_posix(), out)
        self.assertIn(
            "commit them in it", out
        )  # it gets no other note once it is whole
        self.assertIsNone(workers[0].poll())
        go.touch()
        workers[0].wait(120)
        # Whole with no later event.
        self.assertEqual((self.path / "c.md").read_text(), "plan c.md\n" * 3)
        self.assertEqual(run_git(self.path, "status", "--porcelain"), "")
        self.assertFalse(self.hold().exists())

    def test_a_long_copy_keeps_its_hold_fresh_so_no_event_repairs_it(self):
        self.hold().parent.mkdir()
        self.hold().write_text(run_git(self.workspace, "rev-parse", "HEAD"))
        os.utime(self.hold(), (1, 1))
        nap = ("-c", "alias.nap=!sleep 2", "nap")
        with patch.object(sync, "BEAT", 0.1):
            code, _ = sync.run_until(
                time.monotonic() + 60, self.workspace, *nap, hold=self.hold()
            )
        self.assertEqual(code, 0)
        self.assertTrue(self.hold().stat().st_mtime > 1)

    def test_a_copy_past_the_workers_time_is_told_and_finished_by_the_next_start(self):
        # A smudge filter that says it began and then sleeps holds the checkout at c.md.
        begun = Path(self.scratch.name) / "begun"
        (self.workspace / ".gitattributes").write_text("c.md filter=slow\n")
        smudge = f": > '{begun.as_posix()}'; sleep 15; cat"
        run_git(self.workspace, "config", "filter.slow.smudge", smudge)
        adds = []

        class Add(subprocess.Popen):
            """Starts the worker's wait for `git worktree add` once the checkout is at c.md. A busy
            machine takes longer to get there than the worker waits, and a kill before that leaves
            no half-made copy to test."""

            def communicate(self, *args, **more):
                if "worktree" in self.args and "add" in self.args and not adds:
                    adds.append(self)
                    while not begun.exists() and self.poll() is None:
                        time.sleep(0.05)
                return super().communicate(*args, **more)

        with (
            # Used up before the add, on any machine.
            patch.object(sync, "COPY_TIME", 0),
            patch.object(sync.subprocess, "Popen", Add),
        ):
            out = self.run_main("start", "SessionStart")
        self.assertIn("copy is only half made", out)
        self.assertNotIn("commit them in it", out)
        # Returns once no process of the add holds its output pipe: a checkout that outlived the
        # kill finishes first, and has written the index.
        adds[0].communicate()
        self.assertFalse((self.record() / "index").exists())

        run_git(self.workspace, "config", "--unset", "filter.slow.smudge")
        for file in (
            self.record() / "locked",
            self.record() / "index.lock",
            self.hold(),
        ):
            if file.exists():
                os.utime(file, (1, 1))
        with patch.object(sync, "HOOK_BUDGET", 600):  # the repair is not timed here
            out = self.run_main("start", "SessionStart")
        self.assertIn("commit them in it", out)
        self.assertEqual((self.path / "c.md").read_text(), "plan c.md\n" * 3)
        self.assertEqual(run_git(self.path, "status", "--porcelain"), "")
        self.assertFalse((self.record() / "locked").exists())
        self.assertFalse(self.hold().exists())

    def test_no_event_commits_or_merges_from_a_half_made_copy(self):
        self.cut_off()
        before = self.tip()
        for state in ("locked", "no index", "held"):
            for event, hook in (("commit", "Stop"), ("end-worker", "SessionEnd")):
                # No state has an index.lock, which would make git refuse by itself.
                self.hold().unlink(missing_ok=True)
                (self.record() / "index").unlink(missing_ok=True)
                if state != "no index":  # filled again by hand, the files stay missing
                    run_git(self.path, "read-tree", "HEAD")
                if state != "locked":
                    (self.record() / "locked").unlink(missing_ok=True)
                if state == "held":
                    self.hold().parent.mkdir(exist_ok=True)
                    self.hold().write_text(before)
                with (
                    self.subTest(state=state, event=event),
                    patch.object(sync, "settled", return_value=False),
                ):
                    self.run_main(event, hook)
                    self.assertEqual(self.tip(), before)
                    self.assert_main_unchanged()

    def test_stop_tells_the_session_that_nothing_was_committed(self):
        self.cut_off()
        out = json.loads(self.run_main("commit", "Stop"))
        self.assertIn("was committed or merged", out["systemMessage"])

    def test_repair_restores_missing_and_short_files_and_keeps_the_workers_own(self):
        self.cut_off(age=120)
        with (self.path / "a.md").open("a") as file:
            file.write("worker line\n")
        (self.path / "note.md").write_text("worker note\n")
        self.run_main("end-worker", "SessionEnd")
        self.assertEqual(self.main_files(), [*self.names, "note.md"])
        self.assertEqual(
            (self.workspace / "a.md").read_text(), "plan a.md\n" * 3 + "worker line\n"
        )
        for name in ("b.md", "c.md"):
            self.assertEqual((self.workspace / name).read_text(), f"plan {name}\n" * 3)
        self.assertFalse((self.record() / "locked").exists())

    def test_text_written_over_a_missing_or_short_file_is_held_until_its_lines_are_back(
        self,
    ):
        self.cut_off(age=120)
        (self.path / "a.md").write_text("plan a.md\n")  # the worker removed its end
        (self.path / "b.md").write_text("new entry\n")
        (self.path / "c.md").write_text("new entry\n")
        out = json.loads(self.run_main("commit", "Stop"))["systemMessage"]
        self.assertIn("a.md, b.md, c.md", out)
        self.run_main("end-worker", "SessionEnd")
        self.assert_main_unchanged()
        self.assertEqual((self.path / "a.md").read_text(), "plan a.md\n")

        for name in self.names:
            (self.path / name).write_text(f"plan {name}\n" * 3 + "new entry\n")
        self.run_main("end-worker", "SessionEnd")
        for name in self.names:
            self.assertIn("new entry", (self.workspace / name).read_text())

    def test_a_missing_file_committed_as_a_rename_never_reaches_main(self):
        self.cut_off(age=120)
        (self.path / "b.md").write_text("plan b.md\n" * 3)
        (self.path / "d.md").write_text("plan c.md\n" * 3)  # git reads c.md as renamed
        self.commit_by_hand()
        self.run_main("end-worker", "SessionEnd")
        self.assert_main_unchanged()
        # Removing the copy, record and all, does not release its branch.
        run_git(self.workspace, "worktree", "remove", "-f", "-f", str(self.path))
        out = self.run_main("start", "SessionStart", self.workspace.parent)
        self.assertIn(f"{self.branch} were not merged", out)
        self.assert_main_unchanged()
        # Nor does a new worktree of the same name.
        self.assertIn("copy is only half made", self.run_main("start", "SessionStart"))
        os.utime(self.hold(), (1, 1))
        self.run_main("end-worker", "SessionEnd")
        self.assert_main_unchanged()

    def test_a_short_file_committed_by_hand_never_reaches_main(self):
        self.cut_off(age=120)
        (self.path / "b.md").write_text("")
        (self.path / "c.md").write_text("plan c.md\n" * 3)
        self.commit_by_hand()
        self.assertIn("b.md", self.run_main("commit", "Stop"))
        self.run_main("end-worker", "SessionEnd")
        self.assert_main_unchanged()
        # Putting the file back and committing it releases the copy.
        (self.path / "b.md").write_text("plan b.md\n" * 3)
        self.commit_by_hand()
        self.run_main("end-worker", "SessionEnd")
        self.assertFalse(self.hold().exists())

    def test_releasing_a_held_copy_never_commits_its_missing_files_as_deleted(self):
        self.cut_off(age=120)
        run_git(self.path, "read-tree", "HEAD")
        (self.path / "a.md").write_text("reworked plan\n")
        run_git(self.path, "add", "a.md")
        run_git(self.path, "commit", "-q", "-m", "worker commit")
        (self.path / "b.md").write_text("new entry\n")
        out = json.loads(self.run_main("commit", "Stop"))["systemMessage"]
        self.assertIn("a.md", out)
        self.assertIn("b.md", out)
        # The release command of the message.
        run_git(self.path, "worktree", "unlock", str(self.path))
        self.hold().unlink()
        self.run_main("end-worker", "SessionEnd")
        self.assertEqual(self.main_files(), self.names)
        self.assertEqual((self.workspace / "a.md").read_text(), "reworked plan\n")
        self.assertEqual((self.workspace / "c.md").read_text(), "plan c.md\n" * 3)

    def test_a_repaired_copy_takes_in_what_the_main_workspace_committed_since(self):
        self.cut_off(age=120)
        (self.workspace / "later.md").write_text("later plan\n")
        run_git(self.workspace, "add", "-A")
        run_git(self.workspace, "commit", "-q", "-m", "later plan")
        self.run_main("start", "SessionStart")
        self.assertEqual((self.path / "later.md").read_text(), "later plan\n")

    def test_a_folder_git_no_longer_knows_counts_as_a_missing_copy(self):
        self.cut_off(age=120)
        shutil.rmtree(self.record())
        out = self.run_main("start", "SessionStart")
        self.assertIn("has no .agents_workspace copy", out)

    def test_a_slow_repair_leaves_the_merge_to_a_detached_process(self):
        self.cut_off(age=120)
        (self.path / "note.md").write_text("worker note\n")
        with patch.object(sync, "MERGE_TIME", 1000, create=True):
            self.run_main("subagent-end", "SubagentStop")
        self.assertIn("end-worker", self.detach.call_args_list[0].args)
        self.assert_main_unchanged()
        self.assertFalse(self.hold().exists())

    def main_commit(self, name, text):
        (self.workspace / name).write_text(text)
        run_git(self.workspace, "add", "-A")
        run_git(self.workspace, "commit", "-q", "-m", "main edit")

    def test_a_copy_cut_off_by_an_older_version_stays_held_after_its_removal(self):
        self.cut_off(age=120)
        self.commit_by_hand()  # no hold: the older version wrote none
        self.assertFalse(self.hold().exists())
        self.run_main("start", "SessionStart", self.workspace.parent)
        run_git(self.workspace, "worktree", "remove", "-f", "-f", str(self.path))
        self.run_main("start", "SessionStart", self.workspace.parent)
        self.assert_main_unchanged()

    def test_an_edit_in_the_main_workspace_never_counts_as_the_copys_own(self):
        self.cut_off(age=120)
        self.commit_by_hand()  # b.md short, c.md deleted
        self.run_main("commit", "Stop")
        run_git(self.workspace, "worktree", "remove", "-f", "-f", str(self.path))
        self.main_commit("a.md", "main rewrote\n")
        self.run_main("start", "SessionStart")  # a new copy, with main merged in
        os.utime(self.hold(), (1, 1))
        out = json.loads(self.run_main("commit", "Stop"))["systemMessage"]
        self.assertIn("b.md, c.md", out)
        self.assertNotIn("a.md", out)
        # Follow the message: restore each named file from the version it shows.
        base = re.search(r"git show ([0-9a-f]{40}):", out)[1]
        for name in ("b.md", "c.md"):
            text = run_git(self.path, "show", f"{base}:{name}") + "\n"
            (self.path / name).write_text(text)
        self.commit_by_hand()
        self.run_main("end-worker", "SessionEnd")
        self.assertFalse(self.hold().exists())
        self.assertEqual((self.workspace / "a.md").read_text(), "main rewrote\n")
        self.assertEqual((self.workspace / "c.md").read_text(), "plan c.md\n" * 3)

    def test_a_repair_cut_off_after_it_took_in_main_is_finished(self):
        self.cut_off(age=120)
        (self.path / "note.md").write_text("worker note\n")
        self.main_commit("a.md", "main rewrote\n")
        real = sync.take_in

        def killed(*args):
            real(*args)
            return False

        with patch.object(sync, "take_in", killed):
            self.run_main("start", "SessionStart")
        self.assertTrue(self.hold().exists())
        for file in (self.hold(), self.record() / "locked"):
            os.utime(file, (1, 1))
        self.run_main("end-worker", "SessionEnd")
        self.assertFalse(self.hold().exists())
        self.assertEqual((self.workspace / "a.md").read_text(), "main rewrote\n")
        self.assertIn("note.md", self.main_files())

    def test_a_copy_of_another_branch_is_not_repaired(self):
        self.cut_off(age=120)
        tip = self.tip()
        run_git(self.workspace, "switch", "-q", "-c", "other")
        self.main_commit("other.md", "other\n")
        out = json.loads(self.run_main("commit", "Stop"))["systemMessage"]
        self.assertIn(self.branch, out)
        self.assertEqual(self.tip(), tip)
        self.assertTrue((self.record() / "locked").exists())

    def test_a_folder_in_the_place_of_a_missing_file_holds_the_copy(self):
        self.cut_off(age=120)
        (self.path / "c.md").mkdir()
        (self.path / "c.md" / "note.md").write_text("worker note\n")
        out = json.loads(self.run_main("commit", "Stop"))["systemMessage"]
        self.assertIn("c.md", out)
        self.run_main("end-worker", "SessionEnd")
        self.assert_main_unchanged()

    def test_an_unfinished_merge_in_a_held_copy_can_be_aborted(self):
        self.cut_off(age=120)
        run_git(self.path, "read-tree", "HEAD")
        record = self.record()
        (record / "MERGE_HEAD").write_text(self.tip() + "\n")
        (record / "index.lock").touch()
        os.utime(record / "index.lock", (1, 1))
        out = json.loads(self.run_main("commit", "Stop"))["systemMessage"]
        self.assertIn("merge is in progress", out)
        self.assertFalse((record / "index.lock").exists())

    def test_a_failing_git_command_is_named_with_a_way_out_that_works(self):
        self.cut_off(age=120)
        self.hold().parent.mkdir(exist_ok=True)
        self.hold().write_text("")
        os.utime(self.hold(), (1, 1))
        out = json.loads(self.run_main("commit", "Stop"))["systemMessage"]
        self.assertIn("git merge-base or diff failed", out)
        self.assertIn("worktree remove -f -f", out)
        run_git(self.workspace, "worktree", "remove", "-f", "-f", str(self.path))
        self.assertIn("commit them in it", self.run_main("start", "SessionStart"))
        self.assertFalse(self.hold().exists())

    def test_a_held_folder_git_no_longer_knows_says_to_move_it_away(self):
        self.cut_off(age=120)
        self.run_main("commit", "Stop")
        self.hold().parent.mkdir(exist_ok=True)
        self.hold().write_text(self.tip())
        shutil.rmtree(self.record())
        for event, hook in (("start", "SessionStart"), ("commit", "Stop")):
            self.assertIn("Move that folder", self.run_main(event, hook))
        self.path.rename(self.top / "moved")
        self.assertIn("commit them in it", self.run_main("start", "SessionStart"))

    def test_two_starts_at_once_leave_no_hold_on_a_whole_copy(self):
        real = sync.prune

        def other_start_first(main_ws):
            real(main_ws)
            run_git(main_ws, "worktree", "add", "-q", "-b", self.branch, str(self.path))

        with patch.object(sync, "prune", other_start_first):
            out = self.run_main("start", "SessionStart")
        self.assertIn("commit them in it", out)
        self.assertFalse(self.hold().exists())

    def test_a_main_workspace_with_a_separate_git_folder_gets_copies(self):
        git_folder = Path(self.scratch.name) / "separate.git"
        run_git(self.workspace, "init", "-q", f"--separate-git-dir={git_folder}")
        self.assertIn("commit them in it", self.run_main("start", "SessionStart"))
        self.assertTrue((self.path / "a.md").exists())

    def test_a_slow_repair_leaves_the_commit_to_a_later_event(self):
        self.cut_off(age=120)
        (self.path / "note.md").write_text("worker note\n")
        before = self.tip()
        with patch.object(sync, "MERGE_TIME", 1000, create=True):
            self.run_main("commit", "Stop")
        self.assertEqual(self.tip(), before)
        self.run_main("commit", "Stop")
        self.assertNotEqual(self.tip(), before)

    def test_a_removed_half_made_copy_frees_its_branch(self):
        self.cut_off(age=120)
        shutil.rmtree(self.path)
        self.run_main("start", "SessionStart", self.workspace.parent)
        self.assertEqual(run_git(self.workspace, "branch", "--list", "ceh-ws/*"), "")

    def test_a_copy_is_held_when_main_shares_no_commit_with_it(self):
        self.cut_off(age=120)
        run_git(self.workspace, "switch", "-q", "--orphan", "fresh")
        run_git(self.workspace, "commit", "-q", "--allow-empty", "-m", "new root")
        run_git(self.workspace, "branch", "-M", "project")
        out = json.loads(self.run_main("commit", "Stop"))["systemMessage"]
        self.assertIn("git merge-base or diff failed", out)
        self.assertTrue(self.hold().exists())

    def test_a_repo_of_its_own_in_the_copys_place_is_not_cut_off(self):
        self.path.mkdir()
        run_git(self.path, "init", "-q")
        self.assertIn("commit them in it", self.run_main("start", "SessionStart"))

    def test_start_never_concludes_a_merge_in_the_main_workspace(self):
        merge_head = self.workspace / ".git" / "MERGE_HEAD"
        merge_head.write_text(run_git(self.workspace, "rev-parse", "HEAD") + "\n")
        (self.workspace / "a.md").write_text("half resolved\n")
        self.run_main("start", "SessionStart")
        self.assertTrue(merge_head.exists())

    def test_start_reuses_a_branch_git_has_packed(self):
        run_git(self.workspace, "branch", self.branch)
        run_git(self.workspace, "pack-refs", "--all")
        self.assertIn("commit them in it", self.run_main("start", "SessionStart"))
        self.assertTrue((self.path / "a.md").exists())

    def test_a_branch_another_process_merged_is_not_reported_as_failed(self):
        unmerged = [self.branch, ""]  # what git lists before the merge and after it

        def git(repo, *args):
            return 0, unmerged.pop(0) if "--no-merged=HEAD" in args else ""

        with (
            patch.object(sync, "git", git),
            patch.object(sync, "merge", return_value=False),
        ):
            self.assertEqual(sync.catch_up(self.workspace, "project"), ([], []))

    def test_a_stop_with_nothing_to_do_starts_three_git_processes(self):
        with patch.object(sync, "git", wraps=sync.git) as commands:
            self.run_main("commit", "Stop", self.workspace.parent)
        # Find the checkout, check the workspace, ask for its status.
        self.assertEqual(commands.call_count, 3)

    def test_the_branch_name_is_the_one_git_prints(self):
        run_git(self.workspace, "switch", "-q", "-c", "plän")
        _, printed = sync.git(self.workspace, "branch", "--show-current")
        self.assertEqual(sync.current_branch(self.workspace), printed)
        run_git(self.workspace, "switch", "-q", "--detach")
        self.assertEqual(sync.current_branch(self.workspace), "")


if __name__ == "__main__":
    unittest.main()
