"""lifecycle-check.py of check-lifecycle: which documents of the product lifecycle are there, pass
their format check and agree. Each case is one scratch project, and every project is read by one run
through uv, skipped without it. The list of documents is compared with docs/STRATEGY.md on the
stdlib alone."""

from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from pathlib import Path
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[3]
# The environment variable lets a check run these tests against a broken copy of the script.
SCRIPT = Path(
    os.environ.get("LIFECYCLE_CHECK_SCRIPT")
    or REPO
    / "plugins/standalone/ceh-product-direction/skills/check-lifecycle"
    "/scripts/lifecycle-check.py"
)
UV = shutil.which("uv")
PRODUCT = ".agents_workspace/product/"
REPORTS = ".agents_workspace/competitor-analysis/"
PLAN = PRODUCT + "plan/20261201-090000-import.yaml"
DAY = "2026-12-20"
COMMAND = "/ceh-product-direction:develop-business-plan"


def plan(status="built", events=("Checked", "Evidence")):
    phase = {"name": "n", "builds": "b", "check": "c"}
    done = status in ("building", "built")
    phase |= {"status": "done", "evidence": "e"} if done else {"status": "todo"}
    return {
        "schema": "plan/v2",
        "title": "T",
        "status": status,
        "created": DAY,
        "goal": "g",
        "scope": {"in": ["i"], "out": []},
        "design": [{"topic": "t", "decision": "d"}],
        "phases": [phase],
        "open": [],
        "record": [
            {"date": DAY, "event": e, "details": "d"} for e in ("Planned", *events)
        ],
    }


def feature(id_, status="built", plans=(PLAN,)):
    f = {"id": id_, "name": f"Name {id_}", "user": "u", "depends_on": []}
    f |= {"requirements": ["R1. r"], "acceptance": ["A1 (R1, test). a"]}
    return f | {"status": status, "plans": list(plans)}


def described(id_):
    f = {"id": id_, "name": "n", "summary": "s", "takes_in": "t", "does": "d"}
    return f | {"passes_on": "p", "user_steps_in": "u", "cases": []}


def architecture(*ids):
    """A functional architecture that describes these features."""
    hidden = [{"id": i, "reason": "r"} for i in ids]
    return {
        "schema": "functional-architecture/v1",
        "status": "adopted",
        "updated": DAY,
        "product": "Wordy",
        "summary": "s",
        "system": {
            "how_to_read": "h",
            "diagram": "flowchart TD\n  A --> B",
            "not_drawn": hidden,
        },
        "features": [described(i) for i in ids],
        "states": [],
    }


def investor(kind, **keys):
    doc = {"schema": f"investor-{kind}/v2", "plan": "p", "pmf_gate": 8, "draft": False}
    return doc | keys


