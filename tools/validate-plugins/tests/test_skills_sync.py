"""`remove` of tools/skills-sync deletes only skill folders its own manifest lists."""

from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "checks"))

import common

TOOL = ROOT.parent / "skills-sync"


class RemoveTests:
    """The cases, run once per implementation by the classes below."""

    def command(self) -> list[str]:
        raise NotImplementedError

    def setUp(self):
        self.base = self.command()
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
        self.gitignore.write_text("skills/synced/\nskills/mine/\n", encoding="utf-8")
        self.track("synced")

    def track(self, *names):
        (self.skills / ".manifest.json").write_text(
            json.dumps({"source": "local", "path": "x", "skills": names}),
            encoding="utf-8",
        )

    def tracked(self):
        text = (self.skills / ".manifest.json").read_text(encoding="utf-8")
        return json.loads(text)["skills"]

    def remove(self, names):
        return subprocess.run(
            [*self.base, names],
            cwd=self.project,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",  # Python prints in the Windows code page
            timeout=60,
        )

    def test_keeps_a_skill_the_manifest_does_not_list(self):
        r = self.remove("synced,mine")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(self.synced.parent.exists())
        self.assertTrue(self.mine.exists(), "deleted a skill the user wrote")
        self.assertEqual(self.tracked(), [])
        self.assertEqual(self.gitignore.read_text(encoding="utf-8"), "skills/mine/\n")
        self.assertIn("mine", r.stderr)

    def test_refuses_a_path_and_deletes_nothing(self):
        r = self.remove("synced,../../outside")
        self.assertTrue(self.outside.exists(), "deleted a folder outside skills/")
        self.assertTrue(self.synced.exists(), "deleted before every name was checked")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("invalid skill name", r.stderr)

    def test_refuses_a_path_the_manifest_lists(self):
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


class PythonRemoveTests(RemoveTests, unittest.TestCase):
    def command(self):
        return [sys.executable, str(TOOL / "skills-sync.py"), "remove", "--skills"]


class BashRemoveTests(RemoveTests, unittest.TestCase):
    def command(self):
        bash = common.find_bash()
        if (
            not bash
            or subprocess.run(
                [bash, "-c", "command -v jq"], capture_output=True
            ).returncode
        ):
            self.skipTest("bash or jq unavailable")
        script = (TOOL / "skills-sync.sh").as_posix()
        return [bash, script, "remove", "--skills"]


class PowerShellRemoveTests(RemoveTests, unittest.TestCase):
    def command(self):
        pwsh = shutil.which("pwsh")
        if not pwsh:
            self.skipTest("pwsh unavailable")
        script = str(TOOL / "skills-sync.ps1")
        return [pwsh, "-NoProfile", "-File", script, "remove", "-Skills"]


if __name__ == "__main__":
    unittest.main()
