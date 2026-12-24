# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6,<7"]
# ///
"""Parse the frontmatter of each Markdown file named on stdin, one path per line, as YAML.

Prints one `<path>: <problem>` line per block that is unclosed, does not parse, or is not a set of
keys, and exits 1 when there is any. Run through uv by checks/scalars.py, which is stdlib-only.
"""

from __future__ import annotations

import sys
from pathlib import Path

import yaml


def problem(text: str) -> str | None:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    end = next((i for i, line in enumerate(lines[1:], 1) if line.strip() == "---"), 0)
    if not end:
        return "no closing '---'"
    try:
        data = yaml.safe_load("\n".join(lines[1:end]))
    except yaml.MarkedYAMLError as e:
        # The mark counts from 0 inside the block, which starts on the file's second line.
        line = f"line {e.problem_mark.line + 2}: " if e.problem_mark else ""
        return f"{line}{e.problem}"
    except yaml.YAMLError as e:
        return " ".join(str(e).split())
    return None if isinstance(data, dict) else "not a set of keys"


found = False
for name in sys.stdin.read().splitlines():
    if message := problem(Path(name).read_text(encoding="utf-8")):
        found = True
        print(f"{name}: {message}")
sys.exit(found)