def complete():
    """Every document of the lifecycle, valid and in agreement."""
    section = {"body": "b", "subsections": []}
    titles = (
        "executive_summary problem target_customer value_proposition solution alternatives market"
        " business_model go_to_market traction financials risks milestones"
    )
    area = {"status": "passed", "result": "r", "checked_at": "abc1234"}
    areas = ("tests", "qa", "performance", "security", "usability", "plan")
    return {
        PRODUCT + "business/BUSINESS_PLAN.yaml": {
            "schema": "business-plan/v3",
            "status": "validated",
            "created": DAY,
            "updated": DAY,
            "product": "Wordy",
            "stage": "idea",
            "derived_from": [],
            "pmf_gate": 8,
            "sections": {t: section for t in titles.split()},
        },
        PRODUCT + "business/INVESTOR_DECK.yaml": investor(
            "deck",
            plan_updated=DAY,
            company="Wordy",
            one_liner="o",
            slides=[
                {
                    "headline": "h",
                    "lines": [{"text": "t", "tag": "evidence"}],
                    "source": 1,
                }
            ],
        ),
        PRODUCT + "business/INVESTOR_OUTREACH.yaml": investor(
            "outreach",
            fit={k: "x" for k in ("stage", "cheque", "sector", "thesis")},
            investors=[],
            email={"subject": "s", "body": "b"},
            follow_up="f",
        ),
        PRODUCT + "VISION.yaml": {
            "schema": "vision/v2",
            "status": "adopted",
            "updated": DAY,
            "identity": {
                "name": "Wordy",
                "sentence": "s",
                "is": [{"trait": "t", "meaning": "m"}],
                "is_not": ["n"],
            },
            "vision": "v",
            "scope": {"text": "t", "test": "t", "refuses": "r"},
            "goals": [{"goal": "g", "measure": "m"}],
            "non_goals": [],
            "principles": [{"name": "P", "rule": "r", "ask": "a"}],
            "conflicts": {
                "order": [{"principle": "P", "protects": "p"}],
                "example": "e",
            },
            "gaps": [],
            "extra_sections": [],
            "changing": "c",
        },
        PRODUCT + "STRATEGY.yaml": {
            "schema": "strategy/v2",
            "status": "adopted",
            "updated": DAY,
            "concept": "c",
            "parts": {"columns": ["a", "b"], "rows": [["1", "2"]]},
            "work": {
                "rule": "r",
                "reason": "r",
                "next": [{"work": "w", "why": "w"}],
            },
            "measuring": "m",
            "not_to_do": [],
            "gaps": [],
            "open": [],
            "extra_sections": [],
            "changing": "c",
        },
        PRODUCT + "PRD.yaml": {
            "schema": "prd/v2",
            "status": "adopted",
            "updated": DAY,
            "features": [feature("F01")],
            "non_functional": [],
            "non_goals": [],
        },
        PRODUCT + "FUNCTIONAL_ARCHITECTURE.yaml": architecture("F01"),
        PLAN: plan(),
        PRODUCT + "ARCHITECTURE.yaml": {
            "schema": "architecture/v3",
            "overview": {"bullets": ["b"], "flow": "flowchart TD"},
            "diagrams": [],
            "key_decisions": [],
        },
        PRODUCT + "EVIDENCE.yaml": {
            "schema": "evidence/v2",
            "product": "Wordy",
            "runs": [
                {
                    "date": DAY,
                    "sha": "abc1234",
                    "tree": "clean",
                    "areas": {a: area for a in areas},
                    "open_issues": [],
                    "claims": [],
                    "not_run": [],
                }
            ],
        },
        REPORTS + "rival.yaml": {
            "schema": "competitor-report/v2",
            "competitor": "Rival",
            "source": "s",
            "analysed": DAY,
            "summary": "s",
            "verdict": "v",
            "fields": {
                "read": "web pages",
                "author": "a",
                "version": "1",
                "version_from": "v",
                "license": "l",
                "size": "s",
                "size_command": "c",
            },
            "take": {"adopt_now": [], "build": [], "skip": []},
            "how_it_works": ["1", "2", "3"],
            "oh_wow": [],
            "inventory": {"groups": [{"group": "g", "count": 1, "items": "i"}]},
            "coverage": [
                {
                    "group": "g",
                    "rows": [
                        {
                            "component": "c",
                            "evidence": "e",
                            "what": "w",
                            "rating": "N/A",
                        }
                    ],
                }
            ],
        },
    }


CASES = {}


def case(name, *args):
    """Register a project: the function changes the files of a complete one."""

    def register(change):
        files = deepcopy(complete())
        change(files)
        CASES[name] = (files, args)

    return register


def features(files, *rows):
    files[PRODUCT + "PRD.yaml"]["features"] = list(rows)
    ids = [r["id"] for r in rows]
    files[PRODUCT + "FUNCTIONAL_ARCHITECTURE.yaml"] = architecture(*ids)


case("complete")(lambda files: None)
case("no default folder")(lambda files: files.clear())
case("no named folder", "nowhere")(lambda files: None)


@case("empty folder", "product")
def _(files):
    files.clear()
    files["product/notes.txt"] = "no document"


# Check 3, one rule broken per case.
@case("built, no plan")
def _(files):
    features(files, feature("F01"), feature("F02", plans=()))


