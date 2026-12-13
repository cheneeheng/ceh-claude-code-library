---
schema: nightshift-rule/v1
decided: 2026-12-01
source: "nightshift rule r-bd44d10b"
---

# Post merge main sync

After a PR merges, fetch and fast-forward local `main` where it is safe, or report that it is behind, before deleting the merged branch, because after PR #414 `git branch -d` refused the branch as not fully merged and it was force-deleted with `main` left behind.
