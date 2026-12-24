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

Claude Code's built-in `/code-review` and `/security-review` hunt for defects in a diff. Use them
for the finding. This skill adds what they do not carry: the comment prefixes, the review order,
and the verdict, so the author knows exactly what blocks the merge.

## Procedure

1. Check scope drift before judging the code. Compare what the PR says it does (title, body,
   linked issue) with what the diff changes. A file or behavior the description does not account
   for is the first comment: `[blocking]` when it changes behavior, `[question]` otherwise.
2. Fan out to stack reviewers when the diff is large. If more than about 200 changed lines fall in
   files a stack reviewer covers, or the user asks for a deep review, and that reviewer agent is
   installed, write the diff with `git diff <base>...<head> > <scratch>/review.diff` and dispatch
   each matching agent in the background, in parallel, with the brief block (Subagent returns):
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
   `missing from the spec: <spec_line>`. A spec given as an issue is saved to `<scratch>/spec.md`
   first and passed as that path, so every requirement has a `path:line`. Spec findings are never merged into or re-ranked against the standards
   findings: they answer "is it the right change", the rest answer "is the change written well",
   and a merge lets a style nit outrank a missing requirement. A missing requirement is
   `[blocking]`. To check the whole codebase against a build plan rather than one diff,
   `ceh-check-build-against-plan:check-build-against-plan` is the fuller check.
4. Review in priority order:
   1. **Correctness** — does it do what it claims? Are edge cases handled? Are errors swallowed:
      an empty `catch`, a log-and-continue, a fallback default that hides a failure?
   2. **Security** — injection risks, secrets exposure, input validation gaps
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

### Panel mode

Opt-in only, on "panel review", "review with several models", or "second opinion from another
model", because it costs several times a single review. Dispatch the same brief to two or three
background subagents in parallel, each on a different model through the Agent tool's `model`
parameter (for example `opus` and `sonnet`): the brief block, then this skill's priority order,
prefixes, and quote-or-suppress rule, word for word, and the review return shape (Subagent
returns). The brief is identical so that a difference in findings comes from the model, not the
prompt. Parse each panelist's block, then merge their `findings` by `location` and rank by
agreement: a problem every model raised comes first, then those two raised, then single-model
findings. Agreement orders the list and never changes a severity, and a single-model finding
still stands if its `quote` holds when you re-read it. State in the summary which models sat on
the panel and how many findings each raised, the length of each block's `findings`.

### Gate mode

Opt-in only, on "gate this PR", "two reviewers must approve", or "dual review", because every
round costs two reviews. Use it when no human will review the change before it lands. Dispatch two
background subagents in parallel on the session's own model, with the identical brief Panel mode
uses, each returning the gate return block. Neither sees this session or the other's report, so
one reviewer's miss is not the other's. The verdict is **Approve** only when both blocks say
`verdict: Approve`. Otherwise it is **Request changes** with the `blocking` findings either one
raised, each re-read against the file first. The five-`[blocking]` cap of step 6 applies: past
five, keep the five that matter most and name the rest in the summary. After the author fixes them
(`ceh-git-workflow:address-review-comments`), gate again with two fresh reviewers given the same
brief with `confirm` listing the findings to confirm resolved. A `confirm` item either reviewer
marks `resolved: false` stays open and goes into the next round's `confirm`. Stop after three
rounds and hand the findings still open to a human, with what each round changed.

### Subagent returns

Every brief to a stack reviewer, panelist or gate reviewer opens with one fenced `yaml` block you
write. `base` and `head` let the reader open each file at head to check its quotes. `confirm` is
present only in Gate mode from round 2.

```yaml
diff: "<scratch>/review.diff"
intent: "<the PR's stated intent>"
base: "<base commit>"
head: "<head commit>"
confirm:
  - location: "<path:line>"
    comment: "<the finding to confirm resolved>"
```

A stack reviewer or panelist ends its final message with the review return block. `location`,
`label` and `comment` are the `Finding` keys of `references/code-review-model.py`; `quote` is for
the re-read and is not saved. Findings run most severe first, at most fifteen, the rest in
`dismissed` as over the cap. An empty list is `[]`. `web-frontend-reviewer` may add
`deeper_look: ["<part of the diff>"]`.

```yaml
findings:
  - location: "app/orders/repo.py:41"
    label: blocking
    quote: 'cur.execute(f"SELECT * FROM orders WHERE id = {order_id}")'
    comment: "SQL built from an f-string: injection risk. Resolve: pass order_id as a bound parameter."
cannot_verify:
  - location: "app/orders/api.py:30"
    settles: "Whether get_session(), outside the diff, commits on exception."
dismissed:
  - location: "app/orders/schemas.py:7"
    reason: "style only"
```

The spec checker (step 3) returns the spec return block. `location` and `quote` are present
exactly when `status` is not `missing`.

```yaml
spec: "docs/spec.md"
requirements:
  - spec_location: "docs/spec.md:12"
    spec_line: "The orders list pages at 50 items."
    status: diverging
    location: "app/orders/api.py:18"
    quote: "def list_orders(limit: int = 1000):"
  - spec_location: "docs/spec.md:14"
    spec_line: "A cancelled order is never listed."
    status: missing
```

A gate reviewer returns the review return block plus `verdict`, one of `Round.verdict`'s four
values, and `rechecked`, one item per `confirm` item, `[]` in round 1.