@case("built, plan gone")
def _(files):
    gone = PRODUCT + "plan/gone.yaml"
    features(files, feature("F01"), feature("F02", plans=[gone]))


@case("built, plan building")
def _(files):
    files[PRODUCT + "plan/b.yaml"] = plan("building")
    features(files, feature("F01"), feature("F02", plans=[PRODUCT + "plan/b.yaml"]))


@case("planned, plan gone")
def _(files):
    gone = PRODUCT + "plan/gone.yaml"
    features(files, feature("F01"), feature("F02", "planned", [gone]))


@case("planned, plans built")
def _(files):
    features(files, feature("F01"), feature("F02", "planned"))


@case("not in the functional architecture")
def _(files):
    files[PRODUCT + "PRD.yaml"]["features"].append(feature("F02"))


@case("no live feature")
def _(files):
    path = PRODUCT + "FUNCTIONAL_ARCHITECTURE.yaml"
    files[path] = architecture("F01", "F09")


@case("no build check")
def _(files):
    files[PLAN] = plan(events=["Evidence"])


@case("no evidence entry")
def _(files):
    files[PLAN] = plan(events=["Checked"])


@case("area not passed")
def _(files):
    run = files[PRODUCT + "EVIDENCE.yaml"]["runs"][0]
    run["areas"]["security"] = {"status": "not run"}
    run["not_run"] = [{"area": "security", "reason": "r", "skill": "s"}]
    # An older run with a worse result is not read.
    older = deepcopy(run) | {"date": "2026-12-01"}
    older["areas"]["qa"] = older["areas"]["qa"] | {"status": "open issues"}
    files[PRODUCT + "EVIDENCE.yaml"]["runs"].append(older)


@case("deck of an older plan")
def _(files):
    files[PRODUCT + "business/INVESTOR_DECK.yaml"]["plan_updated"] = "2026-12-01"


@case("deck of another gate")
def _(files):
    files[PRODUCT + "business/INVESTOR_DECK.yaml"] |= {"pmf_gate": 5, "draft": True}


@case("notes of another gate")
def _(files):
    path = PRODUCT + "business/INVESTOR_OUTREACH.yaml"
    files[path] |= {"pmf_gate": 5, "draft": True}


# What is no disagreement, and what could not be compared.
@case("plan in no feature")
def _(files):
    files[PRODUCT + "plan/20261210-090000-tidy.yaml"] = plan()


@case("plan of a replaced feature")
def _(files):
    files[PRODUCT + "plan/old.yaml"] = plan()
    old = {"id": "F00", "name": "n", "date": DAY, "replaced_by": ["F01"], "reason": "r"}
    old["plans"] = [PRODUCT + "plan/old.yaml"]
    files[PRODUCT + "PRD.yaml"]["replaced"] = [old]


@case("same name in another folder")
def _(files):
    moved = "other/" + Path(PLAN).name
    features(files, feature("F01"), feature("F02", plans=[moved]))


@case("plan outside the plan folders")
def _(files):
    files["other/x.yaml"] = plan("building")
    features(files, feature("F01"), feature("F02", plans=["other/x.yaml"]))


@case("no PRD")
def _(files):
    del files[PRODUCT + "PRD.yaml"]


@case("six plans without a check")
def _(files):
    paths = [PLAN]
    for n in range(1, 7):
        paths.append(f"{PRODUCT}plan/2026120{n}-100000-p{n}.yaml")
        files[paths[-1]] = plan(events=["Evidence"])
    features(files, feature("F01", plans=paths))


@case("six plans without a time")
def _(files):
    for n in range(1, 7):
        files[f"{PRODUCT}plan/p{n}.yaml"] = plan(events=["Evidence"])


# Check 1 and 2.
@case("Markdown in another encoding")
def _(files):
    del files[PLAN]
    files[PRODUCT + "plans/old.md"] = "---\nstatus: built\n---\né".encode("latin-1")
    files[REPORTS + "comparison.md"] = "é".encode("latin-1")


