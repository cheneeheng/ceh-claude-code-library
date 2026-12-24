"""`artifact.py list`: every plan of the plan folders with its status, creation time and title, newest
first, and a status filter that refuses an unknown status. Runs through uv, skipped without it."""

from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

CLI = (
    Path(__file__).resolve().parents[3]
    / "plugins/standalone/ceh-build-plan/scripts/artifact.py"
)
UV = shutil.which("uv")


def plan(status, title="T", created="2026-12-01", schema="plan/v2"):
    return f"schema: {schema}\ntitle: {title}\nstatus: {status}\ncreated: {created}\n"


@unittest.skipUnless(UV, "uv not on PATH")
class ListPlansTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.repo = Path(tmp.name)
        files = {
            "plan/20261202-090000-b.yaml": plan("building", '"B: \\"quoted\\""'),
            "plan/20261202-100000-a.yaml": plan("ready", "A é"),
            "plan/20261203-000000-typo.yaml": plan("redy"),
            "plan/20261201-000000-c.yaml": plan("built")
            # A phase's own status and title are indented, so they are never read as the plan's.
            + "phases:\n  - title: X\n    status: ready\n",
            # Generated beside its YAML, so not a second plan.
            "plan/20261201-000000-c.md": "---\nstatus: ready\n---\n",
            "plan/notes.md": "# Notes\n\nstatus: ready\n",
            "plan/20261204-000000-fix.yaml": plan("ready", schema="fix-record/v3"),
            # No time in the name: older than any that has one, whatever its date.
            "plans/late.yaml": plan("ready", created="2026-12-20"),
            "plans/old.md": "---\ntitle: Old\nstatus: ready\ncreated: 2026-10-16\n---\n",
        }
        for name, text in files.items():
            path = cls.repo / ".agents_workspace/product" / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")

    def run_list(self, *args, cwd=None):
        return subprocess.run(
            [UV, "run", "--quiet", "--script", str(CLI), "list", *args],
            cwd=cwd or self.repo,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )

    def rows(self, *args):
        r = self.run_list(*args)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return [line.split("\t") for line in r.stdout.splitlines()]

    def test_every_plan_newest_first(self):
        folder = ".agents_workspace/product/"
        self.assertEqual(
            self.rows(),
            [
                [
                    f"{folder}plan/20261203-000000-typo.yaml",
                    "invalid",
                    "2026-12-03 00:00:00",
                    "T",
                ],
                [
                    f"{folder}plan/20261202-100000-a.yaml",
                    "ready",
                    "2026-12-02 10:00:00",
                    "A é",
                ],
                [
                    f"{folder}plan/20261202-090000-b.yaml",
                    "building",
                    "2026-12-02 09:00:00",
                    'B: "quoted"',
                ],
                [
                    f"{folder}plan/20261201-000000-c.yaml",
                    "built",
                    "2026-12-01 00:00:00",
                    "T",
                ],
                [f"{folder}plans/late.yaml", "ready", "2026-12-20", "T"],
                [f"{folder}plans/old.md", "ready", "2026-10-16", "Old"],
            ],
        )

    def test_the_filter_keeps_the_named_statuses_and_a_plan_with_a_broken_one(self):
        got = self.rows("--status", "ready", "--status", "building")
        self.assertEqual(
            [row[1] for row in got],
            ["invalid", "ready", "building", "ready", "ready"],
        )

    def test_a_named_folder_is_the_only_one_read(self):
        got = self.rows(".agents_workspace/product/plans")
        self.assertEqual([Path(row[0]).name for row in got], ["late.yaml", "old.md"])

    def test_an_unknown_status_and_a_missing_folder_are_refused(self):
        for args, said in (
            (("--status", "redy"), "invalid choice: 'redy'"),
            (("no-such-folder",), "no-such-folder"),
        ):
            with self.subTest(args=args):
                r = self.run_list(*args)
                self.assertEqual(r.returncode, 2, r.stdout)
                self.assertIn(said, r.stdout + r.stderr)

    def test_a_repo_with_no_plan_folder_lists_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self.run_list(cwd=tmp)
        self.assertEqual((r.returncode, r.stdout), (0, ""))


if __name__ == "__main__":
    unittest.main()
