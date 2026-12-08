---
schema: nightshift-rule/v1
decided: 2026-12-08
source: "nightshift rule r-181cc0f8"
---

# Review audit fix routing

When an audit or review skill finds problems, prefer that it never fixes on its own, with a chosen audit finding getting a fix record or plan and the audit kept as a fixed report, and a chosen review finding fixed directly, with skills used during development classed as reviews, because review work has not landed yet, the fix record or plan is where changes are documented, and development-time checks are reviews.
