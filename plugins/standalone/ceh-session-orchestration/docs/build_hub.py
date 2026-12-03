"""Build the test hubs of the hub live check beside this file. See CHECKLIST.md.

The hubs are built beside this file, so copy it with CHECKLIST.md to a new folder outside every
git repository first. Never run it here.

Run by the user on Windows on 2026-12-03. Linux and macOS are not run.
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def git(cwd, *args):
    command = ["git", *args]
    try:
        done = subprocess.run(
            command,
            cwd=cwd,
            capture_output=True,
            text=True,
            errors="replace",
            timeout=60,
        )
    except subprocess.TimeoutExpired:
        sys.exit(f"FAILED (timeout) in {cwd}: {' '.join(command)}")
    if done.returncode != 0:
        sys.exit(
            f"FAILED ({done.returncode}) in {cwd}: {' '.join(command)}\n{done.stderr}"
        )
    return done.stdout.strip()


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def init(folder):
    folder.mkdir(parents=True, exist_ok=True)
    git(folder, "init", "-b", "main")
    git(folder, "config", "user.name", "Hub Check")
    git(folder, "config", "user.email", "hub-check@example.invalid")
    git(folder, "config", "commit.gpgsign", "false")


def commit(folder, message):
    git(folder, "add", "-A")
    git(folder, "commit", "-m", message)


def add_remote(folder, name):
    bare = ROOT / "remotes" / f"{name}.git"
    bare.mkdir(parents=True)
    git(bare, "init", "--bare", "-b", "main")
    git(folder, "remote", "add", "origin", bare.as_posix())
    git(folder, "push", "-u", "origin", "main")
    git(folder, "remote", "set-head", "origin", "-a")
    head = git(folder, "symbolic-ref", "--short", "refs/remotes/origin/HEAD")
    if head != "origin/main":
        sys.exit(f"FAILED: origin HEAD of {folder} is {head!r}, expected 'origin/main'")
    print(f"ok  {folder.relative_to(ROOT).as_posix():14} origin HEAD {head}")


def nested(folder, name, ignore=""):
    init(folder)
    write(folder / f"{name}.txt", f"This is repository {name}.\n")
    if ignore:
        write(folder / ".gitignore", ignore)
    commit(folder, f"chore: start {name}")
    add_remote(folder, name)


def main():
    existing = [n for n in ("hub-plain", "hub-git", "remotes") if (ROOT / n).exists()]
    if existing:
        sys.exit(
            f"STOPPED: already exists beside this script: {', '.join(existing)}. "
            "Nothing was changed. Remove or rename these folders yourself, then run again."
        )

    plain = ROOT / "hub-plain"
    write(
        plain / ".claude" / "rules" / "x.md",
        "# Hub test rule\n\nThe purple giraffe rule: this sentence comes from the hub's x.md.\n",
    )
    nested(plain / "a", "a", ignore=".agents_workspace/\n")
    nested(plain / "b", "b")

    workspace = plain / "a" / ".agents_workspace"
    init(workspace)
    write(
        workspace / "product" / "plan" / "20260101-000000-hub-check-plan.md",
        "# Hub check plan\n\nAdd one line to a.txt.\n",
    )
    commit(workspace, "docs: add a test plan")

    hub = ROOT / "hub-git"
    init(hub)
    write(hub / "hub.txt", "This is the git hub.\n")
    write(hub / ".gitignore", "c/\n")
    commit(hub, "chore: start the git hub")
    add_remote(hub, "hub-git")
    nested(hub / "c", "c")

    print("Done. Go on with CHECKLIST.md.")


if __name__ == "__main__":
    main()
