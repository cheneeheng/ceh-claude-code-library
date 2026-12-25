"""Helpers shared by every check: repo paths, the error collector, frontmatter and manifest readers.

Each check module defines `check()`, which records problems with `fail(where, msg)`. `validate.py`
runs them all. A check also runs alone: `python tools/validate-plugins/checks/<name>.py`.
"""

from __future__ import annotations

import functools
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Callable

REPO = Path(__file__).resolve().parents[3]
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
# Claude Code cuts description plus when_to_use at 1,536 characters (skillListingMaxDescChars), and
# the open Agent Skills format allows 1,024. The repo budget is lower because every description is
# paid for in context on every session that installs the plugin (docs/VISION.md, goal 4), and the
# skill listing drops whole descriptions once it overflows its budget of 1% of the context window,
# the least used skills first.
MAX_DESCRIPTION_LEN = 300
MAX_COMPATIBILITY_LEN = 500

errors: list[str] = []


def find_bash() -> str | None:
    if sys.platform != "win32":
        return shutil.which("bash")
    git = shutil.which("git")
    if not git:
        return None
    directory = Path(git).resolve().parent
    root = directory.parent
    # Git for Windows puts git.exe under cmd/, mingw64/bin/, ucrt64/bin/ or clang64/bin/.
    if root.name in ("mingw64", "mingw32", "ucrt64", "clang64", "clangarm64", "usr"):
        root = root.parent
    for candidate in (
        directory / "bash.exe",
        root / "bin/bash.exe",
        root / "usr/bin/bash.exe",
    ):
        if candidate.is_file():
            return str(candidate)
    return None


def check_bash() -> str | None:
    bash = find_bash()
    if bash:
        print(f"Bash checks: {bash}", file=sys.stderr)
    elif os.environ.get("CI"):
        fail("bash", "Git Bash (Windows) or bash (macOS/Linux) is required in CI")
    else:
        print(
            "Bash checks skipped: Git Bash (Windows) or bash (macOS/Linux) not found",
            file=sys.stderr,
        )
    return bash


def fail(where: str, msg: str) -> None:
    errors.append(f"{where}: {msg}")


def rel(p: Path) -> str:
    try:
        return str(p.relative_to(REPO)).replace("\\", "/")
    except ValueError:
        return str(p)


def run_check(check: Callable[[], None]) -> list[str]:
    """Run one check on a clean collector and return the problems it recorded. A command past its
    time limit is one of them, so it never costs the other checks their results."""
    errors.clear()
    try:
        check()
    except subprocess.TimeoutExpired as e:
        fail("time limit", f"{e}, so the rest of this check did not run")
    return list(errors)


def report(results: dict[str, list[str]]) -> int:
    """Print the problems grouped by check name. Return the process exit code."""
    total = sum(len(found) for found in results.values())
    if not total:
        names = (
            "all plugin checks" if len(results) > 1 else f"{next(iter(results))} check"
        )
        print(f"OK: {names} passed")
        return 0
    print(f"FAIL: {total} problem(s) found")
    for name, found in results.items():
        if found:
            print(f"\n[{name}]")
            for e in found:
                print(f"  - {e}")
    return 1


def main(check: Callable[[], None]) -> int:
    """Entry point for running one check module on its own."""
    return report({Path(sys.argv[0]).stem.replace("_", "-"): run_check(check)})


@functools.lru_cache(maxsize=None)
def _unignored_dirs(repo: Path) -> frozenset[str] | None:
    """`plugins/<group>/<plugin>` and `.claude/skills/<skill>` of every file git tracks or would
    track, or None without git."""
    try:
        out = subprocess.run(
            [
                "git",
                "-C",
                str(repo),
                "ls-files",
                "-co",
                "--exclude-standard",
                "--",
                "plugins",
                ".claude/skills",
            ],
            capture_output=True,
            text=True,
            check=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError):
        return None
    return frozenset("/".join(line.split("/")[:3]) for line in out.splitlines())


def _unignored(pattern: str) -> list[Path]:
    """The folders matching `pattern`, skipping one whose files git all ignores, such as the
    `__pycache__` a branch switch leaves behind (fix/20261126-122800-validator-plugin-folders)."""
    dirs = sorted(p for p in REPO.glob(pattern) if p.is_dir())
    kept = _unignored_dirs(REPO)
    if kept is None:  # less-code: without git every folder counts, as before
        return dirs
    return [p for p in dirs if p.relative_to(REPO).as_posix() in kept]


def plugin_dirs() -> list[Path]:
    """Every plugin folder."""
    return _unignored("plugins/*/ceh-*")


