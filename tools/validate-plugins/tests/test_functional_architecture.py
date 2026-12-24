"""functional-architecture/v1: the model accepts a valid file, refuses one bad file per rule with
that rule's message, and renders the sections. Runs artifact.py through uv, skipped without it."""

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
schema: functional-architecture/v1
status: draft
updated: 2026-12-22
product: Wordy
summary: |
  What Wordy does, feature by feature, and how the features connect. How it is built, with its
  components and code, is the technical architecture (`ARCHITECTURE.yaml`). The requirements of each
  feature are in `PRD.yaml`.
system:
  how_to_read: |
    Blue is what the user does, and white is what Wordy does. A feature and its twin share one box.
    The grey box is the folder Wordy keeps its counts in. The numbers 1 to 4 follow one question to the
    user and back.
  diagram: |
    flowchart TD
        run([You run wordy on a file])
        answer([You say yes or no])
        subgraph F01[F01 and F02 Count words or lines]
            count[Count what the file holds]
            ask[Ask before replacing a count]
        end
        subgraph folder[Your folder]
            counts[(counts.yaml)]
        end

        run -- names a file --> count
        count -- 1. finds an old count --> ask
        ask -- 2. shows both counts --> answer
        answer -- 3. yes or no --> ask
        ask -- 4. saves the new one after a yes --> counts
        counts -- the old count --> count

        classDef you fill:#dbe7fb,stroke:#2e5aa8,color:#1b2a41
        classDef feature fill:#ffffff,stroke:#2d3142,color:#2d3142
        classDef kept fill:#ffffff,stroke:#5a6580,color:#2d3142
        class run,answer you
        class F01,count,ask feature
        class counts kept
        style folder fill:#e6e7ea,stroke:#5a6580,color:#2d3142
  not_drawn:
    - id: F04
      reason: it only prints a text and passes nothing on.
features:
  - id: F01
    name: Count words
    summary: |
      Tells the user how many words a file has, and keeps the count when asked to.
    takes_in: |
      the file the user names, and the count saved for it earlier.
    does: |
      counts the words and prints the number. With `--save`, it keeps the count too.
    passes_on: |
      the count, to the next run on the same file.
    user_steps_in: |
      running it, and saying yes or no when a count would be replaced (§[A question to the user]).
    cases:
      - when: Never touches
        then: |
          the file it counts.
        after: does
      - when: When the file is missing
        then: |
          it stops with an error that names the file.
  - id: F02
    name: Count lines
    summary: |
      The twin of F01: it counts the lines of a file.
    mirrors: F01
    does: |
      what it counts. An empty line does not count.
    user_steps_in: |
      as in F01.
    cases: []
  - id: F04
    name: Print the help
    summary: |
      Shows every command with one example.
    takes_in: |
      Nothing.
    does: |
      prints the help text.
    passes_on: |
      Nothing.
    user_steps_in: |
      nowhere. It asks nothing.
    cases: []
states:
  - item: A saved count
    note: |
      A **saved count** is the last number of words or lines the user kept for one file.
    rows:
      - state: "`current`"
        how: |
          The user saved it (F01, F02)
        next: |
          A later run with `--save` asks whether to replace it
      - state: Replaced
        how: |
          The user said yes to a new count (F01)
        next: |
          Nothing, this is the end. The old number is gone
  - item: A question to the user
    note: |
      Wordy asks in the terminal, while the command runs. These are all the kinds:
    kinds:
      - kind: Replace
        asks: |
          The saved count differs from the new one. Replace it?
        no_answer: |
          The old count stays
        features: [F01, F02]
    answers:
      note: |
        Each question can be answered in one of three ways:
      rows:
        - answer: "`y`"
          taken_as: |
            A yes
        - answer: "`n`"
          taken_as: |
            The "no"
        - answer: Nothing, or any other text
          taken_as: |
            The "no", and Wordy says so
    rows_note: |
      They all go through the same states:
    rows:
      - state: Open
        how: |
          A run with `--save` found an old count
        next: |
          The run waits for the answer
      - state: Answered
        how: |
          The user typed an answer, or pressed Enter
        next: |
          The run saves or keeps the count, and ends
"""

# What GOOD renders to, word for word.
EXPECTED = """\
---
schema: functional-architecture/v1
generated_from: FUNCTIONAL_ARCHITECTURE.yaml
generated_note: "Do not edit. artifact.py renders this file from FUNCTIONAL_ARCHITECTURE.yaml: edit the YAML, then run artifact.py render."
status: draft
updated: 2026-12-22
---

<!-- prettier-ignore-start -->

# Functional architecture

What Wordy does, feature by feature, and how the features connect. How it is built, with its
components and code, is the technical architecture (`ARCHITECTURE.yaml`). The requirements of each
feature are in `PRD.yaml`.

