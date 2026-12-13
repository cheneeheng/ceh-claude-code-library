---
schema: nightshift-rule/v1
decided: 2026-12-01
source: "nightshift rule r-552978b3"
---

# Workspace hook push

The workspace sync hook pushes its commits itself rather than leaving the push to a separate sync script, since that script may run much later.
