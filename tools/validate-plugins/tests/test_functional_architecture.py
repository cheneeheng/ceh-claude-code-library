"""functional-architecture/v1: the model accepts a valid file, refuses one bad file per rule with
that rule's message, and renders the sections. Runs artifact.py through uv, skipped without it."""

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
schema: functional-architecture/v1
status: draft
updated: 2026-12-13
summary: |
  Wordy counts the words and lines of a text file.
system:
  how_to_read: |
    Blue is what the user does.
  diagram: |
    flowchart TD
        you([You run wordy]) --> F01[F01 Count words]
        F01 --> F02[F02 Count lines]
  not_drawn:
    - id: F03
      reason: It only prints the help text.
features:
  - id: F01
    name: Count words
    summary: |
      Counts the words of one file.
    takes_in: |
      A file path.
    does: |
      Counts the words.
    passes_on: |
      The count, to F02.
    user_steps_in: |
      Running the command.
    cases:
      - when: When the file is missing
        then: |
          It prints an error.
  - id: F02
    name: Count lines
    summary: |
      The twin of F01, for lines.
    mirrors: F01
    does: |
      Counts the lines.
    cases: []
  - id: F03
    name: Print help
    summary: |
      Prints how to run it.
    takes_in: |
      The help flag.
    does: |
      Prints the help text.
    passes_on: |
      Nothing.
    user_steps_in: |
      Reading it.
    cases: []
states:
  - item: A count
    rows:
      - state: Fresh
        how: |
          The file was just counted.
        next: |
          It is printed.
questions:
  - kind: Overwrite
    asks: |
      Overwrite the saved count?
    no_answer: |
      The old count stays.
    features: [F01]
"""

# One bad file per rule: (what it breaks, old text, new text, the message the model gives).
BAD = [
    ("feature id twice", "id: F03\n    name: Print help", "id: F01\n    name: Print help", "F01: id is used twice"),
    ("state item twice", "questions:", "  - item: A count\n    rows:\n      - {state: Old, how: It aged., next: It is dropped.}\nquestions:", "A count: item is used twice"),
    ("mirrors itself", "mirrors: F01", "mirrors: F02", "F02: mirrors names itself"),
    ("mirrors unknown", "mirrors: F01", "mirrors: F09", "F02: mirrors names F09, which has no section"),
    ("not_drawn unknown", "- id: F03\n      reason", "- id: F08\n      reason", "not_drawn names F08, which has no section"),
    ("id in text unknown", "Wordy counts", "As F09 does, Wordy counts", "names F09, which has no section"),
    ("feature not drawn", "not_drawn:\n    - id: F03\n      reason: It only prints the help text.", "not_drawn: []", "F03: neither in the diagram nor in not_drawn"),
    ("no flowchart line", "flowchart TD", "graph TD", "diagram: no line starts with flowchart"),
    ("code fence", "    flowchart TD", "    ```mermaid\n    flowchart TD", "diagram: holds a code fence"),
    ("section number", "Wordy counts", "See §03.01. Wordy counts", "names a section by number"),
    ("adopted with assumed", "status: draft", "status: adopted", "status adopted allows no [assumed]"),
    ("empty state column", "The file was just counted.", "", "states.0.rows.0.how"),
    ("field missing, no mirrors", "    takes_in: |\n      A file path.\n", "", "F01: takes_in is required unless mirrors is set"),
]  # fmt: skip


def run(command: str, text: str, folder: str) -> subprocess.CompletedProcess:
    path = Path(folder) / "FUNCTIONAL_ARCHITECTURE.yaml"
    path.write_text(text, encoding="utf-8")
    return subprocess.run(
        [UV, "run", "--quiet", "--script", str(SCRIPT), command, str(path)],
        capture_output=True, text=True, encoding="utf-8", timeout=120,
    )  # fmt: skip


@unittest.skipUnless(UV, "uv is not installed")
class FunctionalArchitectureTests(unittest.TestCase):
    def test_good_file_passes_and_renders(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = run("render", GOOD, tmp)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            md = (Path(tmp) / "FUNCTIONAL_ARCHITECTURE.md").read_text(encoding="utf-8")
        for part in (
            "generated_from: FUNCTIONAL_ARCHITECTURE.yaml",
            "## 01. The whole system",
            "```mermaid\nflowchart TD",
            "- F03: It only prints the help text.",
            "### 02.02 F02: Count lines",
            "Mirrors F01, only the differences are listed.",
            "- **Takes in:** A file path.",
            "- **When the file is missing:** It prints an error.",
            "### 03.01 A count",
            "| Fresh | The file was just counted. | It is printed. |",
            "## 04. Questions to the user",
            "| Overwrite | Overwrite the saved count? | The old count stays. | F01 |",
        ):
            self.assertIn(part, md)

    def test_each_rule_refuses_its_bad_file(self):
        for name, old, new, message in BAD:
            with self.subTest(name), tempfile.TemporaryDirectory() as tmp:
                self.assertIn(old, GOOD)
                text = GOOD.replace(old, new, 1)
                if name == "adopted with assumed":
                    text = text.replace("Wordy counts", "Wordy counts [assumed]")
                r = run("check", text, tmp)
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn(message, r.stdout)

    def test_a_directive_may_come_before_flowchart(self):
        with tempfile.TemporaryDirectory() as tmp:
            text = GOOD.replace(
                "    flowchart TD", "    %%{init: {}}%%\n    flowchart TD"
            )
            self.assertEqual(run("check", text, tmp).returncode, 0)


if __name__ == "__main__":
    unittest.main()
