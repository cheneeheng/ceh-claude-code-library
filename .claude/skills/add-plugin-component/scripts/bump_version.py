#!/usr/bin/env python3
"""Bump one plugin's version in plugin.json, marketplace.json and docs/PLUGIN_VERSIONS.md.

    python bump_version.py ceh-testing patch

Run it once per changed plugin, at commit time. A second run bumps again, which is what a branch
needs after it merged a main that took its number. All three files are worked out before any is
written, so a failure changes none. The CHANGELOG.md row stays a hand edit, and is printed.
"""

from __future__ import annotations

import argparse
import datetime
import re
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[4]
LEVELS = ("major", "minor", "patch")


def replace(path: Path, pattern: str, new: str) -> str:
    """The file's text with the one match of `pattern` replaced, or exit naming the file."""
    text, count = re.subn(
        pattern, new, path.read_bytes().decode("utf-8"), count=1, flags=re.M
    )
    if not count:
        sys.exit(f"error: no version to replace in {path}, nothing was written")
    return text


def main(argv: list[str]) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("plugin", help="plugin name, such as ceh-testing")
    parser.add_argument("level", choices=LEVELS)
    args = parser.parse_args(argv)

    manifest = REPO / f"plugins/standalone/{args.plugin}/.claude-plugin/plugin.json"
    if not manifest.is_file():
        sys.exit(f"error: no plugin at {manifest}")
    found = re.search(
        r'^  "version": "(\d+)\.(\d+)\.(\d+)"', manifest.read_text("utf-8"), re.M
    )
    if not found:
        sys.exit(f"error: no X.Y.Z version in {manifest}")
    numbers = [int(n) for n in found.groups()]
    at = LEVELS.index(args.level)
    new = ".".join(map(str, [*numbers[:at], numbers[at] + 1, 0, 0][:3]))

    name, today = re.escape(args.plugin), datetime.date.today()
    marketplace = REPO / ".claude-plugin/marketplace.json"
    table = REPO / "docs/PLUGIN_VERSIONS.md"
    texts = {
        manifest: replace(manifest, r'^(  "version": ")[^"]+', rf"\g<1>{new}"),
        # [^{}] keeps the match inside this plugin's own entry.
        marketplace: replace(
            marketplace,
            rf'("name": "{name}",[^{{}}]*?"version": ")[^"]+',
            rf"\g<1>{new}",
        ),
        table: replace(
            table,
            rf"^(\| `{name}` +\| )[\d.]+ *( \| `)[\d-]+",
            rf"\g<1>{new:<7}\g<2>{today}",
        ),
    }
    for path, text in texts.items():
        path.write_bytes(text.encode("utf-8"))
    print(f"{args.plugin} {'.'.join(map(str, numbers))} -> {new}")
    print(
        f"Add to CHANGELOG.md, `## {today}`, Plugin versions: | `{args.plugin}` | {new} |"
    )


if __name__ == "__main__":
    main(sys.argv[1:])
