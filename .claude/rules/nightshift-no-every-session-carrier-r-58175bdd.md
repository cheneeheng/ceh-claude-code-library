---
schema: nightshift-rule/v1
decided: 2026-12-15
source: "nightshift rule r-58175bdd"
---

# No every session carrier

When fixing hooks copied across plugins, prefer options that avoid parallel runs without making `ceh-every-session` the single carrier of the hooks, because the user ruled that route out.
