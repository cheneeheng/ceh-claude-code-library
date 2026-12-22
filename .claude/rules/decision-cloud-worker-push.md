---
schema: decision-rule/v2
decided: 2026-12-22
source: "conversation"
---

# Cloud worker push

A cloud worker, a session `ceh-session-orchestration:orchestrate-cloud-workers` starts, pushes its
own code branch and the project's branch of the `agents-workspace` repository without asking. It
never pushes the code repository's default branch, never force-pushes, and opens or merges no pull
request: that waits for the user's typed land word in the orchestrator session. That session edits
only a handoff, the decision log and the backlog in `.agents_workspace`, which its scope guard
enforces, and asks before it pushes them.

Why: a cloud worker's container is deleted when it closes, so work that is not pushed is lost, and
nobody types in the worker's session to allow the push.
