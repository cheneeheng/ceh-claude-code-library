---
schema: nightshift-rule/v1
decided: 2026-12-01
source: "nightshift rule r-82ddb645"
---

# Idle worker reuse

Before relaying designs that add branches or workers, check whether existing state can be reused: `claude stop` keeps the worktree, and a new `claude --bg` session started inside it works on the same branch, because two late-landing designs added a branch and removal rules when restarting in the stopped worker's folder was simpler and passed the live check.
