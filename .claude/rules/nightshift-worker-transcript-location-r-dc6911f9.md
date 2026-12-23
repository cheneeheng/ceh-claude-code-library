---
schema: nightshift-rule/v1
decided: 2026-12-15
source: "nightshift rule r-dc6911f9"
---

# Worker transcript location

When the session orchestration skill starts background workers, account for where their transcripts are saved, since the start folder decides it: `claude --bg --worktree <name>` puts each worker's transcript in its own `<project>--claude-worktrees-…-wN` folder under `~/.claude/projects/`, while all workers should save to the main project folder. A trial on Claude Code 2.1.337 showed that starting in the repository folder and then calling `EnterWorktree` keeps the transcript in the main project folder, contrary to the official docs, so re-check this on each Claude Code version before relying on it.
