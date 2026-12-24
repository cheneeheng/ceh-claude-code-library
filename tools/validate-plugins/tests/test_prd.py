"""prd/v2: the model accepts a valid file, refuses one bad file per numbering rule with that rule's
message, and renders the items without the comments beside them. Runs artifact.py through uv,
skipped without it."""

from concurrent.futures import ThreadPoolExecutor
from itertools import repeat
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

SCRIPT = (
    Path(__file__).resolve().parents[3]
    / "plugins/standalone/ceh-product-direction/scripts/artifact.py"
)
UV = shutil.which("uv")

GOOD = """\
schema: prd/v2
status: draft
updated: 2026-12-22
# Requirements and acceptance items follow one sentence shape each.
# R<n>. When <something happens>, Wordy <does this>. Or: Wordy always / never <does this>.
# Or: Wordy <does this> only when <something happens>.
# A<n> (R<n>, test | manual). Given <the situation>, when <action>, then <what you can see>.
# `test` is a check a command decides, `manual` one a person has to look at.
# R3 is a requirement of the same feature, and F01 R3 one of another feature.
# A term with a special sense is defined where it is first used.
# One outcome per requirement: one result that one check can pass or fail. An "and" in the outcome
# splits the requirement. OR and AND chain its conditions, read from left to right, and do not split
# it, unless it cannot be read that way.
# At least one acceptance item checks all of a requirement.
# A requirement may end with its reason, as "because ...", and it holds no example: an example goes
# in a comment beside it.
# A dropped number stays empty, and a new item takes the next free number.
# Features are built in this order. An acceptance item that needs a later feature has to pass only
# once that feature is built too.
features:
  - id: F01
    name: Count the words of a file and save the count
    user: A writer, who wants to know how long a draft is
    requirements:
      - |
        R1. When the user runs `wordy <file>`, Wordy prints the number of words in that file.
      # A word is, for one, "well-known", which counts once.
      - |
        R2. Wordy always counts as one word what stands between two spaces OR line breaks.
      - |
        R3. When the file does not exist OR cannot be read, Wordy stops with an error that names the
        file.
      - |
        R4. When the user runs `wordy <file> --save` AND no count of that file is saved, Wordy saves
        the count in `counts.yaml`.
      # The owner settled R6 on 2026-12-22: a wrong path must not wipe a count.
      - |
        R6. When the user runs `wordy <file> --save` AND a count of that file is saved, Wordy asks
        whether to replace it. The options are:
        - replace it, because the draft has changed
        - the "no": keep it, because it was saved on purpose
      - |
        R5. Wordy replaces a saved count only when the user picks to replace it (R6).
    acceptance:
      - |
        A1 (R1, test). Given a file with three words, when the user runs `wordy` on it, then it prints
        3. Given an empty file, then it prints 0.
      - |
        A4 (R2, test). Given two words with a space between them and a third on the next line, when
        the user runs `wordy` on the file, then it prints 3.
      - |
        A2 (R3, test). Given no file of that name, when the user runs `wordy` on it, then it stops
        with an error that holds the name. Given a file that cannot be read, then it does the same.
      - |
        A3 (R4, R5, R6, test). Given no saved count, when the user runs `wordy` with `--save`, then
        `counts.yaml` holds the count. Given a saved count and a no, then the old count is still
        there. Given a yes, then the new one is.
    depends_on: []
    status: todo
    plans: []
  - id: F02
    name: Count the lines of a file and save the count
    user: A writer, whose publisher sets a limit in lines
    requirements:
      - |
        R1. Wordy always follows F01 for lines, apart from F01 R2, which says what a word is, read
        with "line" for "word".
      # R2 below takes the place of F01 R2.
      - |
        R2. Wordy never counts an empty line.
    acceptance:
      - |
        A1 (R1, test). Given F01's checks, when each but A4 is run with `--lines`, then it passes
        too.
      - |
        A2 (R2, test). Given a file with two lines and an empty one between them, when the user runs
        `wordy --lines` on it, then it prints 2.
    depends_on:
      - F01
    status: todo
    plans: []
  - id: F04
    name: Print the help
    user: A writer, who runs Wordy for the first time
    requirements:
      - |
        R1. When the user runs `wordy --help`, Wordy prints every command with one example.
    acceptance:
      - |
        A1 (R1, manual). Given the list of commands Wordy has, when the user runs `wordy --help`, then
        each of them is there with one example.
    depends_on: []
    status: todo
    plans: []
non_functional:
  # A novel is, for one, 1 MB of text.
  - |
    A count of a 1 MB file takes less than a second.
non_goals:
  - item: A word processor
    reason: Wordy reads files and never changes one.
  - id: F03
    item: Count the pages of a file
    reason: |
      Dropped by the owner on 2026-12-22, because the number of pages depends on the font.
"""

