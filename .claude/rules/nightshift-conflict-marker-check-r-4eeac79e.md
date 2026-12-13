---
schema: nightshift-rule/v1
decided: 2026-12-08
source: "nightshift rule r-4eeac79e"
---

# Conflict marker check

After resolving a rebase or merge conflict, grep touched files such as `CHANGELOG.md` and version files for conflict markers before committing, because a commit carried leftover markers.
