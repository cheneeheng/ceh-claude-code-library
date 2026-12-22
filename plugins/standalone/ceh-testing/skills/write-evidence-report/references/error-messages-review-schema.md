# Error messages review schema

The review `review-error-messages` writes to
`.agents_workspace/product/review/ux/<YYYYMMDD-HHMMSS>-<target>-error-messages/ERROR_MESSAGES.yaml`,
with its `.md` rendered beside it. The time comes from one `date +%Y%m%d-%H%M%S` call when the
folder is first made and never changes. A reference to it names the `.yaml`. Its layout is
`error-messages-review.template.md`.

**Lookup:** a later run of the skill on the same target finds the newest folder in
`.agents_workspace/product/review/ux/` whose name matches
`^\d{8}-\d{6}-<target>-error-messages$`, and adds a round to its report. With none, it makes a
new folder.

**Older reports** are read, never edited: an `error-messages-audit/v1` or `/v2` report in
`.agents_workspace/product/audit/ux/<target>/run-<NNN>/ERROR_MESSAGES.yaml` stays as written. No
skill carries a model for them any more, so `artifact.py check` exits 3 on one and a reader takes
its `.md`.

## Frontmatter

- `target`: the product or codebase reviewed.
- `date`: the date of the latest round.
- `commit`: the commit the latest round read.
- `verdict`: `Done`, `Not yet` or `Cannot judge`.
- `harvested`: the number of messages harvested.
- `already_complete`: how many satisfied all three parts before any rewrite. This is the number
  that moves when a codebase gets better.

## Body

- **Verdict:** the verdict and what flips or settles it.
- **Counts:** the same two numbers as the frontmatter, at the top, because they tell whether the
  next pass is worth running.
- **Triage:** one row per message. Location is the `path:line`, and Current text the message as
  found. Columns 1, 2, and 3 are the skill's three parts, each `✓` or `✗`. Severity is `Blocker`,
  `Detour`, `Friction`, or `Polish`. Rewrite is the new text. Applied is `yes`, or `no` with the
  reason it was left.
- **Systemic causes:** each shared handler or wrapper behind several `✗` rows, and whether it was
  fixed once.
- **Rounds:** one line per round, oldest first: its date and the commit read.

## error-messages-review/v1: YAML with generated Markdown

An `error-messages-review/v1` report is `ERROR_MESSAGES.yaml`, a copy of
`error-messages-review.template.yaml`, and `ERROR_MESSAGES.md` is generated from it in
the layout above, beside it. The YAML is the source: agents read and edit it, and nobody edits the
Markdown, which opens with `generated_from: ERROR_MESSAGES.yaml` and a do-not-edit
`generated_note`.
The templates named here are in the `assets/` folder of the skill that owns this format, and of any
other skill that starts a file from them. A skill without one does not need it: this file and the
model hold the whole format.
The format in code is `error-messages-review-model.py` beside this file, and
`scripts/artifact.py` in the skill checks and renders it through uv:

```bash
uv run --script scripts/artifact.py check <dir>/ERROR_MESSAGES.yaml   # errors, or a stale .md
uv run --script scripts/artifact.py render <dir>/ERROR_MESSAGES.yaml  # check, then write the .md
```

Exit `0` is valid, `1` lists each error as `<path>: <field path>: <error>`, `2` is any other
failure, and `3` means no model for that version. Field paths count from 0, so `rows.0` is row 1.

**Keys**, each required unless marked optional, and no other key allowed:

- `schema`: `error-messages-review/v1`. `target`: one line. `date`: an unquoted date.
- `commit`: the latest round's commit, 7 to 40 lowercase hex characters, never a name such as
  `HEAD`, because `write-evidence-report` runs `git log <commit>..HEAD` on it.
- `verdict`: `Done` when every row is rewritten or left with a stated reason and no `Blocker` row
  is left unapplied, `Not yet` when one is, `Cannot judge` when no message could be harvested. The
  model checks the first two. `verdict_detail`: one line on what flips or settles it.
- `rounds`: at least one, oldest first, each with `date` and `commit`. The top-level `commit`
  equals the last round's, which the model checks.
- `harvested` and `already_complete`: ints, with `already_complete <= harvested`.
- `rows`: `location`, `current`, `checks` (exactly three booleans, the skill's three parts, rendered
  `✓` or `✗`), `severity` (`Blocker`, `Detour`, `Friction` or `Polish`), `rewrite`, `applied`, and
  `reason` (optional), given exactly when `applied` is false. The renderer numbers the rows from 1.
- `systemic`: `handler`, `rows` (the row numbers it is behind, each a row in the file) and `fixed`.
  An empty list is `[]` and renders as `None`.

**Free text goes in `|` blocks or double quotes**, because ` #` starts a YAML comment, and every
value is strict, so quote a value such as `1.10` that must stay text. Never escape a quote inside
single quotes: YAML keeps the backslash there, so `'say \"hi\"'` renders as `say \"hi\"`.
