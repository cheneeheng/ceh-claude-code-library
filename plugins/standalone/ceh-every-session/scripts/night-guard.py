#!/usr/bin/env python3
"""night-guard.py - PreToolUse and PermissionRequest hook

Acts only during a night run: while this session's morning report,
.agents_workspace/handoff/*-<session id>-morning-report.md, says `status: running` and
its `ends` time is less than an hour ago. Otherwise it prints nothing.

PreToolUse: denies a push, a pull request, a merge of one and a release, through git, gh
or a GitHub MCP tool. The user is asleep and has not seen the work.
PermissionRequest: denies the prompt, which would hold the session until morning. An Edit
or Write of the report itself is allowed, so that the run can always be ended.

It stops an honest mistake, not a disguised command. The hook input of a subagent carries
the session id of its parent, so subagents are covered. Fails open: anything unexpected
outside a night run leaves the call to Claude Code.
"""

import json
import os
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

GRACE = timedelta(hours=1)

PUSH_REASON = (
    "Blocked by night-guard: a night run is on, and a push, a pull request, a merge and a "
    "release wait for the user's word in the morning. Do not retry or reshape this call. "
    "Write it in the morning report under Refused and under Waits for your word, then go on "
    "with the next piece of work."
)
PROMPT_REASON = (
    "Denied by night-guard: a night run is on, so nobody is there to answer this permission "
    "prompt. Do not retry or reshape this call. Write it in the morning report under Refused, "
    "defer the work that needs it, and go on with the next piece of work."
)

# Text that is not a command: the body of a heredoc (its rest of line is kept), a comment, and a
# quoted string, whose content is kept only as the script of `bash -c` and its like.
NOT_COMMAND = re.compile(
    r"""(?:"\$\(cat\s+)?(?<!<)<<-?[ \t]*(?P<q>['"]?)(?P<tag>\w+)(?P=q)(?P<rest>[^\n]*)\n
          .*?^[ \t]*(?P=tag)[ \t]*$(?:\s*\)")?
      | (?<![^\s;&|(])\#[^\n]*
      | (?P<shell>\b(?:bash|sh|zsh|pwsh|powershell)(?:\.exe)?\s+(?:-\w+\s+)*-\w*[cC]\w*\s+)?
        (?:"(?P<double>(?:\\.|[^"\\])*)"|'(?P<single>[^']*)')""",
    re.DOTALL | re.MULTILINE | re.VERBOSE,
)
# git or gh where a command starts, then its words up to the end of that command.
COMMAND = re.compile(
    r"""(?:^|[;&|({]|\b(?:then|do|else|sudo|time|exec|command|env|nohup|xargs|timeout\s+\S+)\s)
        \s*(?:\w+=\S*\s+)*(?:[^\s;&|(){}]*[/\\])?(?P<tool>git|gh)(?:\.exe)?
        (?P<words>[ \t][^\n;&|(){}]*)""",
    re.MULTILINE | re.VERBOSE,
)
# Options before the subcommand, those that take a value with it.
GIT_PUSH = re.compile(
    r"(?:\s+(?:-[Cc]|--(?:git-dir|work-tree|namespace))\s+\S+|\s+-\S+)*\s+push(?=\s|$)"
)
GH_OPTIONS = r"(?:\s+(?:-R|--repo)\s+\S+|\s+-\S+)*"
GH_PUBLISH = re.compile(
    rf"{GH_OPTIONS}\s+(?:pr{GH_OPTIONS}\s+(?:create|new|merge|ready)"
    rf"|release{GH_OPTIONS}\s+(?:create|new))(?=\s|$)"
)
MCP_PUBLISH = re.compile(
    r"mcp__.+__(?:create_pull_request|merge_pull_request|push_files|create_or_update_file|delete_file)"
)


def as_command(m):
    if m["tag"]:
        return m["rest"] + "\n"
    script = m["double"] or m["single"]
    if m["shell"] and script:
        return f"\n{script}\n"
    return "Q" if m["double"] is not None or m["single"] is not None else ""


def publishes(command):
    """Whether a Bash or PowerShell script pushes, opens or merges a pull request, or releases."""
    text = re.sub(r"[\\`]\r?\n", " ", command.replace("\r\n", "\n"))
    # less-code: a command inside "$(...)" in double quotes is missed; a shell parser if it matters.
    for m in COMMAND.finditer(NOT_COMMAND.sub(as_command, text)):
        pattern = GIT_PUSH if m["tool"] == "git" else GH_PUBLISH
        if pattern.match(m["words"]):
            return True
    return False


def running_report(payload):
    """The path of this session's report while its night run is on, else None."""
    session = str(payload.get("session_id") or "")
    if not re.fullmatch(r"[\w-]+", session):
        return None
    cwd = Path(payload.get("cwd") or os.getcwd())
    roots = [cwd, *cwd.parents]
    if project := os.environ.get("CLAUDE_PROJECT_DIR"):
        roots.insert(0, Path(project))
    for root in roots:
        folder = root / ".agents_workspace" / "handoff"
        for path in folder.glob(f"*-{session}-morning-report.md"):
            head = path.read_text(encoding="utf-8", errors="replace").split("\n---", 1)[
                0
            ]
            if not re.search(r"^status:\s*[\"']?running\b", head, re.MULTILINE):
                continue
            ends = re.search(
                r"^ends:\s*[\"']?(\d{4}-\d\d-\d\d)[ T](\d\d:\d\d)", head, re.MULTILINE
            )
            try:
                end = datetime.strptime(" ".join(ends.groups()), "%Y-%m-%d %H:%M")
            except (AttributeError, ValueError):
                return path  # No readable end time: the status alone decides.
            if datetime.now() < end + GRACE:
                return path
    return None


def same_file(path, report, cwd):
    if not path:
        return False
    return os.path.normcase(
        os.path.realpath(Path(cwd or ".") / path)
    ) == os.path.normcase(os.path.realpath(report))


def main():
    # Kill switch: CEH_DISABLED_HOOKS lists hook script names to skip.
    disabled = os.environ.get("CEH_DISABLED_HOOKS", "").replace(" ", "").split(",")
    if Path(__file__).stem in disabled:
        return
    payload = json.loads(sys.stdin.buffer.read())
    event = payload.get("hook_event_name")
    tool = payload.get("tool_name") or ""
    given = payload.get("tool_input") or {}
    if event == "PreToolUse" and not (
        MCP_PUBLISH.fullmatch(tool) or publishes(str(given.get("command") or ""))
    ):
        return
    report = running_report(payload)
    if report is None:
        return

    if event == "PreToolUse":
        output = {"permissionDecision": "deny", "permissionDecisionReason": PUSH_REASON}
    elif event == "PermissionRequest":
        own = tool in ("Edit", "Write") and same_file(
            given.get("file_path"), report, payload.get("cwd")
        )
        output = {
            "decision": {"behavior": "allow"}
            if own
            else {"behavior": "deny", "message": PROMPT_REASON}
        }
    else:
        return
    print(json.dumps({"hookSpecificOutput": {"hookEventName": event, **output}}))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001 - report, never block a call by accident
        print(f"ceh night-guard skipped this call: {exc}", file=sys.stderr)
        sys.exit(1)
