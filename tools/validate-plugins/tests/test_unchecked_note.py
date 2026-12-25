"""The note of artifact-render-hook.py about a file it could not check carries the words that the
skills reading the note wait for. The hook runs without uv on its PATH, which is one such case."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest

PLUGINS = Path(__file__).resolve().parents[3] / "plugins/standalone"
HOOKS = sorted(PLUGINS.glob("*/scripts/artifact-render-hook.py"))
# How a skill or schema names the note: "When it says the check could not run, or no `.md` appears".
WAITS_FOR = re.compile(r"\b(?:it|hook) says (the check [^.,]+)")


def words_waited_for():
    texts = (p.read_text(encoding="utf-8") for p in PLUGINS.glob("*/skills/**/*.md"))
    return [w for t in texts for w in WAITS_FOR.findall(" ".join(t.split()))]


def note_without_uv(hook):
    model = next(hook.parents[1].glob("skills/*/references/*-model.py"))
    schema = model.name.removesuffix("-model.py")
    with tempfile.TemporaryDirectory() as tmp:
        file = Path(tmp) / "saved.yaml"
        file.write_text(f"schema: {schema}/v1\n", encoding="utf-8")
        # The hook keeps its once-per-session marker in the temp folder, so each run gets its own.
        env = {k: v for k, v in os.environ.items() if not k.startswith("CEH_")}
        env |= {"PATH": tmp, "TMPDIR": tmp, "TEMP": tmp, "TMP": tmp}
        payload = {
            "session_id": "s",
            "cwd": tmp,
            "tool_input": {"file_path": str(file)},
        }
        r = subprocess.run(
            [sys.executable, str(hook)],
            input=json.dumps(payload),
            cwd=tmp,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
    return json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"]


class UncheckedNoteTests(unittest.TestCase):
    def test_every_reader_waits_for_the_same_words(self):
        found = words_waited_for()
        self.assertGreater(len(found), 40)
        self.assertEqual(set(found), {"the check could not run"})

    def test_the_note_of_every_hook_copy_carries_the_words_its_readers_wait_for(self):
        self.assertGreater(len(HOOKS), 10)
        waited_for = set(words_waited_for())
        with ThreadPoolExecutor(4) as pool:
            notes = list(pool.map(note_without_uv, HOOKS))
        for hook, note in zip(HOOKS, notes):
            with self.subTest(plugin=hook.parents[1].name):
                self.assertIn("uv is not installed", note)
                for words in waited_for:
                    self.assertIn(words, note)


if __name__ == "__main__":
    unittest.main()
