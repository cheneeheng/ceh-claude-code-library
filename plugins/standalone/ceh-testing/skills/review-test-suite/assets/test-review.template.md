---
schema: test-review/v1
target: <target>
date: YYYY-MM-DD
commit: <short sha>
verdict: <Done | Not yet | Cannot judge>
---

# Test suite review: <target>

**Verdict:** <Done | Not yet | Cannot judge> (round <n>) — <what flips or settles it>

## Findings

- `<path:line>` [<blocking | question | advisory>] <finding> (round <n>, <open | fixed: <commit> | won't fix: <reason>>)

## Fixed

- <fix>: closes <finding>

## Round <n>: YYYY-MM-DD at `<short sha>`, <verdict>, <fix | report-only>

**Verdict:** <verdict> — <what flips or settles it>

**Commands run:**

- `<command>`: <verdict>

**Unverified:**

- <finding>
