#!/usr/bin/env python3
"""Print what a repository's history shows for a period, for a period retro. Read-only.

Usage:
    python3 collect-period-history.py <since> <until>

Both are YYYY-MM-DD and both whole days count. Prints each git and gh command it runs, commits by
group, merges, churn, reverts, fixes to files changed earlier in the period, and, when gh answers,
pull request times and sizes. It names no author.
Exit 0: printed. Exit 1: git failed, with its reason. Exit 2: wrong arguments.

Requires: git, Python 3.7+, stdlib only. gh, authenticated, for the pull requests.
"""

import json
import re
import statistics
import subprocess
import sys
from collections import Counter, defaultdict, namedtuple
from datetime import date, datetime

TYPE = re.compile(r"(\w+(?:\([^()]*\))?)!?: ")
REVERT = re.compile(r'revert(?:[ :("!]|$)', re.IGNORECASE)
FIX = re.compile(r"fix(?:\([^()]*\))?!?: ")
GENERATED = re.compile(
    r"(^|/)(__snapshots__/|[^/]*(\.lock|\.lockb|\.snap|-lock\.(json|yaml)|\.min\.(js|css))$"
    r"|(go\.sum|npm-shrinkwrap\.json)$)"
)
PULL_LIMIT = 200
TOP = 10

Commit = namedtuple("Commit", "sha day subject bot files")


def command(*args):
    print("$", " ".join(f"'{a}'" if re.search(r"[\s%:<>]", a) else a for a in args))
    return subprocess.run(
        args,
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        encoding="utf-8",
        errors="replace",
        timeout=300,
    ).stdout


def gh(*args):
    return command("gh", *args)


def heading(name, count=None):
    print(f"\n## {name}" + ("" if count is None else f": {count}") + "\n")


def default_branch():
    """The local or remote-tracking name of the default branch, without asking the network."""
    names = subprocess.run(
        [
            "git",
            "for-each-ref",
            "--format=%(symref:short) %(refname:short)",
            "refs/heads",
            "refs/remotes/origin",
        ],
        check=True,
        stdout=subprocess.PIPE,
        encoding="utf-8",
    ).stdout.splitlines()
    pointed = [n.split(" ")[0] for n in names if not n.startswith(" ")]
    plain = [n.strip() for n in names]
    for name in [*pointed, "origin/main", "origin/master", "main", "master"]:
        if name in plain:
            return name
    return "HEAD"


def read_commits(period):
    log = command(
        "git",
        "-c",
        "core.quotePath=false",
        "log",
        *period,
        "--no-merges",
        "--reverse",
        "--date=short",
        "--name-only",
        "--pretty=format:%x00%h%x1f%ad%x1f%an%x1f%s",
    )
    commits = []
    for block in log.split("\0")[1:]:
        head, *files = block.strip("\n").split("\n")
        sha, day, author, subject = head.split("\x1f", 3)
        kept = [f for f in files if f and not GENERATED.search(f)]
        commits.append(Commit(sha, day, subject, "[bot]" in author, kept))
    return commits


def group_name(commit, typed):
    if typed:
        match = TYPE.match(commit.subject)
        return match[1] if match else "(no type)"
    tops = Counter(
        f.split("/")[0] + "/" if "/" in f else "(root)" for f in commit.files
    )
    return tops.most_common(1)[0][0] if tops else "(no files)"


def print_commits(commits):
    typed = 2 * sum(bool(TYPE.match(c.subject)) for c in commits) >= len(commits)
    groups = defaultdict(list)
    for commit in commits:
        groups[group_name(commit, typed)].append(commit)
    heading("Commits by group", len(commits))
    for name, members in sorted(groups.items(), key=lambda g: (-len(g[1]), g[0])):
        print(f"{name}: {len(members)}")
        for c in members:
            print(f"  {c.sha} {c.day} {c.subject}")


