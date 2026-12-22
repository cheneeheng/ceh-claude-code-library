#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["pydantic>=2,<3", "pyyaml>=6,<7"]
# ///
"""Find the ceh-* plugins and repo-local skills stale against Claude's per-model prompting guides.

No LLM. Run from anywhere:
`uv run --script .claude/skills/audit-plugin-against-prompting-guides/scripts/detect.py [--write]`.
Prints JSON: the guide slugs new since the last run, the in-use slugs, and every stale plugin.

  1. Fetch the best-practices page and extract every `prompting-claude-<slug>` link.
     Zero links is a hard failure, so a page redesign cannot pass silently.
  2. Diff against known-model-guides.yaml (`--write` saves the union back).
  3. A plugin is stale when `shared-files-checked-against` in its
     `.claude-plugin/prompting-guide-audit.yaml` misses an in-use slug, or a pinned agent/skill's
     resolved model differs from its `edits-accepted-for`.
  4. The repo's own skills in `.claude/skills/` count as one more plugin, `repo-skills`, with its
     state in `.claude/prompting-guide-audit.yaml`.

A malformed state or asset file ends the run with one FAIL line per error.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
import urllib.request
from pathlib import Path

import yaml
from pydantic import ValidationError

SKILL_DIR = Path(__file__).resolve().parents[1]
REPO = SKILL_DIR.parents[2]
ASSETS = SKILL_DIR / "assets"
BASE = "https://platform.claude.com/docs/en/build-with-claude/prompt-engineering"
GUIDES_PAGE = f"{BASE}/claude-prompting-best-practices"
GUIDE_LINK = re.compile(r"/prompt-engineering/prompting-claude-([a-z]+(?:-\d+)+)")
SLUG = re.compile(r"^([a-z]+)-(\d+(?:-\d+)*)$")
KNOWN = ASSETS / "known-model-guides.yaml"
IN_USE = ASSETS / "models-in-use.yaml"
STATE_FILE = ".claude-plugin/prompting-guide-audit.yaml"


def load_state_model():
    """references/prompting-guide-audit-model.py, by path because its name holds hyphens."""
    spec = importlib.util.spec_from_file_location(
        "prompting_guide_audit_model",
        SKILL_DIR / "references/prompting-guide-audit-model.py",
    )
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # pydantic resolves the annotations through it
    spec.loader.exec_module(module)
    return module


STATE = load_state_model()


def guide_url(slug: str) -> str:
    return f"{BASE}/prompting-claude-{slug}"


def fetch_slugs() -> set[str]:
    req = urllib.request.Request(
        GUIDES_PAGE, headers={"User-Agent": "ceh-prompting-guide-audit"}
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        slugs = set(GUIDE_LINK.findall(r.read().decode("utf-8", "replace")))
    if not slugs:
        sys.exit(f"FAIL: no prompting-claude-<slug> links found on {GUIDES_PAGE}")
    return slugs


class Loader(yaml.SafeLoader):
    """SafeLoader that leaves an impossible date as text, so the model can name its key."""

    def timestamp(self, node):
        try:
            return self.construct_yaml_timestamp(node)
        except ValueError:
            return node.value


Loader.add_constructor("tag:yaml.org,2002:timestamp", Loader.timestamp)


def load_yaml(path: Path, shown: str):
    """The file's content, None when it is missing or empty. One that is not YAML ends the run."""
    if not path.exists():
        return None
    try:
        return yaml.load(path.read_text(encoding="utf-8"), Loader)
    except (yaml.YAMLError, ValueError) as e:
        sys.exit(f"FAIL: {shown}: not YAML: {' '.join(str(e).split())}")


def load_known() -> list[str]:
    """known-model-guides.yaml, [] when missing or empty. A bad name ends the run, because the
    state of an audit already billed could not be saved with it."""
    known = load_yaml(KNOWN, KNOWN.name) or []
    if not isinstance(known, list):
        sys.exit(f"FAIL: {KNOWN.name}: not a list of guide names")
    if bad := [s for s in known if not (isinstance(s, str) and SLUG.match(s))]:
        sys.exit(f"FAIL: {KNOWN.name}: not guide names such as opus-5-5: {bad}")
    return known


