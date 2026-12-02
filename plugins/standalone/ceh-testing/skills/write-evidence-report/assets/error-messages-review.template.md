---
schema: error-messages-review/v1
target: <target>
date: YYYY-MM-DD
commit: <short-sha>
verdict: <Done | Not yet | Cannot judge>
harvested: <n>
already_complete: <n>
---

# Error messages review — <target>

**Verdict:** <Done | Not yet | Cannot judge> — <what flips or settles it>
**Messages harvested:** <n>
**Complete before rewriting:** <n> of <n>

## Triage

| #   | Location        | Current text | 1        | 2        | 3        | Severity                                  | Rewrite | Applied               |
| --- | --------------- | ------------ | -------- | -------- | -------- | ----------------------------------------- | ------- | --------------------- |
| 1   | `<path>:<line>` | `<text>`     | <✓ \| ✗> | <✓ \| ✗> | <✓ \| ✗> | <Blocker \| Detour \| Friction \| Polish> | `<new>` | <yes \| no: <reason>> |

## Systemic causes

- <handler or wrapper>: <rows>, <fixed once \| not fixed>

## Rounds

1. YYYY-MM-DD at `<short-sha>`
