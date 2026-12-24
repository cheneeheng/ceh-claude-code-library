"""business-plan/v3: the check refuses `status: validated` with a gate below 8, so each skill that
re-scores the gate must say to set `status: draft` in the same edit."""

from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

PLUGIN = (
    Path(__file__).resolve().parents[3] / "plugins/standalone/ceh-product-direction"
)
UV = shutil.which("uv")
SECTIONS = (
    "executive_summary problem target_customer value_proposition solution alternatives market "
    "business_model go_to_market traction financials risks milestones"
).split()
RESCORES = re.compile(r"re-score\s+(?:criteri|`pmf_gate)", re.I)


def plan(status: str, gate: int) -> str:
    return (
        f"schema: business-plan/v3\nstatus: {status}\ncreated: 2026-11-07\nupdated: 2026-11-07\n"
        f"product: Wordy\nstage: idea\nderived_from: []\npmf_gate: {gate}\nsections:\n"
        + "".join(f"  {name}: {{body: '', subsections: []}}\n" for name in SECTIONS)
    )


class BusinessPlanGateTests(unittest.TestCase):
    @unittest.skipUnless(UV, "uv not installed")
    def test_a_lowered_gate_passes_only_with_the_status_lowered_too(self) -> None:
        for status, want in (("validated", 1), ("draft", 0), ("dormant", 0)):
            with self.subTest(status=status), tempfile.TemporaryDirectory() as tmp:
                file = Path(tmp) / "BUSINESS_PLAN.yaml"
                file.write_text(plan(status, 7), encoding="utf-8")
                script = PLUGIN / "scripts/artifact.py"
                r = subprocess.run(
                    [UV, "run", "--quiet", "--script", str(script), "render", str(file)],
                    capture_output=True, text=True, encoding="utf-8", timeout=120,
                )  # fmt: skip
                self.assertEqual(r.returncode, want, r.stdout + r.stderr)

    def test_each_skill_that_rescores_the_gate_lowers_the_status_in_the_same_edit(
        self,
    ) -> None:
        found = 0
        for skill in sorted(PLUGIN.glob("skills/*/SKILL.md")):
            text = skill.read_text(encoding="utf-8")
            for match in RESCORES.finditer(text):
                found += 1
                after = " ".join(text[match.start() : match.start() + 400].split())
                with self.subTest(skill=skill.parent.name):
                    self.assertIn("set `status: draft` in the same edit", after)
        self.assertTrue(
            found, "no skill re-scores the gate: the pattern no longer matches"
        )


if __name__ == "__main__":
    unittest.main()