def version(slug: str) -> tuple[str, tuple[int, ...]]:
    m = SLUG.match(slug)
    if not m:
        return slug, ()
    return m.group(1), tuple(int(n) for n in m.group(2).split("-"))


def resolve(model: str, known: list[str]) -> str | None:
    """Map a model value to a guide slug: a family alias resolves to its newest guide."""
    v = re.sub(r"\[.*\]$", "", model.strip().lower()).removeprefix("claude-")
    v = re.sub(r"-\d{8}$", "", v)
    if v in known:
        return v
    family = [s for s in known if version(s)[0] == v]
    return max(family, key=lambda s: version(s)[1]) if family else None


def in_use(known: list[str]) -> list[str]:
    """models-in-use.yaml entries are slugs or family aliases; absent means every guide."""
    if not IN_USE.exists():
        return sorted(known)
    entries = load_yaml(IN_USE, IN_USE.name) or []
    if not (isinstance(entries, list) and all(isinstance(e, str) for e in entries)):
        sys.exit(f"FAIL: {IN_USE.name}: not a list of guide names or aliases")
    using = sorted({s for e in entries if (s := resolve(e, known))})
    if not using:
        sys.exit(f"FAIL: {IN_USE.name}: no entry matches a known guide: {entries}")
    return using


def plugin_dirs() -> list[Path]:
    """Every plugin under plugins/."""
    return sorted(
        m.parent.parent
        for m in (REPO / "plugins").glob("**/.claude-plugin/plugin.json")
    )


def is_repo_skills(folder: Path) -> bool:
    """Whether `folder` is `.claude`, the root of the repo's own skills. It has no plugin.json."""
    return folder == REPO / ".claude"


def state_path(folder: Path) -> Path:
    return folder / (Path(STATE_FILE).name if is_repo_skills(folder) else STATE_FILE)


def frontmatter_model(path: Path) -> str | None:
    m = re.match(r"---\r?\n(.*?)\r?\n---", path.read_text(encoding="utf-8"), re.S)
    found = m and re.search(r"^model:[ \t]*['\"]?([^'\"\r\n]+)", m.group(1), re.M)
    model = found.group(1).strip() if found else None
    return None if model in (None, "inherit") else model


def pinned_files(plugin_dir: Path) -> dict[str, str]:
    """{plugin-relative path: frontmatter model} for every pinned agent and skill."""
    docs = sorted(plugin_dir.glob("agents/*.md")) + sorted(
        plugin_dir.glob("skills/*/SKILL.md")
    )
    return {
        d.relative_to(plugin_dir).as_posix(): m
        for d in docs
        if (m := frontmatter_model(d))
    }


def load_audit(plugin_dir: Path) -> dict:
    """The plugin's checked state. No file means nothing was checked, a malformed one ends the run."""
    path = state_path(plugin_dir)
    if not path.exists():
        return {"shared-files-checked-against": [], "pinned-files": []}
    shown = path.relative_to(REPO).as_posix()
    audit = load_yaml(path, shown)
    try:
        STATE.MODEL.model_validate(audit)
    except ValidationError as e:
        sys.exit(
            "\n".join(
                f"FAIL: {shown}: {'.'.join(map(str, err['loc'])) or '(top level)'}: {err['msg']}"
                for err in e.errors()
            )
        )
    return audit


def save_audit(plugin_dir: Path, audit: dict) -> None:
    """Write the state. Raises ValidationError, never exits, so one plugin's failure stays its own."""
    STATE.MODEL.model_validate(audit)
    state_path(plugin_dir).write_text(
        yaml.safe_dump(audit, sort_keys=False), encoding="utf-8", newline="\n"
    )


