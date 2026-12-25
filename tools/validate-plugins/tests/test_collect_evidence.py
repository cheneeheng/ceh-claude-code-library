"""collect.py of write-evidence-report: the newest report per area, its check, how far it is behind
HEAD, its figures and open issues. One scratch repo holds every case, read by one run through uv,
skipped without it."""

from pathlib import Path
import json
import shutil
import subprocess
import tempfile
import unittest

SCRIPT = (
    Path(__file__).resolve().parents[3]
    / "plugins/standalone/ceh-testing/skills/write-evidence-report/scripts/collect.py"
)
UV = shutil.which("uv")
# Prints collect.py's YAML as JSON, because the test runs on the stdlib only.
TO_JSON = "import sys, json, yaml; print(json.dumps(yaml.safe_load(open(sys.argv[1], encoding='utf-8'))))"


def bug(id_, status="confirmed", severity="Major", fix=None):
    b = {"id": id_, "severity": severity, "title": f"Title {id_}", "status": status}
    b |= {"steps": ["s"], "expected": "e", "actual": "a", "evidence": "x"}
    return b | ({"fix": {"commit": fix, "rerun": "passes"}} if fix else {})


def qa(commit, bugs):
    return {
        "schema": "qa-report/v2",
        "app": "Wordy",
        "commit": commit,
        "mode": "fix",
        "date": "2026-12-23 10:00",
        "launched_with": {"command": "wordy", "entry": "cli"},
        "charters": [],
        "bugs": bugs,
        "usability_notes": [],
        "not_explored": [],
    }


def attempt(n, median, kept=None):
    a = {"attempt": n, "change": "c", "median": median, "low": median, "high": median}
    a |= {"within_noise": False, "kept": kept is not None}
    return a | ({"kept_commit": kept} if kept else {})


def perf(commit, attempts):
    return {
        "schema": "perf-report/v2",
        "metric": "latency",
        "commit": commit,
        "command": "bench",
        "machine": "laptop",
        "input": "i",
        "unit": "ms",
        "spread": "range",
        "attempts": attempts,
    }


def error_messages(commit, target):
    row = {"location": "a.py:1", "current": "Error", "checks": [False, False, False]}
    row |= {"severity": "Blocker", "rewrite": "Say why", "applied": False}
    return {
        "schema": "error-messages-review/v1",
        "target": target,
        "date": "DATE",
        "commit": commit,
        "verdict": "Not yet",
        "verdict_detail": "one blocker",
        "rounds": [{"date": "DATE", "commit": commit}],
        "harvested": 3,
        "already_complete": 1,
        "rows": [row | {"reason": "not asked"}],
        "systemic": [],
    }


def security(commit):
    finding = {"confidence": "confirmed", "category": "xss", "attacker": "anyone"}
    finding |= {"location": "app.py:3", "attack": "a", "fix": "f"}
    return {
        "schema": "security-audit/v2",
        "repo": "wordy",
        "commit": commit,
        "date": "DATE",
        "attack_surface": "cli",
        "findings": [finding | {"severity": s} for s in ("high", "low", "low")],
        "possible": [],
        "not_checked": [],
    }


def suite_review(target, *rounds, version=2):
    """One round per (commit, verdict), each with an open and a fixed finding."""
    findings = []
    for n, (_, verdict) in enumerate(rounds, 1):
        label = "advisory" if verdict == "Done" else "blocking"
        f = {"round": n, "label": label, "location": f"t.py:{n}", "finding": "x"}
        findings.append(f | {"status": "open"})
        note = "abc1234" if version == 1 else ["abc1234"]
        findings.append(f | {"status": "fixed", "resolution": note})
    shared = {"date": "DATE", "mode": "fix", "verdict_detail": "d", "unverified": []}
    shared["commands"] = [{"command": "pytest", "verdict": "ok"}]
    return {
        "schema": f"test-review/v{version}",
        "target": target,
        "rounds": [shared | {"commit": c, "verdict": v} for c, v in rounds],
        "findings": findings,
        "fixed": [],
    }


def plan(status, done, total, events):
    phase = {"name": "n", "builds": "b", "check": "c"}
    phases = [phase | {"status": "done", "evidence": "e"}] * done
    phases += [phase | {"status": "todo"}] * (total - done)
    return {
        "schema": "plan/v2",
        "title": "T",
        "status": status,
        "created": "DATE",
        "goal": "g",
        "scope": {"in": ["i"], "out": []},
        "design": [{"topic": "t", "decision": "d"}],
        "phases": phases,
        "open": [],
        "record": [
            {"date": "DATE", "event": e, "details": f"details of {e}"} for e in events
        ],
    }


