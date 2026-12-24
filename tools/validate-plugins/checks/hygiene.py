"""hygiene: no invisible Unicode and no personal absolute path in tracked text; every skill and
agent is named in backticks in its plugin README and linked in docs/CATALOG.md."""

from __future__ import annotations

from pathlib import Path
import re
import subprocess
import sys

from common import REPO, doc_files, fail, main, plugin_dirs, rel

INVISIBLE_PAT = re.compile("[\\u200b-\\u200f\\u202a-\\u202e\\u2060-\\u2064\\ufeff]")
# A separator repeats because JSON and source strings double each backslash.
USER_PATH_PAT = re.compile(
    r"[A-Za-z]:[\\/]+Users[\\/]+\w|/Users/\w|/home/\w|[A-Za-z]--Users-\w"
)
HYGIENE_ROOTS = (
    "plugins",
    "docs",
    "tools",
    ".claude",
    ".github",
)
HYGIENE_SUFFIXES = {
    ".md",
    ".json",
    ".py",
    ".sh",
    ".ps1",
    ".yml",
    ".yaml",
    ".html",
    ".txt",
    ".ts",
    ".tsx",
    ".js",
    ".cjs",
    ".mjs",
    ".css",
    ".toml",
}


def committable_files() -> list[Path]:
    """Tracked files plus new ones git would accept, so git-ignored output never fails the gate."""
    listed = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=REPO,
        check=True,
    ).stdout
    return [REPO / name for name in listed.split("\0") if name]


def text_files() -> list[Path]:
    """The committable text files under HYGIENE_ROOTS, and the root Markdown files."""
    return [
        p
        for p in committable_files()
        if p.is_file()
        and p.suffix in HYGIENE_SUFFIXES
        and (
            p.parent == REPO
            and p.suffix == ".md"
            or p.relative_to(REPO).parts[0] in HYGIENE_ROOTS
        )
    ]


def check() -> None:
    for path in text_files():
        text = path.read_text(encoding="utf-8")
        for n, line in enumerate(text.splitlines(), 1):
            if m := INVISIBLE_PAT.search(line):
                fail(f"{rel(path)}:{n}", f"invisible character U+{ord(m.group()):04X}")
            if m := USER_PATH_PAT.search(line):
                fail(f"{rel(path)}:{n}", f"personal absolute path '{m.group()}...'")

    for d in plugin_dirs():
        readme = d / "README.md"
        text = readme.read_text(encoding="utf-8") if readme.exists() else ""
        names = [p.name for p in (d / "skills").glob("*") if p.is_dir()]
        names += [p.stem for p in (d / "agents").glob("*.md")]
        for name in sorted(names):
            if f"`{name}`" not in text:
                fail(rel(readme), f"no row names component `{name}`")

    # The link, not the name: a name also turns up in another row's prose.
    catalog = REPO / "docs/CATALOG.md"
    text = catalog.read_text(encoding="utf-8") if catalog.exists() else ""
    for path in doc_files():
        if f"(../{rel(path)})" not in text:
            fail(rel(catalog), f"no row links {rel(path)}")


if __name__ == "__main__":
    sys.exit(main(check))