```yaml
findings:
  - location: "app/orders/repo.py:41"
    label: blocking
    quote: 'cur.execute(f"SELECT * FROM orders WHERE id = {order_id}")'
    comment: "SQL built from an f-string: injection risk. Resolve: pass order_id as a bound parameter."
cannot_verify: []
dismissed: []
verdict: Request changes
rechecked:
  - location: "app/orders/api.py:18"
    resolved: true
```

Each block uses block style with every free-text value in double quotes, because a quoted code
line holds backticks, `: ` and commas, which break or split a one-line flow mapping.

Save each returned block to `<scratch>/<name>.yaml` and check it before merging anything, adding
the saved brief block as a third argument in Gate mode from round 2:

```bash
uv run --no-project --with "pydantic>=2,<3" --with "pyyaml>=6,<7" python -c "
import importlib.util as iu, sys, yaml
from typing import Annotated, Literal, Optional
from pydantic import StringConstraints, model_validator
s = iu.spec_from_file_location('crm', sys.argv[1]); m = iu.module_from_spec(s)
sys.modules['crm'] = m; s.loader.exec_module(m)
Loc = Annotated[str, StringConstraints(pattern=r'^\S+:\d+$')]
class Item(m._Strict):
    location: str; label: str; quote: m.Line; comment: str
    @model_validator(mode='after')
    def finding(self):
        m.Finding(round=1, status='open', location=self.location, label=self.label, comment=self.comment); return self
class CV(m._Strict): location: Loc; settles: m.Line
class Dis(m._Strict): location: Loc; reason: m.Line
class Re(m._Strict): location: Loc; resolved: bool
class Review(m._Strict):
    findings: list[Item]; cannot_verify: list[CV]; dismissed: list[Dis]
    deeper_look: Optional[list[m.Line]] = None
    verdict: Optional[Literal['Approve', 'Request changes', 'Comment', 'Cannot verify']] = None
    rechecked: Optional[list[Re]] = None
    @model_validator(mode='after')
    def gate(self):
        n = sum(f.label == 'blocking' for f in self.findings)
        if (self.verdict is None) != (self.rechecked is None): raise ValueError('verdict and rechecked come together, in gate mode only')
        if self.verdict == 'Approve' and n: raise ValueError('verdict Approve allows no blocking finding')
        if self.verdict == 'Request changes' and not n: raise ValueError('verdict Request changes needs a blocking finding')
        if bad := {r.location for r in self.rechecked or []} - set(CONFIRM): raise ValueError(f'rechecked locations not in confirm: {sorted(bad)}')
        return self
class Req(m._Strict):
    spec_location: Loc; spec_line: m.Line; status: Literal['met', 'missing', 'diverging']
    location: Optional[Loc] = None; quote: Optional[m.Line] = None
    @model_validator(mode='after')
    def where(self):
        if (self.status == 'missing') != (self.location is None) or (self.location is None) != (self.quote is None): raise ValueError('location and quote are given exactly when status is not missing')
        return self
class Spec(m._Strict): spec: m.Line; requirements: list[Req]
try:
    b = yaml.safe_load(open(sys.argv[2], encoding='utf-8'))
    CONFIRM = [c['location'] for c in yaml.safe_load(open(sys.argv[3], encoding='utf-8')).get('confirm') or []] if len(sys.argv) > 3 else []
    (Spec if isinstance(b, dict) and 'requirements' in b else Review).model_validate(b)
except Exception as e: sys.exit(f'{sys.argv[2]}: {e}')
" ${CLAUDE_SKILL_DIR}/references/code-review-model.py <scratch>/<name>.yaml [<scratch>/brief.yaml]
```

It prints the errors and exits 1 on any. On a failure, send that subagent one SendMessage with the
errors asking for the block again, since it still holds its review. On a second failure,
transcribe its result by hand and say so in the summary. A subagent that stopped on a blocker,
such as an unreadable `diff`, returns the blocker and no block: relay it without a retry. Without
uv, read the blocks by key unchecked and say so in the reply.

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
`${CLAUDE_SKILL_DIR}/assets/code-review.template.yaml` per the `code-review/v3` section of
`${CLAUDE_SKILL_DIR}/references/code-review-schema.md`, so the author can work through them in a later session, and
name the path in the reply. Follow the schema's Review lifecycle, and read the diff before the
review file, so earlier rounds do not anchor this one:

1. Find the branch's file. With none, the file is `<YYYYMMDD-HHMMSS>-<branch>.yaml`, the branch
   with every `/` replaced by `-`, started with
   `uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py new ${CLAUDE_SKILL_DIR}/assets/code-review.template.yaml .agents_workspace/product/review/code/STAMP-<branch>.yaml`,
   which prints the path with the time in place of STAMP, then the template to fill. Without uv,
   take the time from `date +%Y%m%d-%H%M%S` and read the template. A found `code-review/v2` file is
   converted to `v3` in place first.
2. Re-check each `open` finding against the current diff and set it `fixed`, with the resolution
   `found fixed in round <n>`, where the code no longer has the defect.
3. Append the round, and add its comments as findings with `round: <n>` and `status: open`,
   skipping one that repeats an `open` finding and reopening one that repeats a `fixed` finding.

The plugin's hook checks the YAML on each write, renders the `.md` beside it in the layout of
`${CLAUDE_SKILL_DIR}/assets/code-review.template.md` and returns each error to fix. When it says the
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
asks, because landing is the user's call. Outside a git repository, make the edits and commit
nothing. For a subject inside `.agents_workspace/`, make no branch and leave the commit to the
workspace's own sync. With no user present, fix nothing and report the findings.

This skill commits a fix on the PR's own branch, and ticks off the finding in the review file
when there is one. Gate mode keeps its own loop.
