---
name: write-product-requirements
description: >-
  Load this skill when breaking a product into features before any is planned, even if a chat
  list or a hand edit seems enough: PRD.yaml. Trigger on "write the PRD", "break the product into
  features", "what features do we need". Not for one feature (use
  ceh-build-plan:write-build-plan).
disable-model-invocation: false
user-invocable: true
compatibility: >-
  Checking and rendering PRD.yaml needs uv 0.4.19+; without it the file is saved unchecked and its
  Markdown is not rendered.
license: Apache-2.0
---

# Write the product requirements

Write `PRD.yaml`, the list of features a product has or will have, so the next build plan is
picked from a list instead of from whatever seems next. Each feature carries its user, its
requirements, its acceptance criteria and its status. Done means the file passes the tests below
and its check, and is `adopted`, or `draft` with its open questions listed.

## Procedure

1. **Find what exists.** Look for `PRD.yaml` in `.agents_workspace/product/` and any path the
   repo's `CLAUDE.md` names. Run `artifact.py check` on it, per Output, and stop on exit 1 with
   its errors, unless the only error is a stale `.md`, which the render after your edit fixes.
   Exit 3 on a `prd/v1` file means it was written before the numbers. Convert the whole file
   before the change you were asked for, and say so first, because one file holds one version.
   Add the header comment, split each requirement that has two outcomes, number every item, write
   each in its sentence without changing what it asks, and name in each acceptance item what it
   checks. A requirement no item checks gets a new one, marked `[assumed]`. The converted file is
   `draft` until the owner confirms it.
   An existing file is revised in place: change only what the request or a finding
   needs, and keep every `id` in `features`, `non_goals` or `replaced`. A PRD or spec the user
   names in another format (a `PRD.md`, an issue, a pasted document) is input: read it, and
   never edit it.
2. **Read what the repo shows:** the vision and the strategy (`VISION.yaml` and `STRATEGY.yaml`
   in `.agents_workspace/product/`, or their `.md` in `docs/`, the root, or where `CLAUDE.md`
   says), the README, `CLAUDE.md`, the `status`, `goal` and `scope` keys of each plan YAML in
   `.agents_workspace/product/plan/`, and the code. For each `VISION.yaml` or `STRATEGY.yaml`
   that exists, run `uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py check <file>.yaml`
   before reading it (formats in `${CLAUDE_SKILL_DIR}/references/vision-schema.md` and
   `strategy-schema.md`). On exit 1, stop and report its errors, because features drafted from
   a broken source carry the error. On a stale `.md` alone, read the YAML instead. On exit 2 or
   3, or without uv, say in the reply that the file went unchecked, and go on.
   Check each plan YAML the same way (format in `${CLAUDE_SKILL_DIR}/references/plan-schema.md`),
   but on exit 1 name the plan and its errors in the reply and leave that plan out, because one
   broken plan does not stop a feature list.
   Read no business plan: its dated tests would become the features' requirements.

   **Then read what the last round learned,** where the files exist, because the next version starts
   from it. Check each with the same command first (formats in
   `${CLAUDE_SKILL_DIR}/references/evidence-schema.md` and `competitor-report-schema.md`). On
   exit 1, leave that file out and name its errors in the reply, because it only adds candidates.
   A stale `.md` alone, exit 2 or 3, and no uv go as above.
   - `.agents_workspace/product/EVIDENCE.yaml`: only the newest run, `runs.0`. Take its
     `open_issues` and each area in `areas` whose `status` is not `passed`, and drop an issue the
     commits since `runs.0.sha` fixed. An issue that breaks a requirement the product already has
     is a bug: name it in the reply for `ceh-testing:test-a-bug-fix`, and write no feature for it.
     One that no requirement covers, such as a step where newcomers get stuck, is a candidate for
     a requirement or a feature. An area that is `stale` or `not run` is named in the reply as
     unproven, never as a feature.
   - each `.agents_workspace/competitor-analysis/<slug>.yaml`: only `verdict` and `take`. An
     `adopt_now` or `build` idea is a candidate feature, unless `features`, `non_goals` or
     `replaced` already holds it. A `skip` idea is a candidate for `non_goals`, with its `why_not`
     as the reason.

   A candidate is drafted in step 3 as `[assumed]`, with its source in a `#` comment above it. In
   an `adopted` file it is a question in step 4 instead, because the owner decides what the product
   gets.

3. **Draft the file now,** with `status: draft`, because a draft on disk survives an interrupted
   session.
   - One feature is one capability a user can observe that one build plan can deliver in its own
     pull request. A larger one splits into several.
   - List what is already built as `built`, with the plans that built it, so the list is whole.
   - Order the features so each comes after the ones it depends on, then by what the strategy's
     work rule picks first. The order is the build order.
   - A requirement states behaviour a user or caller can observe. An acceptance item is a
     statement a command or a named manual check can pass or fail. Put the header comment of the schema
     above `features`, and write both as The sentences below say.
   - What the product needs across features (speed, security, platforms) goes in
     `non_functional`. These have no number and no acceptance item, so a promise that must be
     checked is a requirement of a feature. A tempting feature the product refuses goes in `non_goals` with its reason.
   - Mark every statement no source backs with `[assumed]`.
