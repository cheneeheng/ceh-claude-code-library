import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

SKILLS = (
    Path(__file__).resolve().parents[3] / "plugins/standalone/ceh-blog-and-seo/skills"
)
SCRIPT = "scripts/read-handoff-files.py"
DAY = "2026-12-01"

VISION = {
    "schema": "vision/v2",
    "status": "draft",
    "updated": DAY,
    "identity": {
        "name": "Tally",
        "sentence": "a tax tool for bakers [assumed]",
        "is": [{"trait": "Small", "meaning": "one command"}],
        "is_not": ["an accounting suite"],
    },
    "vision": "Bakers file taxes\nin a minute.",
    "scope": {"text": "SCOPE-TEXT", "test": "t", "refuses": "r"},
    "goals": [{"goal": "GOAL-TEXT", "measure": "m"}],
    "non_goals": [],
    "principles": [{"name": "p", "rule": "r", "ask": "a"}],
    "conflicts": {"order": [{"principle": "p", "protects": "x"}], "example": "e"},
    "gaps": [],
    "extra_sections": [],
    "changing": "c",
}


def feature(number, user, status):
    return {
        "id": f"F0{number}",
        "name": f"Feature {number}",
        "user": user,
        "requirements": ["R1. REQUIREMENT-TEXT"],
        "acceptance": ["A1 (R1, test). a"],
        "depends_on": [],
        "status": status,
        "plans": [],
    }


PRD = {
    "schema": "prd/v2",
    "status": "draft",
    "updated": DAY,
    "features": [
        feature(1, "a baker at night", "built"),
        feature(2, "their accountant", "todo"),
    ],
    "non_functional": [],
    "non_goals": [],
}
SECTIONS = (
    "executive_summary problem target_customer value_proposition solution alternatives market "
    "business_model go_to_market traction financials risks milestones"
).split()
CHANNEL = {
    "title": "Channel",
    "owner": "plan-go-to-market",
    "body": "PRICE $49",
    "subsections": [],
}
PLAN = {
    "schema": "business-plan/v3",
    "status": "draft",
    "created": DAY,
    "updated": DAY,
    "product": "Tally",
    "stage": "idea",
    "derived_from": [],
    "pmf_gate": 3,
    "sections": {
        key: {"body": f"BODY {key}", "subsections": [CHANNEL]} for key in SECTIONS
    },
}
AREAS = ("tests", "qa", "performance", "security", "usability", "plan")


def evidence_run(sha, **not_passed):
    status = {area: "passed" for area in AREAS} | not_passed
    return {
        "date": DAY,
        "sha": sha,
        "tree": "clean",
        "areas": {
            area: {"status": s, "result": "r", "checked_at": sha}
            for area, s in status.items()
        },
        "open_issues": [],
        "claims": [
            {"claim": f"CLAIM {area} {sha}", "area": area, "figure": f"FIG {area}"}
            for area in AREAS
        ],
        "not_run": [
            {"area": area, "reason": "r", "skill": "s"}
            for area, s in status.items()
            if s == "not run"
        ],
    }


NOT_PASSED = {
    "tests": "failed",
    "qa": "open issues",
    "security": "stale (4)",
    "usability": "not run",
}
EVIDENCE = {
    "schema": "evidence/v2",
    "product": "Tally",
    "runs": [evidence_run("bbbbbbb", **NOT_PASSED), evidence_run("aaaaaaa")],
}
FILES = {
    "VISION.yaml": VISION,
    "PRD.yaml": PRD,
    "business/BUSINESS_PLAN.yaml": PLAN,
    "EVIDENCE.yaml": EVIDENCE,
}
# One process for every case, because each `uv run` start costs seconds on a busy Windows machine.
DRIVER = """
import contextlib, importlib.util, io, json, sys
spec = importlib.util.spec_from_file_location("reader", sys.argv[1])
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
for line in sys.stdin:
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = mod.main([line.rstrip()])
    print(json.dumps([code, out.getvalue()]), flush=True)
"""


def as_yaml(doc):
    """JSON is YAML, so the test needs no yaml package. The reader finds `schema:` at the start of
    a line, and the models want their dates unquoted."""
    text = "\n".join(f"{key}: {json.dumps(value)}" for key, value in doc.items())
    return re.sub(r'"(\d{4}-\d\d-\d\d)"', r"\1", text)


