#!/usr/bin/env python3
"""Validate the ceh-* plugin repo by running every check in checks/.

Stdlib-only so it runs locally (Windows/macOS/Linux) and in CI without installs.
Run from anywhere: `python tools/validate-plugins/validate.py`.
Exits non-zero if any check fails.

Each check is one module in checks/ and also runs alone, e.g.
`python tools/validate-plugins/checks/skills.py`. See README.md for what each one verifies.
"""

from __future__ import annotations

import importlib
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "checks"))

from common import report, run_check  # noqa: E402

# Report in this order. A module name with `_` shows as `-` in the report.
CHECKS = [
    "manifests",
    "version_bumps",
    "skills",
    "agents",
    "keys",
    "scalars",
    "references",
    "budget",
    "skill_refs",
    "retired_names",
    "deps",
    "invocations",
    "repo_rules",
    "registry",
    "setup_registry",
    "doc_tables",
    "hygiene",
    "scripts",
    "hooks",
    "templates",
    "artifact_models",
    "artifact_paths",
    "copies",
]


def run_group(name: str) -> list[str]:
    return run_check(importlib.import_module(name).check)


def main() -> int:
    # less-code: parallelize groups only; split slow groups if measurements justify it.
    with ProcessPoolExecutor(
        max_workers=min(4, os.cpu_count() or 1, len(CHECKS))
    ) as pool:
        results = dict(
            zip(
                (name.replace("_", "-") for name in CHECKS),
                pool.map(run_group, CHECKS),
            )
        )
    return report(results)


if __name__ == "__main__":
    sys.exit(main())
