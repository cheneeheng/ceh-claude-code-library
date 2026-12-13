---
schema: nightshift-rule/v1
decided: 2026-12-01
source: "nightshift rule r-8176b361"
---

# Guide install lifetime

Before saying whether an installed artifact should be committed or kept, establish how long the install is meant to live; `find-available-guide` installs last for the current session only, so neither lock files such as `skills-lock.json` nor installed folders are committed and installs are removed afterwards, because a recommendation to commit `skills-lock.json` was rejected and three rows needed rework in further PRs.
