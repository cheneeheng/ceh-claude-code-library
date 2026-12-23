---
schema: nightshift-rule/v1
decided: 2026-12-15
source: "nightshift rule r-3409e884"
---

# Same worker checks and builds

When a proposal is checked before it may be built, prefer giving the check to the worker that will build it, so the context gathered in the check carries into the build.
