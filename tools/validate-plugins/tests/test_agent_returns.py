"""A subagent never reads the skill that checks its block, so its definition states the rule."""

import unittest
from pathlib import Path

PLUGINS = Path(__file__).resolve().parents[3] / "plugins" / "standalone"


def text(path):
    return " ".join((PLUGINS / path).read_text(encoding="utf-8").split())


class AgentReturnRules(unittest.TestCase):
    def test_bulk_reader_states_the_path_rule_its_block_is_checked_against(self):
        agent = text("ceh-every-session/agents/bulk-reader.md")
        skill = text("ceh-every-session/skills/delegate-bulk-reads/SKILL.md")
        rule = "must equal the paths of the `answer` anchors plus the `no_match` paths"
        self.assertIn(rule, skill)
        self.assertIn(rule, agent)
        self.assertIn("a path in them you never sent is a fault", skill)
        self.assertIn("a path in them you were never sent is a fault", agent)

    def test_bulk_reader_states_the_heading_rule_its_block_is_checked_against(self):
        agent = text("ceh-every-session/agents/bulk-reader.md")
        skill = text("ceh-every-session/skills/delegate-bulk-reads/SKILL.md")
        rule = "on a Markdown heading line is a fault unless the claim begins with that heading's text"
        self.assertIn(rule, skill)
        self.assertIn(rule, agent)

    def test_bulk_reader_is_limited_to_the_files_it_was_sent(self):
        agent = text("ceh-every-session/agents/bulk-reader.md")
        self.assertIn("Read and search no other file.", agent)

    def test_transcript_analyst_states_the_other_lens_keys_its_block_is_checked_against(
        self,
    ):
        agent = text("ceh-session-learning/agents/transcript-analyst.md").replace(
            "`", ""
        )
        skill = text("ceh-session-learning/skills/diagnose-session/SKILL.md")
        rule = "each other_lens entry needs exactly lens, citation and finding"
        self.assertIn(rule, skill)
        self.assertIn(rule, agent)


if __name__ == "__main__":
    unittest.main()
