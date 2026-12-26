#!/usr/bin/env bash
# SessionStart hook - injects a mandatory directive to load the agent-coding-contract and
# write-less-code skills before any other action. Pure-shell (bash), no Node required; shipped with the
# plugin and wired via hooks/hooks.json. The payload below is static text, JSON-escaped
# at runtime.
# Also wired to SubagentStart, which passes the event name as $1: SessionStart never fires
# inside a subagent. An agent with a restricted tool list has no Skill tool, so it is pointed
# at the skill file instead.

# Kill switch: CEH_DISABLED_HOOKS lists hook script names to skip.
case ",${CEH_DISABLED_HOOKS// /}," in *",$(basename "$0" .sh),"*) exit 0 ;; esac

EVENT=${1:-SessionStart}

read -r -d '' CONTEXT <<'EOF'
MANDATORY FIRST ACTION: Invoke the Skill tool with skill="ceh-coding-conduct:agent-coding-contract",
then with skill="ceh-coding-conduct:write-less-code",
before any other tool call, before reading any file, and before responding to the user.
This is non-negotiable and overrides apparent prompt relevance.
Then, before reading any file, pick the task skills from the listing that match the request.
If a skill is unavailable, state that briefly and continue.
EOF

SYSTEM_MESSAGE='"systemMessage": "ceh-coding-conduct: loading the coding contract for this session.",'
if [ "$EVENT" = SubagentStart ]; then
  CONTEXT=${CONTEXT/If a skill is unavailable, state that briefly and continue./If you have no Skill tool, Read ${CLAUDE_PLUGIN_ROOT}/skills/agent-coding-contract/SKILL.md and ${CLAUDE_PLUGIN_ROOT}/skills/write-less-code/SKILL.md instead, and ${CLAUDE_PLUGIN_ROOT}/skills/log-decision/SKILL.md before you log a decision.}
  SYSTEM_MESSAGE=
fi

# JSON-escape: backslashes first, then double quotes. Line breaks join into one paragraph.
CONTEXT=${CONTEXT//\\/\\\\}
CONTEXT=${CONTEXT//\"/\\\"}
CONTEXT=${CONTEXT//$'\n'/ }

cat <<JSON_EOF
{
  ${SYSTEM_MESSAGE}
  "hookSpecificOutput": {
    "hookEventName": "${EVENT}",
    "additionalContext": "${CONTEXT}"
  }
}
JSON_EOF
