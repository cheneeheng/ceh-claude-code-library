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
plain, at most 300 characters, and holds no `<` or `>`: write a placeholder as [word]. For a
skill, write the moment ("Use when [moment]." or "Use to [purpose]."), one sentence with the result
("It [verb] [result]."), two or three trigger phrases, one per distinct case, and at most one "Not
for" pointer, which is optional. A trigger is a quoted phrase a user types or an event, such as an
edit under `catalogue/`. Name the result, never a list of what the skill covers: a list names only
some of the cases a skill is for, and no list can name them all. For an agent, write when to
delegate and whether it is read-only. Every other frontmatter key containing `: ` is quoted, in double quotes, which is
what the prettier pre-commit hook writes. Add
`compatibility` (same `>-` scalar, at most 500 characters) only when running the skill needs
software the machine may not have, naming the runtime, its minimum version, and what fails
without it.

```yaml
---
name: my-skill
description: >-
  Use when doing X. It leaves Y: the colon here is literal, as are "quotes",
  'apostrophes', backslashes and # hashes. Wrap at ~98 chars, 2-space indent.
---
```

`>-` is the only style with **no escaping burden**: every character is literal, and `-` strips the
trailing newline. A plain scalar cannot contain `: `, single-quoted needs `''` doubling,
double-quoted needs `\` and `"` escaping.

Two mechanical rules keep folding lossless: **uniform 2-space indent** on every continuation line (a
more-indented line becomes a literal newline instead) and **no blank lines** inside the block.

Why: `>-` has no escaping burden. Claude Code cuts a description at 1,536 characters and the open Agent Skills format allows 1,024, but 300 keeps the listing small: once it overflows its budget, 1% of the context window, Claude Code drops whole descriptions, the least used skills first. Claude Code shows `<` and `>` as `&lt;` and `&gt;`. A reader of "[moment]: [list]" cannot tell what the list means, and two trigger checks on 2026-12-15 found no clear loading break from the "Use when" opening or the result sentence.
