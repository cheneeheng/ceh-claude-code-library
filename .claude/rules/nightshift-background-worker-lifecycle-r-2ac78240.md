---
schema: nightshift-rule/v1
decided: 2026-12-01
source: "nightshift rule r-2ac78240"
---

# Background worker lifecycle

Start background workers in an already trusted folder or a worktree of a trusted repo (`--worktree <name>`), re-check that a worker's process is still live before relying on it (especially after "Starting background service…"), continue a stopped one only with `claude --bg --resume <full sessionId>` and no other flag, and after sending a task wait for the worker's own report rather than an idle notice, because `claude --bg` failed as untrusted in a temp folder and a new repo, `docs-drift-w1` stopped a minute after launch with no report, and a short id with an extra flag started copy `2550a695`.
