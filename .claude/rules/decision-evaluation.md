---
schema: decision-rule/v2
decided: 2026-10-01
source: "CLAUDE.md (b5fcb75)"
---

# Evaluation

Evals use Anthropic's own tools, nothing bespoke: `skill-creator:skill-creator` for one skill, with
its workspace in `.agents_workspace/product/eval/skill/<skill>/`, never under `plugins/`, and
`claude plugin eval` for a whole plugin. Eval only when asked. Do not run the archived
`ceh-evaluation` plugin. `claude plugin test`, which runs a mod's own tests, makes no model call and
needs no request. On native Windows, never start skill-creator's description loop: tune the
description by hand against the skill's `trigger` cases (decided 2026-12-22).

Why: every run and judge grader is a real model call on the user's account. The loop's script waits
on a pipe in a way Windows does not support, so it scores every query as not triggered after paying
for it.
