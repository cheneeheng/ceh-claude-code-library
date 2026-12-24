#!/usr/bin/env python3
"""Print the commits a changelog entry covers, by section, with the bump level. Read-only.

Usage:
    python3 collect-changes.py [<since-ref>]

Covers the commits after <since-ref>, or after the last tag, or the whole history without one.
Exit 0: printed. Exit 1: git failed, with its reason. Exit 2: wrong arguments.

Requires: git, Python 3.7+, stdlib only.
"""

import re
import subprocess
import sys

TYPE = re.compile(r"(\w+)(?:\([^()]*\))?(!)?: ")
BREAKING = re.compile(r"^BREAKING[ -]CHANGE: *(.*(?:\n(?!\s*$).*)*)", re.MULTILINE)
SECTIONS = {"feat": "Added", "fix": "Fixed", "perf": "Changed"}
JUDGMENT = "Your judgment"


def git(*args):
    return subprocess.run(
        ["git", *args],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        encoding="utf-8",
        errors="replace",
    ).stdout.strip()


def try_git(*args):
    try:
        return git(*args)
    except subprocess.CalledProcessError:
        return ""


def web_address(remote):
    """The remote as an https address, without the user name or token it may hold."""
    match = re.match(
        r"(?:\w+://)?(?:[^@/]*@)?([^/:]+)(?::\d+)?[:/](.+?)(?:\.git)?/?$", remote
    )
    return f"https://{match[1]}/{match[2]}" if match else ""


def next_version(tag, bump):
    match = re.fullmatch(r"(v?)(\d+)\.(\d+)\.(\d+)", tag)
    if not match:
        return ""
    major, minor, patch = (int(n) for n in match.groups()[1:])
    new = {
        "MAJOR": (major + 1, 0, 0),
        "MINOR": (major, minor + 1, 0),
        "PATCH": (major, minor, patch + 1),
    }[bump]
    return match[1] + ".".join(map(str, new))


def main(args):
    if len(args) > 1:
        print(__doc__, file=sys.stderr)
        return 2
    tag = try_git("describe", "--tags", "--abbrev=0")
    since = args[0] if args else tag
    if since:
        git("rev-parse", "--verify", "--quiet", "--end-of-options", since + "^{commit}")
    log = git(
        "log",
        "--no-merges",
        "--pretty=format:%h%x1f%B%x00",
        *([since + "..HEAD"] if since else []),
    )
    tags = try_git("tag", "--sort=-v:refname").splitlines()[:20]
    print(f"Current version: {tag or 'no tag, read it from the project manifest'}")
    print(f"Tags, newest first: {', '.join(tags) or 'none'}")
    print(
        f"Repository: {web_address(try_git('remote', 'get-url', 'origin')) or 'no origin'}"
    )

    parts = {"Breaking": [], "Added": [], "Changed": [], "Fixed": [], JUDGMENT: []}
    bump = "PATCH"
    commits = [c.strip("\n") for c in log.split("\0") if c.strip()]
    print(f"Commits after {since or 'the start'}: {len(commits)}")
    if not commits:
        print("No commits to log.")
        return 0
    for commit in commits:
        sha, message = commit.split("\x1f", 1)
        subject = message.split("\n", 1)[0]
        kind = TYPE.match(subject)
        note = BREAKING.search(message)
        line = f"- {sha} {subject}"
        parts[SECTIONS.get(kind[1], JUDGMENT) if kind else JUDGMENT].append(line)
        if note or (kind and kind[2]):
            text = " ".join(note[1].split()) if note else "no note in the message"
            parts["Breaking"].append(f"{line}\n  {text}")
            bump = "MAJOR"
        elif kind and kind[1] == "feat" and bump == "PATCH":
            bump = "MINOR"
    version = next_version(tag, bump)
    print(f"Bump: {bump}" + (f", to {version}" if version else ""))
    for name, lines in parts.items():
        if lines:
            print(f"\n## {name}: {len(lines)}\n")
            print("\n".join(lines))
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    try:
        sys.exit(main(sys.argv[1:]))
    except (OSError, subprocess.CalledProcessError) as e:
        print(e, getattr(e, "stderr", None) or "", file=sys.stderr)
        sys.exit(1)
