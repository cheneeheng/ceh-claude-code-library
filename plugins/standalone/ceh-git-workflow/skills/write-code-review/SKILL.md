---
name: write-code-review
description: >-
  Load this skill when reviewing a diff before it lands, a pull request or your own unmerged
  branch: review order, blocking versus advisory comments, the verdict, and the saved review
  file. Trigger on "review this PR", "review my branch". Not for finding defects (use the built-in
  /code-review).
compatibility: >-
  Needs uv 0.4.19+, which runs scripts/artifact.py to check the review's YAML and render its
  Markdown. Without uv the review is saved unchecked and unrendered.
disable-model-invocation: false
user-invocable: true
license: Apache-2.0
---

# Code review

Every comment must be clearly marked as **blocking** or **advisory**, and every review ends with
an explicit verdict.

Claude Code's built-in `/code-review` hunts for bugs in a diff, and step 4 takes them from it. This
skill adds what it does not carry: the scope and spec checks, the comment prefixes, the review
order, and the verdict, so the author knows exactly what blocks the merge.

## Procedure

1. Check scope drift before judging the code. Compare what the PR says it does (title, body,
   linked issue) with what the diff changes. A file or behavior the description does not account
   for is the first comment: `[blocking]` when it changes behavior, `[question]` otherwise.
2. Fan out to stack reviewers when the diff is large. If more than about 200 changed lines fall in
   files a stack reviewer covers, or the user asks for a deep review, and that reviewer agent is
   installed, read `${CLAUDE_SKILL_DIR}/references/subagent-reviews.md`, whose Subagent returns
   section holds the blocks this step and step 3 name. Then write the diff with
   `git diff <base>...<head> > <scratch>/review.diff` and dispatch each matching agent in the background, in parallel, with the brief block (Subagent returns):
   `ceh-python-service:python-service-reviewer` for Python service code,
   `ceh-web-frontend:web-frontend-reviewer` for frontend code. Review the rest yourself meanwhile.
   When they return, parse each review return block, then merge by key: each `findings` item
   becomes one comment after its `quote` is re-read against the file at head, items at the same
   `location` merge to one at the higher `label`, `cannot_verify` items go to the summary (and to
   the verdict **Cannot verify** naming `settles` when correctness rests on one), and `dismissed`
   items go to the Dismissed list. The five-`[blocking]` cap applies after the merge. Smaller
   diffs skip this step, since the fan-out costs more than it finds.
3. Check the spec on its own axis. When the PR links a spec (an issue with acceptance criteria, a
   spec or plan file), list each requirement in it and mark it met, missing, or diverging, quoting
   the diff line that meets it or the spec line nothing meets. When step 2 fans out, give this to
   one more background subagent with the spec path and the diff path, and keep it apart from the
   stack reviewers. It returns the spec return block (Subagent returns), and a `missing`
   requirement becomes a `[blocking]` finding at its `spec_location` with the comment
   `missing from the spec: <spec_line>`. Posting a finding against a workspace spec follows the
   private-text rule under Rules instead. A spec given as an issue is saved to `<scratch>/spec.md`
   first and passed as that path, so every requirement has a `path:line`. Spec findings are never merged into or re-ranked against the standards
   findings: they answer "is it the right change", the rest answer "is the change written well",
   and a merge lets a style nit outrank a missing requirement. A missing requirement is
   `[blocking]`. To check the whole codebase against a build plan rather than one diff,
   `ceh-check-build-against-plan:check-build-against-plan` is the fuller check.
4. Review in priority order:
   1. **Correctness** — take the bugs from the built-in `/code-review`. Start it with the Skill
      tool on the diff under review, a PR number or `<base>...<head>`, with only the effort level
      or flags the user named, and do items 2 to 5 while it runs. Give no verdict before it
      returns. Use its findings from this session instead when it already ran on this head. Re-read each finding against the file at
      head, then make it a comment labeled by its effect, not by the severity it was given. Judge
      two things yourself: does the change do what it claims, and are errors swallowed: an empty
      `catch`, a log-and-continue, a fallback default that hides a failure? When `/code-review`
      is not in the skill list or fails, hunt for the bugs and unhandled edge cases yourself, and
      say so in the summary.
   2. **Security** — injection risks, secrets exposure, input validation gaps. For a
      security-heavy change on the current branch, name the built-in `/security-review` in the
      reply.
   3. **Test coverage** — is new behavior tested? Are tests testing behavior?
   4. **Design** — right abstraction? Fits existing patterns? Does a comment the diff left alone
      now describe code that no longer does that? Is a type weaker than the data: `any`, a bare
      `dict` or `str` where a domain type exists, optional where the value is always present?
      Where the repo writes down no standards, the baseline is Fowler's smells: duplicated code,
      long function, long parameter list, feature envy, data clumps, primitive obsession,
      shotgun surgery, speculative generality, middle man.
   5. **Style** — only flag if linting tools don't catch it
5. Leave a **summary** comment — one or two sentences: what the PR does and your overall read.
   Lead with anything that blocks. Give the step 3 spec findings their own **Against the spec**
   list, one line per `requirements` item when the spec checker returned a block. Close it with a **Dismissed** list: each finding you considered and dropped, one line
   with the reason, so the author can overrule the call.
6. Leave **line comments** — each prefixed `[blocking]` / `[advisory]` / `[question]`, anchored to
   the exact line, stating the problem and (for blocking) what would resolve it. Leave at most
   five `[blocking]` comments. With more, leave the five that matter most and say in the summary
   that the PR needs rework before the rest are worth reviewing.
