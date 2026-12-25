"""Two skills write the walker brief and an agent that never sees their files reads it by key, so
the three must name the same keys."""

import re
import unittest
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[3] / "plugins/standalone/ceh-usability"
SKILLS = ("simulate-newcomer-first-run", "review-interface")
AGENT = PLUGIN / "agents/newcomer-simulator.md"
# Keys of one `milestones` row, which the agent describes inside its `milestones` table row.
ROW = {"milestone", "checkpoint", "budget"}


def section(path, heading):
    """The text under a `##` heading, up to the next one."""
    text = path.read_text(encoding="utf-8")
    found = re.search(rf"^## {re.escape(heading)}\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return found.group(1) if found else ""


def block_keys(text):
    """Every key of the first fenced yaml block, nested ones included. Empty when there is none."""
    found = re.search(r"^```yaml\n(.*?)^```", text, re.M | re.S)
    return re.findall(r"^[ -]*(\w+):", found.group(1), re.M) if found else []


class WalkerBriefTests(unittest.TestCase):
    def test_the_agent_reads_every_key_the_skills_write(self):
        given = section(AGENT, "What you are given")
        read = re.findall(r"^\| `(\w+)`", given, re.M)
        for skill in SKILLS:
            with self.subTest(skill=skill):
                shape = (
                    PLUGIN / "skills" / skill / "references/personas-and-severity.md"
                )
                keys = block_keys(section(shape, "The walker brief"))
                self.assertLessEqual(ROW, set(keys))
                self.assertEqual([k for k in keys if k not in ROW], read)
        for key in ROW:
            self.assertIn(f"`{key}`", given)

    def test_each_skill_sends_the_block_and_lists_no_inputs_of_its_own(self):
        for skill in SKILLS:
            with self.subTest(skill=skill):
                body = (PLUGIN / "skills" / skill / "SKILL.md").read_text("utf-8")
                self.assertIn('"The walker brief"', body)
                self.assertIn("missing_inputs", body)
                self.assertNotRegex(body, r"(?m)^\d\. The audience baseline")
                self.assertNotRegex(body, r"(?m)^- \*\*An audience baseline\*\*")

    def test_the_agent_returns_the_missing_required_keys_and_nothing_else(self):
        given = section(AGENT, "What you are given")
        self.assertEqual(block_keys(given), ["missing_inputs"])


if __name__ == "__main__":
    unittest.main()