4. **Ask the owner one round of questions,** each with a recommended answer: which drafted
   features are in, which are non-goals, and each `[assumed]`. Fold the answers in and remove
   each `[assumed]` they settle. Which features a product gets is intent only the owner has.
5. **Cover every requirement, part by part.** Write the coverage list, one line for each
   requirement this run added or changed, or whose acceptance item it changed or dropped, before you
   run the tests, because `artifact.py` sees only
   that a number is named and not what the item checks. A line splits the requirement into its
   parts and names the item and the case that checks each:
   `F01 R3: does not exist -> A2, first case; cannot be read -> A2, second case`. The parts are:
   - each condition joined with OR
   - each condition of an "only when", and each one joined with AND after the "When": the case in
     which all hold, and one per condition in which only that one does not. The command the user
     runs is no such condition
   - its outcome, and each option it lists
   - for a requirement that follows another, the parts of that one, unless an item runs its checks

   A part with no case gets one now, in an acceptance item. The list goes in the reply, per Output.

6. **Run the tests below,** and rewrite or cut what fails.
7. **Ask the owner to confirm the file,** and name each acceptance item added since step 4, because
   they have not seen it. On their yes, set `status: adopted`. Otherwise it stays
   `draft`, because an assumption must not bind later sessions. An `adopted` file takes a change
   the owner has not confirmed only as a question. An answer they gave in the skill that called
   this one is their confirmation. Converting a `prd/v1` file is the exception: it
   is written as `draft`, then confirmed.
8. **Check the Markdown** beside the file, per Output.

## Rules

### The sentences

- A requirement takes one of three forms, with the product's name as the actor:
  - `R1. When <something happens>, <product> <does this>.`
  - `R2. <product> always <does this>.` or `never`
  - `R3. <product> <does this> only when <something happens>.`
- One outcome per requirement: one result that one check can pass or fail. An "and" in the outcome
  splits the requirement. OR and AND chain its conditions, read from left to right, and do not split
  it, unless it cannot be read that way. Two outcomes in one can be half built and look done:
  - Split, two outcomes: "When the user adds a note with a title of 1 to 100 characters AND a width
    and a height from 1 to 4000 pixels each, Wordy adds a note with that title and size." becomes
    one requirement for the title and one for the size, each with its own condition. Width and
    height stay together, because the size is one result.
  - Whole, three conditions and one outcome: "When a note is added OR a note is edited OR a note is
    deleted, Wordy adds one history entry."
- A choice the product puts to its user ends the requirement as a list: "The options are:", then
  one bullet per option with its reason, and the refusing one as `the "no": ...`. An option says
  what it does, in lower case with no quotes and no full stop, and no blank line stands before the
  list. The one outcome is that the product asks, so the list is not split:

  ```
  R6. When the user runs `wordy <file> --save` AND a count of that file is saved, Wordy asks
  whether to replace it. The options are:
  - replace it, because the draft has changed
  - the "no": keep it, because it was saved on purpose
  ```

  A later requirement names the option by what it does: "When the user picks to replace it, ...".

- An acceptance item reads
  `A1 (R1, R3, test). Given <the situation>, when <action>, then <what you can see>.` It may go on
  with further cases, each opening with "Given". Write `test` when a command can decide it, and
  `manual` when a person has to look.
- Each requirement is named by acceptance items that together check all of it, per step 5. The check
  sees only that it is named.
- Name a requirement as `R3` inside its feature, and as `F02 R3` or `F02 (R3 to R6)` anywhere else.
- A requirement may close with a short reason, "because ...". An example, a longer reason or the
  date of a decision goes in a `#` comment on the line above the item, because inside the
  requirement it reads as part of it.
- A dropped number stays empty, and a new item takes the number after the highest one, at the place
  in the list where it reads best, because plans and reviews name the numbers. When the dropped
  number was the highest, leave a comment in its place, such as `# R9 was dropped`, and count on
  from it.
- A feature that is the twin of another says so in one requirement, such as
  `R1. Wordy always follows F01 for lines, apart from F01 R2, read with "line" for "word".`, and
  then holds only what differs. It names the other in `depends_on`, and one acceptance item runs
  the other's checks for it, each but the ones that do not carry over, by number. In the first feature, a
  requirement the twin leaves out gets an acceptance item of its own, because leaving out a shared
  item would also drop the check of the other requirements in it.
- Define a term with a special sense where it is first used, and use no second word for it.

### The tests

