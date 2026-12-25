# Test review schema

The review `review-test-suite` saves to
`.agents_workspace/product/review/test/<YYYYMMDD-HHMMSS>-<target>.yaml`, with its `.md` rendered
beside it, one file per suite, edited in place by every later review of that suite. A reference to
it names the `.yaml`. A subagent in report-only mode returns one round and its findings as YAML
instead, and its caller merges and renders them. Its layout is described below. The
templates named here are in the `assets/` folder of the skill that owns this format. A skill
without one does not need it: this file and the model hold the whole format. `<target>` is the suite's folder, named as a path: relative to the repo
root, with every `/` and `.` replaced by `-`, so `tests/unit` is `tests-unit`.

**Older reports** are read, never edited: a `test-audit/v1` or `/v2` report in
`.agents_workspace/product/audit/test/` or `test-audits/` stays as written. No skill carries a
model for them any more, so `artifact.py check` exits 3 on one, and the lookup below never finds
one, since it searches `review/test/` only.

## Review lifecycle

Every saved review follows these rules, whatever its kind. The section is copied word for word
into each review format's schema, and only the Targets line differs.

- **Name:** `.agents_workspace/product/review/<kind>/<YYYYMMDD-HHMMSS>-<target>.yaml`, the time
  printed by `artifact.py new` when the file is first saved, never changed after. It
  carries no session id, because several sessions edit a review in place.
- **Lookup:** match names in the kind's folder against
  `^\d{8}-\d{6}-([0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}-)?<target>\.yaml$`, so an older name
  with a session id counts and `layout` never matches `workspace-layout`, and take the newest by
  time prefix. With none, save a new file. Older duplicates are left as written.
- **Convert:** a round that edits a found file of an older YAML version first runs
  `artifact.py convert` on it, which rewrites it in place in the new version with its name and every
  round, finding, status and note kept. On exit 3 that version has no model left: rewrite the file by
  hand, its content becoming round 1 and each of its findings `open`. A file no round edits stays in
  its version.
- **Cold round:** the reviewer reads the target before the review file, and a subagent reviewer
  gets the target and never the file, so earlier rounds cannot anchor it.
  A fix-check round, in a skill that has one, gets the previous round's blocking findings and the
  lines each fix changed, never the file.
- **Re-check:** before a round is merged, each `open` finding is read against the current target
  and set `fixed`, adding `found fixed in round <n>` to its `resolution`, where the target no
  longer has the defect.
- **Merge:** a finding that repeats an `open` one is not added again, and one that repeats a
  `fixed` one reopens it: it is `open` again, with a note added to its `reopened` and its
  `resolution` kept.
- **Tick off:** the session that makes a fix sets the finding's status and adds to its `resolution`
  (the edit, commit or PR, or why it will not be fixed) when it knows of the review file.
- **Targets:** the suite's folder, named as a path, as at the top of this file, so a target
  `tests` never matches `-unit-tests`.

## Body

- **Verdict:** the latest round's verdict, `Done`, `Not yet`, or `Cannot judge`, with the round
  number and what flips or settles it.
- **Findings:** one bullet per finding across every round, blocking first, then question, then
  advisory: the `path:line` (or the module, for a mutation result), the label, the finding quoting
  the code it is about, then the round that raised it and its status, `open`, `fixed: <commit>` or
  `won't fix: <reason>`. A reopened finding shows every note in time order, as in
  `open; resolved: <commit>; reopened: <note>`. For example:

  ```
  - `tests/unit/test_billing.py:41` [blocking] `def test_charge_card(client):` no assertion, only checks no exception raised (round 1, open)
  - `src/discount.py:17` [blocking] `if total >= threshold:` 3 surviving mutants (`>=` → `>` unnoticed) (round 1, open)
  ```

- **Labels and severities:** `blocking`, the work cannot be called done until it is fixed.
  `advisory`, better if fixed, but done without it. `question`, the reader cannot tell without an
  answer. `HIGH`, a wrong result, or harm to a user or their data. `MEDIUM`, it works, but breaks
  a stated rule. `LOW`, wording or polish.
- **Fixed:** each fix made on the user's yes, with the finding it closes.
- **Rounds:** one section per round, oldest first, with its date, the commit reviewed, its verdict,
  its mode, the verdict detail, each command run and its verdict, including checks skipped and why,
  and the findings that could not be anchored to quoted code.

## test-review/v2: YAML with generated Markdown

A `test-review/v2` review is a copy of `test-review.template.yaml`, and the `.md` of the
same name is generated from it in the layout above, beside it. The YAML is the source: agents read
and edit it, and nobody edits the Markdown, which opens with `generated_from: <file>.yaml` and a
do-not-edit `generated_note`. The format in code is `test-review-model.py` beside this file, and
`scripts/artifact.py` in the skill checks and renders it through uv:

```bash
uv run --script scripts/artifact.py check <dir>/<file>.yaml   # errors, or a stale .md
uv run --script scripts/artifact.py render <dir>/<file>.yaml  # check, then write the .md
```

Exit `0` is valid, `1` lists each error as `<path>: <field path>: <error>`, `2` is any other
failure, and `3` means no model for that version. Field paths count from 0, so `findings.0` is
the first finding.

**Keys**, each required unless marked optional, and no other key allowed, every value one line:

- `schema`: `test-review/v2`. `target`: as in the file name.
- `rounds`: at least one, oldest first, each with `date` (an unquoted date), `commit` (7 to 40
  lowercase hex characters), `mode` (`fix` or `report-only`), `verdict` (`Done`, `Not yet` or
  `Cannot judge`), `verdict_detail`, `commands` (at least one, each a `command` and its
  `verdict`) and `unverified` (one line per finding). `Done` allows no blocking finding raised in
  that round and `Not yet` needs one, which the model checks. `Cannot judge` is for a suite that
  could not be run or read.
- `findings`: `round` (the round that raised it), `label` (`blocking`, `question` or `advisory`),
  `location` (a `path:line` or a module, with no spaces), `finding`, quoting the code, `status`
  (`open`, `fixed` or `won't fix`), and `resolution` and `reopened` (both optional).
- `resolution` and `reopened`: lists of one-line notes, oldest first. Each time the finding is
  fixed or declined, `resolution` gains a note, and each time it then comes back, `reopened` does.
  An `open` finding has as many of one as of the other, none when it is new, and a `fixed` or
  `won't fix` one has one `resolution` note more.
- `fixed`: `fix` and `closes`, one per fix made on a yes.
- An empty list is `[]` and renders as `None`.

**Quote a value that holds `: ` or ` #`, or starts with a quote or a backtick**, because YAML
reads ` #` as a comment and refuses a plain value that starts with a backtick.

**A `test-review/v1` file** is still checked and rendered until a round converts it. It differs in its
findings only: `resolution` is one line, required exactly when `status` is not `open`, and there is no
`reopened`.
