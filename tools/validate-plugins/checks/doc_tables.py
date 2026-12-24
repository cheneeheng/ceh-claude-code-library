"""doc-tables: three hand-kept tables match what they describe.

- docs/ENVIRONMENT_VARIABLES.md: every variable a plugin's script or mod reads has a row that names
  the plugin and the file, and every row's variable is read there, or named by a skill or agent of
  that plugin when only prose reads it. The CEH_ARTIFACT_CHECK row lists every format the hook checks.
- docs/PLUGIN_DEPENDENCIES.md: the graph and the Edge evidence table hold exactly the edges the
  plugin.json files declare.
- the stage tables of docs/VISION.md, README.md and docs/STRATEGY.md name the same plugins per stage
  (STRATEGY.md holds only the four route stages), and every plugin has a stage.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from common import REPO, fail, main, plugin_deps, plugin_dirs

ENV_DOC = "docs/ENVIRONMENT_VARIABLES.md"
DEPS_DOC = "docs/PLUGIN_DEPENDENCIES.md"
STAGE_DOCS = ("docs/VISION.md", "README.md", "docs/STRATEGY.md")
ROUTE = {"Shape", "Build", "Prove", "Tell"}

# A CEH_ name anywhere in the code counts, because some scripts build or pass the name instead of
# giving it to os.environ directly.
READS = {
    ".py": r"""(?:environ(?:\.get\(|\[)|getenv\()\s*["']([A-Z][A-Z0-9_]*)["']"""
    r"""|["']([A-Z][A-Z0-9_]*)["'] (?:not )?in os\.environ|\b(CEH_[A-Z0-9_]*[A-Z0-9])\b""",
    ".tsx": r"""\benv(?:\.get\(['"]|\.)([A-Z][A-Z0-9_]*)|\b(CEH_[A-Z0-9_]*[A-Z0-9])\b""",
    ".sh": r"\$\{?([A-Z][A-Z0-9_]*)",
}
# bulk-read-guard.py reads f"CEH_{old}" for the old names it lists.
BUILT_NAME = re.compile(r"""["'](?!CEH_)([A-Z]+(?:_[A-Z0-9]+)+)["']""")
SH_ASSIGNED = re.compile(
    r"^\s*(?:(?:local|export|readonly)\s+|for\s+)?([A-Z][A-Z0-9_]*)(?:\+?=|\s+in\s)",
    re.M,
)
SH_BUILTIN = {"BASH_SOURCE", "PIPESTATUS", "OSTYPE", "PWD", "HOME", "PATH", "IFS"}
# The mod files a hooks.json `modules` entry loads end in .tsx, a hook or skill script in .py or .sh.
CODE_GLOBS = ("scripts/*", "hooks/*.tsx", "skills/*/scripts/*")


def env_reads(path: Path) -> set[str]:
    pattern = READS.get(path.suffix)
    if pattern is None:
        return set()
    text = path.read_text(encoding="utf-8")
    names = {next(filter(None, m.groups())) for m in re.finditer(pattern, text)}
    if 'f"CEH_{' in text:
        names |= {f"CEH_{n}" for n in BUILT_NAME.findall(text) if n not in names}
    if path.suffix == ".sh":
        names -= set(SH_ASSIGNED.findall(text)) | SH_BUILTIN
    return names


def read(doc: str) -> str:
    path = REPO / doc
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def rows(text: str, first_header: str) -> list[list[str]]:
    """The cells of each body row of the first table whose first header cell is `first_header`."""
    table: list[list[str]] = []
    inside = False
    for line in text.splitlines():
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", line)[1:-1]]
        if not inside:
            inside = bool(cells) and cells[0] == first_header
        elif not cells:
            break
        elif not re.fullmatch(r"[-:]+", cells[0]):
            table.append(cells)
    return table


def plugins_in(text: str) -> set[str]:
    return set(re.findall(r"`(ceh-[a-z0-9-]+)`", text))


def check_env() -> None:
    documented: dict[tuple[str, str], str] = {}
    # The formats the artifact hook checks: those with a model in a plugin that ships the hook.
    checked = {
        name
        for d in plugin_dirs()
        if (d / "scripts/artifact-render-hook.py").is_file()
        for model in d.glob("skills/*/references/*-model.py")
        for name in re.findall(
            r"""["']([a-z-]+/v\d+)["']""", model.read_text(encoding="utf-8")
        )
    }
    for cells in rows(read(ENV_DOC), "Variable"):
        if cells[0] == "`CEH_ARTIFACT_CHECK`":
            listed = set(re.findall(r"`([a-z-]+/v\d+)`", cells[-1]))
            for name in sorted(checked - listed):
                fail(ENV_DOC, f"CEH_ARTIFACT_CHECK: the row leaves out {name}")
            for name in sorted(listed - checked):
                fail(ENV_DOC, f"CEH_ARTIFACT_CHECK: no model checks {name}")
        for var in re.findall(r"`([A-Z][A-Z0-9_]*)`", cells[0]):
            for plugin in plugins_in(cells[1]):
                documented[plugin, var] = cells[2]

    found: set[tuple[str, str]] = set()
    for d in plugin_dirs():
        for path in sorted(p for g in CODE_GLOBS for p in d.glob(g) if p.is_file()):
            for var in sorted(env_reads(path)):
                found.add((d.name, var))
                cell = documented.get((d.name, var))
                if cell is None:
                    fail(
                        ENV_DOC, f"no row gives {var} to {d.name}, read by {path.name}"
                    )
                elif path.name not in cell and "every hook script" not in cell:
                    fail(
                        ENV_DOC,
                        f"{var}: Read by does not name {d.name}'s {path.name}",
                    )
        prose = "\n".join(
            p.read_text(encoding="utf-8")
            for g in ("skills/*/SKILL.md", "agents/*.md")
            for p in d.glob(g)
        )
        found |= {
            key for key in documented if key[0] == d.name and f"`{key[1]}`" in prose
        }
    for plugin, var in sorted(documented.keys() - found):
        fail(ENV_DOC, f"{var}: nothing in {plugin} reads it")


def check_deps() -> None:
    text = read(DEPS_DOC)
    declared = {(a, b) for a, targets in plugin_deps().items() for b in targets}
    graph = {
        (a, b)
        for a, targets in re.findall(r"^(ceh-[a-z0-9-]+) +──► (.+)$", text, re.M)
        for b in re.findall(r"ceh-[a-z0-9-]+", targets)
    }
    evidence = {
        tuple(re.findall(r"`(ceh-[a-z0-9-]+)`", cells[0]))
        for cells in rows(text, "Edge")
    }
    for name, edges in (("graph", graph), ("Edge evidence table", evidence)):
        for edge in sorted(declared - edges):
            fail(DEPS_DOC, f"{name} lacks {' -> '.join(edge)}")
        for edge in sorted(edges - declared):
            fail(
                DEPS_DOC,
                f"{name} has {' -> '.join(edge)}, which no plugin.json declares",
            )


def check_stages() -> None:
    tables = {
        doc: {cells[0]: plugins_in(cells[-1]) for cells in rows(read(doc), "Stage")}
        for doc in STAGE_DOCS
    }
    vision = tables["docs/VISION.md"]
    for doc in STAGE_DOCS[1:]:
        want = vision
        if doc == "docs/STRATEGY.md":
            want = {stage: names for stage, names in vision.items() if stage in ROUTE}
        for stage in sorted(want.keys() | tables[doc].keys()):
            ours, theirs = tables[doc].get(stage), want.get(stage)
            if ours != theirs:
                fail(
                    doc,
                    f"stage {stage}: {sorted(ours or ())} differ from docs/VISION.md {sorted(theirs or ())}",
                )
    placed = set().union(*vision.values())
    names = {d.name for d in plugin_dirs()}
    for name in sorted(names - placed):
        fail("docs/VISION.md", f"no stage names {name}")
    for name in sorted(placed - names):
        fail("docs/VISION.md", f"the stage table names {name}, which is no plugin")


def check() -> None:
    check_env()
    check_deps()
    check_stages()


if __name__ == "__main__":
    sys.exit(main(check))