@unittest.skipUnless(shutil.which("uv"), "needs uv")
class HandoffReaderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        scratch = tempfile.TemporaryDirectory()
        cls.addClassCleanup(scratch.cleanup)
        cls.dir = Path(scratch.name)
        needs = ["--with", "pydantic>=2,<3", "--with", "pyyaml>=6,<7"]
        script = str(SKILLS / "draft-post" / SCRIPT)
        cls.driver = subprocess.Popen(
            ["uv", "run", "--no-project", *needs, "python", "-c", DRIVER, script],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            encoding="utf-8",
        )
        # Leaving the process closes its input, which ends its loop, and waits for it.
        cls.enterClassContext(cls.driver)

    def write(self, name, files):
        """A product folder holding `files`, a dict of path to document or text."""
        folder = self.dir / name
        for path, doc in files.items():
            target = folder / path
            target.parent.mkdir(parents=True, exist_ok=True)
            text = doc if isinstance(doc, str) else as_yaml(doc)
            target.write_text(text, encoding="utf-8")
        return folder

    def read(self, name, files):
        """Exit code and output of the script's `main` on a folder holding `files`."""
        folder = self.write(name, files)
        self.driver.stdin.write(f"{folder}\n")
        self.driver.stdin.flush()
        return json.loads(self.driver.stdout.readline())

    def test_prints_the_named_fields_and_nothing_else(self):
        code, text = self.read("all", FILES)
        self.assertEqual(code, 0, text)
        for shown in (
            "a tax tool for bakers [assumed]",
            "an accounting suite",
            "one command",
            "Bakers file taxes",
            "a baker at night",
            "status: todo",
            "BODY problem",
            "BODY target_customer",
            "BODY value_proposition",
            "BODY go_to_market",
        ):
            self.assertIn(shown, text)
        for hidden in (
            "SCOPE-TEXT",
            "GOAL-TEXT",
            "REQUIREMENT-TEXT",
            "PRICE",
            "BODY business_model",
            "BODY risks",
            "BODY milestones",
            "BODY financials",
            "BODY traction",
        ):
            self.assertNotIn(hidden, text)

    def test_only_the_newest_run_and_its_passed_areas_give_claims(self):
        code, text = self.read("evidence", {"EVIDENCE.yaml": EVIDENCE})
        self.assertEqual(code, 0, text)
        for shown in ("CLAIM performance bbbbbbb", "FIG performance", "CLAIM plan"):
            self.assertIn(shown, text)
        self.assertNotIn("aaaaaaa", text)
        for area, status in NOT_PASSED.items():
            self.assertNotIn(f"CLAIM {area}", text)
            self.assertIn(f"{area}: {status}", text)

    def test_missing_files_are_named_and_do_not_fail(self):
        code, text = self.read("few", {"PRD.yaml": PRD, "VISION.md": "# Vision\n"})
        self.assertEqual(code, 0, text)
        self.assertIn("a baker at night", text)
        self.assertRegex(text, r"## VISION\.yaml\n\nnot found, read .*VISION\.md\n")
        self.assertIn("## business/BUSINESS_PLAN.yaml\n\nnot found\n", text)
        self.assertIn("## EVIDENCE.yaml\n\nnot found\n", text)

    def test_an_error_in_one_file_prints_no_field_of_any(self):
        broken = {k: v for k, v in PRD.items() if k != "status"}
        code, text = self.read("broken", FILES | {"PRD.yaml": broken})
        self.assertEqual(code, 1, text)
        self.assertIn("PRD.yaml: status: Field required", text)
        self.assertNotIn("BODY", text)
        self.assertNotIn("bakers", text)

    def test_a_version_with_no_model_is_named_and_the_rest_is_read(self):
        newer = VISION | {"schema": "vision/v9"}
        code, text = self.read("newer", {"VISION.yaml": newer, "PRD.yaml": PRD})
        self.assertEqual(code, 0, text)
        self.assertRegex(text, r"vision/v9 not checked.*, read .*VISION\.yaml\n")
        self.assertIn("a baker at night", text)

    def test_a_stale_markdown_is_no_error(self):
        code, text = self.read("stale", {"PRD.yaml": PRD, "PRD.md": "old\n"})
        self.assertEqual(code, 0, text)
        self.assertIn("a baker at night", text)

    def test_command_line_of_both_copies(self):
        folder = self.write("cli", {"PRD.yaml": PRD})
        for skill in ("draft-post", "write-project-listing-text"):
            script = str(SKILLS / skill / SCRIPT)
            for args, code, shown in (
                ([str(folder)], 0, "a baker at night"),
                ([str(self.dir / "none")], 2, "no such folder"),
            ):
                with self.subTest(skill=skill, code=code):
                    out = subprocess.run(
                        ["uv", "run", "--script", script, *args],
                        capture_output=True,
                        encoding="utf-8",
                    )
                    self.assertEqual(out.returncode, code, out.stdout + out.stderr)
                    self.assertIn(shown, out.stdout)


if __name__ == "__main__":
    unittest.main()
