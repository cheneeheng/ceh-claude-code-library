---
name: review-build-plan
description: >-
  Load this skill when a build plan or spec exists and nobody has built from it yet, even for a
  quick look before building: review it on scope, engineering, content, design, and developer experience,
  and end with a verdict. Trigger on "review this plan", "just check the phases", "review the
  spec".
argument-hint: "[plan-file]"
compatibility: >-
  Needs uv 0.4.19+, which runs scripts/artifact.py with Python 3.10+, pydantic 2 and PyYAML to check a
  plan/v2 plan and render its Markdown, and to check a VISION, STRATEGY or ARCHITECTURE YAML before reading it. Without uv the plan is saved unchecked and unrendered, and those files are
  read unchecked.
disable-model-invocation: false
user-invocable: true
license: Apache-2.0
---

# Review a Build Plan

Read a plan the way its builder will, before anything is built, and report every problem you find,
including minor ones and ones you are unsure of: step 6 grades them. A plan error caught here costs one edit. Caught in phase
four, it costs every phase built on it. Done means each applicable lens has run, every finding
quotes the plan, and the verdict is delivered.

## Procedure

1. **Find the plans.** Take the paths from the arguments, one or several. A slug given in place of a
   path is matched as the format's Location section says. With none, run
   `uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py list --status draft --status ready`,
   naming the plan folder after `list` when the repo's `CLAUDE.md` sets one. It prints each plan's
   file, status, creation time and title, newest first: take the first line, and say which. Name a
   plan it lists as `invalid`, whose status is broken, in the reply and never take it. Without uv,
   compare the status and creation time of each plan yourself. The format is in
   `${CLAUDE_SKILL_DIR}/references/plan-schema.md`. Several plans get one review: steps 2 to 7
   run once over all of them, and each plan gets its own findings, Record entry and saved review. With no plan but a spec (an issue, a PRD, a
   spec file), review the spec with the Scope lens and the gap checks of step 5, and skip what
   concerns phases. With neither, stop: there is nothing to review.

   **A `plan/v2` plan is checked first.** When `<slug>.yaml` sits beside the plan's `.md`, the
   YAML is the plan: read and edit it, never the `.md`. Before acting on it, run
   `uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py check <slug>.yaml`. When it exits 1
   with errors, stop and report them, because a stage that acts on a broken plan builds the wrong
   thing. When its only error is a stale `.md`, run the same command with `render` and go on.
   When it exits 3 or uv is missing, say in the reply that the plan went unchecked, and go on.
   The plugin's hook checks and renders the YAML on each write: run `render` yourself only when it
   says the check could not run, or no `.md` appears.

2. **Review from a fresh context when this session wrote the plans, or a plan already has a
   review file.** Dispatch one background subagent on the session's own model with every plan path
   and `${CLAUDE_SKILL_DIR}/SKILL.md`, told that the skill-folder variable in that file's commands
   is not set for it and stands for the folder holding the file, and to run steps 3 to 6 on each and return
   one fenced `yaml` block as the last thing in its final message, never saved: a list with one item per plan, each the
   plan's YAML path as `plan` and the plan-review/v4 keys of one round, without the keys only the
   main session sets (`date` and `fixes_made`, and a finding's `round`, `status`, `resolution` and
   `reopened`). Block style with every free-text value in double quotes, because a plan line
   holds backticks, `: ` and commas, which break a plain value or split a flow-style one:

   ```yaml
   - plan: "<path of the plan's YAML>"
     verdict: <Ready to build | Revise first | Rethink>
     lenses: ["<lens>"]
     skipped:
       - lens: "<lens>"
         reason: "<reason>"
     questions:
       - question: "<question>"
         recommended: "<answer>"
     unverified:
       - finding: "<finding>"
         why: "<why>"
     findings:
       - lens: "<lens>"
         severity: <blocking | advisory>
         plan_line: "<quoted plan line>"
         finding: "<finding>"
         fix: "<fix>"
   ```

   Never give it a review file, so earlier rounds cannot anchor it. One subagent reads
   the shared repo once, where one per plan would read it again for each. The author reads what
   they meant, a fresh reader reads what is written, and only the second is what the builder gets.
   A later round is a fix check, per Rounds below.

3. **Read what the plan rests on**: every file, route, model, and dependency it names in the
   repo. Read no business plan, even when an older plan links to one: the review judges
   the plan against the repo, the vision and the strategy only. A plan claim the repo contradicts
   is a finding. A plan claim that contradicts the repo's `VISION.yaml` or `STRATEGY.yaml` in
   `.agents_workspace/product/`, or its `VISION.md` or `STRATEGY.md` in `docs/`, the root, or
   where the repo's `CLAUDE.md` says, is a finding too. When a
   `VISION.yaml` or `STRATEGY.yaml` sits beside its `.md`, run
   `uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py check <file>.yaml` before reading it
   (formats in `${CLAUDE_SKILL_DIR}/references/vision-schema.md` and `strategy-schema.md`). On exit 1, stop and report its errors, because a review against a
   broken source judges the plan by the wrong standard. On a stale `.md` alone, read the YAML
   instead. On exit 2 or 3, or without uv, say in the reply that the file went unchecked, and go
   on.