| Test       | Ask                                                                                                                            | Fails when                                      |
| ---------- | ------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------- |
| Observable | Does each requirement state behaviour a user or caller can observe?                                                            | It names an implementation                      |
| Checkable  | Can a command or a named manual check pass or fail each acceptance item?                                                       | Nobody could tell                               |
| Sentences  | Is the header comment above `features`, each requirement and acceptance item in its form, and one outcome in each requirement? | One does not                                    |
| Covered    | Does the coverage list hold every requirement step 5 names, with a case for each part?                                         | A requirement or a part is missing              |
| One plan   | Can one build plan deliver each feature in its own pull request?                                                               | It needs several, so it splits                  |
| Traces     | Which vision goal or strategy line does each feature serve?                                                                    | None, or it is a vision non-goal                |
| Refuses    | Name one tempting feature the non-goals refuse.                                                                                | `non_goals` is empty in a product with a vision |
| Clean      | Does the file hold pricing, dates, tests or contacts from a business plan?                                                     | It does                                         |

With no vision or strategy in the repo, mark Traces and Refuses `not run: nothing to test
against`, say so, and suggest `ceh-product-direction:write-vision-and-strategy`.

### What always holds

- Draft first, ask second. A concrete feature list the owner can correct gets a sharper answer
  than "what features do you want?".
- Set a feature's `status` and `plans` only to match plans that exist. Planning a feature is
  `ceh-build-plan:write-build-plan`'s job, and building it `ceh-build-plan:implement-from-plan`'s.
- Never reuse or renumber an `id`. A feature that is dropped moves to `non_goals` with its
  reason and keeps its `id` there, so the check refuses a later feature that takes it, because
  plans and commits name features by `id`.
- Replace a `built` feature, never rewrite it, when code built to its old requirements or
  acceptance items would fail the new ones. The new behaviour is a new feature with a new `id`.
  The old one moves to `replaced` with the successor in `replaced_by`, today's date, the reason
  and its `plans`, so `features` is always the product as it is now and the old text is not
  left beside the new. An acceptance item added in a conversion, for a requirement no item
  checked, replaces nothing.
- Each feature that depended on a replaced one names the successor, or drops the dependency
  when it no longer needs it. Move the successor before its dependants, because `depends_on`
  names only an earlier feature.
- Edit everything else in place and keep its `id`: a reworded item the old code still passes, a
  changed `name` or `user`, and any change to a `todo` or `planned` feature, because nothing is
  built to it yet. For a `planned` one, say in the reply that its plan must be revised before
  it is built.
- A `built` feature that gains a requirement stays `built`. Name the new requirement in the
  reply as work for `ceh-build-plan:write-build-plan`, which sets the feature `planned` when it
  plans it.
- `replaced` is history. Never edit an entry but to correct it, and never plan from one.
- Build skills read this file and must not read business material, so it carries no pricing,
  unit economics, kill criteria, contacts, a home path, or any test, stage or date from a
  business plan, and it never quotes `.agents_workspace/product/business/`.
- A PRD kept outside `.agents_workspace/` is published with the repository. In it, name no file of that
  workspace, by path or by stem, in a `#` comment either, and give no figure or quote that stands only
  there, because the workspace is private and a pushed file cannot be taken back. Carry a decision over
  in words that stand alone. Only `plans` keeps its paths, because the build skills match a plan by
  them.
- Write the YAML only. `PRD.md` is rendered from it, and the caller commits both.

## Output

`PRD.yaml` follows `${CLAUDE_SKILL_DIR}/assets/prd.template.yaml`, per
`${CLAUDE_SKILL_DIR}/references/prd-schema.md`, and goes in `.agents_workspace/product/` unless
step 1 found it elsewhere. `PRD.md` is rendered beside it and never edited by hand.

Before editing an existing file, run
`uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py check <file>` and stop on exit 1 with
its errors, unless the only one is a stale `.md`. The plugin's hook checks the YAML on each write,
renders the `.md` beside it and returns each error to fix. When it says the check could not run, or
no `.md` appears, run the same command with `render`. On exit 2 or 3, or without uv, say in the reply that the file went unchecked and unrendered.

Close the reply with the file's path and status, the feature table (id, name, status, depends
on), the coverage list of step 5, each feature replaced in this run with its successor, the
result of each test, and the open questions.

## Stop conditions

- **No human to answer** (a headless run, or called by another agent): ask nothing. Write a new
  file with `status: draft`, change nothing in an adopted file and report the proposed edits
  instead. End with the questions you would have asked, in order, each with the assumption you
  used.

## Hands off to

- When a feature depends on another, to write how the features work together and what each item
  can become, suggest `ceh-product-direction:write-functional-architecture`. Suggest it too when
  `FUNCTIONAL_ARCHITECTURE.yaml` exists and this run changed a requirement, because the file
  then disagrees with the PRD.
- To settle the technical design the features share, before the first plan, suggest
  `ceh-build-plan:write-technical-design`.
- To plan the first `todo` feature, suggest `ceh-build-plan:write-build-plan`.
