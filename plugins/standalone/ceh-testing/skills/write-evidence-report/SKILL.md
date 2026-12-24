---
name: write-evidence-report
description: >-
  Load before a product is launched or written about: roll the latest test, QA,
  performance, security, and usability results into one evidence report. Trigger on "are we ready
  to launch", "what have we proven", or before a blog post or listing about the product.
argument-hint: "[product or path]"
disable-model-invocation: false
user-invocable: true
compatibility: >-
  Needs git to pin the report to a commit. Running the test suite needs the project's own test
  runner; without it the Tests area is written as not run. Checking and rendering EVIDENCE.yaml and
  the plans, and collecting the saved reports, needs uv 0.4.19+; without it the
  reports are read by hand, unchecked, and the Markdown is not rendered.
license: Apache-2.0
---

# Write the evidence report

Roll every Prove result into one file, `.agents_workspace/product/EVIDENCE.yaml`, that a later
stage reads instead of the scattered reports, with its `EVIDENCE.md` rendered beside it. Done
means a dated run for the current commit sits at the top of the file, every area has a status, and
every claim under Claims cites the result behind it.

The checks leave their reports in `.agents_workspace/product/`, dated, one folder each. A blog
post or a listing that needs "is it tested, fast, safe, usable?" cannot use them: none answers for
the product as a whole. This file is the one answer.

## Procedure

1. **Pin the commit.** Run `git rev-parse --short HEAD` and `git status --porcelain`. A dirty tree
   is named in the report, because results then describe code nobody can check out.
2. **Run the test suite once.** Find the command in the repo's `CLAUDE.md`, README, CI workflow, or
   manifest scripts, run it, and record the command and its summary line (passed, failed, skipped).
   This run is the task, so it needs no separate request. When it cannot run (missing service,
   secret, or runner), the Tests area is `not run` with the reason.
3. **Collect the latest result per area.** Run, from the repo root,
   `uv run --script ${CLAUDE_SKILL_DIR}/scripts/collect.py`, with the product folder as its argument
   when the repo's `CLAUDE.md` names another one. It prints YAML: `commit` and `tree`, then per area
   a list of the newest reports, one per metric for performance, per suite for `suite_review` and
   per target and kind for usability. Each entry has its `file` and a `check`:
   - `ok`: take `commit`, `behind`, `figures` and `open_issues` from the entry. Open the file only
     for a figure they lack.
   - `errors`: the area is `not run`, naming the errors, because a broken report proves nothing.
     When the area has other entries that are `ok`, use those and name the broken file.
   - `no model`: read the named file by hand, its commit or date included, and say so in the reply.

   A `plan` entry with `check: ok` gives the plan's `status`, its phases `done` and `checked`, the
   last check-against-plan result, instead. For a `.md` plan, read those from the file.

   `suite_review` is no area of its own: it says whether a passing suite would catch a defect, so it
   belongs to Tests. The Tests status stays the result of step 2's run. List each of its
   `open_issues` under the report's `open_issues`, with `area: tests` and `severity: blocking`, also
   when the review is behind, because a finding stays open until someone marks it fixed. When its
   `check` is `errors`, name the file in the reply. With no entry, the suite was not reviewed: say
   so in the reply, naming `ceh-testing:review-test-suite`.

   When uv is missing or the script exits 2, say so in the reply and read the same sources by hand,
   newest first, each YAML by key (formats in `${CLAUDE_SKILL_DIR}/references/test-review-schema.md`,
   `qa-report-schema.md`, `perf-report-schema.md`, `security-audit-schema.md`,
   `first-run-review-schema.md`, `interface-review-schema.md`, `error-messages-review-schema.md` and
   `plan-schema.md`):

   | Area        | Source                                                                                                                                                                                                                                                                                                             |
   | ----------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
   | Tests       | the newest `.agents_workspace/product/review/test/<YYYYMMDD-HHMMSS>-<target>.yaml` per target, else its `.md`: the findings `open` and `blocking`, beside step 2's run                                                                                                                                             |
   | QA          | `.agents_workspace/product/qa/<YYYYMMDD-HHMMSS>-<session-id>/QA_REPORT.yaml`, else its `.md`                                                                                                                                                                                                                       |
   | Performance | `.agents_workspace/product/perf/<metric>.yaml`, else its `.md`                                                                                                                                                                                                                                                     |
   | Security    | `.agents_workspace/product/audit/security/<YYYYMMDD-HHMMSS>-<session-id>-security-audit.yaml`, else its `.md`, also in the older `.agents_workspace/product/security-audit/`. A `*-security-audit` name is newer than every older `SECURITY_AUDIT-*` name, and within one form the last by file name is the newest |
   | Usability   | `.agents_workspace/product/review/ux/<YYYYMMDD-HHMMSS>-<target>-<kind>/UX_REVIEW.yaml` and `ERROR_MESSAGES.yaml`, else their `.md`, then the older `.agents_workspace/product/audit/ux/<target>/run-<NNN>/UX_AUDIT.yaml` and `ERROR_MESSAGES.yaml` and `.agents_workspace/product/ux-audits/`                      |
   | Plan        | each plan in `.agents_workspace/product/plan/` with status `building`, plus each `built` plan whose `## Record` has no Evidence line yet: phases `done` with evidence, and any check-against-plan findings                                                                                                         |

   With no such plan, the Plan area is `status: passed`, `result: none in flight` and the commit of
   step 1 as `checked_at`, not `not run`: nothing was skipped. It gives no claim, because no plan
   was checked.
   Any other area with no source is
   `not run`, and names the skill that produces it: QA
   `ceh-testing:explore-app-for-bugs`, performance `ceh-testing:measure-performance`, security
   `ceh-security-audit:audit-codebase-security`, usability
   `ceh-usability:simulate-newcomer-first-run`.

   By hand, performance takes the last attempt whose `kept` is true, else the baseline. In a folder
   with both, the YAML is the report and its `.md` a copy.

