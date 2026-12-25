"""Decision log entries two workers append in parallel stay whole through git's union merge, which the
workspace sync uses for DECISION_LOG.md. git keeps a run of 4 or more lines that both sides added
alike only once, so the entry template may not open with one."""

from pathlib import Path
import re
import subprocess
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[3]
TEMPLATE = (
    REPO / "plugins/standalone/ceh-coding-conduct/skills/agent-coding-contract"
    "/assets/decision-log.template.md"
)
HEAD, ENTRY = TEMPLATE.read_text(encoding="utf-8").split("### ", 1)
# What two workers can fill in alike: they write in the same minute, and a counted ID is the next
# number in the log both started from.
SAME = {"YYYYMMDD-HHMM": "20261224-2320", "ISO-8601": "2026-12-24", "ID": "174"}


def entry(worker: str) -> str:
    text = re.sub(r"<([^<>]+)>", lambda m: SAME.get(m[1], f"{worker} {m[1]}"), ENTRY)
    return f"\n### {text}"


def union_merge(ours: str, base: str, theirs: str) -> str:
    with tempfile.TemporaryDirectory() as tmp:
        paths = [Path(tmp) / name for name in ("ours", "base", "theirs")]
        for path, text in zip(paths, (ours, base, theirs)):
            path.write_bytes(text.encode())
        return subprocess.run(
            ["git", "merge-file", "-p", "--union", *map(str, paths)],
            capture_output=True,
            check=True,
        ).stdout.decode()


class DecisionLogMergeTests(unittest.TestCase):
    def assert_whole(self, ours: list[str], theirs: list[str]) -> None:
        base = HEAD.rstrip() + "\n" + entry("w1")
        merged = union_merge(base + "".join(ours), base, base + "".join(theirs))
        for text in ours + theirs:
            self.assertIn(text, merged)

    def test_parallel_entries_get_different_ids(self) -> None:
        # The same ID twice means renumbering one, an edit that union merges into a doubled line.
        self.assertNotEqual(entry("w2").split("\n")[1], entry("w3").split("\n")[1])

    def test_parallel_entries_of_the_same_minute_stay_whole(self) -> None:
        self.assert_whole([entry("w2")], [entry("w3")])

    def test_several_entries_against_one_stay_whole(self) -> None:
        self.assert_whole([entry("w2"), entry("w2 second")], [entry("w3")])


if __name__ == "__main__":
    unittest.main()
