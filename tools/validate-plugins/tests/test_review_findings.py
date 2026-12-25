"""The five review formats whose findings carry a status: how many notes a finding's `resolution` and
`reopened` lists hold, how the Markdown shows them, and that a review saved in the version before is
still checked by its own rule. Runs each skill's artifact.py through uv, skipped without it."""

import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

PLUGINS = Path(__file__).resolve().parents[3] / "plugins/standalone"
LENSES = ("Customer", "Edge", "Focus", "Money", "Reach", "Survival", "Execution")
DAY = "2026-12-25"

# Per format: the skill, the new and the older version, the review without its findings, one finding
# without its status, and the finding's Markdown line, open and split where its status goes.
FORMATS = {
    "plan-review": (
        "ceh-build-plan/skills/review-build-plan",
        (4, 3),
        {
            "plan": "wordy.yaml",
            "rounds": [
                {
                    "date": DAY,
                    "verdict": "Revise first",
                    "lenses": ["Scope"],
                    "skipped": [],
                    "questions": [],
                    "unverified": [],
                    "fixes_made": None,
                }
            ],
        },
        {
            "lens": "Scope",
            "severity": "blocking",
            "plan_line": "Check",
            "finding": "Proves nothing",
            "fix": "Run it",
        },
        "| 1 | 1 | Scope | blocking | Check | Proves nothing | Run it | {} |",
    ),
    "code-review": (
        "ceh-git-workflow/skills/write-code-review",
        (4, 3),
        {
            "branch": "feat/export",
            "rounds": [
                {
                    "date": DAY,
                    "verdict": "Request changes",
                    "verdict_detail": "fix it",
                    "summary": "Adds export.",
                }
            ],
        },
        {"location": "app.py:4", "label": "blocking", "comment": "swallows it"},
        "- `app.py:4` [blocking] swallows it (round 1, {})",
    ),
    "general-review": (
        "ceh-every-session/skills/review-anything",
        (2, 1),
        {
            "target": "docs",
            "subject": ["docs/"],
            "criteria": ["the vision"],
            "rounds": [
                {
                    "date": DAY,
                    "verdict": "Not yet",
                    "verdict_detail": "fix it",
                    "summary": "A draft.",
                    "not_covered": [],
                }
            ],
        },
        {"location": "docs/a.md:4", "label": "blocking", "comment": "no price"},
        "- `docs/a.md:4` [blocking] no price (round 1, {})",
    ),
    "business-plan-review": (
        "ceh-product-direction/skills/review-business-plan",
        (4, 3),
        {
            "plan": "BUSINESS_PLAN.yaml",
            "product": "Wordy",
            "rounds": [
                {
                    "date": DAY,
                    "verdict": "build",
                    "verdict_reason": "It sells.",
                    "score": 14,
                    "headline_finding": "None",
                    "lenses": [
                        {"lens": n, "score": 2, "evidence": "x", "gap": "none"}
                        for n in LENSES
                    ],
                    "fresh_owner": {"stop": "ads", "start": "calls"},
                    "strongest_part": {"quote": "x", "why": "y"},
                    "run_next": [],
                }
            ],
        },
        {"lens": "Money", "gap": "no price"},
        "- Money (round 1): no price — {}",
    ),
    "test-review": (
        "ceh-testing/skills/review-test-suite",
        (2, 1),
        {
            "target": "tests",
            "rounds": [
                {
                    "date": DAY,
                    "commit": "abc1234",
                    "mode": "fix",
                    "verdict": "Not yet",
                    "verdict_detail": "fix it",
                    "commands": [{"command": "pytest", "verdict": "ok"}],
                    "unverified": [],
                }
            ],
            "fixed": [],
        },
        {"location": "t.py:4", "label": "blocking", "finding": "no assertion"},
        "- `t.py:4` [blocking] no assertion (round 1, {})",
    ),
}

# One process for every case, because each `uv run` start costs seconds on a busy Windows machine.
DRIVER = """
import contextlib, importlib.util, io, json, sys
for line in sys.stdin:
    script, command, path = json.loads(line)
    spec = importlib.util.spec_from_file_location("artifact", script)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        try:
            code = mod.main([command, path])
        except Exception as e:
            code = f"{type(e).__name__}: {e}"
    print(json.dumps([code, out.getvalue()]), flush=True)
"""


def to_yaml(doc):
    """One `key: <JSON>` line per key. JSON is YAML, but a date and the schema stand unquoted."""
    lines = [f"{k}: {json.dumps(v)}" for k, v in doc.items() if k != "schema"]
    body = "\n".join(lines).replace(f'"{DAY}"', DAY)
    return f"schema: {doc['schema']}\n{body}\n"