@case("a file with errors")
def _(files):
    rows = files[PRODUCT + "STRATEGY.yaml"]["parts"]["rows"]
    rows += [["only one"]]


@case("five errors in one file")
def _(files):
    for key in ("vision", "goals", "gaps", "changing", "scope"):
        del files[PRODUCT + "VISION.yaml"][key]


@case("another format in its place")
def _(files):
    files[PRODUCT + "PRD.yaml"] = plan()


@case("a stale Markdown")
def _(files):
    files[PRODUCT + "VISION.md"] = "edited by hand"


@case("an unknown version")
def _(files):
    files[PRODUCT + "PRD.yaml"] = {"schema": "prd/v1"}


@case("a vision in docs as Markdown")
def _(files):
    del files[PRODUCT + "VISION.yaml"]
    files["docs/VISION.md"] = "# Vision"


@case("a vision in docs as YAML")
def _(files):
    files["docs/VISION.yaml"] = files.pop(PRODUCT + "VISION.yaml")


@case("a Markdown plan beside a YAML one")
def _(files):
    files[PRODUCT + "plans/old.md"] = "---\nstatus: built\n---\n"
    files[PRODUCT + "plan/README.md"] = "no plan"


@case("Markdown plans only")
def _(files):
    del files[PLAN]
    files[PRODUCT + "plan/20261201-090000-import.md"] = "---\nstatus: built\n---\n"


@case("a Markdown competitor report")
def _(files):
    del files[REPORTS + "rival.yaml"]
    files[REPORTS + "old.md"] = "---\nschema: competitor-report/v1\n---\n"


@case("a comparison alone")
def _(files):
    del files[REPORTS + "rival.yaml"]
    files[REPORTS + "comparison.md"] = "---\ntitle: x\n---\n# Comparison"


# Skips.
@case("skip a missing document", "--skip", "investor deck, outreach notes")
def _(files):
    del files[PRODUCT + "business/INVESTOR_DECK.yaml"]
    del files[PRODUCT + "business/INVESTOR_OUTREACH.yaml"]


@case("skip a broken document", "--skip", "strategy")
def _(files):
    del files[PRODUCT + "STRATEGY.yaml"]["concept"]


@case("skip the PRD", "--skip", "PRD")
def _(files):
    features(files, feature("F01"), feature("F02", plans=()))


@case("skip with one unknown name", "--skip", "Investor-Deck, outreach note,")
def _(files):
    files[PRODUCT + "business/INVESTOR_DECK.yaml"]["plan_updated"] = "2026-12-01"


@case("no skip again")
def _(files):
    del files[PRODUCT + "business/INVESTOR_DECK.yaml"]


