# /// script
# requires-python = ">=3.10"
# dependencies = ["pydantic>=2,<3", "pyyaml>=6,<7"]
# ///
"""Check this checkout's own build plans: each `.agents_workspace/product/plan/*.yaml` passes
`artifact.py check`, so a hand edit to the YAML outside Claude Code, which no hook sees, does not
leave its generated Markdown stale.

    uv run --script tools/validate-plugins/check_local_plans.py

Run by hand. It is no part of `validate.py`, because the workspace is git-ignored: CI never has it,
and a stale plan is no fault of a branch. All plans are checked in this one process, because a `uv`
start per plan takes minutes. Exits non-zero if a plan fails.
"""

from __future__ import annotations

import contextlib
import importlib.util
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "checks"))

from common import REPO, fail, main, rel  # noqa: E402

CLI = REPO / "plugins" / "standalone" / "ceh-build-plan" / "scripts" / "artifact.py"


def check() -> None:
    spec = importlib.util.spec_from_file_location("artifact_cli", CLI)
    cli = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cli)
    # A workspace not yet migrated keeps its plans in the older plans/.
    plans = sorted((REPO / ".agents_workspace" / "product").glob("plan*/*.yaml"))
    print(f"{len(plans)} plan(s) found", file=sys.stderr)
    for plan in plans:
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                code = cli.main(["check", str(plan)])
        # artifact.py exits 2 on these. One such plan must not hide the others.
        except Exception as e:
            fail(rel(plan), f"{type(e).__name__}: {e}")
            continue
        if code:
            fail(rel(plan), out.getvalue().strip()[-300:])


if __name__ == "__main__":
    # A Windows console or pipe defaults to cp1252, which cannot print every character a plan holds.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(check))
