---
name: review-anything
description: >-
  Load this skill when asked to review work not yet marked done that no other review skill owns
  (a doc, a design, a rule file, a draft): an independent reader checks it, and the verdict is
  saved. Trigger on "review this", "review X against Y".
argument-hint: "[subject] [criteria]"
disable-model-invocation: false
user-invocable: true
compatibility: >-
  Uses uv 0.4.19+, which runs scripts/artifact.py with Python 3.10+, pydantic 2 and PyYAML, to check and
  render the general review. Without uv it is read and written unchecked and unrendered.
license: Apache-2.0
---

# Review anything

Have work that is not yet marked done checked by a reader who has not seen the session that wrote
it, and save the result where the next session finds it. Done when the review file is saved, its
findings checked against their cited places, and the reply gives the verdict and the file path.

## Procedure

1. **Name the subject, then route it.** The subject is the files or folders to review. A subject
   given only as text in the conversation is not reviewed: say to save it to a file first, and
   stop. Then decide the kind from the state of the work, whichever word the user typed. It is
   **done** when it is merged into the default branch, published, released, a plan with
   `status: built`, or the user says it is done. It is **not yet done** when it is uncommitted,
   on a branch that is not merged, a draft, or a plan not yet built. A plan checked against its
   build takes the state of the branch holding the build, not its own `status`: unmerged or
   uncommitted is not yet done, merged is done. When any part of the subject is not yet done,
   such as a merged file with uncommitted edits, the whole subject is not yet done. When the
   state cannot be told, as outside a git repository, the word the user typed decides. Check with
   `git status` and `git log <default-branch> -- <path>`.

   - About how the work went, not the work itself: that is a retro. Name
     `ceh-session-learning:diagnose-session` for a session, or the period retro skill of
     `ceh-git-workflow` for a period, and stop.
   - Done: say in one line that the work is done, so it needs an audit, not a review, then Invoke
     the Skill tool with skill="ceh-every-session:audit-anything" and stop here. When this skill
     was itself reached by a hand-over from an audit, take the review kind and go on: never hand
     back, so the two cannot loop.
   - Not yet done: look for an owner of the review:

     | Subject                           | Owner                                                   |
     | --------------------------------- | ------------------------------------------------------- |
     | A build plan not yet built        | `ceh-build-plan:review-build-plan`                      |
     | A plan checked against its build  | `ceh-check-build-against-plan:check-build-against-plan` |
     | A diff or PR                      | `ceh-git-workflow:write-code-review`                    |
     | A business plan                   | `ceh-product-direction:develop-business-plan`           |
     | A plan to be questioned in rounds | `ceh-every-session:stress-test-plan`                    |
     | Security of a codebase            | `ceh-security-audit:audit-codebase-security`            |
     | A test suite                      | `ceh-testing:review-test-suite`                         |
     | An interface                      | `ceh-usability:review-interface`                        |
     | Error text                        | `ceh-usability:review-error-messages`                   |
     | A first run                       | `ceh-usability:simulate-newcomer-first-run`             |

     For a plan to be questioned in rounds, Invoke the Skill tool with
     skill="ceh-every-session:stress-test-plan" and stop here. For any other owner in the
     session's skill list, load it, follow it, and stop here. When the owner is not installed, say
     in one line which plugin is missing and go on. With no owner, go on to step 2. Security of a
     codebase goes to its audit skill whatever the state, because that audit covers the whole
     checkout and a general review would lose its attack-surface method.

2. **Settle the criteria:** the files the user named, otherwise the repo's vision, the rule files
   and `CLAUDE.md` that apply to the subject, otherwise the subject's own stated purpose. List the
   subject and the criteria in the reply before dispatching.
3. **Dispatch one `ceh-every-session:independent-reader`** in the background, on every run, also
   when this session did not write the subject, so there is one path. The brief holds the kind
   `review`, the subject paths and the criteria, and never an earlier review file. A later round
   is a fix check, per Rounds below.
4. **Check what came back before saving.** First parse the reader's fenced `yaml` block: write it
   with the Write tool to a scratch file outside the repo, such as in the system temp folder, and
   run:

   ```bash
   uv run --no-project --with "pyyaml>=6,<7" python -c '
   import sys, yaml
   d = yaml.safe_load(open(sys.argv[1], encoding="utf-8"))
   def need(ok, what):
       if not ok:
           sys.exit("fault: " + what)
   def items(key, fields):
       need(isinstance(d[key], list), key + " is not a list")
       for i in d[key]:
           need(isinstance(i, dict) and set(i) == fields, f"{key} item keys {i}")
       return d[key]
   need(isinstance(d, dict) and set(d) == {"verdict", "verdict_detail", "findings", "not_covered", "coverage"}, "top-level keys")
   need(d["verdict"] in ("Done", "Not yet", "Cannot judge"), "verdict")
   need(isinstance(d["verdict_detail"], str), "verdict_detail")
   labels = [f["label"] for f in items("findings", {"location", "label", "comment"})]
   need(all(x in ("blocking", "advisory", "question") for x in labels), "label")
   need(isinstance(d["not_covered"], list) and all(isinstance(x, str) for x in d["not_covered"]), "not_covered")
   need(all(type(c["lines"]) is int for c in items("coverage", {"path", "lines"})), "coverage lines")
   need(not (d["verdict"] == "Done" and "blocking" in labels), "Done with a blocking finding")
   need(not (d["verdict"] == "Not yet" and "blocking" not in labels), "Not yet without a blocking finding")
   print("ok")
   ' <file>
   ```

   On a fault, or a return with no block, send the reader one SendMessage naming the fault and
   asking for the block alone, since it still holds what it read. On a second failure, read the
   reply as text, apply the same checks by hand, and say so in the reply. Without uv, read the
   block by eye and say the parse was skipped. Nothing is saved until the block passes.

   Then read the cited place of every `blocking` finding, and drop a finding whose place does not
   say what it claims. Record each dropped finding in the round's `not_covered` with the reason,
   and name it in the reply. Then set the verdict from what remains: `Done` when no `blocking`
   finding is left, saying in `verdict_detail` that a finding was dropped.

