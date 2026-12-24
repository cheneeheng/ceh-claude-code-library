---
name: stress-test-unit-economics
description: >-
  Builds a business plan's per-unit model with the arithmetic shown, dates the cash low point, and
  finds the one input that kills the business, called by ceh-product-direction:develop-business-plan.
disable-model-invocation: false
user-invocable: false
compatibility: >-
  Checking and rendering BUSINESS_PLAN.yaml and calculating the figures need uv 0.4.19+; without it
  the YAML is saved unchecked, its Markdown is not rendered, and the inputs are written with no
  calculated figure.
license: Apache-2.0
---

# Stress-test unit economics

Prove or disprove that one unit of this business makes money and that cash lasts until enough units
are sold. Done is a unit model, a cash timeline, and a sensitivity table in §08 and §11 of
`BUSINESS_PLAN.yaml`, with the single input that kills the business named in §12.

## Procedure

1. Check and read the plan's `BUSINESS_PLAN.yaml`, as the `business-plan/v3` section of
   `${CLAUDE_SKILL_DIR}/references/business-plan-schema.md` says, and render it after your edit. Collect
   every number already stated and where it came from.
2. Define the unit: one customer, one order, one seat, one job. Pick the thing the customer pays
   for. A wrong unit hides the loss, so state it before any arithmetic.
3. Write the inputs as a YAML file in a scratch folder outside the repo, with every key below. Every
   input carries a confidence tag and a source. Where the plan has no number, use your best estimate
   as `value`, put its range in `source`, and tag it `assumption`.

   ```yaml
   unit: one customer
   currency: "$"
   first_month: 2027-01
   inputs:
     price: { value: 49, tag: evidence, source: "three signed orders" } # a month
     variable_cost: { value: 12, tag: assumption, source: "10 to 15" } # a month
     acquisition_cost: { value: 90, tag: assumption, source: "60 to 140" }
     lifetime_months: { value: 14, tag: assumption, source: "8 to 20" } # 1 for a one-off sale
     opening_cash: { value: 20000, tag: evidence, source: "bank balance" }
     starting_units: { value: 5, tag: evidence, source: "paying today" }
     new_units: { value: 10, tag: assumption, source: "5 to 12" } # won in month 1
     growth_pct: { value: 8, tag: assumption, source: "4 to 10" } # of new units, a month
     fixed_cost: {
         value: 3000,
         tag: evidence,
         source: "rent, tools, founder wage",
       } # a month
     collect_days: { value: 0, tag: evidence, source: "card" } # sale to customer's payment
     stock_days: { value: 0, tag: evidence, source: "no stock" } # stock bought to sale
     pay_days: { value: 30, tag: evidence, source: "invoice" } # stock bought to paying for it
   one_off_costs: [{ month: 2, amount: 1500, what: "trademark" }] # [] when none
   bad_cases:
     - { input: price, value: 29, why: "what the cheapest rival charges" }
     - { input: lifetime_months, value: 8, why: "low end of the range" }
   together: [price, lifetime_months] # the two weakest inputs
   ```