4. **Mark staleness.** When an entry's `behind` is above 0, the area is `stale` with that count,
   because the code moved after the check. `behind` counts the commits since the report's `commit`,
   and for a QA report with fixes since its nearest fix commit, because the run re-ran each bug after
   its fix. When it is `null`, git does not know the commit: count from the last commit before the
   report's date. For a report read by hand, run `git rev-list --count <commit>..HEAD` yourself.
5. **Write the claims.** List only what a reader outside the team may be told, each one sentence
   with the area and figure behind it: "All 212 tests pass at a1b2c3d", "p95 search latency 38 ms
   on <machine>". A `stale`, `not run`, or `open issues` area yields no positive claim about the
   thing it checks. Neither does Tests while a suite review has an open blocking finding or fails
   its `check`: "All 212 tests pass" misleads when the review shows that they would miss a defect.
6. **Add the run at the top of `.agents_workspace/product/EVIDENCE.yaml`**, as the first item of `runs`, in the
   Output format. Never edit an earlier run: each one is what was proven at its commit, and a
   plan's Record cites it by date. With no file, copy the template. With only an `EVIDENCE.md`,
   move it first, as the schema's `evidence/v2` section says (a file in the older single-run
   layout becomes one run dated from its **Written** line). Before the edit, run
   `uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py check .agents_workspace/product/EVIDENCE.yaml`
   and stop on exit 1 with its errors. The plugin's hook checks the YAML on each write, renders
   `EVIDENCE.md` beside it and returns each error to fix. When it says the check could not run, or no
   `.md` appears, run the same command with `render`. Never edit the generated `.md`. On exit 2 or 3, or without uv, say in the reply that the file went unchecked and
   unrendered.
7. **Record the evidence in each plan.** Append an Evidence line to the `## Record` of each plan in
   the Plan area: the run date, the short SHA, and every area that is not `passed`. A plan
   with a `<slug>.yaml` beside its `.md` is a `plan/v2` plan (format in
   `${CLAUDE_SKILL_DIR}/references/plan-schema.md`): read its status and Record from the YAML, not
   the `.md`, which can lag behind it, and append to the YAML's `record` list instead, as `date`,
   `event: Evidence`, and a quoted `details`. Before the edit, run `artifact.py check` on it, as in
   step 6. On errors other than a stale `.md`, leave that plan as it is and name the errors in the
   reply. The hook checks and renders the plan as in step 6: fix the line you added for each error it
   returns. Never edit the generated `.md`. On exit 2 or 3, or without uv, say in the reply
   that the plan went unchecked and unrendered.

## Rules

- Every figure is copied from a report or this session's test run, never estimated, reworded, or
  softened. A critical security finding stays critical.
- The file stands alone. Copy the numbers in, because later runs add attempts and rounds to the
  performance and usability reports. Name the source path only as a pointer for the author.
- Never run the other checks from here. They are their own skills, and some need a running app or
  a person. Report them `not run` and name the skill.
- Open issues are listed, not judged: open blocking findings of a suite review, critical and high
  security findings, confirmed QA bugs not yet fixed, usability blockers, and plan items missing or
  failing their check.

## Output

`.agents_workspace/product/EVIDENCE.yaml` follows `${CLAUDE_SKILL_DIR}/assets/evidence.template.yaml`, per the
`evidence/v2` section of `${CLAUDE_SKILL_DIR}/references/evidence-schema.md`: a new file is a copy of it, and each run
adds one item at the top of `runs`. Its `EVIDENCE.md` is rendered from it in the layout of
`${CLAUDE_SKILL_DIR}/assets/evidence.template.md`.

## Stop conditions

- The test suite fails → still write the report with Tests `failed`, list the failures under Open
  issues, and make no Tests claim. A failed run is evidence too.
