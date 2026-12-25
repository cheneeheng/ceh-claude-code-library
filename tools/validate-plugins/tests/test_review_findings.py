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
    script, path = json.loads(line)
    spec = importlib.util.spec_from_file_location("artifact", script)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        try:
            code = mod.main(["render", path])
        except Exception as e:
            code = f"{type(e).__name__}: {e}"
    print(json.dumps([code, out.getvalue()]), flush=True)
"""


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

    def render(self, name, version, status):
        """The review with one finding holding `status`: (exit code, output, Markdown)."""
        skill, _, review, finding, _ = FORMATS[name]
        doc = {"schema": f"{name}/v{version}"} | json.loads(json.dumps(review))
        doc["findings"] = [{"round": 1} | finding | status]
        if name == "business-plan-review":
            # Money at 1 needs an open finding, and a second one keeps the case about the first.
            r = doc["rounds"][0]
            r["score"] = 13
            r["lenses"][3]["score"] = 1
            r["run_next"] = [{"skill": "stress-test-unit-economics", "lens": "Money"}]
            other = {"round": 1, "lens": "Money", "gap": "other", "status": "open"}
            doc["findings"].append(other)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "20261225-120000-x.yaml"
            # JSON is YAML, but a date must stand unquoted and the schema key on its own line.
            schema = doc.pop("schema")
            body = "\n".join(f"{k}: {json.dumps(v)}" for k, v in doc.items())
            body = body.replace(f'"{DAY}"', DAY)
            path.write_text(f"schema: {schema}\n{body}\n", encoding="utf-8")
            script = PLUGINS / skill / "scripts/artifact.py"
            self.driver.stdin.write(json.dumps([str(script), str(path)]) + "\n")
            self.driver.stdin.flush()
            code, out = json.loads(self.driver.stdout.readline())
            md = path.with_suffix(".md")
            return code, out, md.read_text(encoding="utf-8") if md.exists() else ""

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


if __name__ == "__main__":
    unittest.main()
