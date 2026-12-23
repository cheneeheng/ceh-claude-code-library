---
schema: nightshift-rule/v1
decided: 2026-12-22
source: "nightshift rule r-8b60aaa2"
---

# Reversible worker verdicts

When an orchestrator offers accept and reject for a worker's result, treat them only as verdicts that can still be switched, separate from land, keep and close, because neither one removes the branch or merges to `main`.