4. **Run each lens that applies**, and name the ones you skip with the reason.

   | Lens                     | Applies                                   | Asks                                                                                                                                                                                                                                                                                                                                                     |
   | ------------------------ | ----------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
   | **Scope**                | Always                                    | Does In deliver the Goal, and is each item needed now? Does the core flow need anything under Out? Is there a cheaper path to the same Goal: an installed library, an existing component, a smaller MVP?                                                                                                                                                 |
   | **Engineering**          | The build includes code                   | Is each phase buildable from the ones before it? Does each Check prove its phase's Builds, or only that something runs? Are timeouts, retries, duplicate requests, and partial writes designed or left open? Do the Design's types rule out illegal states, is each shared value's writer named, and does each module expose only what its callers need? |
   | **Content**              | The deliverable includes documents        | Is each document's reader named, and does In deliver what that reader needs? Is each claim's source decided? Does the structure fit the repo's existing index and numbering? Is each phase buildable from the ones before it? Does each Check prove the content, such as every claim sourced and every link resolving, or only that the file exists?     |
   | **Design**               | The build has a user interface            | Does every screen in scope have its loading, error, and empty state? Does the plan say what the user sees after each action? Is the core flow as short as it can be?                                                                                                                                                                                     |
   | **Developer experience** | The callers are developers: lib, CLI, API | Can a caller reach a first working call from what the plan builds? Are names, error shapes, and defaults decided, or left to the builder? Does a breaking change get a migration path?                                                                                                                                                                   |

5. **Check the gaps every plan is checked for**, whatever the lenses: an In item no phase builds,
   a phase that builds something missing from In, a placeholder (`TODO`, `...`, "adjust as
   needed"), a name spelled two ways, a reference to a file, route, type, or field that neither the
   plan nor the repo defines, and any Design item from `write-build-plan` step 5 that applies and is
   neither settled nor deferred. What the plan cites to a named `ARCHITECTURE.yaml` entry counts as
   defined and settled once you have opened the file and found that entry, because a plan names such
   an entry instead of restating it. A cited entry that is not there is a finding. Before opening
   it, run `artifact.py check` on `ARCHITECTURE.yaml` as step 3 does for the vision (format in
   `${CLAUDE_SKILL_DIR}/references/architecture-schema.md`), with the same result on each exit
   code.
6. **Grade each finding.** **Blocking**: the build would stop, go wrong, or build the wrong thing.
   **Advisory**: the build succeeds, but worse than it could. Then give the verdict (see Output).
7. **Fix only on request.** By default the review edits no plan content, because the plan belongs
   to its author. It appends one Reviewed entry to the plan's Record (format in the plan format
   file), as a `record` entry in a `plan/v2` YAML or a line under `## Record` in a `plan/v1`
   Markdown plan, so the review stays part of the plan's trail. A spec that is not a plan gets no
   Record line. When asked to fix, fix blocking findings first and advisory ones only after a
   passing verdict, per Rounds. Edit the plan for each blocking finding whose fix the
   plan or the repo already settles, put a finding that would change In or Out under Open as a
   question with a recommended answer, and set `status: draft` while any blocking finding is open,
   back to `ready` once none is and no Open item blocks building.
   Wherever this skill sets `draft`, a `building` plan keeps its status, because the format allows
   `draft` only while no phase is done. Put each open blocking finding under Open instead, its
   question opening with `Blocks building:` and the recommended fix as its assumption, and remove
   that item once the finding is fixed.
   In the review file, set each finding it fixed to `fixed` and add the edit to its `resolution`.

## Rules

- **Quote or suppress.** Every finding quotes the plan line it is about. A missing item names the
  section it belongs in. A finding you cannot anchor goes under Unverified, not in the table.
- **Judge from the plan, not the brief.** A request like "just check the phases" narrows which
  lenses run, never how severe a finding is. Say where the brief asked for less.
- Review only what is unbuilt. In a `building` plan, review the phases still `todo` or
  `unplanned`. A `built` plan is checked against its build by
  `ceh-check-build-against-plan:check-build-against-plan`, not reviewed.
- During the review, put a question only the plan's owner can answer in the round's `questions`
  with a recommended answer. When the build would stop or go wrong without that answer, raise it
  as a blocking finding too.

## Rounds

A request for a review alone, or a review another skill starts, is one round: report, then ask
which findings to fix. A request that also asks for the fix, such as "review and fix", is the yes
for the blocking findings and runs at most three rounds without asking: a full cold review, then
fix checks. "Fix them" after a one-round report joins that loop with the report as round 1, for the
findings the user chose. A number of rounds the user types replaces the three. Count this loop's
rounds, not the earlier ones in the review file.

- Round 1 is the full cold review of step 2. A round 1 with no blocking finding ends the loop: the
  advisory findings are fixed only on the owner's yes, with no further round.
