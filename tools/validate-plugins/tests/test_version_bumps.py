"""The `version-bumps` check, and the script that makes the bump it asks for."""

import contextlib
import datetime
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "checks"))

import common  # noqa: E402
import version_bumps  # noqa: E402

SCRIPT = ROOT.parents[1] / ".claude/skills/add-plugin-component/scripts/bump_version.py"
PLUGIN = "plugins/standalone/ceh-demo"
MANIFEST = f"{PLUGIN}/.claude-plugin/plugin.json"


class TempRepo(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)

    def write(self, name: str, text: str) -> None:
        path = self.repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="")

    def read(self, name: str) -> str:
        return (self.repo / name).read_bytes().decode("utf-8")


class VersionBumpsTests(TempRepo):
    def git(self, *args: str) -> None:
        identity = ("-c", "user.name=t", "-c", "user.email=t@example.com")
        subprocess.run(
            ["git", "-C", str(self.repo), *identity, *args],
            check=True,
            capture_output=True,
        )

    def version(self, version: str) -> None:
        self.write(MANIFEST, json.dumps({"name": "ceh-demo", "version": version}))

    def commit_as_main(self) -> None:
        self.git("add", "-A")
        self.git("commit", "-qm", "x")
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")

    @classmethod
    def setUpClass(cls):
        """One repository, copied for each test: a git call is slow on Windows."""
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        seed = cls()
        seed.repo = cls.seed = Path(tmp.name)
        seed.git("init", "-q")
        seed.version("1.0.9")
        seed.write(f"{PLUGIN}/README.md", "old\n")
        seed.commit_as_main()

    def setUp(self):
        super().setUp()
        shutil.copytree(self.seed, self.repo, dirs_exist_ok=True)

    def problems(self, ci: str = "") -> list[str]:
        with (
            patch.object(common, "REPO", self.repo),
            patch.object(version_bumps, "REPO", self.repo),
            patch.dict(os.environ, {"CI": ci}),
            contextlib.redirect_stderr(io.StringIO()),
        ):
            common._unignored_dirs.cache_clear()
            found = common.run_check(version_bumps.check)
        common.errors.clear()
        return found

    def test_unchanged_plugin_passes(self):
        self.assertEqual(self.problems(), [])

    def test_changed_plugin_needs_a_higher_version(self):
        self.write(f"{PLUGIN}/README.md", "new\n")
        for version, passes in (
            ("1.0.9", False),
            ("1.0.8", False),
            ("1.0.10", True),  # numbers, not text
        ):
            with self.subTest(version=version):
                self.version(version)
                self.assertEqual(self.problems() == [], passes)

    def test_new_untracked_file_counts(self):
        self.write(f"{PLUGIN}/skills/new/SKILL.md", "x\n")
        self.assertEqual(len(self.problems()), 1)

    def test_file_moved_to_another_plugin_counts(self):
        self.write("plugins/standalone/ceh-new/README.md", "old\n")
        (self.repo / PLUGIN / "README.md").unlink()
        self.git("add", "-A")
        found = self.problems()
        self.assertEqual(len(found), 1)
        self.assertIn("ceh-demo", found[0])

    def test_audit_state_alone_needs_no_bump(self):
        self.write(f"{PLUGIN}/.claude-plugin/prompting-guide-audit.yaml", "a: 1\n")
        self.assertEqual(self.problems(), [])

    def test_number_main_took_meanwhile_fails_before_and_after_the_merge(self):
        self.git("branch", "-M", "work")
        self.git("checkout", "-qb", "main")
        self.version("1.0.10")
        self.commit_as_main()
        self.git("checkout", "-q", "work")
        self.version("1.0.10")
        self.write(f"{PLUGIN}/README.md", "new\n")
        self.git("commit", "-qam", "y")
        self.assertEqual(len(self.problems()), 1)
        self.git("merge", "-q", "--no-edit", "main")  # equal bumps: no conflict
        self.assertEqual(len(self.problems()), 1)

    def test_uncommitted_merge_of_main_needs_no_bump(self):
        self.git("branch", "-M", "work")
        self.git("checkout", "-qb", "main")
        self.version("1.0.10")
        self.write(f"{PLUGIN}/README.md", "new\n")
        self.commit_as_main()
        self.git("checkout", "-q", "work")
        self.git("merge", "-q", "--no-ff", "--no-commit", "main")
        self.assertEqual(self.problems(), [])
        self.write(f"{PLUGIN}/README.md", "mine\n")
        self.assertEqual(len(self.problems()), 1)

    def test_new_plugin_passes(self):
        self.write(
            "plugins/standalone/ceh-new/.claude-plugin/plugin.json",
            '{"name": "ceh-new", "version": "1.0.0"}',
        )
        self.assertEqual(self.problems(), [])

    def test_no_base_skips_locally_and_fails_in_ci(self):
        self.git("update-ref", "-d", "refs/remotes/origin/main")
        self.assertEqual(self.problems(), [])
        self.assertEqual(len(self.problems(ci="true")), 1)


