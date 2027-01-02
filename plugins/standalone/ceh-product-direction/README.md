# ceh-product-direction

Decide what to build and whether it is worth it. The plugin has five entry points:

- `write-vision-and-strategy` writes down a repo's direction so later decisions can be settled
  from it: `VISION.yaml`, why the repo exists and which principles decide, and `STRATEGY.yaml`, how
  it gets there and how work is chosen. The repo can hold code or only documents.
- `write-product-requirements` breaks the product into features: `PRD.yaml`, each feature with
  its user, its requirements, its acceptance criteria and its status, so the next build plan is
  picked from a list.
- `write-functional-architecture` writes how those features work together:
  `FUNCTIONAL_ARCHITECTURE.yaml`, with one diagram of the whole system, what each feature takes
  in and passes on, and the states of everything the product keeps, with no component or code.
- `develop-business-plan` turns a product idea, or an existing app plan, into a validated business
  plan with a clear product-market fit (PMF). It drafts from what already exists, then questions
  the plan's weakest assumption until an 8-point readiness gate passes.
- `check-lifecycle` reports whether the product's documents are in order: which are missing, which
  fail their format check, and where two of them disagree. It changes nothing.

## Install

See [Getting started](../../../docs/GETTING_STARTED.md). Checking and rendering the YAML files
needs [uv](https://docs.astral.sh/uv/). Without it each file is saved unchecked, its Markdown is
not rendered, and the agent is told once per session that the file went unchecked. The unit
economics are then written without calculated figures, and `check-lifecycle` checks nothing and says
so. The business plan's HTML page needs Node.js 18+ and network access. Without them the Markdown is still written
and the HTML is skipped.

## Skills

| Skill                           | Say or type                                                                                                                | What it does                                                                                                                                           |
| ------------------------------- | -------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `write-vision-and-strategy`     | "write the vision doc", "create a strategy doc", `/ceh-product-direction:write-vision-and-strategy`                        | Drafts `VISION.yaml` and `STRATEGY.yaml` from what the repo shows, then confirms them with its owner                                                   |
| `write-product-requirements`    | "write the PRD", "break the product into features", `/ceh-product-direction:write-product-requirements`                    | Drafts `PRD.yaml`, the product's features with requirements and acceptance criteria, then confirms it                                                  |
| `write-functional-architecture` | "write the functional architecture", "how do the features connect", `/ceh-product-direction:write-functional-architecture` | Drafts `FUNCTIONAL_ARCHITECTURE.yaml` from the PRD, walks it for gaps, then asks only where a choice is open                                           |
| `develop-business-plan`         | "write a business plan", "validate my product idea", "run a premortem", `/ceh-product-direction:develop-business-plan`     | The entry point for a business plan: finds the plan, works out the moment, and calls the right specialist                                              |
| `check-lifecycle`               | Only by typing `/ceh-product-direction:check-lifecycle [product folder] [skip <document>, ...]`                            | Reports which product documents are missing, fail their format check or disagree, and changes nothing. See [The lifecycle check](#the-lifecycle-check) |
| `find-product-market-fit`       | Called by `develop-business-plan`                                                                                          | Drafts the plan, then asks and revises until the PMF readiness gate passes                                                                             |
| `review-business-plan`          | Called by `develop-business-plan`                                                                                          | Report-only board review: scores seven lenses and names the one finding that most changes the plan                                                     |
| `sharpen-strategy`              | Called by `develop-business-plan`                                                                                          | Where to play, how to win, what to refuse, checked against nine tests                                                                                  |
| `stress-test-unit-economics`    | Called by `develop-business-plan`                                                                                          | A script calculates the per-unit model, 18 months of cash and the one input that kills the business                                                    |
| `plan-go-to-market`             | Called by `develop-business-plan`                                                                                          | The first ten customers, one channel, its arithmetic, and a pass-or-fail channel test                                                                  |
| `run-premortem`                 | Called by `develop-business-plan`                                                                                          | Writes how the business failed, with a warning signal, kill criterion and loss cap per top risk                                                        |
| `set-operating-plan`            | Called by `develop-business-plan`                                                                                          | A 90-day plan: at most three objectives, owned key results, weekly inputs, a stop-doing list                                                           |
| `write-investor-materials`      | Called by `develop-business-plan`                                                                                          | A deck outline and outreach notes from a validated plan, every claim citing its plan section                                                           |

You invoke the first five, and Claude never starts `check-lifecycle` by itself. The other eight have no slash command: `develop-business-plan` calls
the right one and then names the one to run next. When a specialist drops the gate below 8/8, it
sets the plan back to `status: draft` in the same edit.

## Agents

This plugin has no agents.

## Hooks

Two hooks run by themselves while the plugin is enabled. [Settings](#settings) turns them off.

| Hook                 | What it does for you                                                                                                                                                                                                                                                                                                                                                                                                                   |
| -------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Artifact check       | Checks each write to `BUSINESS_PLAN.yaml`, `VISION.yaml`, `STRATEGY.yaml`, `PRD.yaml`, `FUNCTIONAL_ARCHITECTURE.yaml`, `ARCHITECTURE.yaml`, `EVIDENCE.yaml`, a build plan, a competitor report, the business plan review, `INVESTOR_DECK.yaml` and `INVESTOR_OUTREACH.yaml`, and renders its Markdown. Errors go back to the agent to fix, and the Markdown stays as it was. An adopted file that still holds `[assumed]` is an error. |
| Generated-file guard | Stops a hand edit to a Markdown file that is generated from a YAML file, and names the YAML to edit instead, so the edit is not lost at the next render.                                                                                                                                                                                                                                                                               |

## Settings

Set a variable under `env` in a Claude Code settings file. The
[environment variables page](../../../docs/ENVIRONMENT_VARIABLES.md) shows which file and how to
undo it.

| Variable             | Default              | Effect                                                                           |
| -------------------- | -------------------- | -------------------------------------------------------------------------------- |
| `CEH_ARTIFACT_CHECK` | unset (check on)     | `off` turns the artifact check and the generated-file guard off                  |
| `CEH_DISABLED_HOOKS` | unset (all hooks on) | Comma-separated hook names to skip: `artifact-render-hook`, `generated-md-guard` |

## How it works

### Vision, strategy and requirements

Both skills draft from the repo and save the file with `status: draft` and `[assumed]` marks
before they ask anything. They then ask the owner only what the repo cannot show. Only an
`adopted` doc gets a pointer from `CLAUDE.md`, so an assumption never binds a later session.

`PRD.yaml` lists the features in build order, including what is already built. Each has an id
that is never reused, a status (`todo`, `planned` or `built`) and the build plans that deliver it.
Its requirements (`R1`) and acceptance items (`A1 (R1, test)`) are numbered, each in a fixed sentence
form that a comment at the top of the file explains. The check refuses a requirement no acceptance
item names, and the skill's reply lists which case checks each part of each requirement. A file from
before the numbers (`prd/v1`) is no longer checked: ask for `write-product-requirements` to convert
it.
When a built feature's behaviour changes, the new behaviour gets a new id and the old one moves to
the file's `replaced` list.

### The next version

`write-product-requirements`, `write-vision-and-strategy` and `find-product-market-fit` also read
what the last version taught you, when these files exist:

- `EVIDENCE.yaml`, from `ceh-testing`: the open issues of its newest run. An issue no requirement
  covers, such as a step where newcomers get stuck, is put to you as a possible feature. An issue
  that breaks a requirement you already have is a bug, and the reply names it as one.
- The competitor reports, from `ceh-competitor-analysis`: the ideas worth taking, and those worth
  refusing with the reason. In a business plan they fill the competition section.

You decide which of them the product gets. A file that fails its check is left out, and the reply
says so.

### The functional architecture

`write-functional-architecture` works from `PRD.yaml`. Without one it first runs
`write-product-requirements`, which drafts it and asks you its questions. It drafts the whole
`FUNCTIONAL_ARCHITECTURE.yaml` first, in the order the data flows through the features:

- One diagram of the whole system, with your actions in one colour and the product's steps in
  another.
- One section per feature: what it takes in, what it does, what it passes on, and where you step
  in. A feature that works like another shows only what differs.
- One table per item the product keeps, with every state, how the item gets there, and what
  happens next.
- For the questions the product asks you, one table of the kinds with what a "no" does, and one of
  the ways to answer, no answer included.

It then looks for gaps, such as a state nothing leads out of or an answer nothing reads, and asks
you only about the features where a choice is open, one feature at a time. When your answer
changes a requirement, `write-product-requirements` changes `PRD.yaml` in the same step, so the
two files agree. The file holds no component, library or code: that is the technical design,
which `ceh-build-plan` writes.

### The business plan

With no plan on disk, `develop-business-plan` first asks whether the project is a business now or
a tool you build for your own use. For your own use it offers to wait, or to write a
`status: dormant` plan that gets no test, kill or milestone dates until you say it is a business.

Otherwise `find-product-market-fit` drafts `BUSINESS_PLAN.yaml` from your build plans or any spec
you give it. With nothing to read, it asks one grounding question first. It then asks one question
at a time about the weakest gate criterion and revises the plan, until all eight hold and you
confirm. Every key claim is tagged `[evidence]`, `[assumption]` or `[hypothesis-to-test]`.

The gate passes when each of these is evidenced or has a named cheap test:

1. Problem is real and acute
2. Beachhead is narrow and reachable
3. Differentiation is defensible
4. Willingness to pay is established
5. Market math is bottom-up and non-trivial
6. Unit economics can work
7. A credible first channel exists
8. The riskiest assumption has a test

The plan has 13 sections and a `pmf_gate` score out of 8. `BUSINESS_PLAN.md` is rendered from it,
and `BUSINESS_PLAN.html`, one self-contained page, is rebuilt after every specialist. An older
`BUSINESS_PLAN.md` moves to the YAML on the next run, with a `BUSINESS_PLAN.v2.md` backup.
`write-investor-materials` writes `INVESTOR_DECK.yaml` and `INVESTOR_OUTREACH.yaml` and leaves the
plan unchanged.

### The reader rule

The business plan may read the vision, the strategy and the build plans. No vision, strategy,
requirements, build plan or decision rule reads the business plan, so its guesses, tests and dates
stay in it. Product changes found while validating go into a new `ceh-build-plan` plan.
`check-lifecycle` opens it only to check its format and to compare its date and gate score with the
investor files, and the report repeats none of its content.

### The lifecycle check

Type `/ceh-product-direction:check-lifecycle` from the repository root, at any time. The reply is one
report in three parts:

1. Is each document there? One line per document, and for a missing one the command that leads to it.
2. Does each pass its format check? The errors of each file, every build plan included.
3. Do they agree? Each place where two documents contradict each other, such as a feature marked
   built whose build plan is not, and each built plan or test result with no proof behind it.

What the check could not compare is listed at the end with the reason. Nothing is saved, edited or
started. It always expects the full lifecycle, however small the project is, while
`ceh-every-session:whats-next` suggests the next step from where the work is now.

To leave documents out of one run, type `skip` and their names, as in
`/ceh-product-direction:check-lifecycle skip investor deck, outreach notes`. The names are
`competitor reports`, `business plan`, `investor deck`, `outreach notes`, `vision`, `strategy`,
`prd`, `functional architecture`, `build plans`, `architecture` and `evidence`. The report names
what was skipped and any name it does not know, and the next run expects all eleven again.

It looks in `.agents_workspace/product/`, or in the product folder you type before `skip` or your
`CLAUDE.md` names. The competitor reports are read from `.agents_workspace/competitor-analysis/`, and
a vision or strategy is also found in `docs/` and the repository root.

The 22 files in the skill's `references/` folder and its `scripts/artifact.py` are word-for-word
copies of files other skills carry, because every skill folder must work when it is copied out alone.
The script checks each document with the 11 models, and this repository's rules keep each model's
schema beside it. Do not edit a copy by hand: the repository's `validate.py` fails when one differs
from its original.

## Not this plugin

- The **technical** build plan, how the app is built: `ceh-build-plan`. It reads the vision and
  the strategy when they exist. This plugin owns the **business** plan (why it sells, who pays),
  reads the build plans as input, and defers product detail to them.
- One feature's plan, not the whole feature list: `ceh-build-plan:write-build-plan`.
- Docs for users of the product: `ceh-documentation`.

## Where its files live

This plugin saves and reads product files in `.agents_workspace/product/`: `VISION.yaml`,
`STRATEGY.yaml`, `PRD.yaml` and `FUNCTIONAL_ARCHITECTURE.yaml` at its top, or wherever the repo already keeps the vision and
strategy, each with its `.md` rendered beside it. The business plan, its HTML page and the
investor materials go in `.agents_workspace/product/business/`, local and not committed. A
business plan review goes in `.agents_workspace/product/review/business-plan/`. A project with a
root `product/` folder moves each file to the same sub-path under `.agents_workspace/product/`, or
names its own location in `CLAUDE.md`.
