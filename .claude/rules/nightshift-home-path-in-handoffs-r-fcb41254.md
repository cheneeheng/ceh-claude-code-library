---
schema: nightshift-rule/v1
decided: 2026-12-08
source: "nightshift rule r-fcb41254"
---

# Home path in handoffs

When a handoff or similar workspace record names a local path, prefer writing the home folder as `~` over the full local path, even in a private repo, because a full local path exposes the machine's user name.
