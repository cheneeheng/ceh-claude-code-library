import contextlib
import importlib
import io
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "checks"))

import common
import validate


class BashTests(unittest.TestCase):
    def test_custom_git_install_wins_over_wsl(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            git = root / "cmd" / "git.exe"
            git.parent.mkdir()
            git.touch()
            bash = root / "bin" / "bash.exe"
            bash.parent.mkdir()
            bash.touch()
            with (
                patch.object(sys, "platform", "win32"),
                patch.object(common.shutil, "which", return_value=str(git)) as which,
            ):
                self.assertEqual(common.find_bash(), str(bash))
                which.assert_called_once_with("git")

    def test_ucrt64_git_finds_git_bash(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            git = root / "ucrt64" / "bin" / "git.exe"
            git.parent.mkdir(parents=True)
            git.touch()
            bash = root / "usr" / "bin" / "bash.exe"
            bash.parent.mkdir(parents=True)
            bash.touch()
            with (
                patch.object(sys, "platform", "win32"),
                patch.object(common.shutil, "which", return_value=str(git)),
            ):
                self.assertEqual(common.find_bash(), str(bash))

    def test_windows_without_git_bash_never_uses_wsl(self):
        with (
            patch.object(sys, "platform", "win32"),
            patch.object(common.shutil, "which", return_value=None) as which,
        ):
            self.assertIsNone(common.find_bash())
            which.assert_called_once_with("git")

    def test_non_windows_uses_path(self):
        with (
            patch.object(sys, "platform", "linux"),
            patch.object(common.shutil, "which", return_value="/bin/bash") as which,
        ):
            self.assertEqual(common.find_bash(), "/bin/bash")
            which.assert_called_once_with("bash")

    def test_git_without_bash_is_unavailable(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.object(sys, "platform", "win32"),
            patch.object(
                common.shutil, "which", return_value=str(Path(tmp) / "cmd/git.exe")
            ),
        ):
            self.assertIsNone(common.find_bash())

    def test_missing_bash_skips_locally_and_fails_in_ci(self):
        for ci in (False, True):
            with (
                self.subTest(ci=ci),
                patch.object(common, "find_bash", return_value=None),
                patch.dict(os.environ, {"CI": "1"} if ci else {}, clear=True),
                contextlib.redirect_stderr(io.StringIO()) as err,
            ):
                errors = common.run_check(common.check_bash)
                self.assertEqual(bool(errors), ci)
                if not ci:
                    self.assertIn("skipped", err.getvalue())
        common.errors.clear()

    def test_real_disabled_hooks_are_silent(self):
        bash = common.find_bash()
        if not bash:
            self.skipTest("Bash unavailable")
        env = {k: v for k, v in os.environ.items() if not k.startswith("CEH_")}
        for name in ("load-contract", "inject-less-code-reminder"):
            script = f"plugins/standalone/ceh-coding-conduct/scripts/{name}.sh"
            for disabled in ("", name):
                with self.subTest(hook=name, disabled=disabled):
                    r = subprocess.run(
                        [bash, script],
                        cwd=common.REPO,
                        input="{}",
                        text=True,
                        capture_output=True,
                        env={**env, "CEH_DISABLED_HOOKS": disabled},
                        timeout=30,
                    )
                    self.assertEqual(r.returncode, 0, r.stderr)
                    self.assertEqual(bool(r.stdout.strip()), not bool(disabled))


class PluginDirsTests(unittest.TestCase):
    def test_folder_holding_only_ignored_files_is_not_a_plugin(self):
        # A branch switch leaves git-ignored __pycache__ behind a plugin that main lacks.
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            (repo / ".gitignore").write_text("__pycache__/\n", encoding="utf-8")
            new = repo / "plugins/standalone/ceh-new"
            new.mkdir(parents=True)
            (new / "README.md").write_text("x\n", encoding="utf-8")
            cache = repo / "plugins/standalone/ceh-gone/scripts/__pycache__"
            cache.mkdir(parents=True)
            (cache / "a.cpython-313.pyc").write_bytes(b"")
            with patch.object(common, "REPO", repo):
                self.assertEqual(common.plugin_dirs(), [new])


class HomePathTests(unittest.TestCase):
    """The strings are joined from parts, so this file does not hold the paths it tests for."""

    def problems(self, name: str, text: str) -> list[str]:
        hygiene = importlib.import_module("hygiene")
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            path = repo / "tools" / name
            path.parent.mkdir()
            path.write_text(text, encoding="utf-8")
            with (
                patch.object(common, "REPO", repo),
                patch.object(hygiene, "REPO", repo),
                patch.object(hygiene, "committable_files", return_value=[path]),
                patch.object(hygiene, "plugin_dirs", return_value=[]),
            ):
                found = common.run_check(hygiene.check)
        common.errors.clear()
        return found

    def test_finds_a_home_path_however_it_is_escaped(self):
        for sep in ("\\", "\\\\", "\\\\\\\\", "/", "//"):
            with self.subTest(sep=sep):
                text = sep.join(("C:", "Users", "jane"))
                self.assertEqual(len(self.problems("a.json", text)), 1)

    def test_reads_every_source_suffix(self):
        text = "/".join(("", "home", "jane"))
        for suffix in ("ts", "tsx", "js", "cjs", "mjs", "css", "toml"):
            with self.subTest(suffix=suffix):
                self.assertEqual(len(self.problems(f"a.{suffix}", text)), 1)

    def test_passes_a_placeholder(self):
        text = "\\\\".join(("C:", "Users", "<name>"))
        self.assertEqual(self.problems("a.ts", text), [])


FRONTMATTER = """---
name: demo
description: >-
  Load this skill when testing.
disable-model-invocation: false
user-invocable: true
license: Apache-2.0
---
"""
# Everything a repo-local skill may say that a plain text search would misread.
CLEAN_BODY = """
Delete the `TEMPLATE-GUIDANCE` comment. A plugin script is `${CLAUDE_PLUGIN_ROOT}/scripts/...` or
`${CLAUDE_PLUGIN_ROOT}/scripts/<file>`. The syntax is
`Invoke the Skill tool with skill="ceh-<plugin>:<skill>"`, checked on every
`Invoke the Skill tool with skill="..."` call.
Invoke the Skill tool with skill="demo". Suggest `ceh-demo:other`. Copy `assets/S.template.md`
and run `${CLAUDE_SKILL_DIR}/scripts/run.py`.
"""
CALL = 'Invoke the Skill tool with skill="{}"\n'
GUIDANCE = "<!-- TEMPLATE-GUIDANCE: delete this. -->\n"


class RepoSkillsTests(unittest.TestCase):
    """The rules scoped to `.claude/skills/**` hold on the repo-local skills."""

    CHECKS = (
        "skills",
        "keys",
        "scalars",
        "references",
        "skill_refs",
        "templates",
        "copies",
        "scripts",
        "invocations",
        "artifact_models",
    )

    def problems(
        self, module: str, files: dict[str, str], root: dict[str, str] | None = None
    ) -> list[str]:
        """Run one check on a temporary repo: a clean plugin, `files` under .claude/skills/, and
        `root` from the repo root."""
        mod = importlib.import_module(module)
        hygiene = importlib.import_module("hygiene")
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            plugin = "plugins/standalone/ceh-demo"
            for name, text in {
                "docs/CROSS_REFERENCES.md": "# Cross references\n",
                f"{plugin}/.claude-plugin/plugin.json": '{"name": "ceh-demo"}',
                f"{plugin}/skills/other/SKILL.md": FRONTMATTER.replace("demo", "other"),
                **{f".claude/skills/{k}": v for k, v in files.items()},
                **(root or {}),
            }.items():
                path = repo / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            written = [p for p in repo.rglob("*") if p.is_file()]
            with contextlib.ExitStack() as stack:
                stack.enter_context(patch.object(common, "REPO", repo))
                stack.enter_context(patch.object(hygiene, "REPO", repo))
                stack.enter_context(
                    patch.object(hygiene, "committable_files", return_value=written)
                )
                for attr, value in (
                    ("REPO", repo),
                    ("REGISTRY", repo / "docs/CROSS_REFERENCES.md"),
                ):
                    if hasattr(mod, attr):
                        stack.enter_context(patch.object(mod, attr, value))
                if module == "artifact_models":  # the uv half has its own test below
                    stack.enter_context(
                        patch.object(mod.shutil, "which", return_value=None)
                    )
                    stack.enter_context(patch.dict(os.environ, {"CI": ""}))
                stack.enter_context(contextlib.redirect_stderr(io.StringIO()))
                found = common.run_check(mod.check)
        common.errors.clear()
        return found

    def test_clean_skill_passes_every_check(self):
        files = {
            "demo/SKILL.md": FRONTMATTER + CLEAN_BODY,
            "demo/assets/S.template.md": "---\nname: <name>\n---\n" + GUIDANCE,
            "demo/scripts/run.py": "print(1)\n",
        }
        for module in self.CHECKS:
            with self.subTest(check=module):
                self.assertEqual(self.problems(module, files), [])

    @unittest.skipUnless(shutil.which("uv"), "uv unavailable")
    def test_frontmatter_a_yaml_parser_rejects_fails(self):
        ok = FRONTMATTER
        skills = {
            "short/SKILL.md": ok.replace("testing.\n", "testing.\n too short\n"),
            "list/SKILL.md": ok.replace(
                "license:", "allowed-tools:\n  - Read\n - Grep\nlicense:"
            ),
            "open/SKILL.md": ok.removesuffix("---\n"),
            "text/SKILL.md": "---\njust text\n---\n",
        }
        root = {
            ".claude/rules/decision-x.md": "---\npaths:\n  - 'a'\n - 'b'\n---\n",
            "plugins/standalone/ceh-demo/agents/a.md": "---\nname: a\n b: c\n---\n",
            "plugins/standalone/ceh-demo/output-styles/o.md": "---\nname: 'o\n---\n",
        }
        found = "\n".join(self.problems("scalars", skills, root))
        for name in [*(f".claude/skills/{k}" for k in skills), *root]:
            with self.subTest(file=name):
                self.assertRegex(found, rf"(?m)^{name}: frontmatter is not valid YAML")

    def test_missing_uv_skips_locally_and_fails_in_ci(self):
        for ci in ("", "1"):
            with (
                self.subTest(ci=ci),
                patch.object(shutil, "which", return_value=None),
                patch.dict(os.environ, {"CI": ci}),
            ):
                found = self.problems("scalars", {"demo/SKILL.md": FRONTMATTER})
                self.assertEqual(bool(found), bool(ci))

    def test_a_stale_skill_name_fails_wherever_it_is_mentioned(self):
        stale = "See ceh-demo:gone, ceh-demo:other."
        plugin = "plugins/standalone/ceh-demo"
        names = (
            "docs/CATALOG.md",
            "README.md",
            "CLAUDE.md",
            ".claude/rules/decision-x.md",
            f"{plugin}/README.md",
            f"{plugin}/scripts/hook.py",
            f"{plugin}/scripts/hook.sh",
            f"{plugin}/hooks/hooks.json",
            f"{plugin}/skills/other/references/a.md",
        )
        found = self.problems("skill_refs", {}, dict.fromkeys(names, stale))
        want = "skill reference 'ceh-demo:gone' does not resolve"
        self.assertEqual(sorted(found), sorted(f"{n}: {want}" for n in names))

    def test_a_record_or_a_proposal_may_name_a_missing_skill(self):
        names = ("CHANGELOG.md", "docs/IDEAS.md", "docs/IDEAS_DONE.md")
        root = dict.fromkeys(names, "ceh-demo:gone")
        self.assertEqual(self.problems("skill_refs", {}, root), [])

    def test_placeholder_skill_dir_path_is_not_resolved(self):
        # Windows drops trailing dots, so `<skill>/...` exists there and not on Linux. Under a
        # missing folder the path exists on neither, so this fails everywhere without the skip.
        text = "Cite `${CLAUDE_SKILL_DIR}/...` or `${CLAUDE_SKILL_DIR}/gone/...`."
        files = {"demo/SKILL.md": FRONTMATTER + text}
        self.assertEqual(self.problems("references", files), [])

    def test_each_rule_fails_on_a_broken_skill(self):
        ok = FRONTMATTER
        template = "---\nschema: out/v1\n---\n"
        cases = (
            ("skills", {"demo/notes.md": "x"}, "has no SKILL.md"),
            (
                "skills",
                {"demo/SKILL.md": ok.replace("license: Apache-2.0\n", "")},
                "must state 'license'",
            ),
            (
                "skills",
                {
                    "demo/SKILL.md": ok.replace(
                        "Load this skill when testing.", "x" * 301
                    )
                },
                "description is 301 chars",
            ),
            (
                "skills",
                {
                    "demo/SKILL.md": ok.replace(
                        "Load this skill when testing.", "Load this skill on <topic>."
                    )
                },
                "description holds '<' or '>'",
            ),
            (
                "keys",
                {"demo/SKILL.md": ok.replace("license:", "licence:")},
                "frontmatter 'licence'",
            ),
            ("keys", {"demo/SKILL.md": ok + GUIDANCE}, "still present"),
            (
                "scalars",
                {"demo/SKILL.md": ok.replace(">-\n  Load", "Load")},
                "must use the folded block scalar",
            ),
            (
                "references",
                {"demo/SKILL.md": ok + "Read `assets/gone.md`."},
                "'assets/gone.md' not found",
            ),
            (
                "references",
                {"demo/SKILL.md": ok + "Run `${CLAUDE_SKILL_DIR}/scripts/gone.py`."},
                "'scripts/gone.py' not found",
            ),
            (
                "references",
                {"demo/SKILL.md": ok + "Run `${CLAUDE_PLUGIN_ROOT}/scripts/run.py`."},
                "not substituted",
            ),
            (
                "references",
                {
                    "demo/SKILL.md": ok,
                    "demo/references/a.md": "See `../assets/gone.md`.",
                },
                "'../assets/gone.md' not found",
            ),
            (
                "skill_refs",
                {"demo/SKILL.md": ok + "Suggest `ceh-demo:gone`."},
                "'ceh-demo:gone' does not resolve",
            ),
            (
                "templates",
                {
                    "demo/SKILL.md": ok + "`out.template.md`, `out-schema.md`",
                    "demo/references/out-schema.md": "`out.template.md`",
                    "demo/assets/out.template.md": template + f"<{'x' * 31}>\n",
                },
                "belongs in its schema file",
            ),
            (
                "templates",
                {
                    "demo/SKILL.md": ok
                    + "\n## Output\n\nSave `.agents_workspace/product/x.md`.\n"
                },
                "cites no template",
            ),
            (
                "copies",
                {
                    "demo/SKILL.md": ok,
                    "demo/references/a.md": "`${CLAUDE_PLUGIN_ROOT}/scripts/x.py`",
                },
                "points only inside its skill",
            ),
            (
                "copies",
                {
                    "demo/SKILL.md": ok,
                    "demo/scripts/run.py": "print(1)\n",
                    "demo2/SKILL.md": ok.replace("demo", "demo2"),
                    "demo2/scripts/run.py": "print(1)\n",
                },
                "register the copy",
            ),
            (
                "scripts",
                {"demo/SKILL.md": ok, "demo/scripts/run.py": "def (\n"},
                "does not compile",
            ),
            (
                "invocations",
                {"demo/SKILL.md": ok + CALL.format("ceh-demo:other")},
                "'ceh-demo:other' is not a repo-local skill",
            ),
            (
                "invocations",
                {"demo/SKILL.md": ok + CALL.format("Demo_2")},
                "'Demo_2' is not a repo-local skill",
            ),
            (
                "invocations",
                {
                    "demo/SKILL.md": ok + CALL.format("manual"),
                    "manual/SKILL.md": ok.replace("demo", "manual").replace(
                        "invocation: false", "invocation: true"
                    ),
                },
                "sets disable-model-invocation: true",
            ),
            (
                "artifact_models",
                {"demo/SKILL.md": ok, "demo/references/out-model.py": "MODEL = None\n"},
                "no out-schema.md beside it",
            ),
            (
                "artifact_models",
                {
                    "demo/SKILL.md": ok,
                    "demo/references/out-model.py": "MODEL = None\n",
                    "demo/references/out-schema.md": "x",
                },
                "no skill holds out.template.yaml",
            ),
        )
        for module, files, want in cases:
            with self.subTest(check=module, want=want):
                found = self.problems(module, files)
                self.assertEqual(len([e for e in found if want in e]), 1, found)

    def test_model_may_sit_in_a_reader_without_its_template(self):
        files = {
            "writer/SKILL.md": FRONTMATTER.replace("demo", "writer"),
            "writer/references/out-model.py": "MODEL = None\n",
            "writer/references/out-schema.md": "x",
            "writer/assets/out.template.yaml": "schema: out/v1\n",
            "demo/SKILL.md": FRONTMATTER,
            "demo/references/out-model.py": "MODEL = None\n",
            "demo/references/out-schema.md": "x",
        }
        self.assertEqual(self.problems("artifact_models", files), [])

    def test_template_copy_fails_in_a_skill_that_does_not_name_it(self):
        writer = FRONTMATTER.replace("demo", "writer")
        files = {
            "writer/SKILL.md": writer + "`out.template.md`, `out-schema.md`",
            "demo/SKILL.md": FRONTMATTER + "`out-schema.md`",
        }
        for skill in ("writer", "demo"):
            files[f"{skill}/references/out-schema.md"] = "`out.template.md`"
            files[f"{skill}/assets/out.template.md"] = "---\nschema: out/v1\n---\n"
        copy = ".claude/skills/demo/assets/out.template.md: held by several skills"
        # The reader names nothing, or only a template whose name ends the same way.
        for extra in ("", " `other-out.template.md`"):
            with self.subTest(extra=extra):
                files["demo/SKILL.md"] += extra
                found = self.problems("templates", files)
                self.assertEqual([e.startswith(copy) for e in found], [True], found)
        files["demo/SKILL.md"] += " `assets/out.template.md`"
        self.assertEqual(self.problems("templates", files), [])

    def test_template_is_compared_with_its_model(self):
        uv = shutil.which("uv")
        if not uv:
            self.skipTest("uv unavailable")
        with tempfile.TemporaryDirectory() as tmp:
            skill = Path(tmp) / ".claude/skills/demo"
            (skill / "references").mkdir(parents=True)
            (skill / "assets").mkdir()
            (skill / "references/out-model.py").write_text(
                "from pydantic import BaseModel\n"
                "class Out(BaseModel):\n    title: str\nMODEL = Out\n",
                encoding="utf-8",
            )
            (skill / "assets/out.template.yaml").write_text(
                "titel: <title>\n", encoding="utf-8"
            )
            r = subprocess.run(
                [uv, "run", "--quiet", "--script", ROOT / "model_vs_template.py", tmp],
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=120,
            )
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn(".claude/skills/demo/assets/out.template.yaml", r.stdout)

    def test_folder_holding_only_ignored_files_is_not_a_skill(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            (repo / ".gitignore").write_text("__pycache__/\n", encoding="utf-8")
            new = repo / ".claude/skills/new"
            new.mkdir(parents=True)
            (new / "notes.md").write_text("x\n", encoding="utf-8")
            cache = repo / ".claude/skills/gone/scripts/__pycache__"
            cache.mkdir(parents=True)
            (cache / "a.cpython-313.pyc").write_bytes(b"")
            with patch.object(common, "REPO", repo):
                found = common.run_check(importlib.import_module("skills").check)
        common.errors.clear()
        self.assertEqual(found, [".claude/skills/new: skill directory has no SKILL.md"])


class CatalogTests(unittest.TestCase):
    def test_skill_and_agent_need_a_catalog_link(self):
        import hygiene

        plugin = "plugins/standalone/ceh-demo"
        components = [f"{plugin}/skills/one/SKILL.md", f"{plugin}/agents/two.md"]
        links = [f"[X](../{c})" for c in components]
        for catalog, missing in (
            (" ".join(links), []),
            (links[0] + " `two`", components[1:]),  # a name in prose is no row
            (links[1], components[:1]),
        ):
            with self.subTest(catalog=catalog), tempfile.TemporaryDirectory() as tmp:
                repo = Path(tmp)
                for name, text in {
                    **dict.fromkeys(components, "x\n"),
                    f"{plugin}/README.md": "`one` `two`\n",
                    "docs/CATALOG.md": catalog,
                }.items():
                    (repo / name).parent.mkdir(parents=True, exist_ok=True)
                    (repo / name).write_text(text, encoding="utf-8")
                with (
                    patch.object(common, "REPO", repo),
                    patch.object(hygiene, "REPO", repo),
                    patch.object(hygiene, "committable_files", return_value=[]),
                ):
                    found = common.run_check(hygiene.check)
                common.errors.clear()
                self.assertEqual(
                    found, [f"docs/CATALOG.md: no row links {m}" for m in missing]
                )


class LocalPlansTests(unittest.TestCase):
    def test_gate_does_not_check_git_ignored_plans(self):
        mod = importlib.import_module("artifact_models")
        done = subprocess.CompletedProcess([], 0, "", "")
        with tempfile.TemporaryDirectory() as tmp:
            plan = Path(tmp) / ".agents_workspace/product/plan/broken.yaml"
            plan.parent.mkdir(parents=True)
            plan.write_text("schema: plan/v2\n", encoding="utf-8")
            with (
                patch.object(mod, "REPO", Path(tmp)),
                patch.object(mod, "plugin_dirs", return_value=[]),
                patch.object(mod, "repo_skill_dirs", return_value=[]),
                patch.object(mod.shutil, "which", return_value="uv"),
                patch.object(mod.subprocess, "run", return_value=done) as run,
            ):
                common.run_check(mod.check)
        common.errors.clear()
        self.assertTrue(run.called)
        self.assertNotIn("broken.yaml", str(run.call_args_list))


class ProcessTests(unittest.TestCase):
    def test_spawned_groups_keep_errors_separate_and_ordered(self):
        from concurrent.futures import ProcessPoolExecutor
        import multiprocessing

        with tempfile.TemporaryDirectory() as tmp:
            for name in ("first", "second"):
                (Path(tmp) / f"fixture_{name}.py").write_text(
                    f"from common import fail\ndef check():\n    fail('{name}', 'problem')\n",
                    encoding="utf-8",
                )
            sys.path.insert(0, tmp)
            try:
                with ProcessPoolExecutor(
                    max_workers=1, mp_context=multiprocessing.get_context("spawn")
                ) as pool:
                    results = list(
                        pool.map(
                            validate.run_group, ["fixture_first", "fixture_second"]
                        )
                    )
                self.assertEqual(results, [["first: problem"], ["second: problem"]])
                self.assertEqual(common.errors, [])
            finally:
                sys.path.remove(tmp)

    def test_main_reports_a_timed_out_group_and_keeps_the_other_results(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "fixture_slow.py").write_text(
                "import subprocess, sys\nfrom common import fail\ndef check():\n"
                "    fail('slow', 'found before the limit')\n"
                "    subprocess.run([sys.executable, '-c', 'import time; time.sleep(60)'], timeout=0.5)\n",
                encoding="utf-8",
            )
            (Path(tmp) / "fixture_other.py").write_text(
                "from common import fail\ndef check():\n    fail('other', 'problem')\n",
                encoding="utf-8",
            )
            sys.path.insert(0, tmp)
            try:
                with (
                    patch.object(validate, "CHECKS", ["fixture_slow", "fixture_other"]),
                    contextlib.redirect_stdout(io.StringIO()) as out,
                ):
                    code = validate.main()
            finally:
                sys.path.remove(tmp)
        slow, _, other = out.getvalue().partition("[fixture-other]")
        self.assertEqual(code, 1)
        self.assertIn("FAIL: 3 problem(s) found", slow)
        self.assertIn("[fixture-slow]", slow)
        self.assertIn("slow: found before the limit", slow)
        self.assertIn("timed out after 0.5 seconds", slow)
        self.assertIn("other: problem", other)

    def test_main_keeps_report_order_and_failure_exit(self):
        with (
            patch.object(validate, "CHECKS", ["skill_refs", "keys"]),
            patch.object(validate, "ProcessPoolExecutor") as pool,
            contextlib.redirect_stdout(io.StringIO()) as out,
        ):
            pool.return_value.__enter__.return_value.map.return_value = [
                ["first failure"],
                ["second failure"],
            ]
            self.assertEqual(validate.main(), 1)
            self.assertLess(
                out.getvalue().index("[skill-refs]"), out.getvalue().index("[keys]")
            )
            self.assertLessEqual(pool.call_args.kwargs["max_workers"], 2)


if __name__ == "__main__":
    unittest.main()
