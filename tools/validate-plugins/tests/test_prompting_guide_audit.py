"""audit-plugin-against-prompting-guides: detect.py and audit.py on a temporary repo, with the guide
page, the billed `claude` calls and every subprocess faked, so no test costs anything.

The scripts need pydantic and PyYAML. Under a plain Python this file reruns itself through uv,
skipped without it."""

from __future__ import annotations

import contextlib
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SKILL = (
    Path(__file__).resolve().parents[3]
    / ".claude/skills/audit-plugin-against-prompting-guides"
)
UV = shutil.which("uv")

try:
    import pydantic  # noqa: F401
    import yaml
except ImportError:
    yaml = None


if yaml is None:

    @unittest.skipUnless(UV, "uv not installed")
    class ThroughUv(unittest.TestCase):
        def test_suite_passes_under_uv(self):
            r = subprocess.run(
                [UV, "run", "--quiet", "--no-project", "--with", "pydantic>=2,<3",
                 "--with", "pyyaml>=6,<7", "python", __file__],
                capture_output=True, text=True, encoding="utf-8", timeout=600,
            )  # fmt: skip
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertRegex(r.stderr, r"Ran [1-9]\d* tests?")

else:
    sys.path.insert(0, str(SKILL / "scripts"))
    import audit
    import detect

    KNOWN = ["opus-5", "opus-5-5", "sonnet-5", "sonnet-5-5"]
    CURRENT = """\
schema: prompting-guide-audit/v1
shared-files-checked-against: [opus-5, opus-5-5, sonnet-5, sonnet-5-5]
shared-files-last-audited: 2026-12-01
shared-files-model: sonnet-5-5
shared-files-effort: medium
claude-code-version: 2.1.355
pinned-files:
  - file: agents/pinned.md
    runs-on: sonnet-5-5
    edits-accepted-for: sonnet-5-5
    edits-proposed-for: sonnet-5-5
    edits-proposed-by-model: opus-5-5
    edits-proposed-by-effort: high
"""
    CONFIG = """\
shared-files: { model: sonnet, effort: medium }
pinned-files: { model: opus, effort: high }
parallel-plugins: 1
"""

    class AuditTests(unittest.TestCase):
        def setUp(self):
            tmp = tempfile.TemporaryDirectory()
            self.addCleanup(tmp.cleanup)
            self.repo = Path(tmp.name).resolve()
            self.known = self.repo / "known-model-guides.yaml"
            self.in_use = self.repo / "models-in-use.yaml"
            self.config = self.repo / "config.yaml"
            self.known.write_text(yaml.safe_dump(KNOWN), encoding="utf-8")
            self.in_use.write_text("[opus, sonnet]\n", encoding="utf-8")
            self.config.write_text(CONFIG, encoding="utf-8")
            self.demo = self.plugin("ceh-demo")
            self.published = list(KNOWN)
            self.calls: list[dict] = []
            for target, name, value in (
                (detect, "REPO", self.repo),
                (audit, "REPO", self.repo),
                (detect, "KNOWN", self.known),
                (detect, "IN_USE", self.in_use),
                (audit, "CONFIG", self.config),
                (detect, "fetch_slugs", lambda: set(self.published)),
                (audit, "claude", self.fake_claude),
                (audit.subprocess, "run", self.fake_run),
                (audit, "RUNS", []),
            ):
                patch = mock.patch.object(target, name, value)
                patch.start()
                self.addCleanup(patch.stop)

        def plugin(self, name: str) -> Path:
            pdir = self.repo / "plugins/standalone" / name
            (pdir / ".claude-plugin").mkdir(parents=True)
            (pdir / "agents").mkdir()
            (pdir / ".claude-plugin/plugin.json").write_text("{}", encoding="utf-8")
            (pdir / "agents/shared.md").write_text(
                "---\nname: shared\n---\n", encoding="utf-8"
            )
            (pdir / "agents/pinned.md").write_text(
                "---\nname: pinned\nmodel: sonnet\n---\n", encoding="utf-8"
            )
            return pdir

        def fake_claude(self, prompt, model, effort, label, tools=(), system=""):
            self.calls.append(
                {"prompt": prompt, "model": model, "effort": effort, "label": label}
            )
            tokens = ("inputTokens", "outputTokens", "cacheReadInputTokens",
                      "cacheCreationInputTokens")  # fmt: skip
            audit.RUNS.append(
                {"label": label, "turns": 1, "cost": 0.5, **dict.fromkeys(tokens, 1000)}
            )
            used = "" if label.startswith("ceh-broken") else f"{model}-5-5"
            return f"reply to {label}", used, 0

        def fake_run(self, cmd, **_):
            return subprocess.CompletedProcess(cmd, 0, "2.1.355 (Claude Code)", "")

        def state(self, pdir: Path) -> Path:
            return pdir / ".claude-plugin/prompting-guide-audit.yaml"

        def run_main(self, module, *args) -> tuple[object, str]:
            """(exit code or sys.exit message, stdout)."""
            out = io.StringIO()
            with (
                mock.patch.object(sys, "argv", [module.__name__, *args]),
                contextlib.redirect_stdout(out),
                contextlib.redirect_stderr(io.StringIO()),
            ):
                try:
                    code = module.main()
                except SystemExit as e:
                    code = e.code
            return code, out.getvalue()

        def stale(self) -> dict[str, dict]:
            code, out = self.run_main(detect)
            self.assertEqual(code, 0)
            return {s["plugin"]: s for s in json.loads(out)["stale"]}

        # detect.py: which plugins are stale

        def test_plugin_without_a_state_file_misses_every_in_use_guide(self):
            state = self.stale()["ceh-demo"]
            self.assertEqual(state["missing"], ["opus-5-5", "sonnet-5-5"])
            self.assertEqual(
                state["guides"], ["opus-5", "opus-5-5", "sonnet-5", "sonnet-5-5"]
            )

        def test_plugin_checked_against_every_guide_is_not_stale(self):
            self.state(self.demo).write_text(CURRENT, encoding="utf-8")
            self.assertEqual(self.stale(), {})

        def test_tuning_json_is_ignored(self):
            (self.demo / ".claude-plugin/tuning.json").write_text(
                json.dumps({"checked-against": KNOWN, "pinned": {}}), encoding="utf-8"
            )
            self.assertEqual(
                self.stale()["ceh-demo"]["missing"], ["opus-5-5", "sonnet-5-5"]
            )

        def test_models_in_use_matching_no_guide_fails(self):
            self.in_use.write_text("[gemini]\n", encoding="utf-8")
            code, _ = self.run_main(detect)
            self.assertRegex(str(code), r"^FAIL: .*models-in-use\.yaml")

        # The state file

        def test_malformed_state_file_is_refused_with_its_field(self):
            pinned = CURRENT.split("pinned-files:\n")[1]
            for name, text, field in (
                ("unknown key", CURRENT + "targets: general\n", "targets"),
                ("missing key", CURRENT.replace("claude-code-version: 2.1.355\n", ""),
                 "claude-code-version"),
                ("bad guide name", CURRENT.replace("[opus-5,", "[opus,"),
                 "shared-files-checked-against.0"),
                ("no guide", re.sub(r"\[.*\]", "[]", CURRENT),
                 "shared-files-checked-against"),
                ("bad effort", CURRENT.replace("medium", "hihg"), "shared-files-effort"),
                ("file listed twice", CURRENT + pinned, "agents/pinned.md"),
                ("half a proposal",
                 CURRENT.replace("by-effort: high", "by-effort: null"), "pinned-files.0"),
                ("not YAML", CURRENT + "x: [\n", "prompting-guide-audit.yaml"),
                ("empty", "", "(top level)"),
            ):  # fmt: skip
                with self.subTest(name):
                    self.state(self.demo).write_text(text, encoding="utf-8")
                    for module in (detect, audit):
                        code, _ = self.run_main(module)
                        self.assertRegex(
                            str(code),
                            r"^FAIL: plugins/standalone/ceh-demo/\.claude-plugin/"
                            r"prompting-guide-audit\.yaml: ",
                        )
                        self.assertIn(field, str(code))
                    self.assertEqual(self.calls, [], "a billed call was made")

        def test_saved_state_loads_back_equal(self):
            self.state(self.demo).write_text(CURRENT, encoding="utf-8")
            loaded = detect.load_audit(self.demo)
            detect.save_audit(self.demo, loaded)
            self.assertEqual(detect.load_audit(self.demo), loaded)
            self.assertEqual(loaded, yaml.safe_load(CURRENT))
            self.assertNotIn(b"\r", self.state(self.demo).read_bytes())

        def test_write_saves_new_guides(self):
            self.published.append("opus-5-6")
            code, out = self.run_main(detect, "--write")
            self.assertEqual((code, json.loads(out)["new-guides"]), (0, ["opus-5-6"]))
            self.assertEqual(
                yaml.safe_load(self.known.read_text(encoding="utf-8")),
                ["opus-5", "opus-5-5", "opus-5-6", "sonnet-5", "sonnet-5-5"],
            )

        def test_write_leaves_the_known_guides_alone_when_a_state_file_is_malformed(
            self,
        ):
            self.published.append("opus-5-6")
            self.state(self.demo).write_text("schema: x\n", encoding="utf-8")
            before = self.known.read_bytes()
            code, _ = self.run_main(detect, "--write")
            self.assertRegex(str(code), "^FAIL: ")
            self.assertEqual(self.known.read_bytes(), before)

        # audit.py

        def test_audit_writes_the_state_and_keeps_what_the_user_accepted(self):
            self.state(self.demo).write_text(
                CURRENT.replace(
                    "[opus-5, opus-5-5, sonnet-5, sonnet-5-5]", "[sonnet-5]"
                )
                .replace("accepted-for: sonnet-5-5", "accepted-for: sonnet-5")
                .replace("proposed-for: sonnet-5-5", "proposed-for: sonnet-5"),
                encoding="utf-8",
            )
            code, _ = self.run_main(audit)
            self.assertEqual(code, 0)
            saved = detect.load_audit(self.demo)
            self.assertEqual(saved["shared-files-checked-against"], KNOWN)
            self.assertEqual(saved["shared-files-model"], "sonnet-5-5")
            self.assertEqual(saved["claude-code-version"], "2.1.355")
            self.assertEqual(
                saved["pinned-files"],
                [
                    {
                        "file": "agents/pinned.md",
                        "runs-on": "sonnet-5-5",
                        "edits-accepted-for": "sonnet-5",
                        "edits-proposed-for": "sonnet-5-5",
                        "edits-proposed-by-model": "opus-5-5",
                        "edits-proposed-by-effort": "high",
                    }
                ],
            )

        def reports(self) -> Path:
            [day] = self.repo.glob(
                ".agents_workspace/product/audit/prompting-guide/*-*-*"
            )
            return day

        def test_labels_headings_and_report_folder(self):
            code, _ = self.run_main(audit)
            self.assertEqual(code, 0)
            self.assertEqual(
                [c["label"] for c in self.calls],
                [
                    "ceh-demo /doctor",
                    "ceh-demo shared files",
                    "ceh-demo pinned file agents/pinned.md",
                ],
            )
            self.assertIn(
                "edits were last accepted for: never", self.calls[2]["prompt"]
            )
            day = self.reports()
            self.assertTrue((day / "ceh-demo.doctor.md").is_file())
            report = (day / "ceh-demo.md").read_text(encoding="utf-8")
            for line in (
                "# Prompting-guide audit: ceh-demo",
                "## Shared files checked against opus-5, opus-5-5, sonnet-5, sonnet-5-5",
                "Model: sonnet-5-5, effort: medium. Raw output: "
                "[ceh-demo.doctor.md](ceh-demo.doctor.md).",
                "## Pinned file: `agents/pinned.md` for sonnet-5-5",
                "Model: opus-5-5, effort: high. Edits last accepted for: never.",
            ):
                self.assertIn(line, report.splitlines())
            summary = (day / "SUMMARY.md").read_text(encoding="utf-8").splitlines()
            self.assertEqual(summary[0], f"# Prompting-guide audit {day.name}")
            self.assertIn(
                "| Plugin | Report | Shared files checked against "
                "| Pinned files with proposed edits | Strict validate |",
                summary,
            )

        def test_a_pinned_file_with_no_guide_gets_no_edits(self):
            (self.demo / "agents/pinned.md").write_text(
                "---\nname: pinned\nmodel: haiku\n---\n", encoding="utf-8"
            )
            code, _ = self.run_main(audit)
            self.assertEqual((code, len(self.calls)), (0, 2))
            report = (self.reports() / "ceh-demo.md").read_text(encoding="utf-8")
            self.assertIn("## Pinned file: `agents/pinned.md`", report.splitlines())
            self.assertIn(
                "No prompting guide exists for `haiku`, so no edits were proposed.",
                report.splitlines(),
            )

        def test_a_second_summary_of_the_day_keeps_the_first_ones_rows(self):
            self.plugin("ceh-other")
            for name in ("ceh-demo", "ceh-other"):
                audit.RUNS.clear()  # each real run is its own process
                code, _ = self.run_main(
                    audit, "--plugins", f"plugins/standalone/{name}"
                )
                self.assertEqual(code, 0)
            rows = (self.reports() / "SUMMARY.md").read_text(encoding="utf-8")
            for name in ("ceh-demo", "ceh-other"):
                self.assertEqual(rows.count(f"[{name}.md]({name}.md)"), 1)
                self.assertEqual(rows.count(f"| {name} shared files |"), 1)
            self.assertIn(
                "| **all** | 6 | 6,000 | 6,000 | 6,000 | 6,000 | 3.00 |", rows
            )

        def test_model_pairs(self):
            shared, pinned = ("sonnet", "medium"), ("opus", "high")
            for name, in_use, args, want in (
                ("point release", "[opus-5-5]", [], [shared, shared, pinned]),
                ("new generation", "[opus-6]", [], [pinned, pinned, pinned]),
                ("new generation, shared model given", "[opus-6]",
                 ["--shared-files-model", "haiku"],
                 [("haiku", "medium"), ("haiku", "medium"), pinned]),
                ("new generation, shared effort given", "[opus-6]",
                 ["--shared-files-effort", "low"],
                 [("sonnet", "low"), ("sonnet", "low"), pinned]),
                ("pinned pair given", "[opus-5-5]",
                 ["--pinned-files-model", "fable", "--pinned-files-effort", "max"],
                 [shared, shared, ("fable", "max")]),
            ):  # fmt: skip
                with self.subTest(name):
                    self.calls.clear()
                    self.state(self.demo).unlink(missing_ok=True)
                    self.known.write_text(
                        yaml.safe_dump([*KNOWN, "opus-6"]), encoding="utf-8"
                    )
                    self.in_use.write_text(in_use, encoding="utf-8")
                    code, _ = self.run_main(audit, *args)
                    self.assertEqual(code, 0)
                    self.assertEqual(
                        [(c["model"], c["effort"]) for c in self.calls], want
                    )

        def test_effort_outside_the_list_stops_before_a_billed_call(self):
            for name, config, args in (
                ("shared flag", CONFIG, ["--shared-files-effort", "hihg"]),
                ("pinned flag", CONFIG, ["--pinned-files-effort", "hihg"]),
                ("shared config", CONFIG.replace("medium", "hihg"), []),
                ("pinned config", CONFIG.replace("high", "hihg"), []),
            ):
                with self.subTest(name):
                    self.config.write_text(config, encoding="utf-8")
                    code, _ = self.run_main(audit, *args)
                    self.assertNotIn(code, (0, 1, None))
                    self.assertEqual(self.calls, [])

        def test_a_failed_save_is_that_plugins_error_row_only(self):
            broken = self.plugin("ceh-broken")
            code, _ = self.run_main(audit)
            self.assertEqual(code, 1)
            self.assertFalse(self.state(broken).exists())
            self.assertTrue(self.state(self.demo).exists())
            [summary] = self.repo.glob(".agents_workspace/product/audit/*/*/SUMMARY.md")
            rows = summary.read_text(encoding="utf-8").splitlines()
            self.assertRegex(
                "\n".join(rows), r"\| ceh-broken \|.*ERROR: .*shared-files-model"
            )
            self.assertRegex("\n".join(rows), r"\| ceh-demo \|.*\| pass \|")


if __name__ == "__main__":
    unittest.main()
