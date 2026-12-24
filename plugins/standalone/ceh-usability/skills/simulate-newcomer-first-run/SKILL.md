---
name: simulate-newcomer-first-run
description: >-
  Load this skill to find out whether a stranger can get from "just arrived" to a first success
  alone (install, setup, onboarding), using cold persona subagents. Trigger on "can a new user
  figure this out", "test the onboarding", "try this with fresh eyes".
disable-model-invocation: false
user-invocable: true
effort: high
compatibility: >-
  Requires whatever the target project's own first-run steps need - `uv`, `npm`, `docker`, a
  database - none of which this skill assumes is installed; a missing prerequisite is itself a
  review finding. Running personas in parallel additionally needs the git CLI for `git worktree
  add`, or a container runtime, to isolate each walker. Checking and rendering the report's YAML
  needs uv 0.4.19+; without it the report is saved unchecked and unrendered.
license: Apache-2.0
---

# Simulate a newcomer's first run

The question is not "is this documented". It is **"can someone who knows nothing reach a first
success using only what we actually gave them"**, and the only honest way to answer it is to hand
the artifacts to a reader with no context and watch where they stop.

You cannot run this review on yourself. You already know the answers, and every gap you would hit
gets silently bridged by what you know. The whole procedure below exists to buy back that ignorance
by putting the walk in cold subagents and constraining what they are allowed to know.

The run is finished when the report under Output is saved with its gate and verdict and the user,
when one is present, has been asked which finding to fix. A failed gate makes the verdict `Not yet`,
it does not keep the run open.

## Procedure

### 1. Write the success goal, the milestones, and the budget

**The goal.** One sentence, observable, in the user's words. Not "the app is installed": **"they
can see their own data on a page they navigated to themselves"**.

If you cannot state the goal, stop: the review has no pass condition and every finding will be
arguable.

