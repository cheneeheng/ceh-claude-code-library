---
name: check-build-against-plan
description: >-
  Load this skill when checking whether finished work is what a plan said to build: every item
  built, nothing unplanned added, each phase's check still passing. Report-only unless asked to fix.
  Trigger on "check the build against the plan", "did we build what we planned".
argument-hint: "[plan-file]"
compatibility: >-
  Needs uv 0.4.19+, which runs scripts/artifact.py with Python 3.10+, pydantic 2 and PyYAML to check a
  plan/v2 plan and a build-review/v1 report and render their Markdown. Without uv both are saved
  unchecked and unrendered.
disable-model-invocation: false
user-invocable: true
license: Apache-2.0
---

# Check the Build Against the Plan

Compare the repo with what its plan said to build, item by item, and report every gap,
deviation, and unplanned extra with evidence. Tests show that what exists works. This check shows
whether what exists is what was planned, which no test can, because nobody writes a test for a
feature that was never built. Done means every plan item has a status and the report is delivered.

## Procedure

1. **Find the plan.** Take the path from the arguments, matching a slug given in place of a path
   as the format's Location section says. With none, run
   `uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py list --status building --status built`,
   naming the plan folder after `list` when the repo's `CLAUDE.md` sets one. It prints each plan's
   file, status, creation time and title, newest first: take the first line, and say which. Name a
   plan it lists as `invalid`, whose status is broken, in the reply and never take it. Without uv,
   compare the status and creation time of each plan yourself. The format is in
   `${CLAUDE_SKILL_DIR}/references/plan-schema.md`. With no plan, use the spec the user names: an
   issue, a PRD, or a README section. With neither, stop: there is nothing to check against.

   **A `plan/v2` plan is checked first.** When `<slug>.yaml` sits beside the plan's `.md`, the
   YAML is the plan: read and edit it, never the `.md`. Before acting on it, run
   `uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py check <slug>.yaml`. When it exits 1
   with errors, stop and report them, because a stage that acts on a broken plan builds the wrong
   thing. When its only error is a stale `.md`, run the same command with `render` and go on.
   When it exits 3 or uv is missing, say in the reply that the plan went unchecked, and go on.
   The plugin's hook checks and renders the YAML on each write: run `render` yourself only when it
   says the check could not run, or no `.md` appears.

2. **List the plan items.** One row per Scope In item, per Design decision, per Scope Out item
   (which must be absent), and per phase Check.
3. **Check each item against the repo's files**, and give it one status:

   | Status            | Meaning                                                                                               |
   | ----------------- | ----------------------------------------------------------------------------------------------------- |
   | **Built**         | Present and matching the plan                                                                         |
   | **Gap**           | Planned and missing                                                                                   |
   | **Deviation**     | Present, but different from the plan: a renamed field, another route path, a section in another order |
   | **Extra**         | Built, but listed under Out or absent from the plan                                                   |
   | **Failing**       | A phase marked `done` whose Check fails now                                                           |
   | **Cannot verify** | The files cannot settle it, such as a check that needs a service you lack                             |

   Run every phase Check that can run. Start the Checks that depend on no other's result and share
   no state (a database, a port) in one response, and read the files for independent items the
   same way. A phase marked `done` is evidence of when it passed, not that it passes now.

4. **Fix only on a yes.** The check changes no file and no plan content until the user chooses
   what to fix (step 6 only appends its Record line, and Output saves the report), because filling
   a gap is building and belongs to whoever owns the build. Fix the chosen Gaps and Deviations
   whose correct form the plan states, as Fixing findings says, rerun the affected Checks, and
   leave the rest reported. A round keeps each item's status and evidence, and the verdict, as the
   check found them, and its `fixed` list notes each fix. The status and verdict after a fix show
   only in a new round, which a rerun of the whole check adds. A gate round is not a new round. So
   the result of the rerun Checks goes in the reply, not in the round's items.

   A request for the check alone, or a check another skill starts, is one round: report, then ask. A
   request that also asks for the fix, such as "check and fix", loops: fix every item you may fix,
   then run steps 2, 3 and 6 again as a new round of the report. "Fix them" after a one-round report
   joins the loop with that report as round 1, for the items the user chose. Stop when a round leaves
   none of those items to fix, or after three rounds, or the number the user types. Then report what
   is still open and ask the user, or only report with no user present. A fix the user asks for after
   the last round gets its Checks rerun and no new round. A gated fix (step 5) runs its gate rounds
   in place of this loop.

