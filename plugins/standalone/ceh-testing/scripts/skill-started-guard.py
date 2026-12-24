#!/usr/bin/env python3
"""PreToolUse hook: deny a call whose owning skill has not been started in this session.

A subagent has to start the skill itself: the session's own start does not count for it.

Matches the tools its RULES name. Each rule names a moment (a command, a file) and the skills that
own it; the call is denied until one of them was started, by a Skill tool call or a user's slash
command, never a mention. A parent skill that only names a child ("following X", "X sets out how")
does not count: that wording is how the child got skipped. CEH_SKILL_STARTED_GUARD=off disables it.

Each plugin ships this script with only its own rows in RULES, so it works installed alone.

Fails open: anything unexpected allows the call, because a guard that blocked work on its own bugs
would cost more than it saves.
"""

import json
import os
import re
import sys
from pathlib import Path

# (tools, (what the rule matches, pattern), owning skills: any one started is enough)
RULES = [
    (
        {"Edit", "Write", "MultiEdit"},
        (
            "path",
            re.compile(
                r"(^|/)(test_[^/]+\.py|[^/]+_test\.py|[^/]+\.(test|spec)\.[jt]sx?)$"
            ),
        ),
        [
            "ceh-testing:write-test-first",
            "ceh-testing:test-a-bug-fix",
            "ceh-testing:verify-behavior-preserved",
            "ceh-testing:close-test-risk-gaps",
            "ceh-testing:design-test-cases",
            "ceh-testing:review-test-suite",
            "ceh-python-library:write-pytest-library-tests",
            "ceh-python-service:write-pytest-service-tests",
            "ceh-web-frontend:write-vitest-playwright-tests",
            "ceh-web-frontend:check-visual-parity",
        ],
    ),
]

# Each tester agent preloads a testing skill RULES names, so its own test files keep the rule's intent.
TESTER_AGENTS = {
    "pytest-unit-tester",
    "pytest-integration-tester",
    "pytest-system-tester",
    "vitest-unit-tester",
    "vitest-integration-tester",
    "playwright-system-tester",
}


def started(skill: str, transcript: str) -> bool:
    name = re.escape(skill)
    return bool(
        re.search(rf'"skill":\s*"{name}"', transcript)
        or re.search(rf"<command-name>/{name}</command-name>", transcript)
    )


def own_transcript(payload: dict) -> str:
    """The caller's transcript. A subagent's payload names the session's file and an agent_id."""
    path = Path(payload["transcript_path"])
    agent = payload.get("agent_id")
    if agent:
        # rglob: a Workflow agent's file sits a folder deeper than an Agent tool subagent's.
        found = (path.with_suffix("") / "subagents").rglob(f"agent-{agent}.jsonl")
        # No file there raises, so the hook fails open: that subagent is unguarded.
        path = next(found)
    return path.read_text(encoding="utf-8")


def subject(kind: str, ti: dict, cwd: str) -> str:
    """The text a rule matches against, or "" when the rule does not apply."""
    if kind == "command":
        return ti.get("command", "")
    path = ti.get("file_path", "").replace("\\", "/")
    root = cwd.replace("\\", "/").rstrip("/")
    if root and os.path.isabs(path) and not path.lower().startswith(root.lower() + "/"):
        return ""  # scratch files outside the project are nobody's deliverable
    return path


def main() -> None:
    # Kill switch: CEH_DISABLED_HOOKS lists hook script names to skip.
    disabled = os.environ.get("CEH_DISABLED_HOOKS", "").replace(" ", "").split(",")
    if Path(__file__).stem in disabled:
        return
    if os.environ.get("CEH_SKILL_STARTED_GUARD", "").strip().lower() == "off":
        return

    payload = json.load(sys.stdin)
    if (payload.get("agent_type") or "").rsplit(":", 1)[-1] in TESTER_AGENTS:
        return
    tool = payload.get("tool_name", "")
    ti = payload.get("tool_input", {})
    transcript = None
    for tools, (kind, pattern), skills in RULES:
        if tool not in tools or not pattern.search(
            subject(kind, ti, payload.get("cwd", ""))
        ):
            continue
        if transcript is None:
            transcript = own_transcript(payload)
        if any(started(s, transcript) for s in skills):
            continue
        reason = (
            f"This {tool} call is owned by {' or '.join(skills)}, which has not been started "
            "in this session; a skill named inside another skill's steps still has to be "
            "loaded. Start the listed skill that fits this work with the Skill tool, then retry. "
            "The user can turn this guard off with `CEH_SKILL_STARTED_GUARD=off`."
        )
        print(
            json.dumps(
                {
                    "hookSpecificOutput": {
                        "hookEventName": "PreToolUse",
                        "permissionDecision": "deny",
                        "permissionDecisionReason": reason,
                    }
                }
            )
        )
        return


if __name__ == "__main__":
    try:
        main()
    except Exception:  # fail open
        pass
    sys.exit(0)
