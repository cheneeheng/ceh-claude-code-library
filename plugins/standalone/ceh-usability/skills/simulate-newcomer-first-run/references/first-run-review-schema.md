# First-run review schema

The review `simulate-newcomer-first-run` writes to
`.agents_workspace/product/review/ux/<YYYYMMDD-HHMMSS>-<target>-first-run/UX_REVIEW.yaml`, with
its `.md` rendered beside it and the raw walker transcripts beside the report. The time comes from
one `date +%Y%m%d-%H%M%S` call when the folder is first made and never changes. A reference to it
names the `.yaml`. Its layout is `first-run-review.template.md`.

**Lookup:** a later run of the skill on the same target finds the newest folder in
`.agents_workspace/product/review/ux/` whose name matches `^\d{8}-\d{6}-<target>-first-run$`, and
adds a round to its report, so a first-run review never adds a round to an interface review of the
same target. With none, it makes a new folder.

**Older reports** are read, never edited: a `first-run-audit/v1` or `/v2` report in
`.agents_workspace/product/audit/ux/<target>/run-<NNN>/UX_AUDIT.yaml` or `ux-audits/` stays as
written. No skill carries a model for them any more, so `artifact.py check` exits 3 on one and a
reader takes its `.md`.

## Frontmatter

- `target`: the product walked.
- `date`: the date of the latest round.
- `commit`: the commit the latest round walked.
- `gate`: the latest round's gate score out of 5, or out of the remainder with N/A criteria
  (`4/4, 1 N/A`).
- `verdict`: `Done`, `Not yet` or `Cannot judge`.

## Header

- **Verdict:** the verdict and what flips or settles it.
- **Goal:** the one sentence from step 1.
- **Milestones & budget:** each milestone with its action budget.
- **Audience baseline:** verbatim from step 2.
- **Frozen set:** verbatim: what a newcomer actually receives.
- **Walkers:** the personas run, those skipped and why, and how they ran: `in parallel`,
  `serially`, or `in isolated copies`.
- **Method:** stays as the template words it.
- **Gate:** the same score as the frontmatter.

## Sections

- **Results:** one row per persona: the furthest milestone reached, why the walk stopped, actions
  used against the budget, external lookups, machine wait in seconds, and the ID of its first
  stall. Then the estimated newcomer time to goal, from the cost model, not measured, plus the
  machine wait.
- **Findings:** one `### <ID>: <severity>: <one-line title>` per finding. Severity is `Blocker`,
  `Detour`, `Friction`, or `Polish`. **Where** is the `file:line`, screen, or command. **Persona**
  is who stalled. **Expected / got** is what they thought would happen, and what happened.
  **Missing knowledge** is the fact they needed and did not have. **Fix** is the concrete change.
- **Hypotheses:** suspected problems no walker stalled on, unranked.
- **Not covered:** what this method cannot measure, and what was delegated to accessibility.
- **Rounds:** one line per round, oldest first: its date, the commit walked and its gate.

## first-run-review/v1: YAML with generated Markdown

A `first-run-review/v1` report is `UX_REVIEW.yaml`, a copy of `first-run-review.template.yaml`, and
`UX_REVIEW.md` is generated from it in the layout above, beside it. The YAML is the source: agents
read and edit it, and nobody edits the Markdown, which opens with `generated_from: UX_REVIEW.yaml`
and a do-not-edit `generated_note`. The templates named here are in the `assets/` folder of the
skill that owns this format, and of any other skill that starts a file from them. A skill without
one does not need it: this file and the model hold the whole format. The format in code is
`first-run-review-model.py` beside this file, and `scripts/artifact.py` in the skill checks and
renders it through uv, picking the model by the file's `schema:` key, since the interface review
saves a `UX_REVIEW.yaml` too:

```bash
uv run --script scripts/artifact.py check <dir>/UX_REVIEW.yaml   # errors, or a stale .md
uv run --script scripts/artifact.py render <dir>/UX_REVIEW.yaml  # check, then write the .md
```

Exit `0` is valid, `1` lists each error as `<path>: <field path>: <error>`, `2` is any other
failure, and `3` means no model for that version. Field paths count from 0, so `results.0` is the
first persona's row.

**Keys**, each required unless marked optional, and no other key allowed:

- `schema`: `first-run-review/v1`. `target`: one line. `date`: an unquoted date.
- `commit`: the latest round's commit, 7 to 40 lowercase hex characters, never a name such as
  `HEAD`, because `write-evidence-report` runs `git log <commit>..HEAD` on it.
- `verdict`: `Done` when the gate passes on every measured criterion (`score` equals `out_of`),
  `Not yet` otherwise, `Cannot judge` when no walk could run. The model checks the first two.
  `verdict_detail`: one line on what flips or settles it.
- `rounds`: at least one, oldest first, each with `date`, `commit` and `gate`. A re-run after a
  fix adds a round. The top-level `commit` and `gate` equal the last round's, which the model
  checks.
- `goal`: one line. `milestones`: `name` and `budget` (actions), at least one. `audience` and
  `frozen_set`: verbatim, in `|` blocks.
- `walkers`: `run` (the personas run, at least one), `skipped` (`persona` and `why`) and `mode`
  (`in parallel`, `serially` or `in isolated copies`).
- `gate`: `score`, `out_of` and `na`, with `score <= out_of` and `out_of + na == 5`, rendered
  `<score>/5` when `na` is 0 and `<score>/<out_of>, <na> N/A` otherwise.
- `results`: `persona`, `furthest`, `stop_reason`, `actions`, `budget` (the budget of the milestone
  it was walking, rendered `<actions>/<budget>`), `lookups`, `wait_s` (seconds) and `first_stall`
  (optional), which names a finding in the file.
- `minutes`: the estimated newcomer time to goal from the cost model. The renderer adds the machine
  wait, the sum of every `wait_s`.
- `findings`: `id` (unique), `severity` (`Blocker`, `Detour`, `Friction` or `Polish`), `title`,
  `where`, `persona`, `expected`, `got`, `missing_knowledge` and `fix`.
- `hypotheses` and `not_covered`: one string each. An empty list is `[]` and renders as `None`.

**Free text goes in `|` blocks or double quotes**, because ` #` starts a YAML comment, and every
value is strict, so quote a value such as `1.10` that must stay text. Never escape a quote inside
single quotes: YAML keeps the backslash there, so `'say \"hi\"'` renders as `say \"hi\"`.