5. **Save the review**, per Output, following the Review lifecycle in
   `${CLAUDE_SKILL_DIR}/references/general-review-schema.md`:
   1. Find the target's file in `.agents_workspace/product/review/general/` by its Lookup rule.
      A found file whose `subject` differs from this subject is not the target's file: save a new
      one whose target ends in `-2`, or the next free number.
   2. Convert a found file of an older version in place first, with
      `uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py convert <file>.yaml`. Then re-check each `open` finding against the subject as it is now, and set it
      `fixed`, adding `found fixed in round <n>` to its `resolution`, where the defect is gone.
   3. Merge the new round: a finding that repeats an `open` one is not added again, and one that
      repeats a `fixed` one reopens it: set it `open` and add a note to its `reopened`.

   The plugin's hook checks the YAML on each write, renders the `.md` beside it and returns each
   error to fix. When it says the check could not run, or no `.md` appears, run
   `uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py render <file>.yaml`. On exit 2 or 3, or
   without uv, say that the review went unchecked and unrendered. Reply with the verdict, the findings, what was not
   covered, and the file path.

6. **Fix findings** only as the next section says.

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

Fix the chosen blocking findings first and advisory ones only after a passing verdict, per Rounds,
then set each fixed finding's `status` and add the fix to its `resolution`. On a request to review
and fix, the closing question comes after the loop's last round, for what is still open.

## Rules

- The reader judges cold: it gets the subject and the criteria, never this session's reasoning or
  an earlier review, so its findings are its own, except in a fix check, per Rounds.
- Every saved finding cites a place: `path:line`, or for something missing, the file or folder
  it belongs in.
- With no human present the skill still runs whole: in place of the question after the last round it
  reports the open blocking findings, per Rounds.

## Rounds

A request for a review alone, or a review another skill starts, is one round: report, then ask
which findings to fix. A request that also asks for the fix, such as "review and fix", is the yes
for the blocking findings and runs at most three rounds without asking: a full cold review, then
fix checks. "Fix them" after a one-round report joins that loop with the report as round 1, for the
findings the user chose. A number of rounds the user types replaces the three. Count this loop's
rounds, not the earlier ones in the review file.

- Round 1 is the full cold review of step 3. A round 1 with no blocking finding ends the loop: the
  advisory findings are fixed only on the owner's yes, with no further round.
- After a round with blocking findings, the author fixes the blocking findings only. Advisory
  fixes wait for a passing verdict, because a fix made before the next round can add the defect
  that round finds.
- A later round runs only after a round with blocking findings the user wants fixed. One the user
  left out stays open, goes to no fix check and starts no round: leave the subject not done,
  and name the finding in the reply even when the fix check passes. A new blocking finding in the
  changed lines belongs to the loop. A later round is a fix check only when the previous round raised
  blocking findings and this session made the fixes, so it can quote the changed lines. A session
  that did not make them runs a full cold round instead.
- The fix check is one `ceh-every-session:independent-reader`. Its brief holds the kind `review`,
  the subject paths, the criteria, and each blocking finding of the previous round, quoted from
  that round's Output, with the subject's lines as they now read after its fix under it. It never gets the
  review file. It checks only that each finding is fixed and that the changed lines add no
  blocking finding, and returns the same Output as a full round. The round's `summary` opens with
  "Fix check:".
- After a passing verdict, Done, the advisory findings are fixed only on the owner's yes, with no
  further round, and the reply says they were not re-reviewed.
- When the loop's last round still has a blocking finding, start no further one. Report the open
  blocking findings and ask the owner once: run one more full round, fix them and ship without a
  round, or rethink. With no owner present, start no round, leave the subject not done, and
  report the open findings. A later run on a review file whose last round is a fix check that still
  blocks asks the same question first, unless the owner's own request is to review again, which is
  the yes and runs a full cold round.
- A Cannot judge verdict ends the loop.

Why ask after the last round: a further round spends money, which the owner decides. The request to
review and fix already covers the rounds before it, and how many rounds a subject needs is not known
up front, so asking once at that point is still asking once.

## Output

A `general-review/v2` file, saved to
`.agents_workspace/product/review/general/<YYYYMMDD-HHMMSS>-<target>.yaml`, with its `.md` rendered
beside it. Start a new file
with
`uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py new ${CLAUDE_SKILL_DIR}/assets/general-review.template.yaml .agents_workspace/product/review/general/STAMP-<target>.yaml`,
which prints the path with the time in place of STAMP, then the template to fill. Without uv, take
the time from `date +%Y%m%d-%H%M%S` and read the template. Every key, the target name rule
and the verdict rules are in `${CLAUDE_SKILL_DIR}/references/general-review-schema.md`. The
reader's `verdict`, `verdict_detail` and `not_covered` go to the round's keys of the same names,
and each finding's `location`, `label` and `comment` to a finding's, with `round` and
`status: open` set here. Its `coverage` goes to no key.
