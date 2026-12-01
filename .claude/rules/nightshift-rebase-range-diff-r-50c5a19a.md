---
schema: nightshift-rule/v1
decided: 2026-12-01
source: "nightshift rule r-50c5a19a"
---

# Rebase range diff

After resolving rebase conflicts, run `git range-diff` and compare shared files such as the README against the pre-rebase tip before pushing, because conflict resolution for PR #423 dropped a change to the README lifecycle-stage table.
