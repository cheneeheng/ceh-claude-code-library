---
schema: build-review/v1
target: <plan-slug>
date: YYYY-MM-DD
commit: <commit>
verdict: <Done | Not yet | Cannot judge>
---

# Build vs plan: <plan-slug>

**Plan:** `<plan path>`

**Verdict:** <latest round's verdict> (round <n>) — <what flips or settles it>

## Round <n>: YYYY-MM-DD at `<commit>`, <verdict>

**Verdict:** <verdict> — <what flips or settles it>

| Plan item   | Status                                                           | Evidence   |
| ----------- | ---------------------------------------------------------------- | ---------- |
| <plan item> | <Built \| Gap \| Deviation \| Extra \| Failing \| Cannot verify> | <evidence> |

**Counts:** <status> <count>

**Unverified:**

- <unverified finding>

**Fixed:**

- <fixed or left>

**Gate:**

- Round <n>: reviewer 1 <passed | flagged: <lines>>, reviewer 2 <passed | flagged: <lines>>