§02 describes every feature in the PRD, as a draft the user has not confirmed yet.
§03 lists the states of everything Wordy keeps.

## 01. The whole system

Blue is what the user does, and white is what Wordy does. A feature and its twin share one box.
The grey box is the folder Wordy keeps its counts in. The numbers 1 to 4 follow one question to the
user and back.

F04 is not drawn, because it only prints a text and passes nothing on.

```mermaid
flowchart TD
    run([You run wordy on a file])
    answer([You say yes or no])
    subgraph F01[F01 and F02 Count words or lines]
        count[Count what the file holds]
        ask[Ask before replacing a count]
    end
    subgraph folder[Your folder]
        counts[(counts.yaml)]
    end

    run -- names a file --> count
    count -- 1. finds an old count --> ask
    ask -- 2. shows both counts --> answer
    answer -- 3. yes or no --> ask
    ask -- 4. saves the new one after a yes --> counts
    counts -- the old count --> count

    classDef you fill:#dbe7fb,stroke:#2e5aa8,color:#1b2a41
    classDef feature fill:#ffffff,stroke:#2d3142,color:#2d3142
    classDef kept fill:#ffffff,stroke:#5a6580,color:#2d3142
    class run,answer you
    class F01,count,ask feature
    class counts kept
    style folder fill:#e6e7ea,stroke:#5a6580,color:#2d3142
```

## 02. The features

### 02.01. F01: Count words

Tells the user how many words a file has, and keeps the count when asked to.

- **Takes in:** the file the user names, and the count saved for it earlier.
- **Does:** counts the words and prints the number. With `--save`, it keeps the count too.
- **Never touches:** the file it counts.
- **Passes on:** the count, to the next run on the same file.
- **When the file is missing:** it stops with an error that names the file.
- **Where the user steps in:** running it, and saying yes or no when a count would be replaced (§03.02).

### 02.02. F02: Count lines

The twin of F01: it counts the lines of a file.

- **Differs from F01 in:** what it counts. An empty line does not count.
- **Where the user steps in:** as in F01.

### 02.03. F04: Print the help

Shows every command with one example.

- **Does:** prints the help text.
- **Where the user steps in:** nowhere. It asks nothing.

## 03. The states

What each item can be, what brings it there, and what happens next. A value in code style is
the one saved in the file.

### 03.01. A saved count

A **saved count** is the last number of words or lines the user kept for one file.

| State | How it gets there | What happens next |
| --- | --- | --- |
| `current` | The user saved it (F01, F02) | A later run with `--save` asks whether to replace it |
| Replaced | The user said yes to a new count (F01) | Nothing, this is the end. The old number is gone |

### 03.02. A question to the user

Wordy asks in the terminal, while the command runs. These are all the kinds:

| Kind | What it asks | What its "no" does | Feature |
| --- | --- | --- | --- |
| Replace | The saved count differs from the new one. Replace it? | The old count stays | F01, F02 |

Each question can be answered in one of three ways:

| The user answers with | What Wordy takes |
| --- | --- |
| `y` | A yes |
| `n` | The "no" |
| Nothing, or any other text | The "no", and Wordy says so |

They all go through the same states:

| State | How it gets there | What happens next |
| --- | --- | --- |
| Open | A run with `--save` found an old count | The run waits for the answer |
| Answered | The user typed an answer, or pressed Enter | The run saves or keeps the count, and ends |

