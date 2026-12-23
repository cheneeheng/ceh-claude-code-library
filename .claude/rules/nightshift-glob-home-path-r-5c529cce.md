---
schema: nightshift-rule/v1
decided: 2026-12-01
source: "nightshift rule r-5c529cce"
---

# Glob home path

In a skill that searches under the home directory with Glob, pass `~/.claude/projects` as the path and a relative pattern such as `*/<session-id>.jsonl`, and try the form once before writing it into a plan or skill, because Glob did not expand `~` inside the pattern and `explain-action` needed a recorded design change.
