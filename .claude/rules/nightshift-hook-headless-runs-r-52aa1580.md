---
schema: nightshift-rule/v1
decided: 2026-12-01
source: "nightshift rule r-52aa1580"
---

# Hook headless runs

When a hook acts on state set by a SessionStart hook, check how headless and other unattended runs reach it, because the first `orchestrator-scope-guard.py` plan would have blocked every repo edit in a `claude -p` run; in observed runs the undocumented `CLAUDE_CODE_SESSION_ATTENDED` was `0` for `claude -p` and `1` for the interactive CLI.