<!-- prettier-ignore-end -->
"""

KINDS = GOOD[GOOD.index("    kinds:\n") : GOOD.index("    answers:\n")]

# One bad file per rule: (what it breaks, old text, new text, the message the model gives).
BAD = [
    ("feature id twice", "id: F04\n    name", "id: F01\n    name", "F01: id is used twice"),
    ("state item twice", "item: A question to the user", "item: A saved count", "A saved count: item is used twice"),
    ("mirrors itself", "mirrors: F01", "mirrors: F02", "F02: mirrors names itself"),
    ("mirrors unknown", "mirrors: F01", "mirrors: F09", "F02: mirrors names F09, which has no section"),
    ("not_drawn unknown", "- id: F04\n      reason", "- id: F08\n      reason", "not_drawn names F08, which has no section"),
    ("id in text unknown", "What Wordy does", "As F09 does, what Wordy does", "names F09, which has no section"),
    ("feature not drawn", "not_drawn:\n    - id: F04\n      reason: it only prints a text and passes nothing on.", "not_drawn: []", "F04: neither in the diagram nor in not_drawn"),
    ("no flowchart line", "flowchart TD", "graph TD", "diagram: no line starts with flowchart"),
    ("code fence", "    flowchart TD", "    ```mermaid\n    flowchart TD", "diagram: holds a code fence"),
    ("section number", "(§[A question to the user])", "(§03.02)", "or the item as §[its name]"),
    ("unknown item", "§[A question to the user]", "§[A thing]", "§[A thing] names no item in states"),
    ("adopted with assumed", "status: draft", "status: adopted", "status adopted allows no [assumed]"),
    ("empty state column", "The user saved it (F01, F02)", "", "states.0.rows.0.how"),
    ("field missing, no mirrors", "    takes_in: |\n      the file the user names, and the count saved for it earlier.\n", "", "F01: takes_in is required unless mirrors is set"),
    ("twin without does", "    does: |\n      what it counts. An empty line does not count.\n", "", "F02: does is required, it says what differs"),
    ("no answer to where the user steps in", "nowhere. It asks nothing.", "Nothing.", "F04: user_steps_in is never Nothing., write nowhere."),
    ("answers without kinds", KINDS, "", "A question to the user: kinds and answers go together"),
    ("case after a case", "after: does", "after: cases", "features.0.cases.0.after"),
    ("no product", "product: Wordy\n", "", "product"),
]  # fmt: skip


def run(
    command: str, text: str, folder: str, script: Path = SCRIPT
) -> subprocess.CompletedProcess:
    path = Path(folder) / "FUNCTIONAL_ARCHITECTURE.yaml"
    path.write_text(text, encoding="utf-8")
    return subprocess.run(
        [UV, "run", "--quiet", "--script", str(script), command, str(path)],
        capture_output=True, text=True, encoding="utf-8", timeout=120,
    )  # fmt: skip


@unittest.skipUnless(UV, "uv is not installed")
class FunctionalArchitectureTests(unittest.TestCase):
    def rendered(self, text: str) -> str:
        with tempfile.TemporaryDirectory() as tmp:
            r = run("render", text, tmp)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            return (Path(tmp) / "FUNCTIONAL_ARCHITECTURE.md").read_text(
                encoding="utf-8"
            )

    def test_good_file_renders_the_whole_layout(self):
        self.maxDiff = None
        self.assertEqual(self.rendered(GOOD), EXPECTED)

    def test_a_twin_opens_with_what_differs(self):
        text = GOOD.replace("mirrors: F01\n", "mirrors: F01\n    takes_in: a flag.\n")
        self.assertIn(
            "\n\n- **Differs from F01 in:** what it counts. An empty line does not count.\n"
            "- **Takes in:** a flag.\n",
            self.rendered(text),
        )

    def test_a_wrapped_line_keeps_an_item_reference_and_a_table_cell_whole(self):
        text = GOOD.replace(
            "§[A question to the user]", "§[A question\n      to the user]"
        )
        text = text.replace(
            "The user saved it (F01", "The user saved\n          it (F01"
        )
        self.assertEqual(self.rendered(text), EXPECTED)

    def test_each_rule_refuses_its_bad_file(self):
        texts = []
        for name, old, new, message in BAD:
            text = GOOD.replace(old, new, 1)
            if name == "adopted with assumed":
                text = text.replace("What Wordy does", "What Wordy does [assumed]")
            texts.append(text)
        # Each check is a uv process of over a second, so they run side by side.
        with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(8) as pool:
            folders = [tempfile.mkdtemp(dir=tmp) for _ in BAD]
            results = list(pool.map(run, repeat("check"), texts, folders))
        for (name, old, new, message), r in zip(BAD, results):
            with self.subTest(name):
                self.assertIn(old, GOOD)
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn(message, r.stdout)

    def test_a_directive_may_come_before_flowchart(self):
        with tempfile.TemporaryDirectory() as tmp:
            text = GOOD.replace(
                "    flowchart TD", "    %%{init: {}}%%\n    flowchart TD"
            )
            self.assertEqual(run("check", text, tmp).returncode, 0)

    def test_the_skills_that_read_the_file_can_check_it(self):
        skills = SCRIPT.parents[2] / "ceh-build-plan/skills"
        for skill in ("write-technical-design", "write-build-plan"):
            script = skills / skill / "scripts/artifact.py"
            with self.subTest(skill), tempfile.TemporaryDirectory() as tmp:
                self.assertEqual(run("check", GOOD, tmp, script).returncode, 0)
                bad = GOOD.replace("mirrors: F01", "mirrors: F09")
                self.assertEqual(run("check", bad, tmp, script).returncode, 1)


class MissingPrdTests(unittest.TestCase):
    def test_without_a_prd_the_skill_starts_the_prd_skill_and_goes_on(self):
        skill = SCRIPT.parents[1] / "skills/write-functional-architecture/SKILL.md"
        text = " ".join(skill.read_text(encoding="utf-8").split())
        self.assertIn(
            "With none, invoke the Skill tool with "
            'skill="ceh-product-direction:write-product-requirements"',
            text,
        )
        self.assertNotIn("**No `PRD.yaml`:** stop", text)


if __name__ == "__main__":
    unittest.main()
