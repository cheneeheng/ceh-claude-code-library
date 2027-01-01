---
name: write-functional-architecture
description: >-
  Load this skill when working out how a product's features connect, after the PRD:
  FUNCTIONAL_ARCHITECTURE.yaml. Trigger on "write the functional architecture", "how do the
  features connect", "what states can X have". Not for built components (use
  ceh-codebase-explanation:document-architecture).
disable-model-invocation: false
user-invocable: true
compatibility: >-
  Checking and rendering FUNCTIONAL_ARCHITECTURE.yaml needs uv 0.4.19+; without it the file is
  saved unchecked and its Markdown is not rendered.
license: Apache-2.0
---

# Write the functional architecture

Write `FUNCTIONAL_ARCHITECTURE.yaml`: how the product's features work together and what each
item the product keeps can become, with no component, library or code. A list of requirements
hides what lies between the features: a state nothing leads out of, an answer nothing reads, a
change the user never hears of. Done means the file passes the tests below and its check, and is
`adopted`, or `draft` with its open questions listed.

## Procedure

1. **Find what exists.** Look for `PRD.yaml` in `.agents_workspace/product/` and any path the
   repo's `CLAUDE.md` names. With none, invoke the Skill tool with
   skill="ceh-product-direction:write-product-requirements", which drafts it and asks the owner its
   questions, then go on here with the `PRD.yaml` it wrote, `draft` or `adopted`. Say in one line
   that you start with the PRD, because the sections are drafted from its features. Run
   `uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py check <file>` on it (format in
   `${CLAUDE_SKILL_DIR}/references/prd-schema.md`) and stop on exit 1 with its errors, because a
   document drafted from a broken PRD carries the error. On a stale `.md` alone, read the YAML
   instead. On exit 2 or 3, or without uv, say in the reply that the file went unchecked, and go
   on. An existing `FUNCTIONAL_ARCHITECTURE.yaml` is checked the same way and revised in place:
   change only what the request, a PRD change or a finding needs. A
   `FUNCTIONAL_ARCHITECTURE.md` that does not open with `generated_from`, with no YAML beside it,
   was written by hand. Read it, and rename it to `FUNCTIONAL_ARCHITECTURE.v0.md` before you write
   the YAML, because the first write of the YAML renders over it. Never
   rename over an existing file: take the next free number, such as `.v1.md`. Then draft the YAML from it.
2. **Read** the PRD, the README and `CLAUDE.md`. Read no business plan: its dated tests would
   become the features' behaviour.
3. **Draft the whole file now,** with `status: draft`, because a draft on disk survives an
   interrupted session and the owner corrects a concrete document faster than they answer
   questions about an empty one.
   - One section per feature in the PRD's `features` list, in the order the data flows, not by
     number. A feature that is the twin of another sets `mirrors`, its `summary` opens "The twin
     of F01:", its `does` holds what differs, and its `user_steps_in` is filled in like any
     other's.
   - One state table per item the product keeps: every state, how the item gets there, and what
     happens next.
   - When the product asks its user something, one item for the question: its `kinds`, with what a
     "no" does, the ways to answer with what the product takes each as, no answer included, and its
     states from asked to used.
   - The diagram, per The diagram below.
   - Mark every statement no source backs with `[assumed]`.
4. **Walk the draft for gaps,** with the questions under The gap check. Each gap becomes an open
   choice with a recommended answer, never a silent fix, because closing a gap is often a new
   requirement, and which requirements a product gets is the owner's to say. In the draft it is
   the recommended answer, marked `[assumed]`.
5. **Look at the diagram.** Render it from the Markdown the hook wrote (per Output), with `bunx -p @mermaid-js/mermaid-cli mmdc -i <file>.md -o <out>.md -e png` and
   look at the image, `<out>-1.png`. When the Mermaid CLI cannot run, say in the reply that the diagram was not
   rendered.
6. **Walk the features with the owner,** in the order the data flows. Stop only at a feature
   with an open choice or an `[assumed]`: explain it in plain words with one example, then ask
   its questions, each with a recommended answer. Name the features with nothing open in one
   line and do not stop at them. The questions come one feature at a time, not in one batch,
   because an answer can change a requirement, and with it what the features after it take in.
7. **When the answers on a feature change, add or drop a requirement,** invoke the Skill tool with
   skill="ceh-product-direction:write-product-requirements" before the next feature, with every
   change of this feature and the owner's answers, then bring this file in line with the PRD it wrote. The two files
   never disagree when the walk goes on.
8. **Run the tests below,** and rewrite what fails.
9. **Ask once more, for everything left:** every `[assumed]` still in the state tables, and
   whether the owner confirms the file. On their yes, set `status: adopted`. Otherwise it stays
   `draft`, because an assumption must not bind later sessions.
10. **Check the Markdown** beside the file, per Output.
11. **Offer a review** of the PRD and this file together by a reader who has not seen the
    session, with `ceh-every-session:review-anything`, and say that it costs a model run. Most
    of what such a review finds is a sentence here that an earlier PRD change left behind.

## Rules

### The gap check

Ask these of every state, every question and every feature:

- Does each state have a way in and a way out, or is it a wanted end?
- Does something read each answer the user can give: an option, their own words, and no answer?
- Does the user learn of each change the product makes by itself?
- Does each retry end, and does the user hear of it when it does?
- What happens when the user changes or deletes an item by hand, or leaves it damaged?
- What happens when an item cannot be saved?
- What happens when an outside service refuses?
- Does a mirrored feature still work when the one it mirrors changes?

### The diagram

