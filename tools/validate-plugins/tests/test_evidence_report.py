"""evidence/v2 and write-evidence-report: the status the skill names for the Plan area with no plan
in flight passes the format's own check. Runs artifact.py through uv, skipped without it."""

from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

SKILL = (
    Path(__file__).resolve().parents[3]
    / "plugins/standalone/ceh-testing/skills/write-evidence-report"
)
UV = shutil.which("uv")

RUN = """\
schema: evidence/v2
product: Wordy
runs:
  - date: 2026-12-23
    sha: a1b2c3d
    tree: clean
    areas:
      tests: {status: passed, result: "pytest: 3 passed", checked_at: a1b2c3d}
      qa: {status: passed, result: 0 bugs, checked_at: a1b2c3d}
      performance: {status: passed, result: 38 ms, checked_at: a1b2c3d}
      security: {status: passed, result: 0 findings, checked_at: a1b2c3d}
      usability: {status: passed, result: 0 blockers, checked_at: a1b2c3d}
      plan: {status: PLAN_STATUS, result: none in flight, checked_at: a1b2c3d}
    open_issues: []
    claims: []
    not_run: []
"""


@unittest.skipUnless(UV, "uv not on PATH")
class EvidenceReportTests(unittest.TestCase):
    def test_the_status_the_skill_names_with_no_plan_in_flight_is_valid(self):
        body = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        status = re.search(r"With no such plan,[^`]*`(?:status: )?([^`]+)`", body)[1]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "EVIDENCE.yaml"
            path.write_text(RUN.replace("PLAN_STATUS", status), encoding="utf-8")
            r = subprocess.run(
                [UV, "run", "--quiet", "--script"]
                + [str(SKILL / "scripts/artifact.py"), "render", str(path)],
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
