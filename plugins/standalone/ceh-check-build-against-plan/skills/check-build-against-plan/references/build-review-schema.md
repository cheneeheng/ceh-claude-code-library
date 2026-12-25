# Build review schema

The report `check-build-against-plan` saves on every run to
`.agents_workspace/product/review/build/<YYYYMMDD-HHMMSS>-<plan-slug>.yaml`, with its `.md`
rendered beside it, one file per plan, edited in place by every later check of that plan's build.
A reference to it names the `.yaml`. Its layout is described
below. A check against a spec that is not a plan saves nothing.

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
- **Targets:** a build review's target is the plan's slug, and each round checks every plan item
  again, so a round's items are its findings and the Re-check, Merge and Tick off rules are met by
  the next round.

## Body

- **Plan:** the path of the plan checked.
- **Verdict:** the latest round's verdict, with the round number and what flips or settles it.
  `Done` when no item is Gap, Deviation, Extra or Failing, `Not yet` when one is, `Cannot judge`
  when no item could be checked.
- **Rounds:** one section per check, oldest first, with its date, the commit checked and its
  verdict, then a table of every plan item with its status and evidence as found, the count per
  status, the findings that could not be quoted (Unverified), in a fix run what was fixed and what
  was left, and in a gated fix one Gate line per gate round with each reviewer's result: passed, or
  the items it flagged.

The statuses are those of the skill's step 3: Built, Gap, Deviation, Extra, Failing and Cannot
verify. A Deviation, Extra or Failing item quotes the file it is about as `path:line` plus the
line, and a Gap quotes the plan line it is missing.

## build-review/v1: YAML with generated Markdown

A `build-review/v1` report is a copy of `../assets/build-review.template.yaml`, and the `.md` of
the same name is generated from it in the layout above, beside it. The YAML is the source: agents
read and edit it, and nobody edits the Markdown, which opens with `generated_from: <file>.yaml`
and a do-not-edit `generated_note`. The format in code is `build-review-model.py` beside this
file, and `scripts/artifact.py` in the skill checks and renders it through uv:

```bash
uv run --script scripts/artifact.py check <dir>/<file>.yaml   # errors, or a stale .md
uv run --script scripts/artifact.py render <dir>/<file>.yaml  # check, then write the .md
```

Exit `0` is valid, `1` lists each error as `<path>: <field path>: <error>`, `2` is any other
failure, and `3` means no model for that version. Field paths count from 0, so `rounds.0` is the
first round.

**Keys**, each required unless marked optional, and no other key allowed:

- `schema`: `build-review/v1`. `target`: the plan's slug, as in the file name. `plan`: the plan's
  repo-relative path.
- `rounds`: at least one, oldest first, each with `date` (an unquoted date), `commit` (the short or
  full hash checked, quoted when it is all digits), `verdict` (`Done`, `Not yet` or
  `Cannot judge`, as the Body says, checked against the items), `verdict_detail` (what flips or
  settles it, one line), `items`, `unverified` (a list of one-line findings that could not be
  quoted, `[]` when none) and `fixed` (a list of one line per item a fix run fixed or left, `[]`
  when the run fixed nothing, with a gated fix's later gate rounds adding their fixes to the same
  round's list), and `gate` (optional). A round keeps each item's status and evidence, and the
  verdict, as the check found them, and its `fixed` list notes each fix. The status and verdict
  after a fix show only in a new round, which a rerun of the whole check adds. A gate round is not a
  new round.
- `gate` (optional, only on a gated fix's round, the one whose `fixed` lists the fixes): one entry
  per gate round, in order, at most three, each with `reviewer_1` and `reviewer_2`, a list per
  reviewer of `<item> | <status> | <evidence>` lines copied from its returned block for every item
  the fix touched that it reported Gap, Deviation or Failing, `[]` when it passed. A line read
  from a reviewer's prose because its block failed the check twice opens with `read by hand:`.
  A pass changes no item and no verdict of the round, which stay the main session's check.
- `items`: one per plan item, each with `item` (the plan item, led by `In:`, `Design:`, `Out:` or
  `Phase <n> check`), `status` (one of the six statuses) and `evidence` (one line). The counts are
  rendered from the items, never stored.

**Quote a one-line value that holds `: ` or ` #`, or starts with a quote or a backtick**, because
YAML reads ` #` as a comment and refuses a plain value that starts with a backtick.