def run(root, name):
    files, args = CASES[name]
    for path, content in files.items():
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        # A JSON value is a YAML value. Only a date must lose its quotes to load as one.
        if isinstance(content, dict):
            text = "\n".join(f"{k}: {json.dumps(v)}" for k, v in content.items())
            content = re.sub(r'"(\d{4}-\d\d-\d\d)"', r"\1", text)
        target.write_bytes(content if isinstance(content, bytes) else content.encode())
    before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
    r = subprocess.run(
        [UV, "run", "--quiet", "--script", str(SCRIPT), *args],
        cwd=root,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    after = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
    return r, before == after


@unittest.skipUnless(UV, "uv not on PATH")
class LifecycleCheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)

        def one(numbered):
            n, name = numbered
            root = Path(tmp.name) / str(n)
            root.mkdir()
            return name, run(root, name)

        with ThreadPoolExecutor(4) as pool:
            cls.runs = dict(pool.map(one, enumerate(CASES)))

    def report(self, name):
        r, unchanged = self.runs[name]
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(unchanged, "the run changed a file")
        return r.stdout

    def part(self, name, heading):
        """The lines of one section of a report that say something."""
        text = self.report(name)
        self.assertIn(heading, text)
        body = text.split(heading, 1)[1].split("\n### ", 1)[0]
        return [ln for ln in body.splitlines() if ln.strip()]

    def row(self, name, label):
        rows = self.part(name, "### 1. Is each document there?")
        (row,) = [r for r in rows if f"| {label} |" in r]
        return row

    def disagreement(self, name):
        """The one disagreement of a case that breaks one rule."""
        (line,) = self.part(name, "### 3. Do they agree?")
        self.assertTrue(line.startswith("- "), line)
        self.assertIn("1 disagreement.", self.report(name))
        return line

    def unchecked(self, name):
        return " ".join(self.part(name, "### Not checked"))

    def test_a_complete_project_gives_no_finding(self):
        text = self.report("complete")
        self.assertIn("All 11 documents are there, pass their checks and agree.", text)
        self.assertEqual(text.count("Nothing found."), 2)
        self.assertEqual(len(self.part("complete", "### Not checked")), 1)
        self.assertIn("Posts, listings and SEO pages", self.unchecked("complete"))
        self.assertIn("there, 1 built", self.row("complete", "Build plans"))
        self.assertIn("there, 1 report", self.row("complete", "Competitor reports"))
        self.assertIn("there, run of 2026-12-20", self.row("complete", "Evidence"))
        self.assertIn("there, validated", self.row("complete", "Business plan"))

    def test_an_empty_or_absent_folder_misses_all_eleven(self):
        for name in ("empty folder", "no default folder"):
            with self.subTest(name):
                self.assertIn(
                    "0 of 11 documents are there. 11 missing", self.report(name)
                )
                self.assertEqual(self.report(name).count("**missing**"), 11)
                self.assertIn(COMMAND, self.row(name, "Outreach notes"))

    def test_a_named_folder_that_does_not_exist_checks_nothing(self):
        r, _ = self.runs["no named folder"]
        self.assertEqual(r.returncode, 2)
        self.assertNotIn("###", r.stdout)
        self.assertIn("nowhere", r.stdout + r.stderr)
        self.assertEqual(len((r.stdout + r.stderr).strip().splitlines()), 1)

    def test_rule_1_a_built_feature_has_built_plans(self):
        self.assertIn("F02", self.disagreement("built, no plan"))
        self.assertIn("lists no plan", self.disagreement("built, no plan"))
        self.assertIn(
            "`gone.yaml` does not exist", self.disagreement("built, plan gone")
        )
        line = self.disagreement("built, plan building")
        self.assertIn("F02 Name F02 is built in the PRD", line)
        self.assertIn("`b.yaml` is `building`", line)

    def test_rule_2_a_planned_feature_has_a_plan_still_to_build(self):
        line = self.disagreement("planned, plan gone")
        self.assertIn("F02 Name F02 is planned in the PRD", line)
        self.assertIn("`gone.yaml` does not exist", line)
        self.assertIn("F02", self.disagreement("planned, plans built"))

    def test_rule_3_the_prd_and_the_functional_architecture_name_the_same_features(
        self,
    ):
        self.assertIn("F02", self.disagreement("not in the functional architecture"))
        self.assertIn("F09", self.disagreement("no live feature"))

    def test_rule_4_a_built_plan_and_the_newest_evidence_have_proof(self):
        line = self.disagreement("no build check")
        self.assertIn("1 built plan has no build check", line)
        self.assertIn("20261201-090000-import.yaml", line)
        self.assertIn(
            "1 built plan has no evidence", self.disagreement("no evidence entry")
        )
        self.assertIn("security is `not run`", self.disagreement("area not passed"))

    def test_rule_5_the_investor_files_come_from_the_business_plan_as_it_is(self):
        self.assertIn("2026-12-01", self.disagreement("deck of an older plan"))
        self.assertIn("Investor deck", self.disagreement("deck of another gate"))
        self.assertIn("Outreach notes", self.disagreement("notes of another gate"))

    def test_a_plan_in_no_feature_is_one_line_and_no_disagreement(self):
        text = self.report("plan in no feature")
        self.assertIn("1 build plan is named by no PRD feature, which is allowed", text)
        self.assertIn("`20261210-090000-tidy.yaml`", text)
        self.assertIn("pass their checks and agree", text)
        self.assertNotIn("no PRD feature", self.report("plan of a replaced feature"))

    def test_a_plan_is_matched_by_path_and_not_by_name(self):
        line = self.disagreement("same name in another folder")
        self.assertIn("does not exist", line)

    def test_a_plan_outside_the_plan_folders_is_not_called_missing(self):
        name = "plan outside the plan folders"
        self.assertEqual(self.part(name, "### 3. Do they agree?"), ["Nothing found."])
        self.assertIn("x.yaml", self.unchecked(name))

    def test_a_missing_prd_is_one_gap_and_its_rules_are_not_run(self):
        self.assertIn("10 of 11 documents are there. 1 missing", self.report("no PRD"))
        self.assertEqual(
            self.part("no PRD", "### 3. Do they agree?"), ["Nothing found."]
        )
        self.assertIn("the PRD is missing", self.unchecked("no PRD"))
        self.assertNotIn("no PRD feature", self.report("no PRD"))

    def test_more_than_five_files_are_cut_to_the_five_newest(self):
        line = self.disagreement("six plans without a check")
        self.assertIn("6 built plans have no build check", line)
        self.assertEqual(re.findall(r"-p(\d)\.yaml", line), list("65432"))
        self.assertIn("the five newest", line)

    def test_files_without_a_time_are_not_called_the_newest(self):
        line = self.disagreement("six plans without a time")
        self.assertIn("6 built plans have no build check, five of them: ", line)
        self.assertEqual(len(re.findall(r"p\d\.yaml", line)), 5)

    def test_markdown_in_another_encoding_does_not_stop_the_check(self):
        name = "Markdown in another encoding"
        self.assertIn(
            "Markdown only, `.agents_workspace/product/plans`",
            self.row(name, "Build plans"),
        )
        self.assertIn("there, 1 report", self.row(name, "Competitor reports"))

    def test_a_file_with_errors_is_reported_with_its_first_three(self):
        name = "a file with errors"
        (line,) = self.part(name, "### 2. Does each pass its format check?")
        self.assertIn("`STRATEGY.yaml`", line)
        self.assertIn("row 1 has 1 cells", line)
        self.assertIn("there, fails its check", self.row(name, "Strategy"))
        self.assertIn("1 file fails its format check", self.report(name))
        name = "five errors in one file"
        lines = self.part(name, "### 2. Does each pass its format check?")
        self.assertEqual(len(lines), 4)
        self.assertIn("2 more", lines[3])

    def test_another_format_under_a_documents_name_is_an_error(self):
        name = "another format in its place"
        (line,) = self.part(name, "### 2. Does each pass its format check?")
        self.assertIn("plan/v2", line)
        self.assertIn("the PRD is invalid", self.unchecked(name))

    def test_a_stale_markdown_is_one_line_and_still_compared(self):
        name = "a stale Markdown"
        (line,) = self.part(name, "### 2. Does each pass its format check?")
        self.assertIn("`VISION.md`", line)
        self.assertIn("stale", line)
        self.assertIn("adopted", self.row(name, "Vision"))

    def test_an_unknown_version_is_not_checked_and_no_error(self):
        name = "an unknown version"
        errors = self.part(name, "### 2. Does each pass its format check?")
        self.assertEqual(errors, ["Nothing found."])
        self.assertIn("prd/v1", self.unchecked(name))
        self.assertNotIn("pass their checks and agree", self.report(name))

    def test_a_markdown_only_vision_counts_as_there(self):
        name = "a vision in docs as Markdown"
        self.assertIn(
            "11 of 11 documents are there, 1 of them as Markdown only. 0 missing",
            self.report(name),
        )
        self.assertIn("Markdown only, `docs/VISION.md`", self.row(name, "Vision"))
        self.assertIn("Vision: Markdown only", self.unchecked(name))

    def test_a_vision_kept_in_docs_is_checked_there(self):
        name = "a vision in docs as YAML"
        self.assertIn("there, adopted", self.row(name, "Vision"))
        self.assertIn("All 11 documents are there", self.report(name))

    def test_markdown_plans_are_there_and_unchecked(self):
        name = "a Markdown plan beside a YAML one"
        self.assertIn("there, 1 built", self.row(name, "Build plans"))
        self.assertIn("`old.md`", self.unchecked(name))
        self.assertNotIn("README", self.report(name))
        name = "Markdown plans only"
        self.assertIn("Markdown only", self.row(name, "Build plans"))
        self.assertEqual(self.part(name, "### 3. Do they agree?"), ["Nothing found."])
        self.assertIn("the build plans are Markdown only", self.unchecked(name))

    def test_competitor_reports_as_markdown(self):
        name = "a Markdown competitor report"
        self.assertIn("Markdown only", self.row(name, "Competitor reports"))
        self.assertIn("`old.md`", self.unchecked(name))
        name = "a comparison alone"
        self.assertIn("**missing**", self.row(name, "Competitor reports"))

    def test_a_skipped_document_is_named_and_not_missing(self):
        name = "skip a missing document"
        text = self.report(name)
        self.assertIn(
            "All 9 documents checked are there, pass their checks and agree.", text
        )
        self.assertIn("Skipped in this run: investor deck, outreach notes.", text)
        self.assertIn("| skipped |", self.row(name, "Investor deck"))
        self.assertIn(
            "Investor deck and outreach notes against the business plan: the investor deck and"
            " the outreach notes are skipped.",
            self.unchecked(name),
        )

    def test_a_skipped_document_with_an_error_gives_none(self):
        name = "skip a broken document"
        errors = self.part(name, "### 2. Does each pass its format check?")
        self.assertEqual(errors, ["Nothing found."])

    def test_a_skipped_prd_puts_its_rules_under_not_checked(self):
        name = "skip the PRD"
        self.assertEqual(self.part(name, "### 3. Do they agree?"), ["Nothing found."])
        gaps = self.unchecked(name)
        self.assertIn("PRD against the build plans: the PRD is skipped.", gaps)
        self.assertIn("PRD against the functional architecture", gaps)

    def test_an_unknown_name_is_reported_and_the_known_one_still_skipped(self):
        text = self.report("skip with one unknown name")
        self.assertIn("Skipped in this run: investor deck.", text)
        self.assertIn("nothing skipped for it: `outreach note`.", text)
        self.assertIn("Known names: competitor reports, business plan,", text)
        self.assertIn("All 10 documents checked are there", text)

    def test_a_run_without_a_skip_expects_all_eleven_again(self):
        self.assertIn("10 of 11 documents are there", self.report("no skip again"))


