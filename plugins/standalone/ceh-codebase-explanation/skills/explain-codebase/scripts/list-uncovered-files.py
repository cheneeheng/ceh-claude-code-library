#!/usr/bin/env python3
"""List the files of a repository that CODEBASE_EXPLAINED.md covers with nothing. Read-only.

Usage, from the repository root:
    python3 list-uncovered-files.py <document> [--per-file [<path>]]

The files are the tracked ones and the untracked ones git does not ignore, or, outside git, all but
the usual build and dependency folders. A file is covered by the backticked paths, before the dash,
of a `###` heading under Components, or of a `- Group rule:` or `- Excluded:` line under Accounting.
A path covers itself and all below it. `*` stays in one folder, `**` crosses folders, and `.` is only
the files at the root. With --per-file, a component's section must also name each file in backticks,
by its whole path or its path below the component. A <path> limits that to one area.

Exit 0: every file is covered. Exit 1: some are not. Exit 2: the check cannot run, with the reason.

Requires: Python 3.7+, stdlib only.
"""

import argparse
import os
import re
import subprocess
import sys

NOISE = {".git", "node_modules", ".venv", "__pycache__", "dist", "build", ".next"}
RULE = re.compile(r"^[-*] (Group rule|Excluded): *(.*(?:\n[ \t]+\S.*)*)", re.MULTILINE)


def inventory():
    files = set()
    for kind in (["--cached"], ["--others", "--exclude-standard"]):
        try:
            done = subprocess.run(
                ["git", "ls-files", "-z", *kind],
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
            )
        except OSError:
            return walk()
        if done.returncode:
            return walk()
        files.update(done.stdout.decode("utf-8", "replace").split("\0"))
    return sorted(files - {""})


def walk():
    print("git lists no files here, so the folder was walked.")
    files = []
    for folder, below, names in os.walk("."):
        below[:] = [name for name in below if name not in NOISE]
        files += [
            os.path.relpath(os.path.join(folder, n)).replace(os.sep, "/") for n in names
        ]
    return sorted(files)


def section(text, title):
    match = re.search(rf"^## {title}\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    return match[1] if match else ""


def paths(line):
    return re.findall(r"`([^`]+)`", line.partition("—")[0])


def pattern(path):
    path = path[2:] if path.startswith("./") else path
    if path in ("", "."):
        return re.compile(r"[^/]*")
    body = re.escape(path.rstrip("/")).replace(r"\*", "*")
    body = re.sub(
        r"\*\*/|\*\*|\*",
        lambda m: {"**/": "(?:.*/)?", "**": ".*", "*": "[^/]*"}[m[0]],
        body,
    )
    return re.compile(body + ("/.*" if path.endswith("/") else "(?:/.*)?"))


def main(args):
    parser = argparse.ArgumentParser(usage=__doc__)
    parser.add_argument("document")
    parser.add_argument("--per-file", nargs="?", const="**", metavar="path")
    options = parser.parse_args(args)
    with open(options.document, encoding="utf-8", errors="replace") as f:
        text = f.read()

    # (kind, path, pattern, the backticked names of a component's section)
    rules = [
        (kind, path, pattern(path), None)
        for kind, line in RULE.findall(section(text, "Accounting"))
        for path in paths(line)
    ]
    rules.sort(key=lambda rule: rule[0])  # Excluded before Group rule
    for part in re.split(r"^### ", section(text, "Components"), flags=re.M)[1:]:
        heading, _, body = part.partition("\n")
        named = set(re.findall(r"`([^`\n]+)`", part))
        rules += [("Component", path, pattern(path), named) for path in paths(heading)]
    if not any(kind == "Component" for kind, *_ in rules):
        print(
            f"{options.document}: no `### \\`<path>\\` — <role>` heading under ## Components",
            file=sys.stderr,
        )
        return 2

    area = pattern(options.per_file) if options.per_file else None

    def covers(rule, file):
        _, path, covered, named = rule
        if not covered.fullmatch(file):
            return False
        if named is None or not (area and area.fullmatch(file)):
            return True
        folder = path.rstrip("/") + "/"
        below = file[len(folder) :] if file.startswith(folder) else file
        return file in named or below in named

    files = inventory()
    counts = {"Component": 0, "Group rule": 0, "Excluded": 0}
    uncovered = []
    for file in files:
        kind = next((rule[0] for rule in rules if covers(rule, file)), None)
        if kind:
            counts[kind] += 1
        else:
            uncovered.append(file)
    unused = [
        f"`{path}`"
        for _, path, covered, _ in rules
        if not any(covered.fullmatch(file) for file in files)
    ]

    print(f"Files in inventory: {len(files)}")
    print(f"Assigned to a component: {counts['Component']}")
    print(f"Covered by a group rule: {counts['Group rule']}")
    print(f"Excluded: {counts['Excluded']}")
    print(f"Covered by nothing: {len(uncovered)}")
    for file in uncovered:
        print(f"  {file}")
    if unused:
        print(f"Matches no file: {', '.join(unused)}")
    return 1 if uncovered else 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    try:
        sys.exit(main(sys.argv[1:]))
    except OSError as e:
        print(e, file=sys.stderr)
        sys.exit(2)
