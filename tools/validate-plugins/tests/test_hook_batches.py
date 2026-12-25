import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "checks"))
import common
import hooks


class HookBatchTests(unittest.TestCase):
    def tearDown(self):
        common.errors.clear()

    def test_batches_isolate_roots_preserve_sequences_and_report_every_failure(self):
        seen = []
        coordinator = threading.get_ident()
        with tempfile.TemporaryDirectory() as tmp:
            plugins = []
            for name, script in (("one", "a.py"), ("two", "b.py")):
                plugin = Path(tmp) / name
                (plugin / "scripts").mkdir(parents=True)
                (plugin / "hooks").mkdir()
                (plugin / "hooks/hooks.json").write_text(
                    json.dumps({"command": f"python /scripts/{script}"}),
                    encoding="utf-8",
                )
                (plugin / "scripts" / script).write_text(
                    "import json,sys\nfrom pathlib import Path\n"
                    "p=Path(json.load(sys.stdin)['path'])\n"
                    "n=int(p.read_text()) if p.exists() else 0\n"
                    "p.write_text(str(n+1))\n",
                    encoding="utf-8",
                )
                plugins.append(plugin)

            def fixtures(root):
                def after(index, path, count):
                    self.assertEqual(path.read_text(), str(count))
                    seen.append((index, root))

                return [
                    {
                        "script": "one/a.py",
                        "stdin": {"path": str(root / "a")},
                        "before": lambda: self.assertFalse((root / "a").exists()),
                        "out": "missing-0",
                        "after": lambda: after(0, root / "a", 1),
                    },
                    {
                        "script": "two/b.py",
                        "stdin": {"path": str(root / "b")},
                        "repeat": 2,
                        "out": "missing-1",
                        "after": lambda: after(1, root / "b", 2),
                    },
                    {
                        "script": "one/a.py",
                        "stdin": {"path": str(root / "a")},
                        "before": lambda: self.assertEqual(
                            (root / "a").read_text(), "1"
                        ),
                        "out": "missing-2",
                        "after": lambda: after(2, root / "a", 2),
                    },
                ]

            def fail(where, message):
                self.assertEqual(threading.get_ident(), coordinator)
                common.fail(where, message)

            with (
                patch.object(hooks, "plugin_dirs", return_value=plugins),
                patch.object(hooks, "hook_fixtures", side_effect=fixtures),
                patch.object(hooks, "check_bash", return_value=None),
                patch.object(hooks.os, "cpu_count", return_value=2),
                patch.object(hooks, "fail", side_effect=fail),
            ):
                errors = common.run_check(hooks.check)

        self.assertEqual(sorted(i for i, root in seen), [0, 1, 2])
        roots = dict(seen)
        self.assertEqual(roots[0], roots[2])
        self.assertNotEqual(roots[0], roots[1])
        self.assertEqual(len(errors), 3)
        for i, error in enumerate(errors):
            self.assertIn(f"hook fixture {i}", error)
            self.assertIn(f"missing-{i}", error)

    def test_a_timed_out_fixture_fails_and_the_next_ones_still_run(self):
        def slow_setup():
            raise subprocess.TimeoutExpired("setup-command", 30)

        def run(cmd, input, **kwargs):
            if json.loads(input).get("slow"):
                raise subprocess.TimeoutExpired("hook-command", kwargs["timeout"])
            return subprocess.CompletedProcess(cmd, 0, "", "")

        with tempfile.TemporaryDirectory() as tmp:
            plugin = Path(tmp) / "one"
            (plugin / "hooks").mkdir(parents=True)
            (plugin / "hooks/hooks.json").write_text(
                json.dumps({"command": "python /scripts/a.py"}), encoding="utf-8"
            )
            fixtures = [
                {"script": "one/a.py", "stdin": {"slow": True}},
                {"script": "one/a.py", "stdin": {}, "before": slow_setup},
                {"script": "one/a.py", "stdin": {}, "out": "missing-2"},
            ]
            with (
                patch.object(hooks, "plugin_dirs", return_value=[plugin]),
                patch.object(hooks, "hook_fixtures", return_value=fixtures),
                patch.object(hooks, "check_bash", return_value=None),
                patch.object(hooks.os, "cpu_count", return_value=1),
                patch.object(hooks.shutil, "which", return_value="uv"),
                patch.object(hooks.subprocess, "run", side_effect=run),
            ):
                errors = common.run_check(hooks.check)

        wanted = (
            "'hook-command' timed out after 30 seconds",
            "'setup-command' timed out after 30 seconds",
            "missing-2",
        )
        self.assertEqual(len(errors), 3, errors)
        for i, (error, want) in enumerate(zip(errors, wanted)):
            self.assertIn(f"hook fixture {i} (one/a.py)", error)
            self.assertIn(want, error)

    def test_a_log_read_refused_during_a_merge_is_read_again(self):
        # Windows refuses the read while git replaces the file, or reports the file as missing.
        for error in (PermissionError, FileNotFoundError):
            with self.subTest(error.__name__), tempfile.TemporaryDirectory() as tmp:
                with patch.object(
                    Path, "read_text", side_effect=[error(13, "refused"), "w1\nm1\n"]
                ) as read:
                    self.assertIsNone(hooks.settled(Path(tmp), "w1", "m1"))
                self.assertEqual(read.call_count, 2)


if __name__ == "__main__":
    unittest.main()
