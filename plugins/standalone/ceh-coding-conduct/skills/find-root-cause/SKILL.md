---
name: find-root-cause
description: >-
  Load this skill when something is broken and no command has yet shown why, before any fix:
  reproduce it, kill hypotheses with evidence, name the cause. Trigger on "debug this", "find and
  fix these bugs", "why is this failing", an unexplained stack trace, or a second fix that did not
  hold.
disable-model-invocation: false
user-invocable: true
compatibility: >-
  Checking and rendering the fix record's YAML needs uv 0.4.19+; without it the record is saved unchecked
  and unrendered.
license: Apache-2.0
---

# Find Root Cause

Find why something fails before changing any code to fix it. The task is done when you can name
the cause at a `file:line` or a condition, show the evidence that links it to the symptom, and
predict one observation you have not made yet that then comes true.

## Procedure

1. **Make one command go red on the exact symptom.** A test, a script, a `curl`, or a CLI call
   that shows the reported failure, not a nearby one. Run it and keep its output. Form no theory
   before this: a theory formed without a reproduction picks which evidence you go looking for.
   If it will not fail on demand, run it in a loop or force the timing, as in
   `ceh-testing:test-a-bug-fix` "When it will not reproduce deterministically".
2. **Read the whole failure.** The first error, not the last: later errors are often fallout. In
   a stack trace, find the deepest frame in this repo's code, and read that code before going
   further. Then grep `.agents_workspace/product/fix/` (and the older `fixes/` beside it) for that file or function, or with no stack trace, for the
   one the step 1 command calls. An earlier fix record's Cause becomes one of the hypotheses in
   step 3, because a bug that came back often came back the same way. Note the functionality the
   bug sits in and its record, if any, found as the format's "Finding the record of a
   functionality" says, for step 8.
3. **Write 3 to 5 hypotheses, each with what would refute it.** "The cache returns a stale row"
   is refuted by "the row read at line 40 matches the database". A hypothesis no observation can
   refute is a mood, so rewrite it or drop it. Order them by how cheap they are to test, then by
   how likely they are.
4. **Gather evidence, one variable at a time.** Log or print at the boundary in question, step
   through it in a debugger, capture the request or the trace, or `git bisect run` the command
   from step 1 when the behavior used to work. Mark each hypothesis refuted, standing, or
   confirmed, with the output that decided it.
5. **Narrow until one cause remains.** Halve the input, the code path, or the commit range, and
   rerun the step 1 command after each cut. When every hypothesis is refuted, go back to step 3
   with what the evidence showed, and do not reuse the refuted ones.
6. **Confirm by prediction.** From the cause, predict something new: another input that must
   also fail, or one that must pass. Run it. A cause that predicts nothing new is still a guess.
7. **Remove the instrumentation** you added, then hand over with the Output below.
8. **Write the fix record** when the cause is in this repo's code or config, in the
   `fix-record/v3` format in `${CLAUDE_SKILL_DIR}/references/fix-record-schema.md`: one record per functionality, each
   bug one issue in it. When step 2 found an open record of the functionality (`status:
diagnosed`), add the hand-over to its `issues` with `status: diagnosed`. Otherwise save a new
   record holding this one issue, started with
   `uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py new ${CLAUDE_SKILL_DIR}/assets/fix-record.template.yaml .agents_workspace/product/fix/STAMP-<functionality-slug>.yaml`,
   which prints the path with the time in place of STAMP, then the template to fill. Without uv,
   take the time from `date +%Y%m%d-%H%M%S` and read the template. Set `previous:` to a closed
   record of the functionality, and `plan:`, as the format says. Set the record's `status` to the
   one its issues derive. The plugin's hook checks the YAML on each write, renders the `.md` beside
   it and returns each error to fix. When it says the check could not run, or no `.md` appears, run
   `uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py render <the record>.yaml`. Never edit the
   generated `.md`. On exit 2 or 3, or without uv, say in the reply that the record went unchecked
   and unrendered. The chat ends with the session, and the record is how a later reader learns why
   the fix exists. The fix's commit message carries the footer `Refs: fix/<time stamp>`,
   the `YYYYMMDD-HHMMSS` that opens the record's file name and never the words after it. A record
   with no time stamp in its name gets no footer. The rest of the message names no
   `.agents_workspace/` file and gives no figure, quote or decision that stands only there, because the
   workspace is private and a pushed message cannot be taken back. No fix will land here when the cause is outside
   this repo or the user declined the fix: then the issue is `declined`, with its Cause naming where
   the fix belongs or why it was declined. A fix that waits on a user decision is open work, and
   nothing reports the bug as done.
9. **Hand over the fix.** When the fix lands in this session, load `ceh-testing:test-a-bug-fix`
   before writing it: it turns the step 1 command into a regression test and drives the fix.
   Without `ceh-testing` installed, write the failing test before the fix yourself, then in the
   record's YAML set the issue's `fix`, one `tests` item per test and its `status: fixed`, set the
   record's derived `status`, and commit the fix and the test with the footer
   `Refs: fix/<time stamp>`. Then add the commit's short hash and subject line to the issue's `fix`.

## Rules

- **No fix to test a theory.** A change that makes the symptom go away without a confirmed
  cause hides the bug at best and moves it at worst. Change code to gather evidence, never to
  see whether the failure stops.
- **After two failed fixes, attack the premise.** Stop proposing fixes. List what every attempt
  so far assumed, then check each assumption directly: the code that runs is the code you are
  reading (right file, branch, build, installed version), the config and environment are the
  ones you think, the input is what the logs claim, and the cache or build output is not stale.
- **Evidence is output you ran.** A conclusion from reading code is a hypothesis until a command
  confirms it, and the report labels it inferred.
- **A cause in a dependency is reported, not patched.** Name the package, version, and upstream
  issue if one exists, and propose the workaround in this repo's code. When no workaround lands,
  the fix record names the package in its Cause and is saved alone.

## Output

```markdown
**Symptom:** `<command>` → <the failing output line>

| Hypothesis | Refuted by                       | Result                                        |
| ---------- | -------------------------------- | --------------------------------------------- |
| <claim>    | <observation that would kill it> | refuted / confirmed: <output that decided it> |

**Cause:** <file:line or condition>: <one sentence on the chain from cause to symptom>

**Prediction:** `<command>` → <result predicted and seen>

**Status:** verified (prediction held) or inferred (<what stayed unrun and why>)
```

## Stop conditions

- The symptom does not reproduce after a loop and forced timing → report what was tried and
  what each attempt showed, and save it as a fix record with `status: unreproduced`, saved
  alone. Do not ship a speculative fix.
- Confirming the cause needs a production system, real customer data, or a paid service → stop
  and name the exact check the user should run.
