"""review-business-plan's add-round.py: seven lens rows in, a saved and rendered round out."""

import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import textwrap
import unittest

SKILL = (
    Path(__file__).resolve().parents[3]
    / "plugins/standalone/ceh-product-direction/skills/review-business-plan"
)
SCRIPT = SKILL / "scripts/add-round.py"
LENSES = ("Customer", "Edge", "Focus", "Money", "Reach", "Survival", "Execution")


def rows(*scores, **changes):
    return {
        "plan": "BUSINESS_PLAN.yaml",
        "product": "Wordy",
        "path_to_test": True,
        "verdict_reason": "The price is a guess.",
        "headline_finding": "Nobody has paid: #1 risk",
        "lenses": [
            {"lens": n, "score": s, "evidence": '"quote" (§02)', "gap": f"gap {n}"}
            for n, s in zip(LENSES, scores, strict=True)
        ],
        "fresh_owner": {"stop": "ads", "start": "calls"},
        "strongest_part": {"quote": '"ten calls"', "why": "it is dated"},
    } | changes


# One process for every case, because each `uv run` start costs seconds on a busy Windows machine.
DRIVER = """
import contextlib, importlib.util, io, json, sys
import yaml
spec = importlib.util.spec_from_file_location("add_round", sys.argv[1])
mod = importlib.util.module_from_spec(spec)
sys.modules["add_round"] = mod
spec.loader.exec_module(mod)
for line in sys.stdin:
    args = json.loads(line)
    if args[0] == "load":
        text = open(args[1], encoding="utf-8").read()
        print(json.dumps(yaml.safe_load(text), default=str), flush=True)
        continue
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            code = mod.main(args)
    except Exception as e:
        code = f"{type(e).__name__}: {e}"
    print(json.dumps([code, out.getvalue()]), flush=True)
"""