- One Mermaid `flowchart`, never split. A feature map is read as one path from the user through
  the features and back, and a split cuts that path. A diagram of built components is another
  matter, and `ceh-codebase-explanation:document-architecture` splits one past a dozen edges.
- The user's actions are `([ ])` boxes whose labels start with "You". The product's steps are
  `[ ]` boxes, inside a subgraph named by its feature's id. What is kept is `[( )]`, and one
  subgraph around it is the place it is kept in.
- A feature that is a step of another is drawn inside it, as a subgraph. A feature and its twin
  share one box, `subgraph F01[F01 and F02 Count words or lines]`.
- Copy the lines that colour the boxes, and put your own box names in the last four. A feature's
  subgraph and its steps both take the class `feature`:

  ```
  classDef you fill:#dbe7fb,stroke:#2e5aa8,color:#1b2a41
  classDef feature fill:#ffffff,stroke:#2d3142,color:#2d3142
  classDef kept fill:#ffffff,stroke:#5a6580,color:#2d3142
  class run,answer you
  class F01,count,ask feature
  class counts kept
  style folder fill:#e6e7ea,stroke:#5a6580,color:#2d3142
  ```

- `how_to_read` explains the colours, a feature drawn inside another, a box two features share, the
  place things are kept in, and the numbered path. Leave out what the diagram does not have.
- Number the steps of the one path that goes to the user and back.
- Labels are plain words that say what passes, such as "saves a clean copy".
- Name every feature by its id in the diagram, or list it in `not_drawn` with the reason.
- Look at the rendered image after each change. An arrow that runs behind a box reads as
  connected to it, and a longer arrow (`--->`) moves it. An arrow that crosses the title of a
  feature's box is fine.
- Where no arrow joins two subgraphs, chain them with an invisible link (`A ~~~ B`), or Mermaid
  lays them out in an arbitrary order.
- Validate every diagram with the Mermaid CLI,
  `bunx -p @mermaid-js/mermaid-cli mmdc -i <file>.md -o <out>.md -e png`, then look at the rendered
  result, because overflowing labels and a diagram scaled down to unreadable text both pass the
  CLI.

### The tests

| Test     | Ask                                                                                                      | Fails when                                                                                                                                             |
| -------- | -------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Covers   | Does every feature in the PRD's `features` have exactly one section, and no section an id the PRD lacks? | One is missing, doubled or unknown                                                                                                                     |
| Agrees   | Does each section say what the feature's requirements say?                                               | A sentence contradicts a requirement                                                                                                                   |
| No build | Does the file name a component, a library, code, an internal field, or a file the user never sees?       | It does. A command, flag, file or saved value the user types, opens or reads may be named, in code style, and so may the two files `summary` points to |
| Ways out | Does each state have a way in and a way out, or is it a wanted end?                                      | A state is a dead end nobody chose                                                                                                                     |
| Read     | Does a feature read every answer in `kinds` and `answers`, no answer included?                           | An answer is read by nothing                                                                                                                           |

### What always holds

- The PRD says what each feature must do and how it is checked, and
  `ceh-product-direction:write-product-requirements` owns it: this skill changes no requirement
  itself.
- The text says "the user", never "you". Only the boxes of the diagram say "You".
- A table cell does not end with a full stop. A bullet does.
- What a feature prints or shows goes in `does`. `passes_on` is only for what another feature
  or a later run takes in.
- States and paths are in the user's words. The exact fields, values and routes are
  `ceh-build-plan:write-technical-design`'s.
- Name a feature by its id and an item as `§[its name]`, which the renderer turns into its number,
  never by a number you type, because the numbers move. A feature the PRD retired is named by its
  name, since it has no section.
- Write `nowhere.` when the user does nothing, and `Nothing.` in another key with nothing to say,
  which leaves its bullet out, so a reader of the YAML can tell it from a gap.
- Write the YAML only. `FUNCTIONAL_ARCHITECTURE.md` is rendered from it.
- The file carries no pricing, unit economics, contacts, a home path, or any test, stage or date
  from a business plan.
- When step 1 found the PRD outside `.agents_workspace/`, this file sits beside it and is published with
  the repository. In it, name no file of that workspace, by path or by stem, and give no figure or
  quote that stands only there, because the workspace is private and a pushed file cannot be taken
  back. Carry a decision over in words that stand alone. The bare names `PRD.yaml` and
  `ARCHITECTURE.yaml` may stand.

## Output

`FUNCTIONAL_ARCHITECTURE.yaml` follows
`${CLAUDE_SKILL_DIR}/assets/functional-architecture.template.yaml`, per
`${CLAUDE_SKILL_DIR}/references/functional-architecture-schema.md`, and goes beside
`PRD.yaml`, in `.agents_workspace/product/` unless step 1 found the PRD elsewhere. `FUNCTIONAL_ARCHITECTURE.md` is rendered beside
it and never edited by hand.

The plugin's hook checks the YAML on each write, renders the `.md` beside it and returns each error
to fix. When it says the check could not run, or no `.md` appears, run
`uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py render <file>`. On exit 2 or 3, or without uv, say in the reply that the file went unchecked and
unrendered.

Close the reply with the file's path and status, the features in flow order, each gap found, each
change made to the PRD, the result of each test, and the open questions.

## Stop conditions

- **No human to answer** (a headless run, or called by another agent): ask nothing. Write the
  whole file with `status: draft`, change nothing in a `PRD.yaml` that step 1 found, and report
  each change it would need instead. With none, step 1 still has a `draft` one written. End with the questions you would have asked, in flow order, each with the
  assumption you used.

## Hands off to

- To settle the technical design the features share, before the first plan, suggest
  `ceh-build-plan:write-technical-design`.
