# Structured-output audit schema

The audit `find-unstructured-outputs` saves to
`.agents_workspace/product/audit/structured-output/<YYYYMMDD-HHMMSS>-<session-id>-<target>.yaml`,
with its `.md` rendered beside it. Every run writes a new file, never edited after. A reference to
it names the `.yaml`. Its layout is `../assets/structured-output-audit.template.md`, relative to
this file. The time comes from one `date +%Y%m%d-%H%M%S` call, and the session id is the whole id
of the session that ran the audit. `<target>` is a short label for the scope: the component or
plugin name for one path, a label the invocation gives (such as a stage name, `prove`), otherwise
`plugins`.

A later agent takes this file to implement the fixes, so every `should` row carries by key what
that agent needs: the output, where it is written, who reads it and where, the fields the reader
uses, and where it interprets prose today.

## structured-output-audit/v1: YAML with generated Markdown

A `structured-output-audit/v1` audit is a copy of `../assets/structured-output-audit.template.yaml`,
and the `.md` of the same name is generated from it in the layout above, beside it. The YAML is
the source, and nobody edits the Markdown, which opens with `generated_from: <file>.yaml` and a
do-not-edit `generated_note`. The format in code is `structured-output-audit-model.py` beside this
file, and `scripts/artifact.py` in the skill checks and renders it through uv:

```bash
uv run --script scripts/artifact.py check <dir>/<file>.yaml   # errors, or a stale .md
uv run --script scripts/artifact.py render <dir>/<file>.yaml  # check, then write the .md
```

Exit `0` is valid, `1` lists each error as `<path>: <field path>: <error>`, `2` is any other
failure, and `3` means no model for that version. Field paths count from 0, so `outputs.0` is the
first row.

**Keys**, and no other key allowed:

- `schema`: `structured-output-audit/v1`. `date`: an unquoted date. `target`: as in the file name.
  `code_ref`: the short commit SHA the subject was read at.
- `subject`: a list of the paths audited, at least one.
- `summary`: a `|` block, what the audit found in a few lines.
- `outputs`: one item per output, at least one, with `id` numbered 1, 2, 3 in order (checked):
  - `component`: the skill or agent that writes it, as `<plugin>:<name>`, or a hook or script, as
    `<plugin>:<script path>`.
  - `output`: what is written, one line.
  - `written_at`: where the component writes it, `path:line` or `path:start-end`.
  - `reader`: who reads it, one line, `person` when only a person does.
  - `read_at`: where the reader reads it, a location, or `null` when the reader is a person, a
    tool outside the repo, or none was found. Required on a `should` row.
  - `verdict`: one bare token, `already` (already structured), `should` (should be structured),
    `prose` (prose is right) or `unclear`.
  - `note`: optional, one line.
  - On a `should` row only, all required: `fields` (the fields the reader uses, at least one),
    `interpreted_at` (the location where the reader interprets prose), `shape` (`none` when no
    shape is defined, `grammar` when a shape with no model is: a line grammar, a fixed-column
    table, a template), `evidence` (each failure to read this output's content, as
    `<path>: <what failed>`, and the shape count of its real samples, `[]` when none) and `verified` (`true` when this session opened the
    reader, `false` otherwise).
  - On an `unclear` row only, required: `settle`, what would settle it.
- `notes`: what was seen outside the subject, such as code that parses a reply only to re-display
  it. `not_covered`: each part of the subject not judged, with why. Each a list, `[]` when empty.

The model rejects a `should` key on any other row and `settle` on any row but `unclear`, so a row
says only what its verdict means.

## Body

The renderer counts the verdicts from the rows, so nobody counts by hand. It lists the `should`
rows strongest first, evidence before none, then `none` shape before `grammar`, then the unclear
rows with what would settle each, the full inventory table, the notes, and what was not covered.

**Quote a one-line value that holds `: ` or ` #`, or starts with a quote or a backtick**, because
YAML reads ` #` as a comment and refuses a plain value that starts with a backtick.
