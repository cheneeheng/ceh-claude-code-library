---
schema: nightshift-rule/v1
decided: 2026-12-01
source: "nightshift rule r-54b3c403"
---

# Session name

Do not treat a Claude Code session name as stable; re-read it from `ListAgents` or `claude agents --json` before relying on a stored name, note whether a resume or `/rename` happened between reads, and hand over workers when it differs, because a stored `reports_to` name went stale after the session was renamed.