# One bad file per rule: (what it breaks, old text, new text, the message the model gives).
BAD = [
    ("requirement with no number", "R4. When", "When", "F01: requirements.3 does not start with 'R<n>. '"),
    ("requirement number with a colon", "R4. When", "R4: When", "F01: requirements.3 does not start with 'R<n>. '"),
    ("unknown kind of check", "A2 (R3, test)", "A2 (R3, auto)", "F01: acceptance.2 does not start with 'A<n> (R<n>, test). '"),
    ("number used twice", "R4. When", "R1. When", "F01: R1 is used twice"),
    ("unknown requirement", "A2 (R3, test)", "A2 (R3, R9, test)", "F01 A2 names F01 R9, which is no requirement"),
    ("unknown requirement of another feature", "A2 (R2, test)", "A2 (R2, F01 R9, test)", "F02 A2 names F01 R9, which is no requirement"),
    ("requirement no item names", "A3 (R4, R5, R6, test)", "A3 (R4, R5, test)", "F01 R6: no acceptance item names it"),
]  # fmt: skip


def run(command: str, text: str, folder: str) -> subprocess.CompletedProcess:
    path = Path(folder) / "PRD.yaml"
    path.write_text(text, encoding="utf-8")
    return subprocess.run(
        [UV, "run", "--quiet", "--script", str(SCRIPT), command, str(path)],
        capture_output=True, text=True, encoding="utf-8", timeout=120,
    )  # fmt: skip


@unittest.skipUnless(UV, "uv is not installed")
class PrdTests(unittest.TestCase):
    def test_good_file_passes_and_renders_without_comments(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = run("render", GOOD, tmp)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            md = (Path(tmp) / "PRD.md").read_text(encoding="utf-8")
        self.assertIn("- R6. When the user runs `wordy <file> --save` AND", md)
        self.assertIn('  - the "no": keep it, because', md)
        self.assertNotIn("The owner settled R6", md)

    def test_each_rule_refuses_its_bad_file(self):
        texts = [GOOD.replace(old, new) for _, old, new, _ in BAD]
        # Each check is a uv process of over a second, so they run side by side.
        with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(8) as pool:
            folders = [tempfile.mkdtemp(dir=tmp) for _ in BAD]
            results = list(pool.map(run, repeat("check"), texts, folders))
        for (name, old, new, message), r in zip(BAD, results):
            with self.subTest(name):
                self.assertEqual(GOOD.count(old), 1)
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn(message, r.stdout)

    def test_an_item_may_check_a_requirement_of_another_feature(self):
        with tempfile.TemporaryDirectory() as tmp:
            text = GOOD.replace("A2 (R2, test)", "A2 (R2, F01 R4, test)")
            r = run("check", text, tmp)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_a_v1_file_is_not_checked(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = run("check", GOOD.replace("prd/v2", "prd/v1"), tmp)
            self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
            self.assertIn("this plugin knows prd/v2", r.stdout)


if __name__ == "__main__":
    unittest.main()
