---
schema: nightshift-rule/v1
decided: 2026-12-01
source: "nightshift rule r-1687bd04"
---

# Worker removal

Before `claude rm` on a worker, check that its workspace branch is merged into the main workspace branch (planning for `ARCHITECTURE.yaml` conflicts when parallel workers both recorded decisions), move the shell out of its worktree, and after `claude stop` confirm its process exited (e.g. `tasklist`); afterwards prune any leftover `.agents_workspace` worktree and `ceh-ws/...` branch; and for cherry-picked landings confirm with `git cherry` that each patch is in `origin/main`, the diffs against main are empty and the worktree is clean before `--discard-unpushed`, because `claude rm` failed on a still-exiting process and with EBUSY from the shell's folder, a worker left a workspace branch and worktree, worker files stayed on their branches, and cherry-picked worktrees were held as unpushed.