def from_yaml(text):
    """The document of a to_yaml text, without a YAML parser, which the stdlib lacks."""
    first, *lines = text.replace(DAY, f'"{DAY}"').splitlines()
    pairs = (line.split(": ", 1) for line in lines)
    return {"schema": first.split(": ")[1]} | {k: json.loads(v) for k, v in pairs}


@unittest.skipUnless(shutil.which("uv"), "needs uv")
class ReviewFindingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        needs = ["--with", "pydantic>=2,<3", "--with", "pyyaml>=6,<7"]
        cls.driver = subprocess.Popen(
            ["uv", "run", "--no-project", *needs, "python", "-c", DRIVER],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            encoding="utf-8",
        )
        cls.addClassCleanup(cls.driver.communicate)

    def review(self, name, version, *findings):
        """The review of one format, as a document, with these findings."""
        _, _, review, finding, _ = FORMATS[name]
        doc = {"schema": f"{name}/v{version}"} | json.loads(json.dumps(review))
        doc["findings"] = [{"round": 1} | finding | f for f in findings]
        if name == "business-plan-review":
            r = doc["rounds"][0]
            r["score"] = 13
            r["lenses"][3]["score"] = 1
            r["run_next"] = [{"skill": "stress-test-unit-economics", "lens": "Money"}]
        return doc

    def run_on(self, command, name, text):
        """One command on a file of this text: (exit code, output, the file after it, Markdown)."""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "20261225-120000-x.yaml"
            path.write_text(text, encoding="utf-8", newline="")
            script = PLUGINS / FORMATS[name][0] / "scripts/artifact.py"
            ask = json.dumps([str(script), command, str(path)])
            self.driver.stdin.write(ask + "\n")
            self.driver.stdin.flush()
            code, out = json.loads(self.driver.stdout.readline())
            md = path.with_suffix(".md")
            shown = md.read_text(encoding="utf-8") if md.exists() else ""
            return code, out, path.read_bytes().decode("utf-8"), shown

    def render(self, name, version, status):
        """The review with one finding holding `status`: (exit code, output, Markdown)."""
        doc = self.review(name, version, status)
        if name == "business-plan-review":
            # Money at 1 needs an open finding, and a second one keeps the case about the first.
            other = {"round": 1, "lens": "Money", "gap": "other", "status": "open"}
            doc["findings"].append(other)
        code, out, _, md = self.run_on("render", name, to_yaml(doc))
        return code, out, md

    def assert_rendered(self, version, cases):
        for name, (_, versions, _, _, line) in FORMATS.items():
            for status, shown in cases:
                with self.subTest(name, status=status):
                    code, out, md = self.render(name, versions[version], status)
                    self.assertEqual(code, 0, out)
                    self.assertIn(line.format(shown), md.splitlines())

    def assert_refused(self, version, cases):
        for name, (_, versions, _, _, _) in FORMATS.items():
            for status, error in cases:
                with self.subTest(name, status=status):
                    code, out, md = self.render(name, versions[version], status)
                    self.assertEqual(code, 1, out)
                    self.assertIn("findings.0", out)
                    self.assertIn(error, out)
                    self.assertEqual(md, "")

    def test_a_reopened_finding_shows_every_note_in_time_order(self):
        self.assert_rendered(
            0,
            [
                (
                    {"status": "open", "resolution": ["A"], "reopened": ["B"]},
                    "open; resolved: A; reopened: B",
                ),
                (
                    {"status": "fixed", "resolution": ["A", "C"], "reopened": ["B"]},
                    "fixed; resolved: A; reopened: B; resolved: C",
                ),
                (
                    {
                        "status": "open",
                        "resolution": ["A", "C"],
                        "reopened": ["B", "D"],
                    },
                    "open; resolved: A; reopened: B; resolved: C; reopened: D",
                ),
            ],
        )

    def test_a_finding_never_reopened_reads_as_before(self):
        self.assert_rendered(
            0,
            [
                ({"status": "open"}, "open"),
                ({"status": "open", "resolution": [], "reopened": []}, "open"),
                ({"status": "fixed", "resolution": ["A"]}, "fixed: A"),
                ({"status": "won't fix", "resolution": ["A"]}, "won't fix: A"),
            ],
        )

    def test_a_note_count_that_does_not_fit_the_status_is_refused(self):
        as_many = "an open finding has as many resolution notes as reopened notes"
        one_more = "has one resolution note more than reopened notes"
        self.assert_refused(
            0,
            [
                ({"status": "open", "resolution": ["A"]}, as_many),
                ({"status": "open", "reopened": ["B"]}, as_many),
                ({"status": "fixed"}, one_more),
                (
                    {"status": "fixed", "resolution": ["A"], "reopened": ["B"]},
                    one_more,
                ),
                ({"status": "won't fix", "resolution": ["A", "C"]}, one_more),
                ({"status": "fixed", "resolution": "A"}, "valid list"),
            ],
        )

    def test_a_review_of_the_version_before_is_accepted_and_renders_as_it_did(self):
        self.assert_rendered(
            1,
            [
                ({"status": "open"}, "open"),
                ({"status": "fixed", "resolution": "A"}, "fixed: A"),
                ({"status": "won't fix", "resolution": "A"}, "won't fix: A"),
            ],
        )

    def test_a_review_of_the_version_before_keeps_its_own_rule(self):
        only_then = "resolution is required when status is not open, and only then"
        self.assert_refused(
            1,
            [
                ({"status": "open", "resolution": "A"}, only_then),
                ({"status": "fixed"}, only_then),
                ({"status": "fixed", "resolution": ["A"]}, "valid string"),
                ({"status": "open", "reopened": ["B"]}, "Extra inputs"),
            ],
        )

    def test_converting_keeps_every_round_status_and_note_and_a_finding_can_then_reopen(
        self,
    ):
        awkward = 'said "no": [a, b] # c, naïve'
        for name, (_, (new, old), _, _, line) in FORMATS.items():
            with self.subTest(name):
                before = self.review(
                    name,
                    old,
                    {"status": "fixed", "resolution": "A"},
                    {"status": "won't fix", "resolution": awkward},
                    {"round": 2, "status": "open"},
                )
                before["rounds"].append(before["rounds"][0])
                code, out, text, md = self.run_on("convert", name, to_yaml(before))
                self.assertEqual(code, 0, out)
                after = from_yaml(text)
                expected = json.loads(json.dumps(before))
                expected["schema"] = f"{name}/v{new}"
                expected["findings"][0]["resolution"] = ["A"]
                expected["findings"][1]["resolution"] = [awkward]
                self.assertEqual(after, expected)
                self.assertIn(line.format("fixed: A"), md.splitlines())

                after["findings"][0] |= {"status": "open", "reopened": ["B"]}
                code, out, _, md = self.run_on("render", name, to_yaml(after))
                self.assertEqual(code, 0, out)
                self.assertIn(
                    line.format("open; resolved: A; reopened: B"), md.splitlines()
                )

    def test_converting_changes_only_the_version_and_the_notes(self):
        head = (
            "# kept\r\nschema: code-review/v3\r\nbranch: feat/x\r\nrounds:\r\n"
            f"  - date: {DAY}\r\n    verdict: Comment\r\n    verdict_detail: none\r\n"
            "    summary: |\r\n      Adds a resolution: field.\r\nfindings:\r\n"
        )
        row = "  - {}round: 1\r\n    location: a.py:1\r\n    label: advisory\r\n    comment: x\r\n    status: {}\r\n"
        text = (
            head
            + row.format("", "fixed")
            + "    resolution: commit abc, then b\r\n"
            + row.format("", "won't fix")
            + "    resolution: >-\r\n      folded\r\n      note\r\n"
            + row.format("", "open")
            + "    resolution: null\r\n"
            + row.format("", "open")
            + "    resolution:\r\n"
        )
        code, out, after, _ = self.run_on("convert", "code-review", text)
        self.assertEqual(code, 0, out)
        expected = (
            text.replace("review/v3", "review/v4")
            .replace("commit abc, then b", '["commit abc, then b"]')
            .replace(">-\r\n      folded\r\n      note", '["folded note"]')
            .replace("resolution: null", "resolution: []")
            .replace("resolution:\r\n", "resolution: []\r\n")
        )
        self.assertEqual(after, expected)

    def test_converting_leaves_a_file_alone_that_it_cannot_or_need_not_convert(self):
        for name, (_, (new, old), _, _, _) in FORMATS.items():
            broken = self.review(name, old, {"status": "fixed"})
            current = self.review(name, new, {"status": "open"})
            unknown = current | {"schema": f"{name}/v99"}
            for doc, wanted in ((broken, 1), (current, 0), (unknown, 3)):
                with self.subTest(name, wanted=wanted):
                    text = to_yaml(doc)
                    code, out, after, _ = self.run_on("convert", name, text)
                    self.assertEqual((code, after), (wanted, text), out)


if __name__ == "__main__":
    unittest.main()
