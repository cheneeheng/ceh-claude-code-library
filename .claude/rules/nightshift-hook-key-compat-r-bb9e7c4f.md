---
schema: nightshift-rule/v1
decided: 2026-12-08
source: "nightshift rule r-bb9e7c4f"
---

# Hook key compat

When adding a key to a file that an installed hook validates, check how older hook versions treat unknown keys and write the mixed-version risk and safe upgrade order into the plan and check steps, because an older validator rejects a newly added key.
