---
name: implement-from-plan
description: >-
  Load this skill when building from a written plan: phase by phase, failing check first, only what
  the phase names, with each phase's check run and its evidence recorded. Trigger on "implement the
  plan", "build phase 2", "start building the mvp plan".
argument-hint: "[plan-file] [phase]"
compatibility: >-
  Needs uv 0.4.19+, which runs scripts/artifact.py with Python 3.10+, pydantic 2 and PyYAML to check a
  plan/v2 plan, an ARCHITECTURE YAML or a PRD YAML and render its Markdown. Without uv each is
  saved unchecked and unrendered.
disable-model-invocation: false
user-invocable: true
license: Apache-2.0
---

# Implement From a Plan

Build a plan one phase at a time, and prove each phase with its own check before starting the
next. The plan format is in `${CLAUDE_SKILL_DIR}/references/plan-schema.md`. Done means every
targeted phase is `done` with evidence in the plan, or the run stopped at a named phase with the
reason recorded.

## Procedure

1. **Find the plan.** Take the path from the arguments, matching a slug given in place of a path
   as the format's Location section says. With none, run
   `uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py list --status ready --status building`,
   naming the plan folder after `list` when the repo's `CLAUDE.md` sets one. It prints each plan's
   file, status, creation time and title, newest first: take the first line, and say which. Name a
   plan it lists as `invalid`, whose status is broken, in the reply and never take it. Without uv,
   compare the status and creation time of each plan yourself. With no plan at all,
   invoke the Skill tool with skill="ceh-build-plan:write-build-plan" on the request, then go on
   with the plan it saved, or with the first one that needs no other when it saved several. Say
   that you did, because the user may have expected a plan to exist. When it saved none, as for a
   spike, stop and report what it said. A plan found only at the old root `product/plans/`, in a repo whose `CLAUDE.md`
   names no plan folder, is reported with its move (each file under root `product/` to the same
   sub-path under `.agents_workspace/product/`) and the run stops, never reading it or writing
   beside it, because two folders split the artifacts again.

   **A `plan/v2` plan is checked first.** When `<slug>.yaml` sits beside the plan's `.md`, the
   YAML is the plan: read and edit it, never the `.md`. Before acting on it, run
   `uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py check <slug>.yaml`. When it exits 1
   with errors, stop and report them, because a stage that acts on a broken plan builds the wrong
   thing. When its only error is a stale `.md`, run the same command with `render` and go on.
   When it exits 3 or uv is missing, say in the reply that the plan went unchecked, and go on.
   The plugin's hook checks and renders the YAML on each write: run `render` yourself only when it
   says the check could not run, or no `.md` appears. In the YAML, a phase's Status is its `status`
   and `evidence`, the reason or failure the steps below put in a Status goes in its `note`, and a
   Record line is a `record` entry, with `phase` set on a Built Phase entry.

2. **Read the whole plan before any edit.** Design is binding. A plan with `status: draft`, or an
   Open item whose question opens with `Blocks building:`, stops the run before it starts. Name
   what blocks it.
3. **Build each targeted phase in order.** The target is the named phase, or by default every
   `todo` phase. Skip `done` phases. At an `unplanned` phase, stop: it needs planning first.
   For each phase:
   1. Say which phase you are starting and what it builds, in one line. When the phase adds a
      type, module, or function other code calls, take its shape from the plan's Design. When the
      Design does not settle it (an older plan), settle it there
      first: the signature, the file it lives in, a forbidden value each type can hold, what each
      write does when it runs twice, who writes each shared value, and the smallest interface each
      module needs. Append a Design changed line to the Record.
   2. When the phase builds code, write the failing test for the behavior it adds and run it to
      see it fail. When `ceh-testing` is installed, `ceh-testing:write-test-first` sets out how.
      When the phase builds documents, write its acceptance checks (the commands or read-through
      items its Check names) into the phase's `note`, run them, and add one line of their failing
      output to the note.
   3. Implement what **Builds** names, and nothing else.
   4. Run the phase's **Check**. When it fails, fix and rerun. When the same failure comes back
      after two fixes, stop: record the failure and what you tried in the phase's Status, leave
      it `todo`, and report. A third blind fix rarely works, and the next session needs the
      record.
   5. Set the phase's Status to `done` with its evidence: the commit, or the check command and
      one line of its passing output. Append a Built Phase line to the plan's `## Record`. When
      this is the plan's first `done` phase, set `status: building`. When the phase is committed,
      its message carries the footer `Refs: plan/<time stamp>`: the `YYYYMMDD-HHMMSS` that opens
      the plan's file name, never the words after it, because the plan is private and the message
      is not. A plan with no time stamp in its name gets no footer. The rest of the message, and a
      changelog entry, name no `.agents_workspace/` file and give no figure, quote or decision that
      stands only there, because pushed text cannot be taken back.
