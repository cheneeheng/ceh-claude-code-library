"""templates: every output template declares its versioned schema, is cited by its plugin, and has
a cited schema file beside it; a template several skills hold is named by the SKILL.md of each,
because a skill that only reads a format carries no template; a skill whose Output section names a
saved file cites a template, and a skill citing a template does not disallow Edit or Write.
A repo-local skill folder is held to the same, except for a starter template, one that opens a
TEMPLATE-GUIDANCE comment: it starts a file this repo ships, not one a skill saves.
That copies match is the `copies` check's job."""

from __future__ import annotations

import re
import sys
from collections import defaultdict

from common import (
    fail,
    main,
    plugin_dirs,
    rel,
    repo_skill_dirs,
    repo_skill_files,
    skill_files,
)
from keys import TEMPLATE_MARKER

# `schema: <name>/v<N>` is the template's first frontmatter key, or a YAML template's first key.
SCHEMA_PAT = re.compile(r"^schema: ([a-z0-9]+(?:-[a-z0-9]+)*)/v([1-9]\d*)$")
SUFFIXES = (".template.md", ".template.yaml")
# The schema explaining a template: references/<name>-schema.md, a sibling of its assets/ folder.
SCHEMA_SUFFIX = "-schema.md"
# A template holds placeholders, not explanation: a placeholder that is not a `a | b` choice stays
# short, and frontmatter carries no `# comment`. The explanation lives in the schema.
LONG_PLACEHOLDER_PAT = re.compile(r"<[^<>|]{31,}>")
YAML_COMMENT_PAT = re.compile(r"^[a-z_]+: .* #", re.M)
# A saved file in an Output section: a path under .agents_workspace/ or product/ with an extension.
SAVED_FILE_PAT = re.compile(
    r"(?:\.agents_workspace|product)/[^`\s]*\.(?:md|ya?ml|json)"
)
# A skill that fills a template saves a file, so its frontmatter may not take away the tools that
# write it: loading write-code-review once retracted Edit and Write mid-save
# (fix/20261126-105801-code-review-save).
DISALLOWED_WRITE_PAT = re.compile(r"^disallowed-tools:.*\b(?:Edit|Write)\b", re.M)


def schema_line(text: str, yaml: bool) -> str:
    lines = text.splitlines()
    if yaml:
        return lines[0] if lines else ""
    return lines[1] if len(lines) > 1 and lines[0] == "---" else ""


def output_section(text: str) -> str:
    m = re.search(r"^## Output\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1) if m else ""


def check() -> None:
    repo_dirs = repo_skill_dirs()
    holders = defaultdict(list)
    for d in plugin_dirs() + repo_dirs:
        templates = sorted(t for s in SUFFIXES for t in d.rglob("*" + s))
        cited = "\n".join(
            p.read_text(encoding="utf-8")
            for p in d.rglob("*.md")
            if not p.name.endswith(SUFFIXES)
        )
        for t in templates:
            where = rel(t)
            suffix = next(s for s in SUFFIXES if t.name.endswith(s))
            stem = t.name[: -len(suffix)]
            body = t.read_text(encoding="utf-8")
            if d in repo_dirs and TEMPLATE_MARKER in body:
                continue
            holders[t.name].append(t)
            for bad in LONG_PLACEHOLDER_PAT.findall(body) + YAML_COMMENT_PAT.findall(
                body
            ):
                fail(where, f"explanation '{bad}' belongs in its schema file")
            if "<!--" in body:
                fail(where, "comments belong in its schema file")
            m = SCHEMA_PAT.match(schema_line(body, suffix == ".template.yaml"))
            if not m:
                fail(where, f"must open with 'schema: {stem}/v<N>'")
            elif m.group(1) != stem:
                fail(where, f"schema name '{m.group(1)}' != file name '{stem}'")
            if t.parent.name != "assets":
                fail(where, "templates live in an assets/ folder")
            if t.name not in cited:
                fail(where, "no skill, agent, or reference file in its plugin cites it")
            schema = t.parent.parent / "references" / (stem + SCHEMA_SUFFIX)
            if not schema.is_file():
                fail(where, f"no schema file {rel(schema)}")
                continue
            if t.name not in schema.read_text(encoding="utf-8"):
                fail(rel(schema), f"does not name its template {t.name}")
            if schema.name not in cited.replace(schema.read_text(encoding="utf-8"), ""):
                fail(
                    rel(schema),
                    "no skill, agent, or other reference file in its plugin cites it",
                )

    for name, held in holders.items():
        # The lookbehind keeps business-plan.template.yaml from counting as plan.template.yaml.
        named = re.compile(r"(?<![\w-])" + re.escape(name))
        for t in held if len(held) > 1 else []:
            skill = t.parent.parent / "SKILL.md"
            if not (
                skill.is_file() and named.search(skill.read_text(encoding="utf-8"))
            ):
                fail(
                    rel(t),
                    "held by several skills and not named by this SKILL.md: a skill that only "
                    "reads the format carries no template",
                )

    for skill in skill_files() + repo_skill_files():
        text = skill.read_text(encoding="utf-8")
        saved = SAVED_FILE_PAT.search(output_section(text))
        if saved and not any(s in text for s in SUFFIXES):
            fail(rel(skill), f"Output names '{saved.group()}' but cites no template")
        frontmatter = text.split("---", 2)[1] if text.startswith("---") else ""
        if any(s in text for s in SUFFIXES) and DISALLOWED_WRITE_PAT.search(
            frontmatter
        ):
            fail(rel(skill), "cites a template it saves but disallows Edit or Write")


if __name__ == "__main__":
    sys.exit(main(check))
