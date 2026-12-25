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
from importlib.util import find_spec
from pathlib import Path
from unittest import mock

SKILL = (
    Path(__file__).resolve().parents[3]
    / ".claude/skills/audit-plugin-against-prompting-guides"
)
UV = shutil.which("uv")
# The report whose list was lost. Workspace files are not committed, so CI has no copy of it.
REAL_REPORT = (
    SKILL.parents[2]
    / ".agents_workspace/product/audit/prompting-guide/2026-12-23/ceh-every-session.md"
)

if not (find_spec("pydantic") and find_spec("yaml")):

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
    import yaml

    sys.path.insert(0, str(SKILL / "scripts"))
    import audit
    import detect

    REAL_CLAUDE = audit.claude  # every test runs with audit.claude faked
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

    def yaml_block(lists: dict) -> str:
        text = yaml.safe_dump({k: list(v) for k, v in lists.items()}, sort_keys=False)
        return f"```yaml\n{text}```"

    def shared_reply(kept=(), items=(), copies=()) -> str:
        """The reply of a shared-files run, as edit-shared-files.md asks for it."""
        return yaml_block({"kept-changes": kept, "items-left-to-the-owner": items,
                           "copies-to-update": copies})  # fmt: skip

    def pinned_reply(edits=(), copies=()) -> str:
        """The reply of a pinned-file run, as edit-pinned-files.md asks for it."""
        return yaml_block({"proposed-edits": edits, "copies-to-update": copies})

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
            self.on_call = None  # called with each run's label, may raise
            self.denied = 0  # denied tool calls each run reports
            self.reply = shared_reply()
            self.pinned_reply = pinned_reply()
            self.failing = None  # a word of the command line that makes it exit 1
            self.commands: list[list[str]] = []  # every subprocess audit.py starts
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
                {"prompt": prompt, "model": model, "effort": effort, "label": label,
                 "tools": list(tools)}
            )  # fmt: skip
            if self.on_call:
                self.on_call(label)
            tokens = ("inputTokens", "outputTokens", "cacheReadInputTokens",
                      "cacheCreationInputTokens")  # fmt: skip
            audit.RUNS.append(
                {"label": label, "turns": 1, "cost": 0.5, **dict.fromkeys(tokens, 1000)}
            )
            used = "" if label.startswith("ceh-broken") else f"{model}-5-5"
            reply = self.pinned_reply if "pinned file" in label else self.reply
            text = f"reply to {label}\n\n{reply}"
            return text, used, self.denied

        def real_claude(self, model="opus", **out) -> tuple[str, str, int]:
            """audit.claude() itself, on a canned reply of the CLI."""
            reply = subprocess.CompletedProcess([], 0, json.dumps(out), "")
            with mock.patch.object(audit.subprocess, "run", return_value=reply):
                return REAL_CLAUDE("prompt", model, "medium", "ceh-demo shared files")

        def repo_skill(self, model: str = "") -> Path:
            """Adds a repo-local skill. Returns where the state of the local skills goes."""
            skill = self.repo / ".claude/skills/demo/SKILL.md"
            skill.parent.mkdir(parents=True)
            pin = f"model: {model}\n" if model else ""
            skill.write_text(f"---\nname: demo\n{pin}---\n", encoding="utf-8")
            return self.repo / ".claude/prompting-guide-audit.yaml"

        def fake_run(self, cmd, **_):
            self.commands.append([str(c) for c in cmd])
            failed = self.failing is not None and self.failing in cmd
            return subprocess.CompletedProcess(
                cmd, int(failed), "2.1.355 (Claude Code)", ""
            )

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

        def test_models_in_use_matching_no_guide_fails(self):
            self.in_use.write_text("[gemini]\n", encoding="utf-8")
            code, _ = self.run_main(detect)
            self.assertRegex(str(code), r"^FAIL: .*models-in-use\.yaml")

        def test_unusable_asset_file_stops_both_scripts_before_a_billed_call(self):
            for path, text in (
                (self.in_use, ""),
                (self.in_use, "# opus\n"),
                (self.in_use, "opus\n"),
                (self.in_use, "[5]\n"),
                (self.in_use, "x: [\n"),
                (self.known, "opus-5\n"),
                (self.known, "[opus, opus-5-5, sonnet-5-5]\n"),
                (self.known, "[opus-5.6]\n"),
                (self.known, "x: [\n"),
                (self.known, "\xff"),
            ):
                with self.subTest(file=path.name, text=text):
                    before = path.read_bytes()
                    path.write_text(text, encoding="latin-1")
                    for module, args in ((detect, ["--write"]), (audit, [])):
                        code, _ = self.run_main(module, *args)
                        self.assertRegex(str(code), f"^FAIL: {re.escape(path.name)}: ")
                    self.assertEqual(path.read_text(encoding="latin-1"), text)
                    self.assertEqual(self.calls, [])
                    path.write_bytes(before)

        def test_unusable_config_stops_before_a_billed_call(self):
            for text, field in (
                ("", "shared-files.model"),
                ("[sonnet]\n", "shared-files.model"),
                ("shared-files: { model: sonnet, effort: medium }\n", "pinned-files.model"),
                (CONFIG.replace("model: opus", "model:"), "pinned-files.model"),
                (CONFIG.replace("model: opus", "model: 5"), "pinned-files.model"),
                (CONFIG.replace("model: opus", 'model: " "'), "pinned-files.model"),
                (CONFIG.replace("plugins: 1", "plugins: many"), "parallel-plugins"),
                ("x: [\n", "config.yaml"),
            ):  # fmt: skip
                with self.subTest(text):
                    self.config.write_text(text, encoding="utf-8")
                    code, _ = self.run_main(audit)
                    self.assertRegex(str(code), r"^FAIL: config\.yaml: ")
                    self.assertIn(field, str(code))
                    self.assertEqual(self.calls, [])

        def test_write_fills_an_empty_known_guides_file(self):
            self.known.write_text("# none yet\n", encoding="utf-8")
            code, _ = self.run_main(audit)
            self.assertRegex(str(code), "run detect.py --write first")
            code, _ = self.run_main(detect, "--write")
            self.assertEqual(code, 0)
            self.assertEqual(
                yaml.safe_load(self.known.read_text(encoding="utf-8")), KNOWN
            )

        def test_without_models_in_use_every_known_guide_counts(self):
            self.in_use.unlink()
            self.assertEqual(self.stale()["ceh-demo"]["missing"], KNOWN)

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
                ("no such date", CURRENT.replace("2026-12-01", "2026-13-45"),
                 "shared-files-last-audited"),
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

        def test_a_failed_pinned_run_keeps_the_shared_files_result(self):
            def fail_pinned(label):
                if "pinned file" in label:
                    raise RuntimeError("rate limit")

            self.on_call = fail_pinned
            code, _ = self.run_main(audit)
            self.assertEqual((code, len(self.calls)), (1, 3))
            day = self.reports()
            self.assertIn(
                "reply to ceh-demo shared files",
                (day / "ceh-demo.md").read_text(encoding="utf-8"),
            )
            self.assertRegex(
                (day / "SUMMARY.md").read_text(encoding="utf-8"),
                r"\| ceh-demo \| \[ceh-demo\.md\].*ERROR: rate limit",
            )
            # The next run bills only the pinned file.
            self.on_call = None
            self.calls.clear()
            code, _ = self.run_main(audit)
            self.assertEqual(code, 0)
            self.assertEqual(
                [c["label"] for c in self.calls],
                ["ceh-demo pinned file agents/pinned.md"],
            )

        def test_a_state_file_broken_during_the_run_still_gets_a_summary(self):
            other = self.plugin("ceh-other")
            self.on_call = lambda _: self.state(other).write_text("x", encoding="utf-8")
            code, _ = self.run_main(audit)
            self.assertEqual(code, 1)
            summary = (self.reports() / "SUMMARY.md").read_text(encoding="utf-8")
            self.assertRegex(summary, r"\| ceh-demo \|.*\| pass \|")
            self.assertRegex(summary, r"\| ceh-other \|.*ERROR: FAIL: ")

        def test_a_same_day_rerun_keeps_the_first_reports_and_costs(self):
            for model in ("sonnet", "opus"):
                audit.RUNS.clear()  # each real run is its own process
                code, _ = self.run_main(
                    audit, "--plugins", "plugins/standalone/ceh-demo",
                    "--shared-files-model", model,
                )  # fmt: skip
                self.assertEqual(code, 0)
            day = self.reports()
            for name, model in (("ceh-demo", "sonnet"), ("ceh-demo-2", "opus")):
                self.assertTrue((day / f"{name}.doctor.md").is_file())
                self.assertIn(
                    f"Model: {model}-5-5, effort: medium. "
                    f"Raw output: [{name}.doctor.md]({name}.doctor.md).",
                    (day / f"{name}.md").read_text(encoding="utf-8"),
                )
            summary = (day / "SUMMARY.md").read_text(encoding="utf-8")
            self.assertEqual(summary.count("| ceh-demo | ["), 1)
            self.assertIn("| ceh-demo | [ceh-demo-2.md](ceh-demo-2.md) |", summary)
            self.assertEqual(summary.count("| ceh-demo shared files |"), 2)
            self.assertIn("| **all** | 6 |", summary)

        def test_a_plugin_named_twice_is_audited_once(self):
            path = "plugins/standalone/ceh-demo"
            code, _ = self.run_main(audit, "--plugins", path, f"{path}/")
            self.assertEqual((code, len(self.calls)), (0, 3))

        def test_named_plugin_is_audited_again_though_nothing_is_stale(self):
            self.state(self.demo).write_text(CURRENT, encoding="utf-8")
            code, out = self.run_main(audit)
            self.assertEqual((code, out, self.calls), (0, "Nothing stale.\n", []))
            text = CURRENT.replace("accepted-for: sonnet-5-5", "accepted-for: sonnet-5")
            self.state(self.demo).write_text(text, encoding="utf-8")
            self.assertEqual(self.stale(), {}, "the proposal is still unreviewed")
            code, _ = self.run_main(audit, "--plugins", "plugins/standalone/ceh-demo")
            self.assertEqual((code, len(self.calls)), (0, 3))

        def test_an_unreviewed_proposal_is_kept_and_not_made_again(self):
            text = CURRENT.replace("[opus-5, opus-5-5, ", "[").replace(
                "accepted-for: sonnet-5-5", "accepted-for: sonnet-5"
            )
            self.state(self.demo).write_text(text, encoding="utf-8")
            before = detect.load_audit(self.demo)["pinned-files"]
            code, _ = self.run_main(audit)
            self.assertEqual((code, len(self.calls)), (0, 2))
            self.assertEqual(detect.load_audit(self.demo)["pinned-files"], before)

        def test_a_pinned_file_gets_only_the_guides_after_the_accepted_one(self):
            text = CURRENT.replace("ted-for: sonnet-5-5", "ted-for: sonnet-5").replace(
                "sed-for: sonnet-5-5", "sed-for: sonnet-5"
            )
            self.state(self.demo).write_text(text, encoding="utf-8")
            code, _ = self.run_main(audit)
            self.assertEqual((code, len(self.calls)), (0, 1))
            urls = re.findall(r"^- .*prompting-claude-(\S+)$", self.calls[0]["prompt"], re.M)  # fmt: skip
            self.assertEqual(urls, ["sonnet-5-5"])

        def test_only_apply_lets_a_run_edit_and_only_its_plugin(self):
            edit = "Edit(./plugins/standalone/ceh-demo/**)"
            for args, want in (([], []), (["--apply"], [edit])):
                with self.subTest(args):
                    self.calls.clear()
                    self.state(self.demo).unlink(missing_ok=True)
                    self.run_main(audit, *args)
                    doctor, *others = self.calls
                    self.assertEqual(doctor["tools"], [])
                    self.assertEqual(len(others), 2)
                    for call in others:
                        writes = [t for t in call["tools"] if t.startswith(("Edit", "Write", "Bash"))]  # fmt: skip
                        self.assertEqual(writes, want)

        def test_a_failed_validation_fails_the_run_and_shows_in_the_summary(self):
            for word, line in (
                ("--strict", r"\| ceh-demo \|.*\| FAIL \|"),
                ("tools/validate-plugins/validate.py", r"`validate\.py`: FAIL\."),
            ):
                with self.subTest(word):
                    self.failing = word
                    self.state(self.demo).unlink(missing_ok=True)
                    code, _ = self.run_main(audit)
                    self.assertEqual(code, 1)
                    self.assertRegex(
                        (self.reports() / "SUMMARY.md").read_text(encoding="utf-8"),
                        line,
                    )

        def test_denied_tool_calls_are_counted_in_the_report(self):
            self.denied = 2
            self.run_main(audit)
            self.assertIn(
                "- WARNING: 4 tool call(s) were denied, so the report may be incomplete.",
                (self.reports() / "ceh-demo.md")
                .read_text(encoding="utf-8")
                .splitlines(),
            )

        def test_jobs_wins_over_the_config(self):
            for args, want in (([], 1), (["--jobs", "4"], 4)):
                self.state(self.demo).unlink(missing_ok=True)
                with mock.patch.object(
                    audit, "ThreadPoolExecutor", wraps=audit.ThreadPoolExecutor
                ) as pool:
                    self.run_main(audit, *args)
                pool.assert_called_once_with(want)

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

        # What audit.claude() keeps of a reply

        def test_the_recorded_model_is_the_one_passed_not_the_one_that_wrote_most(self):
            opus, haiku = "claude-opus-5-6", "claude-haiku-5-5"
            both = {opus: {"outputTokens": 15}, haiku: {"outputTokens": 59}}
            for name, model, usage, want in (
                ("alias passed", "opus", both, "opus-5-6"),
                ("full name passed", opus, both, "opus-5-6"),
                ("fell back to another model", "opus", {haiku: {"outputTokens": 1}},
                 "haiku-5-5"),
                ("two models of the name", "opus",
                 {"claude-opus-5-5": {"outputTokens": 1}, **both}, "opus-5-6"),
                ("no usage", "opus", {}, "opus"),
            ):  # fmt: skip
                with self.subTest(name):
                    _, used, _ = self.real_claude(model, result="x", modelUsage=usage)
                    self.assertEqual(used, want)

        def test_the_answers_of_earlier_turns_are_kept_before_the_last(self):
            text, _, _ = self.real_claude(
                result="The check passed.\n",
                earlier_results=["## Kept changes\n\nOne.", "Waiting."],
            )
            self.assertEqual(
                text, "## Kept changes\n\nOne.\n\nWaiting.\n\nThe check passed."
            )
            self.assertEqual(self.real_claude(result=" Only one.\n")[0], "Only one.")

        def test_a_run_with_two_models_gets_a_cost_row_for_each(self):
            def usage(n, cost):
                return {"inputTokens": n, "outputTokens": n, "cacheReadInputTokens": n,
                        "cacheCreationInputTokens": n, "costUSD": cost}  # fmt: skip

            models = {"claude-haiku-5-5": usage(59, 0.6), "claude-opus-5-6": usage(15, 2)}  # fmt: skip
            self.real_claude(
                result="x", num_turns=7, total_cost_usd=2.6, modelUsage=models
            )
            run = {"out_dir": self.repo, "date": "d", "cc_version": "v", "apply": False}
            lines = audit.write_summary([], run, True).read_text(encoding="utf-8")
            for row in (
                "| ceh-demo shared files (haiku-5-5) | 0 | 59 | 59 | 59 | 59 | 0.60 |",
                "| ceh-demo shared files (opus-5-6) | 7 | 15 | 15 | 15 | 15 | 2.00 |",
                "| **all** | 7 | 74 | 74 | 74 | 74 | 2.60 |",
            ):
                self.assertIn(row, lines.splitlines())

        def test_applied_edits_without_their_list_fail_the_plugin(self):
            none, edits = "The kept changes stand.", self.pinned_reply
            for name, args, reply, pinned, want in (
                ("no list", ["--apply"], none, edits, 1),
                ("no pinned list", ["--apply"], self.reply, none, 1),
                ("nothing was applied", [], none, none, 0),
            ):
                with self.subTest(name):
                    self.reply, self.pinned_reply = reply, pinned
                    self.state(self.demo).unlink(missing_ok=True)
                    code, _ = self.run_main(audit, *args)
                    self.assertEqual(code, want)
                    summary = (self.reports() / "SUMMARY.md").read_text(encoding="utf-8")  # fmt: skip
                    row = r"\| ceh-demo \| \[ceh-demo.*\.md\)"
                    self.assertRegex(
                        summary, row + (r".*ERROR: .*no list" if want else r".*pass")
                    )

        def test_copies_to_update_reach_the_summary_and_survive_a_second_run(self):
            self.plugin("ceh-other")
            copy = {"where": "docs/A.md:3", "old": "a |\nb", "new": "c"}
            self.reply = shared_reply(copies=[copy])
            other = {"where": "docs/B.md:4", "old": "d", "new": "e"}
            self.pinned_reply = pinned_reply(copies=[copy, other])
            self.pinned_reply += "\n\nThe check passed.\n"
            row = "| ceh-demo | `docs/A.md:3`. Old: a \\| b. New: c |"
            code, _ = self.run_main(audit, "--plugins", "plugins/standalone/ceh-demo")
            self.assertEqual(code, 0)
            path = self.reports() / "SUMMARY.md"
            first = path.read_text(encoding="utf-8").splitlines()
            # The shared-files run and the pinned-file run named the same copies.
            self.assertEqual(first.count(row), 1)
            self.assertIn("| ceh-demo | `docs/B.md:4`. Old: d. New: e |", first)
            self.assertNotIn("The check passed.", first)
            self.reply = shared_reply()
            self.pinned_reply = pinned_reply()
            self.run_main(audit, "--plugins", "plugins/standalone/ceh-other")
            second = path.read_text(encoding="utf-8")
            self.assertEqual(second.splitlines().count(row), 1)
            self.run_main(audit, "--plugins", "plugins/standalone/ceh-demo")
            self.assertNotIn("Copies to update", path.read_text(encoding="utf-8"))

        def test_items_left_to_the_owner_reach_the_summary_with_their_status(self):
            self.plugin("ceh-other")
            applied = "applied: `a.md:3`, the stop rule. Old: `x | y`. New: `z`"
            skipped = "not applied: `b.md:9`, who commits. Two skills disagree"
            items = [
                {"status": "applied", "where": "a.md:3", "item": "the stop rule",
                 "detail": "Old: `x | y`.\nNew: `z`"},
                {"status": "not applied", "where": "b.md:9", "item": "who commits",
                 "detail": "Two skills disagree"},
            ]  # fmt: skip
            self.reply = shared_reply(items=items) + "\n\nAll done."
            rows = [
                f"| ceh-demo | {t} |" for t in (applied.replace("|", "\\|"), skipped)
            ]
            demo, other = (f"plugins/standalone/{p}" for p in ("ceh-demo", "ceh-other"))
            code, _ = self.run_main(audit, "--apply", "--plugins", demo)
            self.assertEqual(code, 0)
            path = self.reports() / "SUMMARY.md"
            self.reply = shared_reply()
            self.pinned_reply = "No list."
            for name in ("first audit", "a second plugin that fails"):
                with self.subTest(name):
                    lines = path.read_text(encoding="utf-8").splitlines()
                    self.assertIn("## Items left to the owner", lines)
                    self.assertEqual([lines.count(r) for r in rows], [1, 1])
                    self.assertNotIn("All done.", lines)
                self.run_main(audit, "--apply", "--plugins", other)

        def test_an_owner_item_changed_by_a_later_pinned_run_is_not_shown_as_open(self):
            file = "plugins/standalone/ceh-demo/agents/pinned.md"
            head = "---\nname: pinned\nmodel: sonnet\n---\n\n"
            old = head + "Stop early.\nKeep this.\n\nTwice.\nTwice.\n"
            new = head + "Added.\nStop when done.\nKeep this.\nTwice.\n"
            still, later = "not applied", "changed by a later run"
            wheres = {
                f"{file}:6": later,
                "agents/pinned.md:6": later,
                f"{file}:5-6": later,
                f"{file}:9": later,  # one of two equal lines is gone
                f"{file}:7": still,  # only moved
                f"{file}:8": still,  # a blank line
                f"{file}:99": still,
                file: still,
                "agents/shared.md:6": still,
            }
            self.reply = shared_reply(
                items=[
                    {"status": "not applied", "where": w, "item": "i", "detail": "d"}
                    for w in wheres
                ]
            )

            def edit(label, fail=False):
                if "pinned file" in label:
                    (self.repo / file).write_text(new, encoding="utf-8")
                    if fail:
                        raise RuntimeError("rate limit")

            for name, on_call, code in (
                ("the run ends", edit, 0),
                ("the run fails after its edit", lambda label: edit(label, True), 1),
            ):
                with self.subTest(name):
                    (self.repo / file).write_text(old, encoding="utf-8")
                    self.on_call = on_call
                    got, _ = self.run_main(
                        audit, "--apply", "--plugins", "plugins/standalone/ceh-demo"
                    )
                    self.assertEqual(got, code)
                    text = (self.reports() / "SUMMARY.md").read_text(encoding="utf-8")
                    self.assertEqual(
                        sorted(
                            re.findall(r"^\| ceh-demo \| (.*`, i\. d) \|$", text, re.M)
                        ),
                        sorted(
                            f"{status}: `{w}`, i. d" for w, status in wheres.items()
                        ),
                    )

        def test_applied_edits_with_a_broken_reply_pass_with_a_warning(self):
            self.plugin("ceh-other")
            full = self.reply
            broken = "```yaml\nkept-changes: []\ncopies-to-update: []\n```"
            warning = r"(?m)^\| ceh-demo \| \*\*WARNING:\*\* .*could not be read"
            applied = warning + ".*may have been applied"
            demo, other = (f"plugins/standalone/{p}" for p in ("ceh-demo", "ceh-other"))
            for name, args, reply, want in (
                ("broken", ["--apply", "--plugins", demo], broken, applied),
                ("kept by the next audit", ["--apply", "--plugins", other], full, applied),
                ("whole", ["--apply", "--plugins", demo], full, None),
                ("nothing was applied", ["--plugins", demo], broken, warning),
            ):  # fmt: skip
                with self.subTest(name):
                    self.reply = reply
                    code, _ = self.run_main(audit, *args)
                    self.assertEqual(code, 0)
                    text = (self.reports() / "SUMMARY.md").read_text(encoding="utf-8")
                    self.assertRegex(text, r"\| ceh-demo \| \[ceh-demo.*\| pass \|")
                    if want:
                        self.assertRegex(text, want)
                    else:
                        self.assertNotRegex(text, warning)
                    if want != applied:
                        self.assertNotRegex(text, applied)

        def test_a_shared_files_reply_that_cannot_be_read_warns_in_both_tables(self):
            copy = {"where": "docs/A.md:3", "old": "a", "new": "b"}
            whole = shared_reply(copies=[copy])
            for name, reply, reason in (
                ("no block", "Nothing to change.", "0 closed `yaml` blocks"),
                (
                    "the old Markdown, reworded",
                    "## Kept changes\n\nNone.\n\n#### Items for the owner\n\n- a\n\n"
                    "## Copies that need updating\n\n- b",
                    "0 closed `yaml` blocks",
                ),
                ("cut off", whole.removesuffix("```"), "0 closed `yaml` blocks"),
                ("two blocks", f"{whole}\n\n{whole}", "2 closed `yaml` blocks"),
                ("two blocks, one cut off", f"{whole}\n\n```yaml\na: 1", "is not closed"),
                ("not YAML", "```yaml\nkept-changes: [\n```", "not YAML"),
                ("not a mapping", "```yaml\n- a\n```", "(top level)"),
                ("empty", "```yaml\n```", "(top level)"),
                ("reworded key", whole.replace("copies-to-update", "copies"),
                 "copies-to-update"),
                ("key twice", whole.replace("```yaml\n", "```yaml\ncopies-to-update: []\n"),
                 "copies-to-update is there twice"),
                ("list left empty", whole.replace("kept-changes: []", "kept-changes:"),
                 "kept-changes"),
                ("missing field", shared_reply(copies=[{"where": "a", "old": "b"}]),
                 "copies-to-update.0.new"),
                ("empty field", shared_reply(copies=[{**copy, "where": " "}]),
                 "copies-to-update.0.where"),
                ("unknown status",
                 shared_reply(items=[{"status": "done", "where": "a", "item": "b",
                                      "detail": "c"}]),
                 "items-left-to-the-owner.0.status"),
            ):  # fmt: skip
                with self.subTest(name):
                    shutil.rmtree(self.repo / ".agents_workspace", ignore_errors=True)
                    self.reply = reply
                    code, _ = self.run_main(
                        audit, "--plugins", "plugins/standalone/ceh-demo"
                    )
                    self.assertEqual(code, 0)
                    text = (self.reports() / "SUMMARY.md").read_text(encoding="utf-8")
                    for heading in ("Items left to the owner", "Copies to update"):
                        self.assertIn(f"\n## {heading}\n", text)
                        table = text.split(f"\n## {heading}\n")[1].split("\n## ")[0]
                        self.assertRegex(
                            table,
                            r"(?m)^\| ceh-demo \| \*\*WARNING:\*\* .*ceh-demo\.md",
                        )
                        self.assertIn(reason, table)
                    # The reply itself is not lost.
                    report = (self.reports() / "ceh-demo.md").read_text(encoding="utf-8")  # fmt: skip
                    self.assertIn(reply, report)

        def test_a_pinned_file_reply_that_cannot_be_read_warns_under_copies(self):
            copy = {"where": "docs/A.md:3", "old": "a", "new": "b"}
            whole = pinned_reply(copies=[copy])
            for name, args, reply, reason in (
                ("no block", [], "Nothing to change.", "0 closed `yaml` blocks"),
                ("the old Markdown, reworded", [],
                 "### Proposed edits\n\nNone.\n\n### Copies that need updating\n\n- b",
                 "0 closed `yaml` blocks"),
                ("cut off", [], whole.removesuffix("```"), "0 closed `yaml` blocks"),
                ("reworded key", [], whole.replace("copies-to-update", "copies"),
                 "copies-to-update"),
                ("missing field", [], pinned_reply(edits=[{"where": "a", "why": "b"}]),
                 "proposed-edits.0.before"),
                ("the shared-files block", [], shared_reply(), "proposed-edits"),
                ("reworded key after --apply", ["--apply"],
                 whole.replace("copies-to-update", "copies"), "copies-to-update"),
            ):  # fmt: skip
                with self.subTest(name):
                    shutil.rmtree(self.repo / ".agents_workspace", ignore_errors=True)
                    self.pinned_reply = reply
                    code, _ = self.run_main(
                        audit, *args, "--plugins", "plugins/standalone/ceh-demo"
                    )
                    self.assertEqual(code, 0)
                    text = (self.reports() / "SUMMARY.md").read_text(encoding="utf-8")
                    self.assertIn("\n## Copies to update\n", text)
                    table = text.split("\n## Copies to update\n")[1].split("\n## ")[0]
                    self.assertRegex(
                        table,
                        r"(?m)^\| ceh-demo \| \*\*WARNING:\*\* .*`agents/pinned\.md`"
                        r".*ceh-demo\.md",
                    )
                    self.assertIn(reason, table)
                    # The shared-files reply was whole, so its own list has nothing to warn of.
                    self.assertNotIn("Items left to the owner", text)
                    report = (self.reports() / "ceh-demo.md").read_text(encoding="utf-8")  # fmt: skip
                    self.assertIn(reply, report)

        def test_the_report_shows_the_edits_proposed_for_a_pinned_file(self):
            edit = {"where": "agents/pinned.md:3", "why": "\"Be clear\"\nhttps://x",
                    "before": "### Copies to update\n- not a copy", "after": "new"}  # fmt: skip
            self.pinned_reply = pinned_reply(edits=[edit])
            code, _ = self.run_main(audit)
            self.assertEqual(code, 0)
            report = (self.reports() / "ceh-demo.md").read_text(encoding="utf-8")
            self.assertIn(
                '### Proposed edits\n\n#### agents/pinned.md:3\n\n"Be clear" https://x\n\n'
                "Before:\n\n    ### Copies to update\n    - not a copy\n\nAfter:\n\n    new\n\n"
                "### Copies to update\n\nNone.\n",
                report,
            )
            summary = (self.reports() / "SUMMARY.md").read_text(encoding="utf-8")
            self.assertNotIn("not a copy", summary)
            self.assertNotIn("WARNING", summary)

        def test_the_report_shows_the_kept_changes_and_text_around_the_block(self):
            change = {"where": "a.md:3", "rule": "1", "why": "\"Be clear\"\nhttps://x",
                      "before": "## Copies to update\n```\n- not a copy", "after": ""}  # fmt: skip
            self.reply = shared_reply(kept=[change]) + "\n\nOne page did not load."
            code, _ = self.run_main(audit)
            self.assertEqual(code, 0)
            report = (self.reports() / "ceh-demo.md").read_text(encoding="utf-8")
            self.assertIn(
                '## Kept changes\n\n### a.md:3\n\nRule 1. "Be clear" https://x\n\nBefore:\n\n'
                "    ## Copies to update\n    ```\n    - not a copy\n\nAfter:\n\n    (nothing)\n",
                report,
            )
            for text in ("reply to ceh-demo shared files", "One page did not load."):
                self.assertIn(text, report)
            summary = (self.reports() / "SUMMARY.md").read_text(encoding="utf-8")
            self.assertNotIn("not a copy", summary)
            self.assertNotIn("WARNING", summary)

        def summary_of(self, report: str) -> list[str]:
            """The lines of the SUMMARY.md written for one ceh-demo report holding `report`."""
            (self.repo / "r.md").write_text(report, encoding="utf-8")
            run = {"out_dir": self.repo, "date": "d", "cc_version": "v", "apply": False}
            result = {"plugin": "ceh-demo", "report": "r.md", "guides": [], "edited": [],
                      "valid": True}  # fmt: skip
            path = audit.write_summary([result], run, True)
            return path.read_text(encoding="utf-8").splitlines()

        @unittest.skipUnless(REAL_REPORT.is_file(), "the workspace report is not here")
        def test_the_report_that_lost_its_copies_lists_them_all(self):
            lines = self.summary_of(REAL_REPORT.read_text(encoding="utf-8"))
            self.assertIn("## Copies to update", lines)
            copies = lines[lines.index("## Copies to update") :]
            copies = copies[: copies.index("## Reviewer checklist")]
            self.assertEqual(sum(r.startswith("| ceh-demo |") for r in copies), 32)

        def test_bullets_after_text_under_their_heading_are_listed(self):
            for heading in ("Items left to the owner", "Copies to update"):
                with self.subTest(heading):
                    lines = self.summary_of(
                        f"## {heading}\n\nOnly the first is a rule.\n\n- one\n  more\n\n"
                        "Then these.\n\n- two\n\n### In docs\n\n- three\n\nDone.\n\n"
                        "## Kept changes\n\n- other\n"
                    )
                    self.assertEqual(
                        [r for r in lines if r.startswith("| ceh-demo | ")][1:],
                        [f"| ceh-demo | {t} |" for t in ("one more", "three", "two")],
                    )

        def test_a_heading_with_no_list_to_copy_gets_a_warning_row(self):
            warning = (
                "| ceh-demo | **WARNING:** the list under this heading in r.md could not be "
                "read in full. Read the report. |"
            )
            for heading in ("Items left to the owner", "Copies to update"):
                for name, body, warned in (
                    ("numbered list", "1. `a.md`: old", True),
                    ("prose only", "`a.md` needs the new wording.", True),
                    ("nothing", "", True),
                    ("None of", "None of these were edited:\n\n1. `a.md`", True),
                    ("None. with an exception", "None. Only `a.md` needs it.", True),
                    ("numbered after bullets", "- a\n\nThen:\n\n1. b", True),
                    ("table after bullets", "- a\n\n| b |\n| --- |", True),
                    ("None.", "None.", False),
                    ("None", "None", False),
                    ("nested list", "- a\n  1. b", False),
                ):
                    for level in ("##", "###"):
                        with self.subTest(heading=heading, body=name, level=level):
                            (self.repo / "SUMMARY.md").unlink(missing_ok=True)
                            lines = self.summary_of(f"{level} {heading}\n\n{body}\n")
                            self.assertEqual(lines.count(warning), int(warned))

        def test_every_line_of_the_reviewer_checklist_is_an_empty_tick_box(self):
            for copies in ([], [{"where": "docs/A.md:3", "old": "a", "new": "b"}]):
                with self.subTest(copies):
                    self.reply = shared_reply(copies=copies)
                    self.run_main(audit, "--plugins", "plugins/standalone/ceh-demo")
                    text = (self.reports() / "SUMMARY.md").read_text(encoding="utf-8")
                    checklist = text.split("## Reviewer checklist\n\n")[1].splitlines()
                    self.assertEqual(len(checklist), 6 if copies else 5)
                    for line in checklist:
                        self.assertRegex(line, r"^- \[ \] \S")

        def test_the_shared_files_prompt_asks_for_every_item_left_to_the_owner(self):
            self.run_main(audit)
            # The example in the prompt is itself a reply audit.py reads, with one item per status.
            reply, _ = audit.read_reply(self.calls[1]["prompt"], audit.SharedReply)
            self.assertEqual(
                [i.status for i in reply.items_left_to_the_owner],
                ["applied", "not applied"],
            )
            self.assertEqual((len(reply.kept_changes), len(reply.copies_to_update)), (1, 1))  # fmt: skip

        def test_the_example_in_the_pinned_files_prompt_is_a_reply_audit_reads(self):
            self.run_main(audit)
            reply, _ = audit.read_reply(self.calls[2]["prompt"], audit.PinnedReply)
            self.assertEqual((len(reply.proposed_edits), len(reply.copies_to_update)), (1, 1))  # fmt: skip

        def test_edit_prompts_ask_for_copies_and_leave_validating_to_the_caller(self):
            self.run_main(audit)
            for call in self.calls[1:]:
                with self.subTest(call["label"]):
                    self.assertIn("docs/CROSS_REFERENCES.md", call["prompt"])
                    self.assertRegex(call["prompt"], r"(?m)^copies-to-update:$")
                    self.assertIn("Do not run `validate.py`", call["prompt"])

        # The repo's own skills, audited as one unit

        def test_repo_skills_are_stale_until_their_state_holds_every_guide(self):
            self.assertEqual(set(self.stale()), {"ceh-demo"}, "no local skill")
            state = self.repo_skill()
            unit = self.stale()["repo-skills"]
            self.assertEqual(unit["missing"], ["opus-5-5", "sonnet-5-5"])
            self.assertEqual(unit["pinned"], [])
            text = CURRENT.split("pinned-files:")[0] + "pinned-files: []\n"
            state.write_text(text, encoding="utf-8")
            self.assertEqual(set(self.stale()), {"ceh-demo"})
            state.write_text(text.replace("opus-5-5, ", ""), encoding="utf-8")
            self.assertEqual(self.stale()["repo-skills"]["missing"], ["opus-5-5"])

        def test_repo_skills_are_audited_in_two_runs_at_their_own_folder(self):
            state = self.repo_skill()
            code, _ = self.run_main(audit, "--plugins", ".claude")
            self.assertEqual(code, 0)
            self.assertEqual(
                [c["label"] for c in self.calls],
                ["repo-skills /doctor", "repo-skills shared files"],
            )
            self.assertEqual(
                self.calls[0]["prompt"], "/doctor prompt-audit .claude/skills"
            )
            self.assertIn("folder at `.claude/skills`,", self.calls[1]["prompt"])
            [validate] = [c for c in self.commands if "validate" in c]
            self.assertEqual(
                validate[1:], ["plugin", "validate", ".claude/skills", "--strict"]
            )
            saved = yaml.safe_load(state.read_text(encoding="utf-8"))
            self.assertEqual(saved["shared-files-checked-against"], KNOWN)
            self.assertFalse((self.repo / ".claude/.claude-plugin").exists())
            day = self.reports()
            self.assertTrue((day / "repo-skills.md").is_file())
            self.assertTrue((day / "repo-skills.doctor.md").is_file())
            self.assertRegex(
                (day / "SUMMARY.md").read_text(encoding="utf-8"),
                r"\| repo-skills \| \[repo-skills\.md\]\(repo-skills\.md\) \|.*\| pass \|",
            )

        def test_apply_never_edits_the_repo_skills_and_the_reports_say_so(self):
            self.repo_skill()
            demo = "plugins/standalone/ceh-demo"
            for paths, applied in (
                ([demo], "yes"),
                ([demo, ".claude"], "yes, except repo-skills"),
                ([".claude"], "no"),
            ):
                with self.subTest(paths):
                    self.calls.clear()
                    code, _ = self.run_main(audit, "--apply", "--plugins", *paths)
                    self.assertEqual(code, 0)
                    for call in self.calls:
                        plugin, kind = call["label"].split(" ", 1)
                        edits = [t for t in call["tools"] if t.startswith("Edit")]
                        want = plugin == "ceh-demo" and kind != "/doctor"
                        self.assertEqual(bool(edits), want, call["label"])
                    summary = (self.reports() / "SUMMARY.md").read_text(
                        encoding="utf-8"
                    )
                    self.assertIn(f"Edits applied: {applied}.\n", summary)
            self.assertIn("Do not edit any file.", self.calls[1]["prompt"])
            report = (self.reports() / "repo-skills.md").read_text(encoding="utf-8")
            self.assertIn(
                "- Edits applied: no, edits to the local skills are always made by hand",
                report.splitlines(),
            )

        def test_a_pinned_repo_skill_gets_its_own_run(self):
            self.repo_skill(model="sonnet")
            code, _ = self.run_main(audit, "--plugins", ".claude")
            self.assertEqual((code, len(self.calls)), (0, 3))
            self.assertIn("`.claude/skills/demo/SKILL.md`", self.calls[2]["prompt"])

        def test_malformed_repo_skills_state_stops_both_scripts(self):
            self.repo_skill().write_text("schema: nonsense\n", encoding="utf-8")
            for module, args in (
                (detect, ()),
                (audit, ()),
                (audit, ("--plugins", ".claude")),
            ):
                with self.subTest(module=module.__name__, args=args):
                    code, _ = self.run_main(module, *args)
                    self.assertIn(
                        "FAIL: .claude/prompting-guide-audit.yaml: schema", str(code)
                    )
            self.assertEqual(self.calls, [])

        def test_a_folder_that_is_neither_is_refused_and_names_the_local_value(self):
            self.repo_skill()
            for path in ("docs", ".claude/skills"):
                with self.subTest(path):
                    code, _ = self.run_main(audit, "--plugins", path)
                    self.assertIn(f"FAIL: no plugin at {path}", str(code))
                    self.assertIn("`.claude`", str(code))
            self.assertEqual(self.calls, [])


if __name__ == "__main__":
    unittest.main()
