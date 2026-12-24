# Reviews that dispatch subagents

Read before dispatching a stack reviewer (step 2), a spec checker (step 3), a panelist or a gate
reviewer. "Step" means a step of the Procedure in `SKILL.md`, and `<skill-dir>` is the folder that
holds `SKILL.md`.

## Panel mode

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

In the brief of a panelist or gate reviewer, item 1 of the priority order reads as below, because
each hunts for bugs itself and starts no `/code-review`. You start none either in these two modes:

> **Correctness** — does it do what it claims? Are edge cases handled? Are errors swallowed: an
> empty `catch`, a log-and-continue, a fallback default that hides a failure?

## Gate mode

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

## Subagent returns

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
`label` and `comment` are the `Finding` keys of `code-review-model.py` beside this file; `quote` is
for the re-read and is not saved. Findings run most severe first, at most fifteen, the rest in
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
" <skill-dir>/references/code-review-model.py <scratch>/<name>.yaml [<scratch>/brief.yaml]
```

It prints the errors and exits 1 on any. On a failure, send that subagent one SendMessage with the
errors asking for the block again, since it still holds its review. On a second failure,
transcribe its result by hand and say so in the summary. A subagent that stopped on a blocker,
such as an unreadable `diff`, returns the blocker and no block: relay it without a retry. Without
uv, read the blocks by key unchecked and say so in the reply.
