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


if __name__ == "__main__":
    unittest.main()
