"""plan-review/v3: when a finding may and must carry a resolution. Runs artifact.py through uv,
skipped without it."""

from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

SCRIPT = (
    Path(__file__).resolve().parents[3]
    / "plugins/standalone/ceh-build-plan/skills/review-build-plan/scripts/artifact.py"
)
UV = shutil.which("uv")

REVIEW = """\
schema: plan-review/v3
plan: .agents_workspace/product/plan/wordy.yaml
rounds:
  - date: 2026-12-25
    verdict: Revise first
    lenses: [Scope]
    skipped: []
    questions: []
    unverified: []
    fixes_made: null
findings:
  - round: 1
    lens: Scope
    severity: blocking
    plan_line: 'Phase 2 Check: "it runs"'
    finding: Proves nothing
    fix: Run the tests
"""


@unittest.skipUnless(UV, "needs uv")
class Resolution(unittest.TestCase):
    def render(self, finding_end):
        """artifact.py render on REVIEW with the last keys of its finding: (exit code, output, md)."""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "20261225-120000-wordy.yaml"
            path.write_text(REVIEW + finding_end, encoding="utf-8")
            run = subprocess.run(
                [UV, "run", "--script", str(SCRIPT), "render", str(path)],
                capture_output=True,
                encoding="utf-8",
            )
            md = path.with_suffix(".md")
            text = md.read_text(encoding="utf-8") if md.exists() else ""
            return run.returncode, run.stdout, text

    def test_reopened_finding_keeps_a_note_in_its_resolution(self):
        code, out, md = self.render(
            "    status: open\n    resolution: Reopened in round 2, the check is gone again\n"
        )
        self.assertEqual(code, 0, out)
        self.assertIn("| open: Reopened in round 2, the check is gone again |", md)

    def test_fixed_finding_without_a_resolution_is_refused(self):
        code, out, _ = self.render("    status: fixed\n")
        self.assertEqual(code, 1, out)
        self.assertIn("resolution is required when status is not open", out)


if __name__ == "__main__":
    unittest.main()
