#!/usr/bin/env python3
"""Check a commit message against the format in this skill's SKILL.md.

Usage:
    python3 check-commit-message.py <file>
    python3 check-commit-message.py -m "<subject>"
    python3 check-commit-message.py --workspace <file>     # a commit inside .agents_workspace/

A workspace path, the name of a dated workspace file, and a `Refs: fix/` or `Refs: plan/` footer
with more than time stamps and issue numbers are errors without --workspace. A private figure or
quote is not checked: no pattern can tell it.

Exit 0: the format holds. Exit 1: one error per line. Exit 2: wrong arguments or no such file.
Mood, a lowercase first word and a body that says why are not checked: no pattern gets them right.

Requires: Python 3.6+, stdlib only.
"""

import re
import sys

TYPES = "feat fix refactor perf test docs style build ci chore revert".split()
SUBJECT = re.compile(r"(?P<type>\w+)(?:\((?P<scope>[^()]+)\))?!?: \S.*")
WIDTH = 72
# A line that cannot be wrapped: indented code, a link, or a trailer.
UNWRAPPABLE = re.compile(r" {4}|\t|.*://|\w+(-\w+)+: |\w+: \S+$")
# A footer line that names a fix record or plan, but no git ref such as refs/heads/fix/x. Its value
# may hold only time stamps and issue numbers, so a branch or a link there is refused too. The
# lookahead before the value keeps a long run of spaces or colons from being tried at every split.
RECORD_REF = re.compile(
    r"\W*refs?\b(?!/)[\s:]*(?![\s:])(.*\b(?:fix(?:es)?|plans?)/.*)", re.IGNORECASE
)
PUBLIC_REFS = re.compile(r"((^|[,\s]+)((fix|plan)/[0-9]{8}-[0-9]{6}|#[0-9]+))+\s*")
# The name of a dated workspace file, wherever it stands.
DATED_NAME = re.compile(r"[0-9]{8}-[0-9]{6}-\w")


def private_errors(message):
    found = []
    for number, line in enumerate(message.strip("\r\n").splitlines(), start=1):
        if re.search(r"\.agents_workspace[/\\]", line):
            found.append(
                f"line {number}: drop the `.agents_workspace/` path, the workspace is private. "
                "To name only the folder, leave out the slash"
            )
        ref = RECORD_REF.match(line)
        dated = DATED_NAME.search(line)
        if dated or (ref and not PUBLIC_REFS.fullmatch(ref[1])):
            found.append(
                f"line {number}: name a workspace file only by its time stamp, in the footer "
                "`Refs: fix/<YYYYMMDD-HHMMSS>` or `Refs: plan/<YYYYMMDD-HHMMSS>`, or not at all"
                + (
                    ""
                    if dated
                    else ". Put a branch or a link on a line that does not start with `Refs`"
                )
            )
    return found


def errors(message):
    lines = [line.rstrip() for line in message.strip("\r\n").splitlines()]
    if not lines or not lines[0].strip():
        return ["the message is empty"]
    subject, body = lines[0], lines[1:]
    found = []
    match = SUBJECT.fullmatch(subject)
    if not match or match["type"] not in TYPES:
        found.append(
            f"subject: start with `<type>(<scope>): `, type one of {', '.join(TYPES)}"
        )
    elif match["scope"] and match["scope"] != match["scope"].lower():
        found.append(f"subject: write the scope `{match['scope']}` in lowercase")
    if len(subject) > WIDTH:
        found.append(f"subject: {len(subject)} characters, at most {WIDTH}")
    if subject.endswith("."):
        found.append("subject: drop the final period")
    if body and body[0]:
        found.append("line 2: leave it blank, between the subject and the body")
    for number, line in enumerate(body, start=2):
        if len(line) > WIDTH and " " in line.strip() and not UNWRAPPABLE.match(line):
            found.append(f"line {number}: {len(line)} characters, wrap at {WIDTH}")
    if match and match["type"] == "revert" and "Reverts " not in message:
        found.append("body: a revert names its commit, `Reverts <sha>`")
    return found


def main(args):
    workspace = args[:1] == ["--workspace"]
    if workspace:
        args = args[1:]
    if len(args) == 2 and args[0] == "-m":
        message = args[1]
    elif len(args) == 1:
        try:
            with open(args[0], encoding="utf-8-sig") as f:
                message = f.read()
        except OSError as e:
            print(e, file=sys.stderr)
            return 2
    else:
        print(__doc__, file=sys.stderr)
        return 2
    found = errors(message) + ([] if workspace else private_errors(message))
    for error in found:
        print(error, file=sys.stderr)
    return 1 if found else 0


if __name__ == "__main__":
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
