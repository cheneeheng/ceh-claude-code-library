---
schema: interface-review/v1
target: <target>
surface: <surface>
date: YYYY-MM-DD
commit: <short-sha>
gate: <N>/5
verdict: <Done | Not yet | Cannot judge>
---

# Interface Review — <target> (<surface>)

**Verdict:** <Done | Not yet | Cannot judge> — <what flips or settles it>
**Goal(s) walked:** <goal> (<budget> actions)
**Audience baseline:** <baseline>
**Allowlist:** <allowlist>
**Walkers:** <personas run> (<skipped: why>)
**Method:** cold persona-constrained agents — proxy for a user test, not a user test
**Gate:** <N>/5

## Five questions

| Screen / command | Where am I | What for | Primary action | What happened | Way out  |
| ---------------- | ---------- | -------- | -------------- | ------------- | -------- |
| <screen>         | <answer>   | <answer> | <answer>       | <answer>      | <answer> |

## Findings

### <ID> — <Blocker | Detour | Friction | Polish> — <title>

- **Where:** <screen, command, or file:line>
- **Persona:** <persona>
- **Expected / got:** <expected> / <got>
- **Fix:** <fix>

## Hypotheses (no walker stalled — unranked)

- <hypothesis>

## Delegated

- <skill>: <what>

## Not covered

- <what>

## Rounds

1. YYYY-MM-DD at `<short-sha>`, gate <N>/5