4. Find the cost floor. Break the largest cost into its components and ask what each must cost at
   minimum (Elon Musk's first-principles pass on battery and rocket costs). Then run it the other
   way: start from the price the customer will pay and state what the cost must come down to
   (Ingvar Kamprad designed IKEA products from the price tag backward).
5. Set the cash timing from the real terms: when cash is paid out, when it is collected. Michael
   Dell collected from customers before paying suppliers, so growth funded itself. Most plans have
   the reverse, where growth consumes cash. Use the current cost base and a growth rate already
   observed or conservatively assumed.
6. Set the bad cases. Flex each input to its own plausible bad case, not a uniform 10%, because a
   uniform flex hides which input actually kills the business. For the margin of safety, name the
   two weakest inputs in `together`: the plan must still work with both at their bad case.
   (Benjamin Graham's principle, Buffett's first rule: do not lose the money.)
7. Run `uv run --script ${CLAUDE_SKILL_DIR}/scripts/calculate-unit-economics.py <inputs>.yaml`,
   which prints the tables under Output with every figure worked out. On exit 1, fix the input each
   line names and rerun. Never work out or change a figure by hand: change the input and rerun. The
   rules behind the cash series are in the comment at the top of the script. When one does not fit
   the business (prices paid a year ahead, seasonal sales), say so under the tables. Without uv, or
   on exit 2, write the inputs with their tags and sources, leave out every calculated figure, and
   say in the reply that the model was not calculated.
8. Read the result. `Default alive` answers Paul Graham's test: does the business reach break-even
   before the cash runs out? The kill input is the one whose bad case has `Survives: no`. When
   several do, take the one whose bad case is most likely, and when only the pair fails, the less
   certain of the two. When the base row is already `no`, no bad case is needed to kill the
   business: say so first, and name the input that would have to change.
9. Write §08 and §11 now, and add the kill input to §12 as one line with its cheapest test, ending
   `(stress-test-unit-economics)`. Writing before asking keeps the model if the session is
   interrupted.
10. Show the user the tables and ask about the kill input first, one question per turn,
    three questions at most. After each answer, change the inputs file, rerun the script and replace
    the tables. An input still open stays tagged `[assumption]`. Then re-score criteria 5 and 6 of
    the PMF gate. When that takes `pmf_gate` of a `validated` plan below `8`, set `status: draft`
    in the same edit, because the check refuses the two together.

## Checks on the model

| Check           | Ask                                                                                                                    | Warning sign                                                          |
| --------------- | ---------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------- |
| Price basis     | Is the price tied to what the customer spends on the alternative today?                                                | The price is cost plus a margin, or a guess                           |
| Contribution    | Does one unit cover its own variable costs, including support, payment fees, returns, and delivery?                    | Margin is quoted before those costs                                   |
| Acquisition     | Is the cost to win a customer measured, or borrowed from a blog post?                                                  | It rests on free channels that have not been tried                    |
| Payback         | How many months until a customer returns what it cost to win them?                                                     | Payback is longer than the cash on hand allows                        |
| Retention       | How long does a customer stay, and what is that based on?                                                              | Lifetime value assumes a retention figure nobody has observed         |
| Scale direction | Does unit cost fall as volume grows, and by how much? (Henry Ford and Sam Walton cut prices as scale cut their costs.) | Costs rise with volume: people, support, or compute scale one for one |
| Fixed cost      | What must be paid whether or not anything sells?                                                                       | Fixed cost is committed before the first sale                         |
| Founder pay     | Does the model include a wage for the founders?                                                                        | Profit exists only because the founders work for nothing              |

Common rules of thumb for subscription software are lifetime value at least three times
acquisition cost and payback within twelve months. Treat them as conventions to state and compare
against. Other business types have their own, so ask what the norm is in the user's industry
before applying one.

## Rules

- No number without its arithmetic. Write `40 customers x $49 x 12 = $23,520`, never `$23.5k ARR`.
  Only a visible input can be checked or replaced.
- Never invent the user's figures. An estimate is a range with an `[assumption]` tag and a named
  way to replace it with a real number.
- Bottom-up only. Revenue is customers times price. A percentage of a large market is not a
  forecast.
- Three numbers decide viability: contribution per unit, payback period, cash low point. Lead with
  those. A five-year projection adds false precision and is out of scope.
- State bad news in the first line. If the unit loses money, say so before showing the tables,
  because it changes every decision downstream and is easy to skim past below them.
- Re-tag as numbers firm up. An input the user confirms from a real invoice or a real sale becomes
  `[evidence]`.

## Output

`Unit model` goes into `business_model.subsections` (§08) and `Cash and sensitivity` into
`financials.subsections` (§11) of `BUSINESS_PLAN.yaml`, each with
`owner: stress-test-unit-economics`, and a re-run finds both by title and replaces them. `Cash` and
`Sensitivity` are `subsections` of the second. The script prints everything below except the
`Kill input` line, which you add. Copy its output word for word. Rendered, without the numbers the
renderer adds:

```markdown
### Unit model

Unit: <one customer>

| Line                  | Value | Arithmetic or source     | Tag |
| --------------------- | ----- | ------------------------ | --- |
| Price                 |       |                          |     |
| Variable cost         |       |                          |     |
| Contribution per unit |       | price - variable         |     |
| Cost to acquire       |       |                          |     |
| Payback (months)      |       | acquire / contribution   |     |
| Expected lifetime     |       |                          |     |
| Lifetime value        |       | contribution x lifetime  |     |
| Unit result           |       | lifetime value - acquire |     |

### Cash and sensitivity

#### Cash

- Cash conversion cycle: <days>, <collect before or after paying> (<stock + collect - pay>)
- Lowest balance: <amount> in <month>
- Default alive: <yes | no>, break-even in <month> against cash-out in <month>

| Cash input | Value | Source | Tag |
| ---------- | ----- | ------ | --- |

| Month | New units | Active units | Collected | Variable cost | Acquisition | Fixed and one-off | Net | Balance |
| ----- | --------- | ------------ | --------- | ------------- | ----------- | ----------------- | --- | ------- |

#### Sensitivity

| Input | Base | Bad case | Why that bad case | Unit result | Cash-out month | Survives |
| ----- | ---- | -------- | ----------------- | ----------- | -------------- | -------- |

**Kill input:** <input> — <the cheapest test that would replace the estimate with a number>
```

## Stop conditions

- The unit loses money at the base case and no price or cost change the user accepts fixes it →
  report that the business does not work as planned, with the gap in money per unit.
- There is no price and no customer signal to anchor one → stop and name
  `ceh-product-direction:find-product-market-fit`. A model on a guessed price tests nothing.
- **No human to answer** (a headless run, or called by another agent): ask nothing. Draft and
  revise from what the plan holds, tag every gap `[assumption]`, and end with the questions you
  would have asked, in order, each with the assumption you used instead.

## Hands off to

- When the kill input is acquisition cost or conversion, suggest
  `ceh-product-direction:plan-go-to-market` to test the channel.
- When the model only works at a price the customer has not signaled, suggest
  `ceh-product-direction:sharpen-strategy` for the pricing-power test.
