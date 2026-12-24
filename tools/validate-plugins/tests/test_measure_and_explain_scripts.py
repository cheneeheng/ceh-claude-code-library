"""The scripts of measure-performance and explain-codebase, on short commands and scratch repos."""

import contextlib
import importlib.util
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

PLUGINS = Path(__file__).resolve().parents[3] / "plugins/standalone"
TIME = PLUGINS / "ceh-testing/skills/measure-performance/scripts/time-command.py"
UNCOVERED = (
    PLUGINS
    / "ceh-codebase-explanation/skills/explain-codebase/scripts/list-uncovered-files.py"
)

# No user or system git config, so a machine's ignore file cannot hide a scratch file.
ENV = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")} | {
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_NOSYSTEM": "1",
}


def run(script, *args, cwd):
    return subprocess.run(
        [sys.executable, str(script), *args],
        cwd=cwd,
        env=ENV,
        capture_output=True,
        encoding="utf-8",
    )


class ScratchFolder(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name)


class TimeCommand(ScratchFolder):
    def measure(self, seconds, *options):
        """Run main() in this process on a clock that makes each run take the given time."""
        spec = importlib.util.spec_from_file_location("time_command", TIME)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        ticks = [t for s in seconds for t in (0.0, s)]
        out = io.StringIO()
        with (
            mock.patch("time.perf_counter", side_effect=ticks),
            contextlib.redirect_stdout(out),
        ):
            code = module.main([*options, "--", sys.executable, "-c", ""])
        self.assertEqual(code, 0)
        return out.getvalue().splitlines()

    def test_median_and_range_leave_out_the_warm_up(self):
        lines = self.measure([9, 0.1, 0.04, 0.01, 0.02], "--warmup", "1", "--runs", "4")
        for line in (
            "unit: ms",
            "spread: range",
            "median: 30.0",
            "low: 10.0",
            "high: 100.0",
        ):
            self.assertIn(line, lines)

    def test_unit_seconds(self):
        lines = self.measure(
            [61.5, 60.25, 62], "--unit", "s", "--warmup", "0", "--runs", "3"
        )
        for line in ("unit: s", "median: 61.500", "low: 60.250", "high: 62.000"):
            self.assertIn(line, lines)

    def test_runs_the_command_eleven_times_by_default_with_its_own_options(self):
        script = "import sys; open('ran', 'a').write(sys.argv[1] + ' ')"
        done = run(TIME, "--", sys.executable, "-c", script, "--runs", cwd=self.path)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual((self.path / "ran").read_text(), "--runs " * 11)
        self.assertRegex(done.stdout, r"(?m)^median: \d+\.\d$")

    def test_a_failing_run_gives_its_error_and_no_median(self):
        script = (
            "import os, sys\n"
            "if os.path.exists('ran'): sys.exit('no such table')\n"
            "open('ran', 'w').close()"
        )
        done = run(TIME, "--", sys.executable, "-c", script, cwd=self.path)
        self.assertEqual(done.returncode, 1)
        self.assertIn("no such table", done.stderr)
        self.assertNotIn("median", done.stdout)

    def test_a_missing_command_is_named(self):
        done = run(TIME, "--", "no-such-command-here", cwd=self.path)
        self.assertEqual(done.returncode, 1)
        self.assertIn("no-such-command-here", done.stderr)

    def test_wrong_arguments_are_refused(self):
        command = ("--", sys.executable, "-c", "")
        for args in (
            (),
            ("--",),
            ("--runs", "1", *command),
            ("--warmup", "-1", *command),
        ):
            with self.subTest(args=args):
                self.assertEqual(run(TIME, *args, cwd=self.path).returncode, 2)


