---
schema: nightshift-rule/v1
decided: 2026-12-01
source: "nightshift rule r-343bbca0"
---

# Session start live check

When writing live-check steps or startup messages for SessionStart-loaded behaviour, state that nothing runs until the user sends a first message, because a live-check step expected a takeover with no input while the skill loads only at the first model turn.
