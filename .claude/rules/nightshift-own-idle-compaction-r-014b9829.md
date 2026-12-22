---
schema: nightshift-rule/v1
decided: 2026-12-22
source: "nightshift rule r-014b9829"
---

# Own idle compaction

When long-lived sessions sit idle, use the plugin's own idle compaction for both orchestrator and worker sessions rather than the built-in one, because the built-in one did not run reliably and a worker's cache can expire during hours of running work.