**The milestones.** Break the goal into two to four ordered, observable checkpoints: the first is
usually the cheapest thing that proves the product is real ("the command runs and prints its
version"), the last is the goal itself. A walk that dies at milestone 2 of 3 tells you where the
cliff is; a bare `reached goal: no` does not.

**The budget.** Give each milestone a maximum number of walker **actions** before dispatching.
Declared up front it is a prediction; declared afterwards it is a rationalization, so write it
first. If you have no basis for a number, **count the steps the documentation itself prescribes and
use that as the budget**: a walker needing materially more actions than the doc's own step count
means the doc omits steps that reality requires, and that gap is the finding.

|                  | Example                                                                  |
| ---------------- | ------------------------------------------------------------------------ |
| Goal             | They see their own booking listed on a page they navigated to themselves |
| M1 (≤ 4 actions) | The install command completes and `myapp --version` prints               |
| M2 (≤ 6 actions) | They are signed in and looking at an empty bookings list                 |
| M3 (≤ 5 actions) | Their first booking appears in that list                                 |

### 2. Declare the audience baseline

**Name what the intended audience already knows before this product.** One line, and it is
load-bearing: without it "assume no prior knowledge" collapses into a walker that stalls on "clone",
"terminal", or "browser tab" and reports a Blocker on every target that has ever existed.

> Baseline: a developer who has used a terminal and git, but has never seen this tool or its domain.

> Baseline: someone who can use a browser and has an email account. No developer knowledge.

Everything **inside** the baseline is free: the walker may use it without counting it as an external
lookup. Everything **outside** it must be on the surface or it is a stall. The baseline is the
audience _the product claims_, not the audience it wishes it had: if the README says "for data
scientists", you may not quietly widen it to "anyone" to manufacture findings, and you may not
quietly narrow it to "our team" to excuse them.

Record the baseline verbatim in the report. Two reviews of the same target under different baselines
are not comparable, and a reader cannot judge a finding without it.

### 3. Freeze the artifact set

List **exactly** what a newcomer has, and nothing else. Everything after this step is only as honest as this list.

| Surface        | Typical frozen set                                                                                 |
| -------------- | -------------------------------------------------------------------------------------------------- |
| Repo / library | `README.md`, the landing section of the docs site, `--help`, the install command, the package page |
| Web app        | The public landing page, the sign-up flow, in-product empty states, whatever the email says        |
| CLI            | `--help`, `<cmd> help`, the man page, the README quickstart                                        |
| Internal tool  | The wiki page the newcomer was sent, plus the tool itself                                          |

Record the list verbatim in the report. **Source code is not in the frozen set** unless the target's
audience is people reading the source. Neither is anything you explained in this conversation, an
issue thread, or a commit message.

**For a library, CLI, or API, the last milestone is the first real call**: the smallest program or
command a developer would write from the docs, returning the documented result. Tell the walker to
copy every code block on its path verbatim, with no edits, and to report each one whose output,
error, or required setup differs from what the doc shows. A sample that only works after the walker
fixes it is a stall, because a newcomer who pastes it gets the error instead.

### 4. Dispatch cold walkers

Spawn one `ceh-usability:newcomer-simulator` agent **per persona** (below). Each gets these six
things, plus step 3's code-block instruction for a library, CLI, or API:

1. The success goal from step 1, **and its milestones with their action budgets**.
2. The audience baseline from step 2, verbatim.
3. The entry point (a path, a command, or a page's text).
4. Its persona constraint, verbatim.
5. The frozen artifact set, as an explicit allowlist of paths, commands, and page texts. The walker
   cannot open a URL, so save a page's text to a file and list that file.
6. Whether it may run state-changing setup commands, see the isolation rule below.

And one hard rule, which the agent restates back: **stop at the first point you cannot proceed
without information that is not in the frozen set, and report exactly where.** Do not infer the
missing step from how tools like this usually work. Do not fix anything.

**Isolation rule: this decides whether the walk is parallel.** Read-only walks run all five walkers
at once; they cannot interfere. But a walk whose first step is `uv sync`, `npm install`, or `docker
compose up` **mutates the checkout every other walker is reading**, and five of those at once
produce five corrupted transcripts and a dirty working tree.

| Walk touches                                                                   | Run                                                                                                                                                       |
| ------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Reading files, pages, `--help` only                                            | All personas in parallel                                                                                                                                  |
| Any command that writes to the working tree, a lockfile, a database, or a port | One persona at a time, **or** give each walker its own copy of the target (`git worktree add`, a scratch clone, a container), and say which in the report |

Deciding this is your job, not the walker's: it only knows what you told it it may run.

Browser caveat: **the walker has no browser tools**: its `tools` list is Read, Glob, Grep and Bash.
For a live web UI, run the walk yourself in the main session, holding one persona at a time and
narrating the stall points into the same format, or hand the walker screenshots and page text
instead of a URL.

#### The personas

Read `${CLAUDE_SKILL_DIR}/references/personas-and-severity.md` before dispatching. It holds the
five personas, each a constraint catching a distinct failure class, and the severity scale step 5
ranks with. Run all five unless a surface makes one meaningless (`Small Screen` on a library API);
skipping one is recorded as a skip, not omitted.

### 5. Score by observed outcome, not by appearance

Severity comes from what actually happened to a walker, never from how bad something looks to
you, so the report records observed outcomes instead of the reviewer's preferences. Assign each stall one of the four
severities (Blocker, Detour, Friction, Polish) by the conditions in
`${CLAUDE_SKILL_DIR}/references/personas-and-severity.md`.

Anything you noticed but no walker stalled on is **not a finding**. It goes in a separate
`Hypotheses` list, unranked, and never counts against the gate. Three measurements make the ranking
reproducible:

- **Actions per milestone**: discrete steps taken, counted against the budget declared in step 1.
- **External lookups**: times a walker needed something outside the frozen set _and_ outside the
  audience baseline. Any count above zero is a Detour by definition, and the missing information
  names its own fix.
- **Machine wait**: real seconds spent waiting on the product (install, build, first response).

Each walker ends with one fenced `yaml` block. Read it by key and copy, never reword: `persona`,
`furthest` and `lookups` go to the walker's `results` row, `stop_reason` takes `stopped_because`,
`actions` and `budget` come from the last `milestones` row (the milestone it stopped on), and
`wait_s` is the sum over `milestones`. Each `stalls` entry's `where`, `expected`, `got` and
`missing` become a finding's `where`, `expected`, `got` and `missing_knowledge`.

A run that ends because the walker exhausted its turns (`stopped_because: ran out of turns`) is
**not a result**. It is an instrument failure, and it is never a Blocker: only a stall the walker
actually reported is a finding. Resume the stopped walker first, so it carries on from where it
stopped. When it cannot be resumed, re-dispatch over a **narrower goal** (one milestone per walker,
chained), since the agent's turn ceiling is fixed in its frontmatter and a caller cannot raise it
for one dispatch. A return with no block, a block that does not parse, a `reached_goal` or
`stopped_because` outside its fixed values or disagreeing with the other, or a stall without
exactly its five keys is an instrument failure too: resume the walker once with SendMessage asking
for the block alone, then re-dispatch as for turn exhaustion. Merge nothing from it until it
parses.

A stall recorded as `not permitted to execute` or `unsafe to execute` is a limit set on the walk,
not a defect of the product. List it under `not_covered`, never as a finding. When it ended the
walk, the milestones after it are unwalked, not missed: mark each gate criterion it left unmeasured
N/A with that reason.

#### The budget: how long "too long" is

Without an upper bound, a README that takes forty steps passes as long as nobody stalls outright.
But **length is itself a usability failure**, and the most common one after an outright blocker.
The budget from step 1 is what makes it measurable.

**Walker wall-clock is meaningless: do not record it.** How long the agent took is a fact about
model throughput, not about your product. Two numbers are meaningful and both go in the report:

1. **Actions against budget**, per milestone. This is the evidence. It is reproducible, it is a
   property of the design, and it does not move when the model changes.
2. **Machine wait**, measured for real. The seconds a human genuinely spends staring at `Installing
dependencies…` are the product's property, not the walker's. Record them with `time` and put
   them in the report unchanged.

Then translate actions into human minutes with a **fixed, stated cost model**, so the number is
reproducible and arguable rather than invented:

| Action class                                                                 | Newcomer cost                    |
| ---------------------------------------------------------------------------- | -------------------------------- |
| Read a short paragraph, a label, or one line of output                       | 15s                              |
| Read and choose between two plausible options                                | 30s                              |
| Type or paste a command; fill one field                                      | 20s                              |
| Navigate and re-orient on a new screen                                       | 30s                              |
| Find something not where it was expected (a stall the walker recovered from) | 60s                              |
| Create an account or verify an email                                         | 90s                              |
| Machine wait                                                                 | the measured seconds, unmodelled |

**Report it as `estimated ~N min (model, not measured)` with the action count beside it.** The
action count is the evidence; the minutes are a translation for whoever has to care about the
number. Never write it as an observation, and never write "users take N minutes".

Overrun feeds the existing severities: it does not add a new axis:

| Overrun                                                                       | Severity                                                    |
| ----------------------------------------------------------------------------- | ----------------------------------------------------------- |
| Within budget                                                                 | not a finding                                               |
| Over budget, milestone still reached                                          | **Detour**: name the steps that were not in the doc's count |
| Over 2× budget, or a milestone missed on a walk that did not run out of turns | **Blocker**                                                 |

If you set a budget you cannot defend, say so and mark criterion 5 N/A rather than tuning the
budget after the walk to make it pass. A budget revised upward to fit the result measures nothing.

### 6. Report

Write the report described under Output, with the raw walker transcripts beside it.

### 7. Loop

Ask which finding to fix, as Fixing findings says. On shipped work, hand it on as that section
says and stop here. Otherwise, on a yes, fix the **top Blocker only**, commit it, then re-run **only the personas that stalled on it**, once, from the commit that holds the fix,
so a walker's copy made with `git worktree add` or a clone holds the fix. A full re-run after every
edit is waste, and re-running a persona that already passed tells you nothing. Add the round to the
report and ask again.

The gate decides the `Done` verdict, and is not a reason to loop unasked: a user may stop at any round
or accept a lower score, and the verdict records it. Report the gate honestly at every round: a
3/5 that is stated is worth more than a 5/5 that was argued into place.

**Report other defects, do not fix them.** A security hole or a logic bug found on the way is
reported as a finding, even on a line you are already rewriting, because the user expects the
diff to hold only this skill's edits.

## Rules

### Honest limits: state these in the report

An LLM playing a novice is a proxy, not a user test. It **reliably** catches undefined jargon,
missing prerequisites, steps that reference things that do not exist yet, dead ends, silent
failures, and unlabeled destructive actions. It **cannot** measure motor precision, reading fluency,
patience, or emotional response. Never write "validated with users". Write "walked cold by N
persona-constrained agents".

### The gate

| #   | Criterion                                                                                                                        |
| --- | -------------------------------------------------------------------------------------------------------------------------------- |
| 1   | Every persona that was run reached the goal, on a completed walk, not one that ran out of turns                                  |
| 2   | Zero open Blockers                                                                                                               |
| 3   | No step required knowledge outside the frozen set _or_ the declared audience baseline: every walker's external-lookup count is 0 |
| 4   | Every destructive or irreversible step states its consequence _before_ the action and names an undo                              |
| 5   | Every persona reached every milestone within its declared action budget, or each overrun is a recorded finding                   |

A criterion that cannot be measured on this target is marked **N/A with a reason** and the gate is
reported out of the remaining count (`4/4, 1 N/A`). Never quietly score an unmeasured criterion as
passing.

## Output

Write `.agents_workspace/product/review/ux/<YYYYMMDD-HHMMSS>-<target>-first-run/UX_REVIEW.yaml`.
Start a new one with
`uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py new ${CLAUDE_SKILL_DIR}/assets/first-run-review.template.yaml .agents_workspace/product/review/ux/STAMP-<target>-first-run/UX_REVIEW.yaml`,
which prints the path with the time in place of STAMP, then the template to fill. Without uv, take
the time from `date +%Y%m%d-%H%M%S` and read the template. A later run on the
same target first looks for the newest folder in `.agents_workspace/product/review/ux/` matching
`^\d{8}-\d{6}-<target>-first-run$` and adds a round to its report. Create missing parents. Keep raw
walker transcripts in that folder: a finding without its transcript is an opinion. An older
report in `.agents_workspace/product/audit/ux/<target>/run-<NNN>/` or `ux-audits/` is read, never
edited. The report fills `${CLAUDE_SKILL_DIR}/assets/first-run-review.template.yaml`, per the `first-run-review/v1`
section of `${CLAUDE_SKILL_DIR}/references/first-run-review-schema.md`, with each round's `commit` from
`git rev-parse --short HEAD` in the target as walked, and the `verdict` the schema defines.

The plugin's hook checks the YAML on each write, renders `UX_REVIEW.md` beside it in the layout of
`${CLAUDE_SKILL_DIR}/assets/first-run-review.template.md` and returns each error to fix. When it says
the check could not run, or no `.md` appears, run
`uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py render <dir>/UX_REVIEW.yaml`. Before editing
a saved report, run the same command with `check` and stop on exit 1 with its errors. Never edit the generated `.md`. On exit 2 or 3, or without uv, say in the reply
that the report went unchecked and unrendered.

## Fixing findings

First tell whether the reviewed work has shipped. It has when it is merged into the default branch,
published or released, or when the user says it is done, unless any part of it is uncommitted or on
an unmerged branch. Check with `git status` and `git log <default-branch> -- <path>`. When the state
cannot be told, as outside a git repository, treat it as not shipped.

On shipped work, fix nothing directly, even when the request itself asks for the change. Ask which
findings to act on, unless the request names them, then hand each chosen one on before any edit: a
bug to `ceh-coding-conduct:find-root-cause`, which writes a fix record, any other change to
`ceh-build-plan:write-build-plan`, each naming this review's file as its source. When that plugin is
not installed, say so and leave the finding open. A finding outside this repository is left for the
user. With no user present, hand nothing on. The rest of this section is for work that has not
shipped.

End by asking the user which findings to fix, once, after the report. Fix only the chosen ones,
directly, with no fix record or plan, because the work has not landed. A request that itself asks
for the change, such as "improve the error messages", counts as the yes for the findings it names.
Commit each fix on the current branch when it is a feature branch that fits the fix, otherwise on a
new fix branch, never on the default branch. Push nothing and open no pull request unless the user
asks, because landing is the user's call. Outside a git repository, make the edits and commit
nothing. For a subject inside `.agents_workspace/`, make no branch and leave the commit to the
workspace's own sync. With no user present, fix nothing and report the findings.

This skill fixes one Blocker per yes, then re-runs the personas that stalled on it, as step 7 says.

## Stop conditions

- **The frozen set cannot be established**: nobody can say what a newcomer actually receives → ask;
  guessing invalidates every finding downstream. With no user present, stop, report why, and fix
  nothing.
- **The target needs credentials, payment, or a live account** to reach the goal → report the walk
  up to that boundary and say plainly that the rest is unwalked. Never invent test credentials.
- **A walker's fix requires a product decision** (removing a feature, changing what the thing is
  for) → report it; do not decide it.

## Hands off to

- They got in: is the interface itself usable? `ceh-usability:review-interface`.
- The stall was an error message: `ceh-usability:review-error-messages`.
- The stall was wording: `ceh-usability:write-plain-language`.
- The stall was a missing or incorrect doc: `ceh-documentation:write-guides-and-runbooks`, or
  `ceh-git-workflow:update-readme` for the README.
- The project has no docs set at all: `ceh-documentation:write-project-docs`.
- The stall was keyboard, contrast, or screen-reader: `ceh-web-frontend:make-ui-accessible`.
- The README's first screen does not say what this is: `ceh-blog-and-seo:write-project-listing-text`.
