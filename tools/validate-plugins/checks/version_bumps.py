"""version-bumps: a plugin changed since the merge base with origin/main has a higher version than
origin/main has now, so a forgotten bump, or a number another branch took first, fails."""

from __future__ import annotations

import json
import os
import subprocess
import sys

from common import REPO, SEMVER, fail, main, plugin_dirs, plugin_versions, rel

BASE = "origin/main"
# The audit skill writes this file without a bump, since no user reads it.
NO_BUMP = ".claude-plugin/prompting-guide-audit.yaml"


def git(*args: str) -> str | None:
    """The output of a git command, or None when it fails."""
    r = subprocess.run(
        ["git", *args], capture_output=True, text=True, encoding="utf-8", cwd=REPO
    )
    return r.stdout if r.returncode == 0 else None


def check() -> None:
    fork = git("merge-base", "HEAD", BASE)
    if fork is None:
        if os.environ.get("CI"):
            fail("git", f"no merge base with {BASE}: check out the full history")
        else:
            print(f"Version bump check skipped: no {BASE}", file=sys.stderr)
        return

    def names(*args: str) -> set[str]:
        return {f for f in (git(*args, "-z") or "").split("\0") if f}

    # --no-renames: a file moved to another plugin also changes the plugin it left.
    diff = ("diff", "--name-only", "--no-renames")
    # Against the tip too: in an uncommitted merge, main's own changes also differ from the fork.
    changed = names(*diff, fork.strip()) & names(*diff, BASE)
    changed |= names("ls-files", "--others", "--exclude-standard")

    versions = plugin_versions()
    for d in plugin_dirs():
        root = rel(d)
        if not any(
            f.startswith(f"{root}/") and f != f"{root}/{NO_BUMP}" for f in changed
        ):
            continue
        # The tip of main, not the fork: git merges two equal bumps without a conflict.
        manifest = git("show", f"{BASE}:{root}/.claude-plugin/plugin.json")
        if manifest is None:  # a new plugin
            continue
        old, now = json.loads(manifest)["version"], versions.get(d.name, "")
        if not SEMVER.match(now):  # `manifests` reports it
            continue
        if [int(n) for n in now.split(".")] <= [int(n) for n in old.split(".")]:
            fail(
                root,
                f"changed, but version {now} is not above the {old} on {BASE}: "
                f"run bump_version.py {d.name} <major|minor|patch>",
            )


if __name__ == "__main__":
    sys.exit(main(check))