@unittest.skipUnless(shutil.which("uv"), "needs uv")
class AddRoundTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        needs = ["--with", "pydantic>=2,<3", "--with", "pyyaml>=6,<7"]
        cls.driver = subprocess.Popen(
            ["uv", "run", "--no-project", *needs, "python", "-c", DRIVER, str(SCRIPT)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            encoding="utf-8",
        )
        cls.addClassCleanup(cls.driver.communicate)

    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.input = Path(scratch.name) / "rows.yaml"
        self.folder = Path(scratch.name) / "review" / "business-plan"

    def ask(self, *args):
        self.driver.stdin.write(json.dumps([str(a) for a in args]) + "\n")
        self.driver.stdin.flush()
        return json.loads(self.driver.stdout.readline())

    def add(self, doc):
        text = doc if isinstance(doc, str) else json.dumps(doc)  # JSON is YAML
        self.input.write_text(text, encoding="utf-8")
        return self.ask(self.input, self.folder)

    def saved(self):
        (file,) = self.folder.glob("*.yaml")
        return self.ask("load", file)

    def test_the_verdict_follows_the_scores(self):
        for scores, path, verdict, total in (
            ((2, 2, 2, 1, 1, 1, 1), True, "build", 10),
            ((2, 2, 1, 1, 1, 1, 1), True, "fix first", 9),
            ((2, 2, 2, 2, 2, 2, 0), True, "fix first", 12),
            ((0, 2, 2, 2, 2, 2, 2), True, "fix first", 12),
            ((0, 2, 2, 2, 2, 2, 2), False, "do not build", 12),
            # No path to a test counts only with Customer at 0.
            ((1, 1, 1, 1, 1, 1, 1), False, "fix first", 7),
            ((2, 2, 2, 2, 2, 2, 2), True, "build", 14),
        ):
            with self.subTest(scores=scores, path=path):
                shutil.rmtree(self.folder, ignore_errors=True)
                code, out = self.add(rows(*scores, path_to_test=path))
                self.assertEqual(code, 0, out)
                self.assertIn(f"verdict: {verdict}, {total}/14", out)
                last = self.saved()["rounds"][-1]
                self.assertEqual((last["verdict"], last["score"]), (verdict, total))

    def test_a_first_round_is_saved_rendered_and_names_the_next_skills(self):
        given = rows(2, 2, 2, 1, 0, 2, 2)
        code, out = self.add(given)
        self.assertEqual(code, 0, out)
        (file,) = self.folder.glob("*.yaml")
        self.assertRegex(file.name, r"^\d{8}-\d{6}-business-plan-review\.yaml$")
        self.assertIn(file.name, out)
        doc = self.saved()
        saved = doc["rounds"][0]
        for key in ("headline_finding", "lenses", "fresh_owner", "strongest_part"):
            self.assertEqual(saved[key], given[key])
        prefix = "ceh-product-direction:"
        self.assertEqual(
            saved["run_next"],
            [
                {"skill": prefix + "stress-test-unit-economics", "lens": "Money"},
                {"skill": prefix + "plan-go-to-market", "lens": "Reach"},
            ],
        )
        self.assertEqual(
            [(f["lens"], f["round"], f["status"]) for f in doc["findings"]],
            [("Money", 1, "open"), ("Reach", 1, "open")],
        )
        md = file.with_suffix(".md").read_text(encoding="utf-8")
        self.assertIn("**Verdict:** fix first (round 1)", md)

    def test_a_second_round_ticks_off_and_opens_findings(self):
        self.add(rows(2, 2, 2, 1, 1, 2, 2))
        code, out = self.add(rows(2, 1, 2, 2, 1, 2, 2))
        self.assertEqual(code, 0, out)
        doc = self.saved()
        self.assertEqual(len(doc["rounds"]), 2)
        self.assertEqual(
            [
                (f["lens"], f["round"], f["status"], f.get("resolution"))
                for f in doc["findings"]
            ],
            [
                ("Money", 1, "fixed", ["found fixed in round 2"]),
                ("Reach", 1, "open", None),
                ("Edge", 2, "open", None),
            ],
        )

    def edit_saved(self, *changes):
        (file,) = self.folder.glob("*.yaml")
        text = file.read_text(encoding="utf-8")
        for old, new in changes:
            self.assertEqual(text.count(old), 1)
            text = text.replace(old, new)
        file.write_text(text, encoding="utf-8")

    def test_the_text_leaves_a_finding_open_because_the_check_refuses_it_closed(self):
        schema = SKILL / "references/business-plan-review-schema.md"
        text = " ".join(schema.read_text(encoding="utf-8").split())
        rule = re.search(r"- \*\*Tick off:\*\* (.*?) - \*\*Targets", text)[1]
        self.assertIn("leaves the finding `open`", rule)
        self.assertNotIn("sets the finding's status", rule)
        for status in ("fixed", "won't fix"):
            with self.subTest(status):
                shutil.rmtree(self.folder, ignore_errors=True)
                self.add(rows(2, 2, 2, 1, 2, 2, 2))
                self.edit_saved(
                    ("  status: open\n", f"  status: {status}\n  resolution: [A]\n")
                )
                code, out = self.add(rows(2, 2, 2, 2, 2, 2, 2))
                self.assertEqual(code, 1, out)
                self.assertIn("Money scored below 2 in the latest round", out)

    def test_a_reopened_finding_that_is_closed_again_keeps_its_earlier_notes(self):
        self.add(rows(2, 2, 2, 1, 2, 2, 2))
        self.edit_saved(
            ("  status: open\n", "  status: open\n  resolution: [A]\n  reopened: [B]\n")
        )
        code, out = self.add(rows(2, 2, 2, 2, 2, 2, 2))
        self.assertEqual(code, 0, out)
        (finding,) = self.saved()["findings"]
        self.assertEqual(finding["resolution"], ["A", "found fixed in round 2"])
        self.assertEqual(finding["reopened"], ["B"])

    def test_a_returned_gap_reopens_its_fixed_finding_with_a_note(self):
        self.add(rows(2, 2, 2, 1, 2, 2, 2))
        self.add(rows(2, 2, 2, 2, 2, 2, 2))
        code, out = self.add(rows(2, 2, 2, 1, 2, 2, 2))
        self.assertEqual(code, 0, out)
        self.assertEqual(
            self.saved()["findings"],
            [
                {
                    "round": 1,
                    "lens": "Money",
                    "gap": "gap Money",
                    "status": "open",
                    "resolution": ["found fixed in round 2"],
                    "reopened": ["found again in round 3: gap Money"],
                }
            ],
        )
        (md,) = self.folder.glob("*.md")
        self.assertIn(
            "open; resolved: found fixed in round 2; "
            "reopened: found again in round 3: gap Money",
            md.read_text(encoding="utf-8"),
        )

    def test_only_the_newest_fixed_finding_of_a_lens_is_reopened(self):
        self.add(rows(2, 2, 2, 1, 2, 2, 2))
        self.add(rows(2, 2, 2, 2, 2, 2, 2))
        self.edit_saved(
            (
                "  status: fixed\n  resolution:\n  - found fixed in round 2\n",
                "  status: fixed\n  resolution: [A]\n"
                "- round: 1\n  lens: Money\n  gap: later\n"
                "  status: fixed\n  resolution: [B, C]\n  reopened: [D]\n",
            )
        )
        given = rows(2, 2, 2, 1, 2, 2, 2)
        given["lenses"][3]["gap"] = "no cash date"
        code, out = self.add(given)
        self.assertEqual(code, 0, out)
        older, newer = self.saved()["findings"]
        self.assertEqual((older["status"], older.get("reopened")), ("fixed", None))
        self.assertEqual(
            (newer["status"], newer["gap"], newer["resolution"], newer["reopened"]),
            (
                "open",
                "later",
                ["B", "C"],
                ["D", "found again in round 3: no cash date"],
            ),
        )

    def test_a_declined_finding_is_not_reopened(self):
        self.add(rows(2, 2, 2, 1, 2, 2, 2))
        self.add(rows(2, 2, 2, 2, 2, 2, 2))
        self.edit_saved(("  status: fixed\n", "  status: won't fix\n"))
        code, out = self.add(rows(2, 2, 2, 1, 2, 2, 2))
        self.assertEqual(code, 0, out)
        self.assertEqual(
            [(f["round"], f["status"]) for f in self.saved()["findings"]],
            [(1, "won't fix"), (3, "open")],
        )

    def test_a_round_converts_a_review_of_the_version_before(self):
        self.add(rows(2, 2, 2, 1, 1, 2, 2))
        self.edit_saved(
            ("business-plan-review/v4", "business-plan-review/v3"),
            (
                "gap: gap Money\n  status: open\n",
                "gap: gap Money\n  status: won't fix\n  resolution: free for now\n"
                "- round: 1\n  lens: Money\n  gap: other\n  status: open\n",
            ),
        )
        first = self.saved()["rounds"][0]
        code, out = self.add(rows(2, 2, 2, 1, 2, 2, 2))
        self.assertEqual(code, 0, out)
        doc = self.saved()
        self.assertEqual(doc["schema"], "business-plan-review/v4")
        self.assertEqual((len(doc["rounds"]), doc["rounds"][0]), (2, first))
        self.assertEqual(
            [(f["lens"], f["status"], f.get("resolution")) for f in doc["findings"]],
            [
                ("Money", "won't fix", ["free for now"]),
                ("Money", "open", None),
                ("Reach", "fixed", ["found fixed in round 2"]),
            ],
        )

    def test_a_repeated_run_adds_no_round(self):
        self.add(rows(2, 2, 2, 1, 1, 2, 2))
        code, out = self.add(rows(2, 2, 2, 1, 1, 2, 2))
        self.assertEqual(code, 0, out)
        self.assertEqual(len(self.saved()["rounds"]), 1)

    def test_only_the_newest_review_of_this_target_is_edited(self):
        self.add(rows(2, 2, 2, 1, 1, 2, 2))
        (first,) = self.folder.glob("*.yaml")
        old = self.folder / "20200101-000000-business-plan-review.yaml"
        other = self.folder / "20990101-000000-old-business-plan-review.yaml"
        sid = "7c70204e-717d-404c-a9b9-943aca46c8bf"
        new = self.folder / f"20980101-000000-{sid}-business-plan-review.yaml"
        for copy in (old, other, new):
            shutil.copy(first, copy)
        before = first.read_bytes()
        code, out = self.add(rows(2, 2, 2, 2, 2, 2, 2))
        self.assertEqual(code, 0, out)
        self.assertIn(new.name, out)
        self.assertEqual([p.read_bytes() for p in (first, old, other)], [before] * 3)

    def test_bad_input_writes_nothing(self):
        good = rows(*[1] * 7)
        lenses = good["lenses"]
        no_path = {k: v for k, v in good.items() if k != "path_to_test"}
        cut = json.dumps(no_path)[:-1] + ",\n path_to_test: true #1\n}"
        for name, doc, want in (
            ("score 3", rows(3, 1, 1, 1, 1, 1, 1), "lenses.0.score"),
            ("score as text", rows("1", 1, 1, 1, 1, 1, 1), "lenses.0.score"),
            ("six lenses", good | {"lenses": lenses[:6]}, "the seven"),
            ("a lens twice", good | {"lenses": lenses + lenses[:1]}, "the seven"),
            ("a computed key", good | {"verdict": "build"}, "verdict: Extra"),
            ("no path_to_test", no_path, "path_to_test: Field required"),
            ("an empty product", good | {"product": ""}, "product: "),
            ("a cut value", cut, "value cut at ' #'"),
            ("broken YAML", "a: [", "YAML"),
            ("an empty file", "", "(top level)"),
        ):
            with self.subTest(name):
                code, out = self.add(doc)
                self.assertEqual(code, 1, out)
                self.assertIn(want, out)
                self.assertFalse(self.folder.exists())

    def test_the_example_in_the_skill_lacks_only_the_other_six_lenses(self):
        skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        example = re.search(r"```yaml\n(.*?)```", skill, re.S)[1]
        code, out = self.add(textwrap.dedent(example))
        self.assertEqual(code, 1, out)
        self.assertEqual(len(out.splitlines()), 1, out)
        self.assertIn("the seven", out)

    def test_an_older_or_broken_review_is_named_and_left_alone(self):
        self.folder.mkdir(parents=True)
        file = self.folder / "20200101-000000-business-plan-review.yaml"
        for text, want in (
            ("schema: business-plan-review/v2\n", "convert"),
            ("schema: business-plan-review/v4\nrounds: []\n", "rounds"),
        ):
            with self.subTest(want):
                file.write_text(text, encoding="utf-8")
                code, out = self.add(rows(*[1] * 7))
                self.assertEqual(code, 1, out)
                self.assertIn(want, out)
                self.assertEqual(file.read_text(encoding="utf-8"), text)


class HandoffTests(unittest.TestCase):
    def test_the_skill_and_the_script_send_each_lens_to_the_same_skill(self):
        skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        listed = {
            (lens, target)
            for names, target in re.findall(
                r"^- ([A-Z][\w ]+) → `ceh-product-direction:([\w-]+)`", skill, re.M
            )
            for lens in names.split(" or ")
        }
        mapped = set(
            re.findall(r'"([A-Z]\w+)": "([\w-]+)"', SCRIPT.read_text(encoding="utf-8"))
        )
        self.assertEqual({lens for lens, _ in mapped}, set(LENSES))
        self.assertEqual(listed, mapped)


if __name__ == "__main__":
    unittest.main()