class UncoveredFiles(ScratchFolder):
    def files(self, *names):
        for name in names:
            path = self.path / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()

    def repo(self, *names):
        """A git repository with these files tracked, and doc.md kept out of its listing."""
        self.git("init", "-q")
        (self.path / ".git/info").mkdir(exist_ok=True)
        (self.path / ".git/info/exclude").write_text("doc.md\n")
        self.files(*names)
        self.git("add", ".")

    def git(self, *args):
        subprocess.run(
            ["git", *args], cwd=self.path, env=ENV, check=True, capture_output=True
        )

    def check(self, *options, components="", accounting=""):
        (self.path / "doc.md").write_text(
            f"## Components\n\n{components}\n\n## Repo meta\n\n## Accounting\n\n{accounting}\n",
            encoding="utf-8",
        )
        done = run(UNCOVERED, "doc.md", *options, cwd=self.path)
        self.assertEqual(done.stderr, "")
        return done.returncode, done.stdout

    def uncovered(self, *options, **doc):
        """The paths printed as covered by nothing, checked against the exit code."""
        code, out = self.check(*options, **doc)
        _, _, rest = out.partition("Covered by nothing: ")
        paths = [line[2:] for line in rest.splitlines() if line.startswith("  ")]
        self.assertEqual(code, 1 if paths else 0, out)
        self.assertEqual(rest.split("\n", 1)[0], str(len(paths)))
        return paths

    def test_everything_covered_with_each_file_counted_once(self):
        self.repo(
            "src/a.py", "src/b.py", "src/gen/x.py", "src/m/1.sql", "src/m/2.sql", "k"
        )
        code, out = self.check(
            components="### `src/`, `k` — core, calls `lib/`",
            accounting="- Group rule: `src/m/`\n- Excluded: `src/gen/` — generated",
        )
        self.assertEqual(code, 0)
        self.assertEqual(
            out.splitlines()[:5],
            [
                "Files in inventory: 6",
                "Assigned to a component: 3",
                "Covered by a group rule: 2",
                "Excluded: 1",
                "Covered by nothing: 0",
            ],
        )

    def test_lists_tracked_and_untracked_files_nothing_covers(self):
        self.repo("src/a.py", "src2/é x.py", ".gitignore")
        (self.path / ".gitignore").write_text("*.log\n")
        self.files("new.py", "debug.log")
        self.assertEqual(
            self.uncovered(components="### `src/` — core"),
            [".gitignore", "new.py", "src2/é x.py"],
        )

    def test_a_mention_in_prose_covers_nothing(self):
        self.repo("src/a.py", "lib/b.py")
        self.assertEqual(
            self.uncovered(
                components="### `src/` — core, calls `lib/`\n\nCalls `lib/b.py`."
            ),
            ["lib/b.py"],
        )

    def test_patterns(self):
        cases = {
            "*.md": ["docs/a.md", "docs/img/b.md", "src/[id]/p.ts"],
            "**/*.md": ["src/[id]/p.ts"],
            ".": ["docs/a.md", "docs/img/b.md", "src/[id]/p.ts"],
            "./docs": ["README.md", "src/[id]/p.ts"],
            "docs/*/": ["README.md", "docs/a.md", "src/[id]/p.ts"],
            "docs/**": ["README.md", "src/[id]/p.ts"],
            "src/[id]/p.ts": ["README.md", "docs/a.md", "docs/img/b.md"],
        }
        self.repo("README.md", "docs/a.md", "docs/img/b.md", "src/[id]/p.ts")
        for pattern, expected in cases.items():
            with self.subTest(pattern=pattern):
                self.assertEqual(
                    self.uncovered(components=f"### `{pattern}` — x"), expected
                )

    def test_names_a_path_that_matches_no_file(self):
        self.repo("src/a.py")
        code, out = self.check(
            components="### `src/` — core\n\n### `srv/` — typo",
            accounting="- Excluded: `dist/`,\n  `node_modules/` — vendored",
        )
        self.assertEqual(code, 0)
        self.assertIn("Matches no file: `dist/`, `node_modules/`, `srv/`", out)

    def test_per_file_needs_each_file_named_in_its_component(self):
        self.repo("src/a.py", "src/sub/b.py", "src/sub/c.py", "src/m/1.sql", "lib/a.py")
        doc = {
            "components": "### `src/` — core\n\n- `a.py`: x\n- `src/sub/b.py`: y\n- `c.py`: z\n\n"
            "### `lib/` — helpers\n\nUsed by `src/sub/c.py`.",
            "accounting": "- Group rule: `src/m/`",
        }
        self.assertEqual(self.uncovered(**doc), [])
        self.assertEqual(
            self.uncovered("--per-file", **doc), ["lib/a.py", "src/sub/c.py"]
        )
        self.assertEqual(self.uncovered("--per-file", "src/", **doc), ["src/sub/c.py"])

    def test_outside_git_walks_the_folder_without_the_usual_noise(self):
        self.files("a.py", "b.py", "node_modules/x/i.js", "sub/__pycache__/a.pyc")
        with mock.patch.dict(
            ENV, {"GIT_CEILING_DIRECTORIES": str(self.path.parent.resolve())}
        ):
            self.assertEqual(
                self.uncovered(components="### `a.py`, `doc.md` — all"), ["b.py"]
            )

    def test_refuses_a_document_it_cannot_check(self):
        self.repo("a.py")
        (self.path / "doc.md").write_text(
            "# Notes\n\n### `a.py` — not a component\n", encoding="utf-8"
        )
        for name in ("doc.md", "missing.md"):
            with self.subTest(name=name):
                done = run(UNCOVERED, name, cwd=self.path)
                self.assertEqual(done.returncode, 2)
                self.assertIn(name, done.stderr)


if __name__ == "__main__":
    unittest.main()
