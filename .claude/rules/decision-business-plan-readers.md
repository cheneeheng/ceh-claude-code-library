---
schema: decision-rule/v2
decided: 2026-11-20
source: "conversation, `.agents_workspace/product/retro/2026-11-11-39c94071-business-plan-leak.md`"
paths:
  - "plugins/**"
  - ".claude/skills/**"
---

# Business plan readers

The business plan flows one way. The vision, the strategy and the build plans may feed it, and no
skill that writes a committed product document (vision, strategy, product requirements, build
plan, decision rule, architecture) reads it. Tell may read it for audience and positioning, `whats-next` for whether
it exists, and `check-lifecycle` for whether it is there, passes its format check and matches the
investor files, never for its content.

Why: a business plan turns guesses into dated tests, and a skill that reads it copies those tests
into files later sessions treat as binding, as the retro shows.