7. End with an explicit verdict (see Output).
8. Edit no file during the review. It is report-only until the author or user says yes to a fix,
   as Fixing findings says.

### Panel and Gate modes

Both are opt-in, because they cost several times a single review. Read
`${CLAUDE_SKILL_DIR}/references/subagent-reviews.md` and follow its section when the user asks for one:

- **Panel mode**, on "panel review", "review with several models", or "second opinion from another
  model": the same review on two or three models, ranked by agreement.
- **Gate mode**, on "gate this PR", "two reviewers must approve", or "dual review": two fresh
  reviewers who must both approve, up to three rounds.

### Comment prefixes

| Prefix       | Meaning                                     | Author must                       |
| ------------ | ------------------------------------------- | --------------------------------- |
| `[blocking]` | Must be resolved before merge               | Fix or discuss with reviewer      |
| `[advisory]` | Suggestion, optional improvement            | Address or explicitly acknowledge |
| `[question]` | Seeking understanding, not a change request | Answer the question               |

Examples:

```
[blocking] app/orders/repo.py:41 `cur.execute(f"SELECT * FROM orders WHERE id = {order_id}")`: SQL injection risk. Resolve: pass order_id as a bound parameter.

[advisory] app/orders/api.py:22 `def _format_total(cents):`: app/invoices/api.py has the same helper. One shared function would do.

[question] app/orders/client.py:9 `MAX_RETRIES = 3`: Why 3?
```

## Rules

- Do not re-litigate decisions already recorded in the repo's decision records unless new risk
  is identified.
- Verify each finding against the current file contents.
- **Quote or suppress.** Every finding quotes the code it is about, as `path:line` plus the line
  itself. A finding you cannot anchor to quoted code goes in the Dismissed list as unverified,
  never in a line comment.
- **Judge from the code, not the brief.** A request that says "don't flag X" or "minor issues
  only" narrows where to look, never how severe a finding is. Report every finding at its real
  severity, and say where the brief asked for less.
- In a summary, comment or reply posted on a pull request, write only what a reader of this
  repository can have. Name no `.agents_workspace/` file, by path or by stem, and give no figure,
  quote or decision that stands only there: the workspace is private, and a posted review cannot be
  taken back. Give the reason in words that stand alone. When the spec of step 3 is a workspace
  file, the posted **Against the spec** list holds only the missing and diverging requirements, each
  in your own words with its label, and no spec line or `spec_location`. Such a finding needs no
  quote and is not dismissed for lacking one. A review saved in the workspace may name its files and
  quote them.
- Approve with non-blocking nits rather than withholding approval to force trivial changes:
  withholding stalls the author and blurs what `[blocking]` is for.

### Responding as the author

- `[blocking]`: fix it, or reply with the reasoning and reach agreement before merge.
- `[advisory]`: address it or acknowledge why you're not ("good idea, out of scope for this PR").
- `[question]`: answer in-thread; if the code was unclear enough to prompt the question, that's
  often a signal to clarify the code or a comment.

Resolve a thread only once it's actually addressed. Don't merge over unresolved `[blocking]`
threads.

## Output

| Verdict             | When                                                                               |
| ------------------- | ---------------------------------------------------------------------------------- |
| **Approve**         | No `[blocking]` comments. Advisory items can be left to the author's judgment.     |
| **Request changes** | One or more `[blocking]` comments. Say what must change to flip to approve.        |
| **Comment**         | Questions outstanding, or not your call to approve — no verdict yet.               |
| **Cannot verify**   | Correctness rests on code, config, or data outside the diff. Name what settles it. |

When the comments are posted on a PR, the PR is the record. Otherwise (a local diff, or comments
not posted) save the summary, the line comments, and the verdict as a round of the branch's one
review file in `.agents_workspace/product/review/code/`, filling
`${CLAUDE_SKILL_DIR}/assets/code-review.template.yaml` per the `code-review/v4` section of
`${CLAUDE_SKILL_DIR}/references/code-review-schema.md`, so the author can work through them in a later session, and
name the path in the reply. Follow the schema's Review lifecycle, and read the diff before the
review file, so earlier rounds do not anchor this one:

1. Find the branch's file. With none, the file is `<YYYYMMDD-HHMMSS>-<branch>.yaml`, the branch
   with every `/` replaced by `-`, started with
   `uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py new ${CLAUDE_SKILL_DIR}/assets/code-review.template.yaml .agents_workspace/product/review/code/STAMP-<branch>.yaml`,
   which prints the path with the time in place of STAMP, then the template to fill. Without uv,
   take the time from `date +%Y%m%d-%H%M%S` and read the template. A found file of an older version
   is converted in place first, with
   `uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py convert <file>.yaml`, or by hand as the
   lifecycle says when that exits 3.
2. Re-check each `open` finding against the current diff and set it `fixed`, adding
   `found fixed in round <n>` to its `resolution`, where the code no longer has the defect.
3. Append the round, and add its comments as findings with `round: <n>` and `status: open`,
   skipping one that repeats an `open` finding. One that repeats a `fixed` finding reopens it: set
   it `open` and add a note to its `reopened`.

The plugin's hook checks the YAML on each write, renders the `.md` beside it
and returns each error to fix. When it says the
check could not run, or no `.md` appears, run
`uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py render <file>.yaml`. Never edit the
generated `.md`. On exit 2 or 3, or without uv, say in the reply that the review went unchecked and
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

This skill commits a fix on the PR's own branch, and ticks off the finding in the review file
when there is one. Gate mode keeps its own loop.
