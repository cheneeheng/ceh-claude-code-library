---
schema: nightshift-rule/v1
decided: 2026-12-08
source: "nightshift rule r-06d0a4a8"
---

# Worker location guard

Before sending a worker to a folder outside its worktree, check the worktree guard allows it, whether the folder is a git repo, and that it meets the test's premise such as being a plain folder, because a test hub location was both blocked and itself a repo.
