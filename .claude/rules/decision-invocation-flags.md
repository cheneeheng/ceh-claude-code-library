---
schema: decision-rule/v2
decided: 2026-12-13
source: "plugins/CLAUDE.md (1778e9c)"
paths:
  - "plugins/**"
  - ".claude/skills/**"
---

# Invocation flags

Every skill states `disable-model-invocation`, `user-invocable`, and `license` explicitly, in one
of three cases:

- Model only (`false`, `false`): standards and gates applied at a moment, and skills a hook,
  router, agent, or skill calls. Every skill a hook script names is model only. The one exception is
  a script that names a skill only to detect that it ran, listed by name in `NAMES_TO_DETECT` in
  `tools/validate-plugins/checks/repo_rules.py` with its reason. A model-only skill's
  `docs/CATALOG.md` Invoke cell reads `Model-only, no slash command`.
- User only (`true`, `true`): runs that are the human's decision to start. Rare, and each gets a
  row in the User-only skills table of `ceh-every-session:whats-next`. The row is for plugin skills only,
  because `whats-next` ships to users who do not have this repo's `.claude/skills/`.
- Model and user (`false`, `true`): everything else, the default.

When a hook names the skill on every firing, its description is one line: what the skill is, with
no trigger phrases and no mention of the hook.

Why: the frontmatter says who invokes the skill, and a hook-delivered skill has no moment for trigger phrases to fire on.
A standard that holds the whole session, such as `write-less-code`, has no moment of its own, so the
hook is its delivery and trigger phrases only cost listing space. User only is rare because the
library is agents-first: such a skill drops out of the skill listing, so no natural-language
request, agent, workflow stage, or `Invoke the Skill tool` call can start it.
