"""invocations: every `Invoke the Skill tool with skill="X"` resolves, is in-plugin or in a declared
dependency, and does not set `disable-model-invocation: true`. A repo-local skill has no plugin.json
to declare a dependency in, so it may call only another repo-local skill."""

from __future__ import annotations

import re
import sys

from common import (
    REPO,
    doc_files,
    fail,
    known_components,
    main,
    parse_frontmatter,
    plugin_deps,
    plugin_dirs,
    rel,
    repo_skill_files,
)

INVOKE_PAT = re.compile(r'Invoke the Skill tool with skill="([^"]+)"')


def check_repo_skills() -> None:
    skills = {p.parent.name: parse_frontmatter(p) or {} for p in repo_skill_files()}
    for doc in repo_skill_files():
        for ref in dict.fromkeys(INVOKE_PAT.findall(doc.read_text(encoding="utf-8"))):
            if "<" in ref or ref == "...":
                continue  # the syntax add-plugin-component teaches, not a call
            if ref not in skills:
                fail(
                    rel(doc),
                    f"invocation target '{ref}' is not a repo-local skill - "
                    "write a plugin's skill as a bare name",
                )
            elif skills[ref].get("disable-model-invocation", "").lower() == "true":
                fail(
                    rel(doc),
                    f"invokes '{ref}', which sets disable-model-invocation: true",
                )


def check() -> None:
    check_repo_skills()
    comps = known_components()
    deps = plugin_deps()
    skill_fm: dict[str, dict[str, str]] = {}
    for d in plugin_dirs():
        for skill_dir in (d / "skills").glob("*"):
            if (skill_dir / "SKILL.md").exists():
                skill_fm[f"{d.name}:{skill_dir.name}"] = (
                    parse_frontmatter(skill_dir / "SKILL.md") or {}
                )

    def reachable(root: str) -> set[str]:
        seen, stack = {root}, [root]
        while stack:
            for t in deps.get(stack.pop(), []):
                if t not in seen:
                    seen.add(t)
                    stack.append(t)
        return seen

    for doc in doc_files():
        where = rel(doc)
        source = doc.relative_to(REPO / "plugins").parts[1]
        allowed = reachable(source)
        for ref in dict.fromkeys(INVOKE_PAT.findall(doc.read_text(encoding="utf-8"))):
            if ref not in comps:
                fail(where, f"invocation target '{ref}' does not resolve")
                continue
            target = ref.split(":", 1)[0]
            if target not in allowed:
                fail(
                    where,
                    f"invokes '{ref}' but '{source}' does not depend on '{target}'",
                )
            if (
                str(skill_fm.get(ref, {}).get("disable-model-invocation", "")).lower()
                == "true"
            ):
                fail(
                    where, f"invokes '{ref}', which sets disable-model-invocation: true"
                )


if __name__ == "__main__":
    sys.exit(main(check))
