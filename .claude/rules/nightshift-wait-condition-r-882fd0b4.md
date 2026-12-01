---
schema: nightshift-rule/v1
decided: 2026-12-01
source: "nightshift rule r-882fd0b4"
---

# Wait condition

Wait on session state (idle in `claude agents --json`) or on a marker that cannot appear in the prompt, not on a string the prompt includes, because a handover-test wait fired early on a string the prompt itself contained.