- After a round with blocking findings, the author fixes the blocking findings only. Advisory
  fixes wait for a passing verdict, because a fix made before the next round can add the defect
  that round finds.
- A later round runs only after a round with blocking findings the user wants fixed. One the user
  left out stays open, goes to no fix check and starts no round: set the plan to `status: draft`,
  and name the finding in the reply even when the fix check passes. A new blocking finding in the
  changed lines belongs to the loop. A later round is a fix check only when the previous round raised
  blocking findings and this session made the fixes, so it can quote the changed lines. A session
  that did not make them runs a full cold round instead.
- The fix check is one fresh subagent on the session's own model. Its brief holds the plan path
  and each blocking finding of the previous round, quoted from that round's Output, with the plan
  lines as they now read after its fix under it. It never gets the review file. It checks only
  that each finding is fixed and that the changed lines add no blocking finding, and returns the
  same fenced `yaml` block as a full round. The round is recorded with `lenses: [Fix check]` and an empty
  `skipped`.
- After a passing verdict, Ready to build, the advisory findings are fixed only on the owner's
  yes, with no further round, and the reply says they were not re-reviewed.
- When the loop's last round still has a blocking finding, start no further one. Report the open
  blocking findings and ask the owner once: run one more full round, fix them and build without a
  round, or rethink. With no owner present, start no round, set the plan to `status: draft`, and
  report the open findings. A later run on a review file whose last round is a fix check that still
  blocks asks the same question first, unless the owner's own request is to review again, which is
  the yes and runs a full cold round.
- A Rethink verdict ends the loop.

Why ask after the last round: a further round spends money, which the owner decides. The request to
review and fix already covers the rounds before it, and how many rounds a plan needs is not known
up front, so asking once at that point is still asking once.

## Output

The review fills `${CLAUDE_SKILL_DIR}/assets/plan-review.template.yaml`, per the `plan-review/v4` section of
`${CLAUDE_SKILL_DIR}/references/plan-review-schema.md`, one file per plan that every review of the plan adds a round
to. The plugin's hook checks the YAML on each write, renders the `.md` beside it
and returns each error to fix. When it says the
check could not run, or no `.md` appears, run
`uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py render <file>.yaml`. Never edit the
generated `.md`. On exit 2 or 3, or without uv, say in the reply that the review went unchecked and
unrendered.

| Verdict            | When                                                                               |
| ------------------ | ---------------------------------------------------------------------------------- |
| **Ready to build** | No blocking finding.                                                               |
| **Revise first**   | Blocking findings, each fixable by editing the plan.                               |
| **Rethink**        | A Scope finding changes what to build, or shows the Goal is out of reach as drawn. |

Save the whole review to the plan's review file in `.agents_workspace/product/review/plan/`,
because the Record line keeps only the verdict and counts, and the author fixing the plan in a
later session needs the findings and which are still open. Follow the schema's Review lifecycle:

1. Find the plan's file by its slug. With none, the file is
   `<YYYYMMDD-HHMMSS>-<plan-slug>.yaml`, started with
   `uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py new ${CLAUDE_SKILL_DIR}/assets/plan-review.template.yaml .agents_workspace/product/review/plan/STAMP-<plan-slug>.yaml`,
   which prints the path with the time in place of STAMP, then the template to fill. Without uv,
   take the time from `date +%Y%m%d-%H%M%S` and read the template. A found file of an older version
   is converted in place first, with
   `uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py convert <file>.yaml`, or by hand as the
   lifecycle says when that exits 3.
2. Before merging the new round, re-check each `open` finding against the current plan and set it
   `fixed`, adding `found fixed in round <n>` to its `resolution`, where the plan no longer has the
   defect.
3. Append the round, and add its findings with `round: <n>` and `status: open`, skipping one that
   repeats an `open` finding. One that repeats a `fixed` finding reopens it: set it `open` and add
   a note to its `reopened`.

The main session does this, never the subagent, which returns only its block. A report with more
than one fenced `yaml` block fails, even when one of them is right: take none of them. Before
merging, load the block with a YAML parser, such as
`uv run --no-project --with pyyaml python -c "import sys,yaml; print(yaml.safe_load(sys.stdin))"` with the block
on stdin, and check that each item holds only the keys of the example and that `verdict` and
`severity` take its values. On a report or block that fails any of these, send the subagent one
message asking for the block again with the error, since it still holds its review. On a second
failure, transcribe the round by hand and say so in the reply. Nothing is merged until one block
passes, so a retry writes nothing. Then merge by key. Before merging the round, read the cited plan line of every blocking finding, and drop one whose line does not say
what it claims, recording it in the round's `unverified` with the reason. Then set the round's
verdict from the findings that remain. Reply with the
verdict, the blocking findings, the findings still open from earlier rounds, and the path.

## Hands off to

- On **Ready to build** with no blocking finding still open, `ceh-build-plan:implement-from-plan`
  builds the plan phase by phase.
- On **Revise first**, the owner decides, per Rounds: after a one-round review which findings to fix,
  and after the loop's last round whether a further round runs.
