import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = (
    Path(__file__).resolve().parents[3]
    / "plugins/standalone/ceh-session-orchestration/skills/orchestrate-worker-sessions/scripts/last-reply.py"
)


def assistant(mid, text=None, tool=False, **extra):
    content = [{"type": "text", "text": text}] if text else []
    if tool:
        content.append({"type": "tool_use", "id": "t", "name": "Bash", "input": {}})
    rec = {"type": "assistant", "message": {"id": mid, "content": content}}
    rec["message"].update(extra.pop("message", {}))
    rec.update(extra)
    return json.dumps(rec)


class LastReplyTests(unittest.TestCase):
    # m1..m5 hold text, and m3 spans two records whose texts join. The tail holds a tool-only
    # record, a sidechain record, a <synthetic> record and a partial line, all skipped.
    LINES = [
        assistant("m1", "one"),
        assistant("m2", "two"),
        assistant("m3", "three-a"),
        assistant("m3", "three-b"),
        assistant("m4", "four"),
        assistant("m5", "five", tool=True),
        assistant("m6", tool=True),
        assistant("m7", "side", isSidechain=True),
        assistant("m8", "limit", message={"model": "<synthetic>"}),
        '{"type": "assistant", "mess',
    ]

    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.home = Path(scratch.name)
        self.transcript = self.home / ".claude/projects/p/s.jsonl"
        self.transcript.parent.mkdir(parents=True)

    def run_script(self, lines, count=None, sid="s"):
        self.transcript.write_text("\n".join(lines), encoding="utf-8")
        env = {
            k: v for k, v in os.environ.items() if k != "CEH_ORCHESTRATION_LAST_REPLIES"
        }
        env.update(HOME=str(self.home), USERPROFILE=str(self.home))
        if count is not None:
            env["CEH_ORCHESTRATION_LAST_REPLIES"] = count
        return subprocess.run(
            [sys.executable, str(SCRIPT), sid],
            capture_output=True,
            encoding="utf-8",
            env=env,
        )

    def test_default_prints_last_three_messages_oldest_first(self):
        out = self.run_script(self.LINES)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout, "three-a\nthree-b\n\n---\n\nfour\n\n---\n\nfive\n")

    def test_variable_sets_the_count(self):
        self.assertEqual(self.run_script(self.LINES, "1").stdout, "five\n")
        out = self.run_script(self.LINES, "4")
        self.assertTrue(out.stdout.startswith("two\n\n---\n\nthree-a"), out.stdout)

    def test_fewer_messages_than_count_prints_all(self):
        self.assertEqual(self.run_script([assistant("m1", "one")], "5").stdout, "one\n")

    def test_invalid_count_falls_back_to_three(self):
        for bad in ("0", "-2", "x", " ", "²"):
            with self.subTest(value=bad):
                out = self.run_script(self.LINES, bad)
                self.assertEqual(out.returncode, 0, out.stderr)
                self.assertTrue(out.stdout.startswith("three-a"), out.stdout)

    def test_no_text_exits_2(self):
        self.assertEqual(self.run_script([assistant("m1", tool=True)]).returncode, 2)

    def test_no_transcript_exits_1(self):
        self.assertEqual(self.run_script(self.LINES, sid="missing").returncode, 1)


if __name__ == "__main__":
    unittest.main()
