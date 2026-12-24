"""implement-from-plan: a plan is set to built only after the build check ran and read Done."""

from pathlib import Path
import unittest

SKILL = (
    Path(__file__).resolve().parents[3]
    / "plugins/standalone/ceh-build-plan/skills/implement-from-plan/SKILL.md"
)


class ClosePlanOrderTests(unittest.TestCase):
    def test_the_build_check_and_its_verdict_come_before_built(self):
        body = " ".join(SKILL.read_text(encoding="utf-8").split())
        check = body.index(
            "run `ceh-check-build-against-plan:check-build-against-plan`"
        )
        verdict = body.find("`Done`", check)
        built = body.index("set `status: built`")
        self.assertLess(check, built, "the plan is set to built before the check runs")
        self.assertTrue(check < verdict < built, "no verdict is read before built")


if __name__ == "__main__":
    unittest.main()