@unittest.skipUnless(UV, "uv not on PATH")
class CollectEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.repo = Path(tmp.name)
        cls.git("init", "--quiet")
        cls.shas = [cls.commit(n) for n in range(4)]
        c0, c1, c2, c3 = cls.shas

        # An older QA folder that would win if the newest were not taken by name.
        cls.write("qa/20261201-000000-s/QA_REPORT.yaml", qa(c3, []))
        bugs = [
            bug("B1", fix=c1),
            bug("B2", fix=c2),
            bug("B3", fix="deadbeef"),
            bug("B4"),
        ]
        bugs.append(bug("B5", status="unconfirmed", severity="Critical"))
        cls.write("qa/20261202-000000-s/QA_REPORT.yaml", qa(c0, bugs))
        cls.write("qa/20261203-000000-s/notes.txt", "no report here")

        steps = [attempt("baseline", 9.0), attempt(1, 5.0, kept=c1), attempt(2, 7.0)]
        cls.write("perf/latency.yaml", perf(c3, steps))
        cls.write(
            "perf/only-baseline.yaml", perf("abcdef1", [attempt("baseline", 9.0)])
        )
        cls.write("perf/broken.yaml", {"schema": "perf-report/v2", "metric": "m"})
        cls.write("perf/legacy.md", "# old layout")
        # The backup measure-performance leaves when it moves a v1 report to YAML, and a metric
        # that only looks like one: nothing was converted from it.
        cls.write("perf/latency.v1.md", "# the layout before")
        cls.write("perf/api.v1.md", "# old layout")

        cls.write("audit/security/20261201-000000-s-security-audit.yaml", security(c1))
        cls.write("security-audit/SECURITY_AUDIT-20270101.md", "# older name form")

        ux = "review/ux/2026120{}-000000-{}-error-messages/ERROR_MESSAGES.yaml"
        cls.write(ux.format(1, "cli"), error_messages(c0, "cli"))
        cls.write(ux.format(2, "cli"), error_messages(c3, "cli"))
        for run in ("run-001", "run-002"):
            cls.write(f"audit/ux/cli/{run}/UX_AUDIT.md", "# old")
            cls.write(f"audit/ux/cli/{run}/ERROR_MESSAGES.md", "# replaced")

        suite = "review/test/2026120{}-000000-{}.yaml"
        cls.write(suite.format(1, "tests"), suite_review("tests", (c3, "Done")))
        rounds = [(c0, "Not yet"), (c2, "Not yet")]
        cls.write(suite.format(2, "tests"), suite_review("tests", *rounds))
        # A review saved in the version before is still checked and read.
        unit = suite_review("tests-unit", (c3, "Done"), version=1)
        cls.write(suite.format(1, "tests-unit"), unit)

        cls.write("plan/a.yaml", plan("building", 1, 2, ["Planned", "Checked"]))
        cls.write("plan/b.yaml", plan("built", 1, 1, ["Planned"]))
        cls.write("plan/c.yaml", plan("built", 1, 1, ["Planned", "Evidence"]))
        cls.write("plan/d.yaml", plan("ready", 0, 1, ["Planned"]))
        # Its keys can be read, but the model rejects it: building needs a done phase.
        cls.write("plan/f.yaml", plan("building", 0, 1, ["Planned"]))
        cls.write(
            "plan/e.md", "---\nstatus: built\n---\n\n## Record\n\n- x Planned: y\n"
        )
        cls.write("plan/a.md", "---\nstatus: building\n---\n")

        cls.out = cls.collect(cls.repo)

    @classmethod
    def git(cls, *args):
        who = ["-c", "user.name=t", "-c", "user.email=t@example.com"]
        r = subprocess.run(
            ["git", *who, *args],
            cwd=cls.repo,
            capture_output=True,
            text=True,
            check=True,
        )
        return r.stdout.strip()

    @classmethod
    def commit(cls, n):
        cls.git("commit", "--quiet", "--allow-empty", "-m", f"c{n}")
        return cls.git("rev-parse", "HEAD")

    @classmethod
    def write(cls, name, content):
        path = cls.repo / ".agents_workspace/product" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        # A JSON value is a YAML value. Only the dates must lose their quotes to load as dates.
        if not isinstance(content, str):
            lines = [f"{k}: {json.dumps(v)}" for k, v in content.items()]
            content = "\n".join(lines).replace('"DATE"', "2026-12-23")
        path.write_text(content, encoding="utf-8")

    @classmethod
    def collect(cls, cwd):
        r = subprocess.run(
            [UV, "run", "--quiet", "--script", str(SCRIPT)],
            cwd=cwd,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        assert r.returncode == 0, r.stdout + r.stderr
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "out.yaml"
            path.write_text(r.stdout, encoding="utf-8")
            loaded = subprocess.run(
                [UV, "run", "--quiet", "--no-project", "--with", "pyyaml>=6,<7"]
                + ["python", "-c", TO_JSON, str(path)],
                capture_output=True,
                text=True,
                check=True,
            )
        return json.loads(loaded.stdout)

    def by_name(self, area):
        return {Path(e["file"]).name: e for e in self.out[area]}

    def test_head_and_tree(self):
        self.assertTrue(self.shas[3].startswith(self.out["commit"]))
        self.assertEqual(self.out["tree"], "dirty (1 files)")

    def test_qa_takes_the_newest_folder_and_counts_from_the_nearest_known_fix(self):
        (entry,) = self.out["qa"]
        self.assertIn("20261202-000000-s", entry["file"])
        self.assertEqual((entry["check"], entry["behind"]), ("ok", 1))
        self.assertEqual(entry["figures"]["fixed"], 3)
        self.assertEqual(len(entry["open_issues"]), 1)
        self.assertIn("B4", entry["open_issues"][0])

    def test_performance_reads_the_last_kept_attempt_or_the_baseline(self):
        got = self.by_name("performance")
        self.assertEqual(got["latency.yaml"]["figures"]["median"], 5.0)
        self.assertEqual(got["latency.yaml"]["behind"], 0)
        self.assertEqual(got["only-baseline.yaml"]["figures"]["median"], 9.0)
        self.assertIsNone(got["only-baseline.yaml"]["behind"])

    def test_a_report_with_errors_gives_the_errors_and_no_figures(self):
        entry = self.by_name("performance")["broken.yaml"]
        self.assertEqual(entry["check"], "errors")
        self.assertTrue(any("attempts" in e for e in entry["errors"]))
        self.assertNotIn("figures", entry)

    def test_a_markdown_only_report_is_named_for_reading(self):
        self.assertEqual(self.by_name("performance")["legacy.md"]["check"], "no model")

    def test_a_converted_performance_report_is_listed_once_without_its_backup(self):
        files = [Path(e["file"]).name for e in self.out["performance"]]
        self.assertEqual([f for f in files if "latency" in f], ["latency.yaml"])

    def test_a_versioned_metric_name_with_no_converted_report_stays_listed(self):
        self.assertEqual(self.by_name("performance")["api.v1.md"]["check"], "no model")

    def test_security_prefers_the_new_name_form(self):
        (entry,) = self.out["security"]
        self.assertEqual(entry["figures"], {"high": 1, "low": 2})
        self.assertEqual(entry["behind"], 2)
        self.assertEqual(len(entry["open_issues"]), 1)
        self.assertIn("app.py:3", entry["open_issues"][0])

    def test_usability_takes_the_newest_per_target_and_kind(self):
        files = [e["file"] for e in self.out["usability"]]
        self.assertEqual(len(files), 2)
        self.assertIn("20261202-000000-cli-error-messages", files[0])
        self.assertIn("audit/ux/cli/run-002/UX_AUDIT.md", files[1])
        self.assertEqual(len(self.out["usability"][0]["open_issues"]), 1)

    def test_plans_in_flight_or_without_evidence(self):
        got = self.by_name("plan")
        self.assertEqual(sorted(got), ["a.yaml", "b.yaml", "e.md", "f.yaml"])
        self.assertEqual(got["a.yaml"]["check"], "ok")
        self.assertEqual(got["e.md"]["check"], "no model")
        self.assertEqual(got["a.yaml"]["done"], "1/2")
        self.assertEqual(got["a.yaml"]["checked"], "details of Checked")
        self.assertIsNone(got["b.yaml"]["checked"])

    def test_a_plan_the_model_rejects_gives_the_errors(self):
        entry = self.by_name("plan")["f.yaml"]
        self.assertEqual(entry["check"], "errors")
        self.assertIn("at least one phase done", " ".join(entry["errors"]))

    def test_suite_review_takes_the_newest_per_target_and_its_open_blocking_findings(
        self,
    ):
        got = self.by_name("suite_review")
        old, new = "20261201-000000-tests-unit.yaml", "20261202-000000-tests.yaml"
        self.assertEqual(sorted(got), [old, new])
        self.assertEqual((got[new]["check"], got[new]["behind"]), ("ok", 1))
        self.assertEqual(got[new]["figures"]["verdict"], "Not yet")
        self.assertEqual(got[new]["figures"]["open"], {"blocking": 2})
        self.assertEqual(len(got[new]["open_issues"]), 2)
        self.assertIn("t.py:1", got[new]["open_issues"][0])
        self.assertEqual(got[old]["check"], "ok")
        self.assertEqual(got[old]["figures"]["open"], {"advisory": 1})
        self.assertEqual(got[old]["open_issues"], [])

    def test_a_repo_with_no_report_gives_empty_areas(self):
        with tempfile.TemporaryDirectory() as tmp:
            shutil.copytree(self.repo / ".git", Path(tmp) / ".git")
            out = self.collect(Path(tmp))
        self.assertEqual(
            {k: v for k, v in out.items() if k not in ("commit", "tree")},
            {k: [] for k in self.out if k not in ("commit", "tree")},
        )
        self.assertEqual(out["tree"], "clean")


if __name__ == "__main__":
    unittest.main()
