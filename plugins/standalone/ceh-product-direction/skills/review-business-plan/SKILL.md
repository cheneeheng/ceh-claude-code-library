---
name: review-business-plan
description: >-
  Report-only board review of a business plan that scores seven lenses and names the one finding
  that most changes it, called by ceh-product-direction:develop-business-plan.
disable-model-invocation: false
user-invocable: false
compatibility: >-
  Checking BUSINESS_PLAN.yaml and saving the review round need uv 0.4.19+; without it the plan goes
  unchecked, and the round is written by hand, unchecked and with no Markdown.
license: Apache-2.0
---

# Review business plan

Judge a business plan on the seven things experienced operators check first, and return a scored
report with one headline finding. Done is the report in the Output format with all seven lenses
scored, each score backed by a quote or "nothing found", and the next skill named.

## Procedure

1. Read the whole plan. Default to `.agents_workspace/product/business/BUSINESS_PLAN.yaml`,
   checked first as the `business-plan/v3` section of
   `${CLAUDE_SKILL_DIR}/references/business-plan-schema.md` says, or its `BUSINESS_PLAN.md` when
   no YAML exists, since a review only reads. Any other plan, deck, or memo the user supplies is
   reviewed the same way.
2. Score each lens 0, 1, or 2 using the table below. Quote the sentence in the plan that earns the
   score. A lens with nothing to quote scores 0.
3. Answer the fresh-owner question: if new owners took this plan over tomorrow with no attachment
   to it, what would they stop, and what would they do first? (Andy Grove asked this of Intel's
   memory business and exited it.)
4. Pick the headline finding: the single lens whose failure makes the other scores irrelevant.
   Order of precedence when several score 0: customer, then survival, then money, then edge, reach,
   focus, execution. A plan nobody wants needs no cost model.
5. Decide whether the plan offers a path to a test of its customer claim. It is the one judgement in
   the verdict, which the script under Output sets from the scores:
   - **do not build:** Customer scores 0 and the plan offers no path to a test.
   - **build:** no lens scores 0 and the total is 10 or more.
   - **fix first:** everything else.
6. Save the round as Output says, report what the script printed, and stop. Do not edit the plan.

## The seven lenses

| Lens      | The question                                                                                                                   | Scores 2 when                                                                                      |
| --------- | ------------------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------- |
| Customer  | Who is the customer, what do they value, and what do they do today instead? (Drucker's three questions.)                       | A named person or account, their words quoted, and their current workaround with its cost          |
| Edge      | Why does this customer pick you, and what stops a better-funded rival doing the same? (Buffett's moat.)                        | The advantage costs a rival something real to copy, and the plan says what                         |
| Focus     | What is the plan refusing to do? (Jobs cut Apple's line to four products in 1997.)                                             | One segment, one product, one channel, and an explicit list of attractive things declined          |
| Money     | Does one unit make money, and does cash arrive before it runs out?                                                             | Unit arithmetic is shown, the cash low point is dated, and the plan survives its own bad case      |
| Reach     | How do the first ten customers hear about this, and what does each one cost to win?                                            | The first ten are named or listed, one channel is chosen, and a cost per customer is estimated     |
| Survival  | What kills this, how would you know early, and what is the most that can be lost? (Munger: invert.)                            | Top risks have a warning signal, a kill criterion set in advance, and the maximum loss is a number |
| Execution | What happens in the next 90 days, who owns it, and which weekly number shows it working? (Grove's objectives and key results.) | At most three objectives, each with an owner, a date, and a controllable weekly input              |

Score 1 is the middle case on every lens: the plan asserts an answer but offers no evidence and no
test.

## Rules

- Score what is written, not what the author probably meant. A reviewer who fills gaps with charity
  hides exactly the holes the review exists to find.
- Evidence is a quote, a transaction, a signed letter, a measured number, or a comparable spend. A
  market-size report and "everyone I asked liked it" are not evidence.
- Treat the plan's own confidence tags as claims to check. An `[evidence]` tag with nothing behind
  it scores as an assertion, and the report says so.
- Say "do not build this" when the customer lens scores 0 and the plan offers no path to a test.
  That verdict is the most valuable one a review can give.
- Praise only what is specific. Name the strongest sentence in the plan and why it is strong, so
  the author keeps it through the next revision.
- No rewrite suggestions longer than one line per lens. The fix belongs to the skill the report
  routes to.

## Output

Each review is a round of the one review file in `.agents_workspace/product/review/business-plan/`,
never written into the plan, which this skill only reads, so the scores survive into the session
that runs the next skill. Do not open an earlier review, so its rounds cannot anchor this one.

1. Write the judgements as a YAML file in a scratch folder outside the repo, with every key below:
   the seven lenses in the table's order, and every value on one line.

   ```yaml
   plan: .agents_workspace/product/business/BUSINESS_PLAN.yaml
   product: Ledgerline
   # Step 5: true when the plan offers a way to test its customer claim.
   path_to_test: true
   verdict_reason: "One sentence on what decides this plan, without naming a verdict."
   headline_finding: "The one thing that most changes this plan."
   lenses:
     - lens: Customer
       score: 1
       # The quote and its section, or "nothing found".
       evidence: '"I lose the last Friday of every month to this" (§02)'
       gap: "One line on what is missing, or none."
     # then Edge, Focus, Money, Reach, Survival and Execution
   fresh_owner:
     { stop: "paid ads", start: "ten calls from the association list" }
   strongest_part:
     { quote: '"400 practices x $79"', why: "the arithmetic is shown" }
   ```

2. Run `uv run --script ${CLAUDE_SKILL_DIR}/scripts/add-round.py <rows>.yaml`. It works out the total,
   the verdict and the next skills, adds the round to the newest review file or starts one, sets
   each finding to `open` or `fixed`, writes the `.md` beside the YAML in the layout of
   `${CLAUDE_SKILL_DIR}/assets/business-plan-review.template.md`, and prints the path, the verdict and
   the skill for each lens below 2. On exit 1, nothing was saved: fix what each line
   names and rerun. A `business-plan-review/v2` file it names is first converted to `v3` in place,
   per `${CLAUDE_SKILL_DIR}/references/business-plan-review-schema.md`.

Name the path in the reply. Never edit the generated `.md`. On exit 2, or without uv, write the round
by hand into the newest review file, or into a copy of
`${CLAUDE_SKILL_DIR}/assets/business-plan-review.template.yaml` saved as
`<YYYYMMDD-HHMMSS>-business-plan-review.yaml` with the time from `date +%Y%m%d-%H%M%S`, per the
schema's Review lifecycle and its `business-plan-review/v3` section. The plugin's hook checks that
write, renders the `.md` and returns each error to fix. When it says the check could not run, or no
`.md` appears, say in the reply that the review went unchecked and unrendered.

## Stop conditions

- No plan exists, only an idea → say there is nothing to review yet and name
  `ceh-product-direction:find-product-market-fit` as the place to start.
- The plan describes a different product than the app plan or repository it sits beside → report
  the mismatch as the headline finding. Every other score is unreliable until it is settled.

## Hands off to

Each handoff is conditional on the lens scoring below 2, so the user chooses which to run.

- Customer → `ceh-product-direction:find-product-market-fit`
- Edge or Focus → `ceh-product-direction:sharpen-strategy`
- Money → `ceh-product-direction:stress-test-unit-economics`
- Reach → `ceh-product-direction:plan-go-to-market`
- Survival → `ceh-product-direction:run-premortem`
- Execution → `ceh-product-direction:set-operating-plan`
