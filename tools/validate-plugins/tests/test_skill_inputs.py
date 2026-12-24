"""What a skill needs before a step works: the model of each checked format it reads, and the pytest
add-ons its commands use, which no stack standard installs."""

from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

PLUGINS = Path(__file__).resolve().parents[3] / "plugins/standalone"
UV = shutil.which("uv")

# Skill that reads the format without writing it: the formats it reads.
READS = {
    "ceh-build-plan/skills/review-build-plan": ["architecture/v3"],
    "ceh-build-plan/skills/write-technical-design": ["plan/v2"],
    "ceh-product-direction/skills/find-product-market-fit": ["plan/v2"],
    "ceh-product-direction/skills/write-product-requirements": ["plan/v2"],
    "ceh-product-direction/skills/write-vision-and-strategy": [
        "plan/v2",
        "architecture/v3",
    ],
}


class SkillInputTests(unittest.TestCase):
    @unittest.skipUnless(UV, "uv not on PATH")
    def test_a_skill_can_check_each_format_it_reads_and_says_so(self):
        for skill, formats in READS.items():
            for schema in formats:
                with self.subTest(skill=skill, schema=schema):
                    with tempfile.TemporaryDirectory() as tmp:
                        path = Path(tmp) / "x.yaml"
                        path.write_text(f"schema: {schema}\n", encoding="utf-8")
                        script = PLUGINS / skill / "scripts/artifact.py"
                        r = subprocess.run(
                            [UV, "run", "-q", "--script", str(script), "check", path],
                            capture_output=True,
                            text=True,
                            encoding="utf-8",
                        )
                    # 1 is the model listing the missing keys, 3 is no model.
                    self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                    name = schema.partition("/")[0]
                    body = (PLUGINS / skill / "SKILL.md").read_text(encoding="utf-8")
                    self.assertIn(f"{name}-schema.md", body)

    def test_a_skill_names_the_add_on_behind_each_pytest_option(self):
        for skill, options in {
            "review-test-suite": {
                "-p randomly": "pytest-randomly",
                "--count": "pytest-repeat",
                "-n auto": "pytest-xdist",
            },
            "test-a-bug-fix": {"--count": "pytest-repeat"},
        }.items():
            path = PLUGINS / "ceh-testing/skills" / skill / "SKILL.md"
            body = path.read_text(encoding="utf-8")
            for option, package in options.items():
                with self.subTest(skill=skill, option=option):
                    self.assertIn(option, body)
                    self.assertIn(package, body)

    def test_implement_from_plan_leaves_a_missing_plan_to_write_build_plan(self):
        skill = PLUGINS / "ceh-build-plan/skills/implement-from-plan"
        body = (skill / "SKILL.md").read_text(encoding="utf-8")
        call = 'Invoke the Skill tool with skill="ceh-build-plan:write-build-plan"'
        self.assertIn(call.lower(), " ".join(body.split()).lower())
        self.assertFalse((skill / "assets/plan.template.yaml").exists())


if __name__ == "__main__":
    unittest.main()