def generation(slug: str, known: list[str]) -> list[str]:
    """`slug` and its same-generation predecessors (opus-5-5 -> opus-5, opus-5-5), oldest first.

    Each guide is a diff from its predecessor, so the newest alone misses what earlier point
    releases of its generation introduced. Older generations are skipped as superseded.
    """
    family, top = version(slug)
    return sorted(
        (
            s
            for s in known
            if version(s)[0] == family
            and version(s)[1][:1] == top[:1]
            and version(s)[1] <= top
        ),
        key=lambda s: version(s)[1],
    )


def guide_chain(accepted: str | None, target: str, known: list[str]) -> list[str]:
    """Guides from just after `accepted` up to `target` in one family, oldest first."""
    family, top = version(target)
    old_family, low = version(accepted) if accepted else (None, ())
    if old_family != family:
        return generation(target, known)
    return sorted(
        (s for s in known if version(s)[0] == family and low < version(s)[1] <= top),
        key=lambda s: version(s)[1],
    )


def plugin_state(
    plugin_dir: Path, known: list[str], using: list[str], force: bool = False
) -> dict:
    """State of one plugin.

    `missing`: in-use slugs not yet checked, the audit trigger. `guides`: those slugs with their
    same-generation predecessors, minus what is checked, the guides to act on. `other-guides`: the
    in-use generations of the other families, which a shared-file change must not hurt. `force`
    ignores what was checked and proposes edits again for pinned files whose last proposal is still
    unreviewed. `audited`: the folder a run is pointed at, `path` except for the repo's own skills:
    `.claude` also holds rules and, in the main checkout, worktrees, full copies of the repo.
    """
    audit = load_audit(plugin_dir)
    recorded = {p["file"]: p for p in audit["pinned-files"]}
    checked = set() if force else set(audit["shared-files-checked-against"])
    missing = [s for s in using if s not in checked]
    guides = {g for s in missing for g in generation(s, known)} - checked
    stale_families = {version(s)[0] for s in missing}
    others = {
        g
        for s in using
        if version(s)[0] not in stale_families
        for g in generation(s, known)
    }
    pinned = []
    for path, model in pinned_files(plugin_dir).items():
        entry = recorded.get(path, {})
        accepted = entry.get("edits-accepted-for")
        target = resolve(model, known)
        proposed = not force and entry.get("edits-proposed-for") == target
        pinned.append(
            {
                "file": path,
                "frontmatter-model": model,
                "target": target,
                "edits-accepted-for": accepted,
                "stale": target is not None and target != accepted and not proposed,
                "chain": guide_chain(accepted, target, known) if target else [],
            }
        )
    path, local = plugin_dir.relative_to(REPO).as_posix(), is_repo_skills(plugin_dir)
    return {
        "plugin": "repo-skills" if local else plugin_dir.name,
        "path": path,
        "audited": f"{path}/skills" if local else path,
        "missing": missing,
        "guides": sorted(guides, key=version),
        "other-guides": sorted(others, key=version),
        "pinned": pinned,
    }


def stale_plugins(known: list[str]) -> list[dict]:
    using = in_use(known)
    folders = plugin_dirs()
    if any((REPO / ".claude/skills").glob("*/SKILL.md")):
        folders.append(REPO / ".claude")
    states = [plugin_state(d, known, using) for d in folders]
    return [s for s in states if s["missing"] or any(p["stale"] for p in s["pinned"])]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument(
        "--write", action="store_true", help="save new slugs to known-model-guides.yaml"
    )
    args = ap.parse_args()

    known = load_known()
    fetched = fetch_slugs()
    new = sorted(fetched - set(known))
    known = sorted(fetched | set(known), key=lambda s: version(s))
    report = {"new-guides": new, "in-use": in_use(known), "stale": stale_plugins(known)}
    # Last, so a malformed state file ends the run with the known guides unchanged.
    if args.write and new:
        KNOWN.write_text(yaml.safe_dump(known), encoding="utf-8", newline="\n")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
