"""scalars: `description` uses the folded block scalar `>-`; no other frontmatter key is a plain
scalar containing ': ' (which strict YAML rejects).

`description` must be a folded block scalar (`>-`). It is the only style with no escaping burden:
':', '"', "'", '\\' and '#' are all literal inside it, so no description can break the block, and
'-' strips the trailing newline. Every other style needs escaping that has silently broken files
here before.

Any other key must not be a plain scalar containing ': ' - a strict YAML parser reads that as a
nested mapping and rejects the block. Quote those values.

The whole block, of a rule and an output style too, must also parse as YAML: a bad indent breaks
it with no key looking wrong. Only a YAML parser can tell, so that part runs through uv.
"""

from __future__ import annotations

import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

from common import (
    REPO,
    doc_files,
    fail,
    main,
    output_style_files,
    rel,
    repo_skill_files,
)

SCRIPT = Path(__file__).resolve().parents[1] / "frontmatter_yaml.py"


def _parses_as_yaml() -> None:
    """Skipped without uv, as shellcheck is in checks/scripts.py, but required in CI."""
    uv = shutil.which("uv")
    if not uv:
        if os.environ.get("CI"):
            fail(
                ".github/workflows/validate.yml",
                "uv is not installed, frontmatter was not parsed as YAML",
            )
        else:
            print(
                "scalars: uv not installed, frontmatter not parsed as YAML",
                file=sys.stderr,
            )
        return
    rules = sorted((REPO / ".claude" / "rules").glob("*.md"))
    files = doc_files() + repo_skill_files() + output_style_files() + rules
    r = subprocess.run(
        [uv, "run", "--quiet", "--script", str(SCRIPT)],
        input="\n".join(rel(p) for p in files),
        cwd=REPO, capture_output=True, text=True, encoding="utf-8", timeout=120,
    )  # fmt: skip
    for line in r.stdout.splitlines():
        where, _, problem = line.partition(": ")
        fail(where, f"frontmatter is not valid YAML: {problem}")
    if r.returncode not in (0, 1) or (r.returncode == 1 and not r.stdout.strip()):
        fail(SCRIPT.name, f"exited {r.returncode}: {r.stderr.strip()[-300:]}")


def check() -> None:
    _parses_as_yaml()
    for path in doc_files() + repo_skill_files():
        text = path.read_text(encoding="utf-8")
        if not text.startswith("---"):
            continue
        lines = text.splitlines()
        end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
        for line in lines[1 : end or 1]:
            m = re.match(r"^([A-Za-z0-9_-]+):[ \t]*(.*)$", line)
            if not m:
                continue
            key, value = m.group(1), m.group(2).strip()
            if key == "description":
                if value != ">-":
                    fail(
                        rel(path),
                        "'description' must use the folded block scalar '>-' "
                        f"(found {value[:12]!r}...) - see .claude/rules/decision-frontmatter-scalars.md",
                    )
            elif value and not value.startswith(("'", '"', ">", "|")) and ": " in value:
                fail(
                    rel(path),
                    f"'{key}' is an unquoted scalar containing ': ' - quote it",
                )


if __name__ == "__main__":
    sys.exit(main(check))
