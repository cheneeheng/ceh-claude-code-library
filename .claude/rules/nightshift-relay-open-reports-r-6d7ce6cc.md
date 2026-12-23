---
schema: nightshift-rule/v1
decided: 2026-12-15
source: "nightshift rule r-6d7ce6cc"
---

# Relay open reports

When the orchestrator relays open worker reports, prefer repeating each report's summary and decisions until the user answers or voids it, with details returned on demand such as "details N", and never repeating a question that is no longer valid, because full repeats make replies too long, summaries alone are sometimes not enough, and a voided question repeated is wrong.
