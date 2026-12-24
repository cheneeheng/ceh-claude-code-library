# Plugin Authoring Context

Loaded when working under `plugins/`. Repo-wide context stays in the root `CLAUDE.md`.

The authoring decisions are the `.claude/rules/decision-*.md` files whose `paths` name `plugins/**`.
They load by themselves on the first matching read, and `grep -l 'plugins/' .claude/rules/*.md`
lists them. This file explains how they are checked.

## Skills

`validate.py` (the `templates` check) rejects a template without its schema line or its schema
file, a template that carries explanation, a template or schema no file in its plugin cites, a
template several skills hold that one of their `SKILL.md` files does not name, and a
skill whose `## Output` names a saved `.agents_workspace/` file but cites no template. The
`artifact-paths` check rejects a root `product/` path, and a `.md` path of a format with a YAML
source, anywhere under `plugins/standalone/` outside its allowlist, because every product artifact
lives in `.agents_workspace/product/` and is named by its `.yaml`. The `copies` check rejects a whole-file copy registered in `docs/CROSS_REFERENCES.md` that
differs from its canonical file, an identical copy left unregistered, a plugin root holding
`assets/` or `references/`, and a citation of either through `${CLAUDE_PLUGIN_ROOT}`.
Apart from `artifact-paths`, the same checks cover the repo-local skills, as
`tools/validate-plugins/README.md` describes.

`validate.py` cannot check part of speech, so the naming rule is a review rule.

## Frontmatter

`validate.py` enforces the `>-` scalar and the 300-character limit. The skill listing has a budget
of 1% of the context window, and agent descriptions load into every session too.

## Invocation

The validator checks that all three invocation keys are present, and that a skill a hook script
names sets `user-invocable: false`, apart from the scripts in `NAMES_TO_DETECT`. It also checks each
user-only skill's row in `ceh-every-session:whats-next`.
