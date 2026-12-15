---
schema: decision-rule/v2
decided: 2026-11-23
source: "plugins/CLAUDE.md (1778e9c)"
paths:
  - "plugins/**"
  - ".claude/skills/**"
---

# Frontmatter scalars

A skill or agent `description` is always a folded block scalar (`>-`), never quoted and never
plain, and at most 300 characters. For a skill, write the moment ("Use when [moment]." or "Use to
[purpose]."), one sentence with the result ("It [verb] [result]."), two or three trigger phrases,
and at most one "Not for" pointer. Name the result, never a list of what the skill covers: a list
names only some of the cases a skill is for, and no list can name them all. For an agent, write when to delegate and whether it is
read-only. Every other frontmatter key containing `: ` is quoted, in double quotes, which is
what the prettier pre-commit hook writes. Add
`compatibility` (same `>-` scalar, at most 500 characters) only when running the skill needs
software the machine may not have, naming the runtime, its minimum version, and what fails
without it.

Why: `>-` has no escaping burden, and once the skill listing overflows its budget Claude Code drops whole descriptions. A reader of "[moment]: [list]" cannot tell what the list means, and two trigger checks on 2026-12-15 found no clear loading break from the "Use when" opening or the result sentence.
