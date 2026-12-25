"""Two orchestrator skills tell a worker how to report, and the orchestration file keeps the report, so
the three must give its questions the same form."""

import re
import unittest
from pathlib import Path

SKILLS = (
    Path(__file__).resolve().parents[3]
    / "plugins/standalone/ceh-session-orchestration/skills"
)
LOCAL = SKILLS / "orchestrate-worker-sessions"
CLOUD = SKILLS / "orchestrate-cloud-workers"


def needs_user(path):
    """The needs_user key and the indented lines under it, without the key's own indent."""
    text = path.read_text(encoding="utf-8")
    found = re.search(r"^( *)needs_user:.*\n(?:\1 +.*\n)*", text, re.M)
    indent = len(found.group(1))
    return [line[indent:] for line in found.group(0).splitlines()]


def keys(lines):
    """Each line's indent, dash and key, without its value."""
    return [re.match(r" *(?:- ?)?(?:\w+:)?", line).group(0).rstrip() for line in lines]


class WorkerReportTests(unittest.TestCase):
    def test_both_start_prompts_ask_for_a_list_of_questions_with_options(self):
        block = needs_user(LOCAL / "SKILL.md")
        self.assertEqual(
            keys(block), ["needs_user:", "  - question:", "    options:", "      -"]
        )
        self.assertEqual(block, needs_user(CLOUD / "SKILL.md"))

    def test_the_orchestration_file_template_has_the_same_keys(self):
        template = LOCAL / "assets/orchestration-instance.template.yaml"
        self.assertEqual(
            keys(needs_user(LOCAL / "SKILL.md")), keys(needs_user(template))
        )

    def test_both_start_prompts_keep_none_for_no_question(self):
        for skill in (LOCAL, CLOUD):
            with self.subTest(skill=skill.name):
                text = (skill / "SKILL.md").read_text(encoding="utf-8")
                self.assertTrue("Write needs_user: none when you ask nothing" in text)


if __name__ == "__main__":
    unittest.main()
