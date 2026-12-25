Edit the pinned file `{file}` for the model `{target}`. Its frontmatter pins `model: {frontmatter_model}`,
and its edits were last accepted for: {edits_accepted_for}.

Fetch the general best-practices page, then these model guides in order. Each guide is written as
the differences from its predecessor, so together they describe what changed since the last accepted
edits (or, if never, the current generation of the model):

{guide_urls}

Read the file. Adapt it to both: the general page applies to every model, and the model guides
refine it for `{target}`. Where they disagree, the newest model guide wins. Remove instructions a
page says cause problems, and rewrite or add instructions where a page recommends a different
approach. Model-specific wording is fine here, since only `{target}` runs this file. Keep the
agent's role, tools, inputs, and output contract unchanged. Tie every edit to a page statement.

{apply_instruction}

An edit can leave the same rule worded the old way elsewhere. For each edit, look for `{file}` and
the section in `docs/CROSS_REFERENCES.md`, which lists text several files share, and search
`plugins/`, `docs/` and `.claude/skills/` for the wording it replaces. Edit only `{file}`, and list
every match in another file under `copies-to-update`.

Do not run `validate.py` or any other validator, because the caller runs them after your reply.

A script reads your reply. Reply with only one fenced YAML block, with exactly these two keys and
the fields shown, all of them required:

```yaml
proposed-edits:
  - where: <file>:<line>
    why: |-
      "<backing quote>" <its URL>
    before: |-
      <old wording>
    after: |-
      <new wording>
copies-to-update:
  - where: <file>:<line>
    old: |-
      <the old wording it still has>
    new: |-
      <the new wording it needs>
```

- `proposed-edits`: one entry per edit to `{file}`, applied or not.
- `copies-to-update`: one entry per place in another file.

Write `[]` for a list with no entry, as in `proposed-edits: []` when the file already fits the
model. Keep every free text in a `|-` block as shown, indented under its key, so quotes, colons and
code need no escaping. When the first line of a wording starts with a space, write `|2-` in place of
`|-`.