class DocumentListTests(unittest.TestCase):
    """The list of documents in the script, on the stdlib alone."""

    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("lifecycle_check", SCRIPT)
        mod = importlib.util.module_from_spec(spec)
        sys.path.insert(0, str(SCRIPT.parent))
        try:
            spec.loader.exec_module(mod)
        finally:
            sys.path.remove(str(SCRIPT.parent))
        cls.docs = mod.DOCS

    def test_the_handoff_files_are_those_of_the_strategy(self):
        text = (REPO / "docs/STRATEGY.md").read_text(encoding="utf-8")
        section = text.split("\n## The spine: handoff files\n", 1)[1]
        table = section.split("\n| Stage", 1)[1].split("\n\n", 1)[0]
        writes = [ln.split("|")[3] for ln in table.splitlines()[2:]]
        named = {n for cell in writes for n in re.findall(r"`([^`]+\.yaml)`", cell)}
        self.assertEqual({d.path for d in self.docs if d.handoff}, named)
        self.assertEqual(len(self.docs), 11)

    def test_each_command_is_a_skill_the_user_can_type(self):
        for d in self.docs:
            with self.subTest(d.name):
                plugin, skill = d.command.split(":")
                path = (
                    REPO / "plugins/standalone" / plugin / "skills" / skill / "SKILL.md"
                )
                head = path.read_text(encoding="utf-8").split("\n---\n", 1)[0]
                self.assertIn("\nuser-invocable: true\n", head)


if __name__ == "__main__":
    unittest.main()