4. **Check the build, then close the plan.** When every phase is `done`, the plan is still
   `building`, and a run that finds it so starts here. When `ceh-check-build-against-plan` is
   installed, run `ceh-check-build-against-plan:check-build-against-plan` on the plan, which adds
   its Checked line, and read the verdict:
   - `Done`: go on.
   - `Not yet` or `Cannot judge`: leave the plan `building` and the PRD feature as it is, skip
     step 5, and report the items behind the verdict, because a plan marked `built` tells every
     later stage that nothing is missing. Go on only when a rerun of the whole check after the
     fixes reads `Done`, or when the user accepts the items as they are: name each accepted item in
     the last phase's `note`.

   When that plugin is not installed, or the user said they check the build themselves, go on and
   say in the reply that the build was not checked against the plan.

   Then set `status: built`. When
   `.agents_workspace/product/PRD.yaml` exists, run `artifact.py check` on it (format in
   `${CLAUDE_SKILL_DIR}/references/prd-schema.md`). When a feature's `plans` holds this plan's
   path, read the `status` of every plan that feature lists: when all are `built`, set the
   feature's `status` to `built` and the PRD's `updated`, which the hook renders as it does the plan.
   Otherwise leave the feature as it is. A PRD whose check lists errors is reported and left
   alone, because the build is already proven and does not stop here. When the only error is a
   stale `.md`, go on, since the next render fixes it. When the check exits 2 or 3 or uv is missing,
   make the edit and say in the reply that the PRD went unchecked and unrendered.

5. **Copy the lasting decisions, once the plan is `built`.** The built plan stays in the plan
   folder as the record of this change: later planning runs read only its frontmatter. Append each
   Design decision a later reader still needs to
   `key_decisions` in `.agents_workspace/product/ARCHITECTURE.yaml`, in the shape of
   `${CLAUDE_SKILL_DIR}/assets/architecture.template.yaml`, per the `architecture/v3` section of
   `${CLAUDE_SKILL_DIR}/references/architecture-schema.md` (a missing file starts as a copy of the template, and an
   `ARCHITECTURE.md` with no YAML beside it is moved first, as that section says). Check the YAML with
   `artifact.py check` before the edit. The hook renders it after, as for the plan. Never edit the
   generated `ARCHITECTURE.md`. Skip a decision the log already holds, under the same title or
   with the same decision, or that a `technical_design` entry already states, and say which
   were skipped. When the plan's Design, or one of its Design changed entries, states a
   different choice on a `technical_design` entry's topic, edit that entry to what was built:
   the decision you copy is its history, and each earlier `Accepted` entry of `key_decisions`
   on that topic becomes `Superseded by <date> <title>`. Say which entries you edited. Then look at each diagram marked `planned: true`: when
   every node or entity it shows now exists in the code, remove the key, delete the built entry
   of the same `name` that it replaces when there is one, and say so. Otherwise leave it and
   name what is still missing. Add a changelog entry when the repo keeps a changelog. Say which
   decisions were copied.

## Rules

- Build only what the phase names. A gap you find in the plan goes under Open with the
  assumption you took, never into the build as unplanned scope.
- When the build has to depart from Design, edit the Design line, give the reason in the phase's
  Status, and append a Design changed line to the plan's `## Record` quoting the old line, so the
  plan stays true to the build and the original decision survives.
- A phase is `done` only on a passing Check run after its last edit. A check you could not run
  leaves the phase `todo`, with the reason in its Status. The one exception is a check the user
  reports having run: it sets the phase `done` with
  `evidence: reported by the user, not run by the agent`, and its Built Phase line carries the
  same words.

## Output

After the run, report per phase: done or stopped, the Check command and its result, assumptions
taken, and anything not verified with the command the user should run. List the phases set `done`
on the user's report apart from the ones whose Check you ran. Give the build check's verdict, or
that no check ran, and the plan's status. List the decisions copied
to `.agents_workspace/product/ARCHITECTURE.yaml`. Name the PRD feature the plan delivers and its
status after the run, when there is one.

## Stop conditions

- The plan is `draft`, an Open item opens with `Blocks building:`, or the next phase is
  `unplanned` → stop and name it.
  `ceh-build-plan:write-build-plan` plans it.
- A Check needs a secret, a service, or a device the session cannot reach → stop at that phase,
  record what it needs, leave it `todo`, and report.
- The same check failure survives two fixes → stop as in step 3.4.