5. **Gate the fix with two reviewers, when asked** ("gate it", "two reviewers", "don't trust one
   pass"). It costs two extra checks per round, so it runs only on request. After the fixes,
   dispatch two background subagents on the session's own model, in parallel, or one after the
   other when a phase Check uses state both would share (a database, a port), because a clash
   there looks like a Failing item. Give each the same brief: the plan path,
   `${CLAUDE_SKILL_DIR}/SKILL.md`, that the skill-folder variable in that file's commands is not
   set for it and stands for the folder holding the file, and "run steps 1 to 3, report only: save
   no file, append no Record line, and end your final message with one fenced `yaml` block,
   nothing after it", in this shape:

   ```yaml
   items:
     - item: "<plan item, led by In:, Design:, Out: or Phase <n> check>"
       status: <Built | Gap | Deviation | Extra | Failing | Cannot verify>
       evidence: "<path:line and the quoted line, or the plan line a Gap misses>"
   unverified:
     - "<finding that could not be quoted>"
   ```

   Block style, every free-text value in double quotes and paths written with `/`, because an
   item holds backticks, `: ` and commas that a one-line mapping misreads, and a backslash in
   double quotes is an escape. Neither reviewer sees this session or the other's report, so neither
   inherits the fixer's belief that the fix worked. Write each block to a scratchpad file with the
   Write tool and check it before using it:

   ```bash
   uv run --no-project --with "pyyaml>=6,<7" python -c "import sys,yaml; d=yaml.safe_load(open(sys.argv[1],encoding='utf-8')); S={'Built','Gap','Deviation','Extra','Failing','Cannot verify'}; assert isinstance(d,dict) and set(d)=={'items','unverified'}, 'top keys must be items and unverified'; assert all(isinstance(i,dict) and set(i)=={'item','status','evidence'} and i['status'] in S for i in d['items']), 'each item needs exactly item, status, evidence, with status one of the six'; print('ok')" <block file>
   ```

   It prints `ok` on a good block and exits 1 with the error otherwise. On a failure, send that
   reviewer one SendMessage with the error, asking for the block again. On a second failure, read
   its prose by hand, say so in the reply, and open its flagged lines with "read by hand:". The
   build passes only when both report no Gap, Deviation, or Failing on an item the fix touched.
   Otherwise fix exactly the items either one flagged, quoting its finding, and nothing else, add
   those fixes to the same round's `fixed`, then gate again with two fresh reviewers. Each gate
   round, once both blocks are read, adds one entry to that round's `gate`: `reviewer_1` and
   `reviewer_2` each list `<item> | <status> | <evidence>`, copied from the block, for every item
   the fix touched that it reported Gap, Deviation or Failing, `[]` when it passed. A pass
   changes no item and no verdict of that round. Stop after three gate rounds and report what is
   still flagged, by which reviewer, and the fixes each gate round tried.

6. **Record the check in the plan.** Append one Checked entry to the plan's Record, as a `record`
   entry in a `plan/v2` YAML or a line under `## Record` in a `plan/v1` plan: the count per status,
   each item that is not Built, and `report <path>` naming the saved report. It is the one write
   to the plan a check makes, so the plan keeps how its build was checked. The entry gives its
   round as found, also after a fix, and a rerun appends its own entry. Checking against a spec that
   is not a plan writes nothing.

## Rules

- **Quote or suppress.** A Deviation, Extra, or Failing finding quotes the file it is about, as
  `path:line` plus the line itself. A Gap quotes the plan line it is missing. A finding you
  cannot quote goes under Unverified, not in the table.
- **Judge from the files, not the brief.** A request that says "skip the frontend" or "minor
  issues only" narrows where to look, never how severe a finding is. Report every finding at its
  real status, and say where the brief asked for less.
- A Deviation where the build may be right and the plan wrong is reported, never fixed: which one
  changes is a decision for whoever owns the plan.

## Output

```markdown
## Build vs plan: <plan path>

| Plan item                                           | Status    | Evidence                                                                                           |
| --------------------------------------------------- | --------- | -------------------------------------------------------------------------------------------------- |
| In: user can reset password                         | Gap       | plan: "In: user can reset password", no route                                                      |
| In: November 2026 appendix in inference-and-serving | Gap       | plan: "In: November 2026 appendix in inference-and-serving", no appendix-b-november-2026-update.md |
| Design: POST /items → 201                           | Deviation | `app/api/items.py:41` `status_code=200`                                                            |
| Out: social login                                   | Extra     | `app/auth/google.py:1` `class GoogleOAuth`                                                         |
| Phase 2 check                                       | Built     | `uv run pytest tests/test_items.py`: 12 passed                                                     |
```

Below the table: counts per status, Cannot verify items with what would settle them, Unverified
findings, and, in fix mode, what was fixed, what was left and the result of the rerun Checks. A
gated fix keeps each gate round's per-reviewer result in the fixed round's `gate`, as step 5 says.
End with a verdict: `Done` when no item is Gap, Deviation, Extra or Failing, `Not yet` when one is,
`Cannot judge` when no item could be checked. After a fix with no later round, such as a gated one,
the verdict stays as found: say so, and that a rerun of the whole check adds the round that can
change it.

Save the report, checking against a plan, to
`.agents_workspace/product/review/build/<YYYYMMDD-HHMMSS>-<plan-slug>.yaml`, filling
`${CLAUDE_SKILL_DIR}/assets/build-review.template.yaml` per the `build-review/v1` section of
`${CLAUDE_SKILL_DIR}/references/build-review-schema.md`, and name the path in the reply. Follow the schema's Review
lifecycle: a later check of the same plan finds its file and adds a round. Start a new file with
`uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py new ${CLAUDE_SKILL_DIR}/assets/build-review.template.yaml .agents_workspace/product/review/build/STAMP-<plan-slug>.yaml`,
which prints the path with the time in place of STAMP, then the template to fill. Without uv, take
the time from `date +%Y%m%d-%H%M%S` and read the template.

The plugin's hook checks the YAML on each write, renders the `.md` beside it
and returns each error to fix. When it says the
check could not run, or no `.md` appears, run
`uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py render <file>.yaml`. Never edit the
generated `.md`. On exit 2 or 3, or without uv, say in the reply that the report went unchecked and
unrendered.

## Fixing findings

End by asking the user which findings to fix, once, after the report. Fix only the chosen ones,
directly, with no fix record or plan, because the work has not landed. A request that itself asks
for the change, such as "improve the error messages", counts as the yes for the findings it names.
Commit each fix on the current branch when it is a feature branch that fits the fix, otherwise on a
new fix branch, never on the default branch. Push nothing and open no pull request unless the user
asks, because landing is the user's call. In the commit message, name no `.agents_workspace/` file,
such as this review, and give no figure, quote or decision that stands only there, because the
workspace is private and a pushed message cannot be taken back. Outside a git repository, make the
edits and commit nothing. For a subject inside `.agents_workspace/`, make no branch and leave the
commit to the workspace's own sync. With no user present, fix nothing and report the findings.

This skill fixes only Gaps and Deviations whose correct form the plan states, as step 4 says, and
records them in the round's `fixed`. A request to check and fix is the yes for all of them, and the
closing question comes after the loop's last round, for what is still open.
