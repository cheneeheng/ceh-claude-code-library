"""tools/skills-sync deletes or replaces only skill folders its own manifest lists."""

from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[2] / "skills-sync" / "skills-sync.py"


class SkillsSyncTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.project = Path(scratch.name) / "project"
        self.skills = self.project / ".claude" / "skills"
        self.synced = self.skills / "synced" / "SKILL.md"
        self.mine = self.skills / "mine" / "SKILL.md"
        self.outside = self.project / "outside" / "SKILL.md"
        for path in (self.synced, self.mine, self.outside):
            path.parent.mkdir(parents=True)
            path.write_text("x\n", encoding="utf-8")
        self.gitignore = self.project / ".claude" / ".gitignore"
        self.gitignore.write_bytes(b"skills/synced/\nskills/mine/\n")
        self.source = Path(scratch.name) / "source"
        for name in ("synced", "mine", "fresh"):
            path = self.source / name / "SKILL.md"
            path.parent.mkdir(parents=True)
            path.write_text("new\n", encoding="utf-8")
        self.manifest = self.skills / ".manifest.json"
        self.track("synced")

    def track(self, *names):
        self.manifest.write_text(
            json.dumps({"source": "local", "path": str(self.source), "skills": names}),
            encoding="utf-8",
        )

    def tracked(self):
        return json.loads(self.manifest.read_text(encoding="utf-8"))["skills"]

    def remove(self, names):
        return self.call("remove", "--skills", names)

    def call(self, *args):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            cwd=self.project,
            capture_output=True,
            text=True,
            timeout=60,
        )

    def test_remove_keeps_a_skill_the_manifest_does_not_list(self):
        r = self.remove("synced,mine")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(self.synced.parent.exists())
        self.assertTrue(self.mine.exists(), "deleted a skill the user wrote")
        self.assertEqual(self.tracked(), [])
        self.assertEqual(self.gitignore.read_text(encoding="utf-8"), "skills/mine/\n")
        self.assertIn("mine", r.stderr)

    def test_remove_refuses_a_path_and_deletes_nothing(self):
        r = self.remove("synced,../../outside")
        self.assertTrue(self.outside.exists(), "deleted a folder outside skills/")
        self.assertTrue(self.synced.exists(), "deleted before every name was checked")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("invalid skill name", r.stderr)

    def test_remove_refuses_a_path_the_manifest_lists(self):
        names = ("..", "...", "../../outside", "..\\..\\outside", "C:")
        self.track(*names)
        # A refused run writes nothing, so the runs can share the project and go side by side.
        with ThreadPoolExecutor() as pool:
            results = list(pool.map(self.remove, names))
        self.assertTrue(self.outside.exists())
        self.assertTrue(self.mine.exists())
        for name, r in zip(names, results):
            with self.subTest(name=name):
                self.assertIn("invalid skill name", r.stderr)

    def test_never_replaces_a_skill_the_manifest_does_not_list(self):
        install = ("install", "--path", str(self.source))
        calls = {
            "install": install,
            "first install": install,
            "update": ("update", "--skills", "synced,mine"),
            "add": ("add", "--skills", "mine"),
        }

        def files(project):
            return {
                p.relative_to(project).as_posix(): p.read_bytes()
                for p in project.rglob("*")
                if p.is_file()
            }

        def run(case):
            project = self.project.with_name(case)
            shutil.copytree(self.project, project)
            if case == "first install":
                (project / ".claude" / "skills" / ".manifest.json").unlink()
            before = files(project)
            r = self.call(*calls[case], "--target", str(project))
            return before, files(project), r

        with ThreadPoolExecutor() as pool:
            results = list(pool.map(run, calls))
        for case, (before, after, r) in zip(calls, results):
            with self.subTest(case=case):
                self.assertEqual(after, before)
                self.assertNotEqual(r.returncode, 0)
                self.assertRegex(r.stderr, r"not in the manifest, left alone: .*mine")

    def test_still_replaces_a_listed_skill_and_adds_a_new_one(self):
        for call in (
            ("install", "--path", str(self.source), "--skills", "synced"),
            ("update",),
            ("add", "--skills", "fresh,synced"),
        ):
            with self.subTest(command=call[0]):
                self.synced.write_text("x\n", encoding="utf-8")
                r = self.call(*call)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertEqual(self.synced.read_text(encoding="utf-8"), "new\n")
        self.assertEqual(self.tracked(), ["fresh", "synced"])
        self.assertEqual(self.mine.read_text(encoding="utf-8"), "x\n")

    def test_writes_lf_line_endings(self):
        """Red on Windows only: elsewhere Python never writes CRLF by itself."""
        for call in (("add", "--skills", "fresh"), ("remove", "--skills", "fresh")):
            self.assertEqual(self.call(*call).returncode, 0)
            for path in (self.manifest, self.gitignore):
                with self.subTest(command=call[0], file=path.name):
                    self.assertNotIn(b"\r", path.read_bytes())


if __name__ == "__main__":
    unittest.main()