def print_files(commits):
    people = [c for c in commits if not c.bot]
    churn = Counter(f for c in people for f in c.files)
    heading("Churn, commits per file")
    for name, count in churn.most_common(TOP):
        print(f"{count} {name}")

    last, fixes = {}, []
    for c in people:
        again = [f for f in c.files if f in last]
        if FIX.match(c.subject) and again:
            # Least changed first: a file every commit touches says nothing about this fix.
            again.sort(key=lambda f: churn[f])
            files = ", ".join(f"{f} (after {last[f]})" for f in again[:5])
            fixes.append(f"{c.sha} {c.subject}\n  {files}")
        last.update(dict.fromkeys(c.files, c.sha))
    heading("Fixes to files changed earlier in the period", len(fixes))
    print("\n".join(fixes))


def duration(hours):
    if hours < 1:
        return f"{hours * 60:.0f} min"
    return f"{hours:.1f} h" if hours < 48 else f"{hours / 24:.1f} d"


def print_pull_requests(since, until):
    heading("Pull requests")
    try:
        pulls = json.loads(
            gh(
                "pr",
                "list",
                "--state",
                "merged",
                "--search",
                f"merged:{since}..{until}",
                "--json",
                "number,title,createdAt,mergedAt,additions,deletions,reviews",
                "--limit",
                str(PULL_LIMIT),
            )
        )
    except (OSError, ValueError, subprocess.SubprocessError) as e:
        reason = (getattr(e, "stderr", None) or str(e)).strip().splitlines()
        print(f"No pull request data, use the merges: {reason[0] if reason else e}")
        return
    print(f"Pull requests merged: {len(pulls)}")
    if len(pulls) == PULL_LIMIT:
        print("That is the limit of one call, so more may exist: split the period.")
    if not pulls:
        return

    def hours(pull):
        opened, merged = (
            datetime.strptime(pull[key], "%Y-%m-%dT%H:%M:%SZ")
            for key in ("createdAt", "mergedAt")
        )
        return (merged - opened).total_seconds() / 3600

    def size(pull):
        return pull["additions"] + pull["deletions"]

    slowest = max(pulls, key=hours)
    print(f"Median time to merge: {duration(statistics.median(map(hours, pulls)))}")
    print(
        f"Slowest: {duration(hours(slowest))} #{slowest['number']} {slowest['title']}"
    )
    bare = [f"#{p['number']}" for p in pulls if not p["reviews"]]
    print(
        f"Merged without a review: {len(bare)}"
        + (f" ({', '.join(bare)})" if bare else "")
    )
    print("Largest diffs:")
    for pull in sorted(pulls, key=size, reverse=True)[:5]:
        print(f"  {size(pull)} lines #{pull['number']} {pull['title']}")


def main(args):
    try:
        since, until = (date.fromisoformat(a) for a in args)
        if since > until:
            raise ValueError("since is after until")
    except ValueError as e:
        print(e, __doc__, sep="\n\n", file=sys.stderr)
        return 2
    # A bare date would take the current time of day and drop part of the first and last day.
    period = [f"--since={since}T00:00:00", f"--until={until}T23:59:59"]
    print(f"Period: {since} to {until}")
    commits = read_commits(period)
    branch = default_branch()
    merges = command(
        "git",
        "log",
        *period,
        "--merges",
        "--first-parent",
        "--date=short",
        "--pretty=format:%h %ad %s",
        branch,
    )
    print_commits(commits)
    heading(f"Merges on {branch}", len(merges.splitlines()))
    print(merges)
    print_files(commits)
    reverts = [c for c in commits if REVERT.match(c.subject)]
    heading("Reverts", len(reverts))
    for c in reverts:
        print(f"{c.sha} {c.subject}")
    print_pull_requests(since, until)
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    try:
        sys.exit(main(sys.argv[1:]))
    except (OSError, subprocess.SubprocessError) as e:
        print(e, getattr(e, "stderr", None) or "", file=sys.stderr)
        sys.exit(1)
