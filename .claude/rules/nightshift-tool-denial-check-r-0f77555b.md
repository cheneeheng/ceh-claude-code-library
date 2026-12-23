---
schema: nightshift-rule/v1
decided: 2026-12-01
source: "nightshift rule r-0f77555b"
---

# Tool denial check

Before reporting a tool as blocked, try a call and check the loaded skill's `disallowed-tools`, because Edit and Write were reported as denied by a permission rule when `write-code-review`'s `disallowed-tools: Edit Write` had removed them.