def repo_skill_dirs() -> list[Path]:
    """Every repo-local skill folder. A check that walks folders starts from these, never from
    `.claude/`, which holds worktrees, full copies of the repo, in the main checkout."""
    return _unignored(".claude/skills/*")


def repo_skill_files() -> list[Path]:
    return [p for d in repo_skill_dirs() if (p := d / "SKILL.md").is_file()]


def skill_files() -> list[Path]:
    """Every plugin skill. The repo-local ones are `repo_skill_files()`."""
    return [p for d in plugin_dirs() for p in sorted((d / "skills").glob("*/SKILL.md"))]


def agent_files() -> list[Path]:
    return [p for d in plugin_dirs() for p in sorted((d / "agents").glob("*.md"))]


def doc_files() -> list[Path]:
    """Every plugin skill and agent file."""
    return skill_files() + agent_files()


def output_style_files() -> list[Path]:
    return sorted(p for d in plugin_dirs() for p in (d / "output-styles").glob("*.md"))


def parse_frontmatter(path: Path) -> dict[str, str] | None:
    """Return top-level scalar keys from the leading `---` YAML block.

    Minimal parser: enough to read `name`/`description` (inline or block scalar).
    Returns None if the file has no frontmatter block.
    """
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return None
    lines = text.splitlines()
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
    if end is None:
        return None
    keys: dict[str, str] = {}
    current: str | None = None
    block = False
    for line in lines[1:end]:
        m = re.match(r"^([A-Za-z0-9_-]+):(.*)$", line)
        if m and not line.startswith((" ", "\t")):
            current = m.group(1)
            value = m.group(2).strip()
            block = value in (">", "|", ">-", "|-", ">+", "|+")
            keys[current] = "" if block else value.strip("'\"")
        elif current and block and line.strip():
            keys[current] = (keys[current] + " " + line.strip()).strip()
    return keys


def check_name_and_description(
    path: Path, fm: dict[str, str], expected_name: str
) -> None:
    """The frontmatter rules a skill and an agent share: name, description, compatibility."""
    where = rel(path)
    name = fm.get("name")
    if not name:
        fail(where, "frontmatter missing 'name'")
    elif name != expected_name:
        fail(
            where, f"frontmatter name '{name}' != file/directory name '{expected_name}'"
        )
    desc = fm.get("description")
    if not desc:
        fail(where, "frontmatter missing 'description'")
    else:
        if len(desc) > MAX_DESCRIPTION_LEN:
            fail(
                where,
                f"description is {len(desc)} chars, exceeds {MAX_DESCRIPTION_LEN} limit",
            )
        # Claude Code shows them as &lt; and &gt;, and the platform guide forbids XML tags.
        if re.search(r"[<>]", desc):
            fail(where, "description holds '<' or '>': write a placeholder as [word]")
    compat = fm.get("compatibility")
    if compat and len(compat) > MAX_COMPATIBILITY_LEN:
        fail(
            where,
            f"compatibility is {len(compat)} chars, exceeds {MAX_COMPATIBILITY_LEN} limit",
        )


def load_json(path: Path, where: str) -> dict | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        fail(where, "file not found")
    except json.JSONDecodeError as e:
        fail(where, f"invalid JSON: {e}")
    return None


def plugin_versions() -> dict[str, str]:
    """{plugin name: version} from every readable plugin.json. Silent: `manifests` reports faults."""
    out: dict[str, str] = {}
    for d in plugin_dirs():
        try:
            data = json.loads((d / ".claude-plugin/plugin.json").read_text("utf-8"))
        except (OSError, ValueError):
            continue
        if data.get("name") and data.get("version"):
            out[data["name"]] = str(data["version"])
    return out


def plugin_deps() -> dict[str, list[str]]:
    """{plugin: [dependency names]}. Accepts bare strings or {"name": ...} objects."""
    out: dict[str, list[str]] = {}
    for d in plugin_dirs():
        data = load_json(d / ".claude-plugin/plugin.json", rel(d)) or {}
        names = []
        for dep in data.get("dependencies", []):
            names.append(dep["name"] if isinstance(dep, dict) else dep)
        out[d.name] = names
    return out


def known_components() -> set[str]:
    comps: set[str] = set()
    for d in plugin_dirs():
        for skill_dir in (d / "skills").glob("*"):
            if (skill_dir / "SKILL.md").exists():
                comps.add(f"{d.name}:{skill_dir.name}")
        for agent in (d / "agents").glob("*.md"):
            comps.add(f"{d.name}:{agent.stem}")
            fm = parse_frontmatter(agent)
            if fm and fm.get("name"):
                comps.add(f"{d.name}:{fm['name']}")
    return comps
