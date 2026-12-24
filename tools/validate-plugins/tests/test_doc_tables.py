"""doc-tables fails on each way a hand-kept table can drift, and passes the same repo undrifted."""

import contextlib
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "checks"))

import common
import doc_tables

ENV, DEPS, STRATEGY = doc_tables.ENV_DOC, doc_tables.DEPS_DOC, "docs/STRATEGY.md"
A, B = "plugins/standalone/ceh-a", "plugins/standalone/ceh-b"
STAGES = "| Stage | Plugins |\n| --- | --- |\n| Build | `ceh-a` |\n"
CLEAN = {
    f"{A}/.claude-plugin/plugin.json": '{"name": "ceh-a", "dependencies": ["ceh-b"]}',
    f"{A}/scripts/artifact-render-hook.py": 'os.environ.get("CEH_ARTIFACT_CHECK")\n',
    f"{A}/skills/s/references/plan-model.py": 'schema: Literal["plan/v2"]\n',
    f"{A}/skills/s/SKILL.md": "Read `CEH_PROSE`.\n",
    f"{A}/scripts/guard.py": 'f"CEH_{old}"\nfor old in ("OLD_NAME",)\n"GIT_X" in os.environ\n',
    f"{B}/.claude-plugin/plugin.json": '{"name": "ceh-b"}',
    f"{B}/scripts/run.sh": 'TARGET=1\necho "$TARGET ${URL:-} MODE=x ${MODE:-}"\n',
    f"{B}/hooks/label.tsx": "await $.env.get('TMPDIR')\n",
    ENV: "| Variable | Plugin | Read by | Default | Effect |\n| - | - | - | - | - |\n"
    "| `CEH_ARTIFACT_CHECK` | `ceh-a` | `artifact-render-hook.py` | unset | (`plan/v2`) |\n"
    "| `CEH_PROSE` | `ceh-a` | `s` (skill prose) | unset | x |\n"
    "| `CEH_OLD_NAME`, `GIT_X` | `ceh-a` | `guard.py` | unset | x |\n"
    "| `URL`, `MODE` | `ceh-b` | `run.sh` | unset | x |\n"
    "| `TMPDIR` | `ceh-b` | `label.tsx` | unset | x |\n",
    DEPS: "```\nceh-a  ──► ceh-b\n```\n\n"
    "| Edge | Fires on |\n| --- | --- |\n| `ceh-a` ──► `ceh-b` | every run |\n",
    "docs/VISION.md": STAGES + "| Core | `ceh-b` |\n",
    "README.md": STAGES + "| Core | [`ceh-b`](plugins/standalone/ceh-b/) |\n",
    STRATEGY: STAGES,
}


class DocTablesTests(unittest.TestCase):
    def problems(self, *edits: tuple[str, str, str]) -> list[str]:
        """The problems in the clean repo after each (file, old text, new text)."""
        files = dict(CLEAN)
        for name, old, new in edits:
            self.assertIn(old, files[name])
            files[name] = files[name].replace(old, new)
        with tempfile.TemporaryDirectory() as tmp, contextlib.ExitStack() as stack:
            for name, text in files.items():
                path = Path(tmp) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            for module in (common, doc_tables):
                stack.enter_context(patch.object(module, "REPO", Path(tmp)))
            # The temporary repo has no git, so skip starting it once per case.
            stack.enter_context(
                patch.object(common, "_unignored_dirs", return_value=None)
            )
            found = common.run_check(doc_tables.check)
        common.errors.clear()
        return found

    def test_matching_tables_pass(self):
        self.assertEqual(self.problems(), [])

    def test_each_drift_fails_once(self):
        cases = (
            ((ENV, "`URL`, ", ""), "no row gives URL to ceh-b, read by run.sh"),
            ((ENV, "`CEH_OLD_NAME`, ", ""), "no row gives CEH_OLD_NAME to ceh-a"),
            ((ENV, "`label.tsx`", "`gone.tsx`"), "does not name ceh-b's label.tsx"),
            ((ENV, "`TMPDIR` |", "`TMPDIR`, `GONE` |"), "GONE: nothing in ceh-b reads"),
            ((ENV, "`plan/v2`", "none"), "the row leaves out plan/v2"),
            ((ENV, "`plan/v2`", "`plan/v2`, `x/v1`"), "no model checks x/v1"),
            ((DEPS, "ceh-a  ──► ceh-b", ""), "graph lacks ceh-a -> ceh-b"),
            ((DEPS, "| `ceh-a` ──► `ceh-b` | every run |\n", ""), "table lacks ceh-a"),
            ((DEPS, "──► ceh-b", "──► ceh-b, ceh-c"), "graph has ceh-a -> ceh-c"),
            (("README.md", "`ceh-a`", "`ceh-b`"), "stage Build: ['ceh-b'] differ"),
            ((STRATEGY, "| Build | `ceh-a` |\n", ""), "stage Build: [] differ"),
            (("docs/VISION.md", "`ceh-b`", "`ceh-c`"), "no stage names ceh-b"),
            (("docs/VISION.md", "`ceh-b`", "`ceh-b`, `ceh-c`"), "which is no plugin"),
        )
        for edit, want in cases:
            with self.subTest(want=want):
                found = self.problems(edit)
                self.assertEqual(len([e for e in found if want in e]), 1, found)


if __name__ == "__main__":
    unittest.main()