class BumpScriptTests(TempRepo):
    FILES = {
        MANIFEST: '{\n  "name": "ceh-demo",\n  "version": "1.2.9",\n  "keywords": ["a"]\n}\n',
        ".claude-plugin/marketplace.json": '{\n  "plugins": [\n'
        '    { "name": "ceh-demo-two", "version": "1.2.9" },\n'
        '    { "name": "ceh-demo", "source": "./x", "version": "1.2.9" },\n'
        '    { "name": "ceh-last", "version": "1.2.9" }\n  ]\n}\n',
        "docs/PLUGIN_VERSIONS.md": "| Plugin         | Version | Changed in   |\n"
        "| `ceh-demo-two` | 1.2.9   | `2026-01-01` |\n"
        "| `ceh-demo`     | 1.2.9   | `2026-01-01` |\n",
    }

    def setUp(self):
        super().setUp()
        for name, text in self.FILES.items():
            self.write(name, text)

    def bump(self, *args: str) -> int:
        spec = importlib.util.spec_from_file_location("bump_version", SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with (
            patch.object(module, "REPO", self.repo),
            contextlib.redirect_stdout(io.StringIO()),
            contextlib.redirect_stderr(io.StringIO()),
        ):
            try:
                module.main(list(args))
            except SystemExit as e:
                return 0 if e.code in (None, 0) else 1
        return 0

    def test_each_level(self):
        for level, new in (
            ("patch", "1.2.10"),
            ("minor", "1.3.0"),
            ("major", "2.0.0"),
        ):
            with self.subTest(level=level):
                self.setUp()
                self.assertEqual(self.bump("ceh-demo", level), 0)
                self.assertEqual(json.loads(self.read(MANIFEST))["version"], new)

    def test_only_this_plugin_changes_and_the_layout_stays(self):
        self.assertEqual(self.bump("ceh-demo", "patch"), 0)
        today = datetime.date.today().isoformat()
        for name, text in self.FILES.items():
            with self.subTest(file=name):
                before, after = text.splitlines(), self.read(name).splitlines()
                changed = [(a, b) for a, b in zip(before, after, strict=True) if a != b]
                self.assertEqual(len(changed), 1)
                old, new = changed[0]
                expected = old.replace("1.2.9 ", "1.2.10").replace("1.2.9", "1.2.10")
                self.assertEqual(new, expected.replace("2026-01-01", today))

    def test_a_missing_row_changes_nothing(self):
        self.write("docs/PLUGIN_VERSIONS.md", "| Plugin | Version | Changed in |\n")
        self.assertEqual(self.bump("ceh-demo", "patch"), 1)
        self.assertEqual(self.read(MANIFEST), self.FILES[MANIFEST])

    def test_unknown_plugin_or_level_fails(self):
        self.assertEqual(self.bump("ceh-nope", "patch"), 1)
        self.assertEqual(self.bump("ceh-demo", "huge"), 1)


if __name__ == "__main__":
    unittest.main()
