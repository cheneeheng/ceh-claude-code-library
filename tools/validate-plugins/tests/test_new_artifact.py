"""`artifact.py new`: the dated path and the template in one call. And the skills that save a YAML
file: they take the path from it, and leave the render to the plugin's hook where there is one."""

from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[3]
PLUGINS = REPO / "plugins/standalone"
CLI = PLUGINS / "ceh-build-plan/scripts/artifact.py"
UV = shutil.which("uv")
SKILLS = [
    p
    for top in (
        PLUGINS.glob("*/skills/*/SKILL.md"),
        REPO.glob(".claude/skills/*/SKILL.md"),
    )
    for p in top
    if (p.parent / "scripts/artifact.py").exists()
]
NEW = re.compile(r"artifact\.py new \$\{CLAUDE_SKILL_DIR\}/(\S+) ([^`]+)`")
# A render ordered after a save, whatever ran before it. The stale-Markdown repair and the step
# without the hook are worded otherwise.
ORDERED = re.compile(
    r"(?:last edit(?: to each)?|last write to the YAML|each edit|the edit|Then|then)[^.]{0,20},? "
    r"(?:render it\b|run\b[^.]{0,60}(?:artifact\.py render|`render`))"
)


def text(path):
    return " ".join(path.read_text(encoding="utf-8").split())


@unittest.skipUnless(UV, "uv not on PATH")
class NewCommandTests(unittest.TestCase):
    def new(self, *args):
        return subprocess.run(
            [UV, "run", "-q", "--script", str(CLI), "new", *map(str, args)],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )

    def test_it_prints_the_dated_path_then_the_template_and_creates_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            template = Path(tmp) / "x.template.yaml"
            template.write_text("schema: x/v1\ntitle: <é>\n", encoding="utf-8")
            r = self.new(template, f"{tmp}/qa/STAMP-id/REPORT.yaml")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            path, _, rest = r.stdout.partition("\n")
            self.assertRegex(path, r"/qa/\d{8}-\d{6}-id/REPORT\.yaml$")
            self.assertEqual(rest, "schema: x/v1\ntitle: <é>\n")
            self.assertEqual([p.name for p in Path(tmp).iterdir()], [template.name])

    def test_a_path_without_stamp_a_missing_template_or_argument_exits_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            template = Path(tmp) / "x.template.yaml"
            template.write_text("schema: x/v1\n", encoding="utf-8")
            for args in (
                (template, "plan/x.yaml"),
                (Path(tmp) / "none.yaml", "plan/STAMP-x.yaml"),
                (template,),
            ):
                with self.subTest(args=args):
                    r = self.new(*args)
                    self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                    self.assertNotIn("schema:", r.stdout)


class SkillTests(unittest.TestCase):
    def test_a_skill_with_the_script_takes_a_dated_path_from_it(self):
        for skill in SKILLS:
            body = text(skill)
            if "%Y%m%d" in body:
                with self.subTest(skill=skill.parent.name):
                    self.assertRegex(body, NEW)
                    self.assertRegex(body, r"[Ww]ithout uv, take the time from `date")

    def test_each_new_command_names_a_template_that_exists_and_a_stamp(self):
        found = [(s, m) for s in SKILLS for m in NEW.finditer(text(s))]
        self.assertGreater(len(found), 15)
        for skill, m in found:
            with self.subTest(skill=skill.parent.name):
                self.assertTrue((skill.parent / m[1]).is_file(), m[1])
                self.assertEqual(m[2].count("STAMP"), 1, m[2])

    def test_a_skill_with_the_hook_orders_no_render_after_a_save(self):
        for skill in SKILLS:
            plugin = skill.parents[2]
            if (plugin / "scripts/artifact-render-hook.py").exists():
                with self.subTest(skill=skill.parent.name):
                    found = ORDERED.search(text(skill))
                    self.assertIsNone(found, found and found[0])


if __name__ == "__main__":
    unittest.main()
