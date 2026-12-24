---
schema: decision-rule/v2
decided: 2026-11-20
source: "plugins/CLAUDE.md (f366fe9)"
paths:
  - "plugins/**"
  - ".claude/skills/**"
---

# Output templates

Every file a skill saves has a versioned template, `<schema>.template.md` in the skill's
`assets/`, its frontmatter opening with `schema: <schema>/v<N>`. Each template has a
schema, `<schema>-schema.md` in the `references/` beside that `assets/` folder, which says where the
file is saved, names the template as `../assets/<schema>.template.md`, and explains every field and
section. Only the skill that owns a format, and a skill whose `SKILL.md` names the template because
it starts a file from it, carries the template. A skill that only reads or edits the format carries
the schema, and the model of a YAML format, and no template (decided by the user on 2026-12-22). A
schema copied into another skill therefore names its template by file name alone, never by a path.
The template is a bare skeleton: short placeholders (`<title>`) and choices as `<a | b>`,
with comments, explanation, and examples in the schema. The skill body cites both instead of
spelling the format inline. A reference file cites a sibling folder's file relative to itself
(`../assets/<file>`). Bump `v<N>` when a required field or heading is renamed or removed. Out of
scope: what the user ships, and a file a script generates from a templated one.

A format may instead be YAML validated end to end: `<schema>.template.yaml`, whose first key is
`schema: <schema>/v<N>`, with `<schema>-model.py` beside the schema file holding its pydantic model
and Markdown renderer. The skill saves the YAML, and the Markdown generated from it is saved
beside it with `generated_from: <file>.yaml` and a do-not-edit `generated_note` in its
frontmatter, its body inside a prettier-ignore range, and never edited by hand. In a plugin with
the artifact hook (`decision-artifact-validation.md`), the hook checks the YAML and renders the
Markdown on each write, so a skill there names `artifact.py render` only as the step for a run
where the hook could not check or no `.md` appeared. A skill with no such hook, in a `READERS`
plugin or `.claude/skills/`, runs `render` after its last edit. A skill that starts a file with a
time in its name gets the path and the template from one call, `artifact.py new <template> <path>`,
where the path holds `STAMP` for the time, and falls back to `date` only without uv (agreed by the
user on 2026-12-24). The YAML formats are the ones with a `<schema>-model.py`. A YAML file
that only scripts read, such as `prompting-guide-audit.yaml`, has a schema, a template and a model,
and no renderer or Markdown (agreed by the user on 2026-12-22).

Why: the format lives in one pair of files, and each saved file names its version. A YAML format
adds the model, so every field of the file, body included, is checked rather than described.
A template is used only to start a file, so a copy in a skill that never starts one is a file to
keep in step that nothing opens. A render the hook already did, or a separate call for the time, is
a call every save pays for nothing.
