# PRD schema

The product requirements: the features a product has or will have, each with its requirements
and acceptance criteria, what the product refuses, and what a later version replaced. It goes in
`.agents_workspace/product/PRD.yaml` in the target repo, with its Markdown rendered beside it,
unless the repo's `CLAUDE.md` names another location, because later sessions and the Build stage
read it, and users of the product do not. A reference to it names the `.yaml`. There is one per
repo, revised in place. `ceh-product-direction:write-product-requirements` writes it.
`ceh-build-plan:write-build-plan` and `ceh-build-plan:implement-from-plan` write only a feature's
`status` and `plans`, and `updated`. `ceh-build-plan:write-technical-design` and
`ceh-every-session:whats-next` read it. This file is copied
word for word into every skill that reads a PRD.

## prd/v2: YAML with generated Markdown

A `prd/v2` file is `PRD.yaml` beside the `PRD.md` it renders, a copy of
`prd.template.yaml`. The Markdown is generated and saved beside
it: nobody edits it, and it opens with `generated_from: PRD.yaml` and a do-not-edit
`generated_note`. The renderer writes the section numbers, the Contents list, the feature table
and every anchor, so the YAML holds none of them.
The template named here is in the `assets/` folder of the skill that owns this format, and of any
other skill that starts a file from it. A skill without one does not need it: this file and the
model hold the whole format.
The format in code is `prd-model.py` beside this
file, and `scripts/artifact.py` in the skill checks and renders it through uv:

```bash
uv run --script scripts/artifact.py check .agents_workspace/product/PRD.yaml   # errors, or a stale .md
uv run --script scripts/artifact.py render .agents_workspace/product/PRD.yaml  # check, then write the .md
```

Exit `0` is valid, `1` lists each error as `<path>: <field path>: <error>`, `2` is any other
failure, and `3` means no model for that version. Field paths count from 0, so `features.0` is the
first feature. A rule across keys is reported at the top level, and its message names the feature
id.

A `prd/v1` file was written before its items had numbers. No current model checks it, so it exits
`3`, and `ceh-product-direction:write-product-requirements` converts it when it next changes it.

**Keys**, each required unless marked optional, and no other key allowed:

- `schema`: `prd/v2`.
- `status`: `draft` while any `[assumed]` remains or the owner has not confirmed the file,
  `adopted` once they have. `updated`: the date of the last change, unquoted.
- `features`: at least one, in build order: a feature comes after every feature it depends on.
  Each has:
  - `id`: `F` and two or more digits, such as `F01`. Unique, and never reused or renumbered, so
    a plan or a commit that names it stays right.
  - `name`: one line, with no em dash, what the feature does, starting with a verb. `user`: one
    line, who the feature is for and what makes them need it.
  - `requirements`: at least one, each with one outcome a user or caller can observe, never an
    implementation. Each opens with its number, `R<n>. `, counted from 1 in each feature.
  - `acceptance`: at least one, each a statement a command or a named manual check can pass or
    fail. Each opens with its number, the requirements it checks and how it is checked:
    `A<n> (R1, R2, test). ` for a command, `manual` in place of `test` for a person. A requirement
    of another feature is named with its feature, `A3 (R1, F02 R4, test). `.
  - `depends_on`: the ids of features listed before it, `[]` when none.
  - `status`: `todo` (no plan yet), `planned` (a plan exists) or `built`.
  - `plans`: the repo-relative path of each build plan that delivers it, each ending `.yaml`,
    `[]` when none. A path uses forward slashes on every OS, with no leading slash, drive
    letter, backslash, or empty, `.` or `..` segment, so one plan has one spelling.
- `non_functional`: requirements that hold across features, such as speed, security or
  platforms, `[]` when none.
- `non_goals`: `item` and `reason` per feature deliberately not built, `[]` when none. An item
  renders in bold with a full stop after it, so write it without one. `id` (optional) is the id
  of a feature that was dropped: it stays here so no later feature takes it, and its `reason` says
  where the feature went, who decided it and when.
- `replaced` (optional): the features a later version replaced, oldest first. It is history,
  never a requirement: `features` alone says what the product is now. With nothing replaced,
  leave the key out. It renders as `## 04. Replaced features`, and a file without it renders no
  such section. Each entry has:
  - `id` and `name`: the id and the name the feature had in `features`.
  - `date`: the day it was replaced, unquoted.
  - `replaced_by`: at least one id, each a feature, the `id` of a `non_goals` entry (a
    successor that was dropped later), or a `replaced` entry listed later (a successor that
    was replaced in turn).
  - `reason`: what the feature did, in a sentence, and why that no longer holds. Its old
    requirements are not kept here: the plans hold what was built, and `git log` the old text.
  - `plans`: the plans that built it, as a feature's `plans`, `[]` when none.

**Rules across keys:** an id appears once, across the features, the `non_goals` that carry
one, and `replaced`. A `depends_on` id names a feature listed earlier, which rules out a feature
depending on itself and any cycle, so a feature that depended on a replaced one names its
successor or drops the dependency. A `replaced_by` id names a feature, a `non_goals` id or a
later `replaced` entry, which rules out an entry replaced by itself and any cycle. `depends_on`,
`replaced_by` and `plans` each list an entry once. A `todo` feature has no plans, and a
`planned` one has at least one. A `built` feature may have none, because a product that existed
before its PRD has features no plan built. Every requirement and acceptance item has its number,
used once in its feature. An acceptance item names only requirements that exist, and each
requirement is named by at least one acceptance item. `status: adopted` with `[assumed]` anywhere in the file
is an error.

Not checked, so the skill checks it by reading: whether the items that name a requirement check all
of what it says.

## The header comment

This comment stands above `features` in every file, with the product's name for Wordy, so a reader
of the YAML knows the forms of the sentences. No check sees it.

```yaml
# Requirements and acceptance items follow one sentence shape each.
# R<n>. When <something happens>, Wordy <does this>. Or: Wordy always / never <does this>.
# Or: Wordy <does this> only when <something happens>.
# A<n> (R<n>, test | manual). Given <the situation>, when <action>, then <what you can see>.
# `test` is a check a command decides, `manual` one a person has to look at.
# R3 is a requirement of the same feature, and F01 R3 one of another feature.
# A term with a special sense is defined where it is first used.
# One outcome per requirement: one result that one check can pass or fail. An "and" in the outcome
# splits the requirement. OR and AND chain its conditions, read from left to right, and do not split
# it, unless it cannot be read that way.
# At least one acceptance item checks all of a requirement.
# A requirement may end with its reason, as "because ...", and it holds no example: an example goes
# in a comment beside it.
# A dropped number stays empty, and a new item takes the next free number.
# Features are built in this order. An acceptance item that needs a later feature has to pass only
# once that feature is built too.
```

Two examples of the outcome rule, which stay out of the comment because they are not about the
product:

- Split, two outcomes: "When the user adds a note with a title of 1 to 100 characters AND a width
  and a height from 1 to 4000 pixels each, Wordy adds a note with that title and size." becomes one
  requirement for the title and one for the size, each with its own condition. Width and height
  stay together, because the size is one result.
- Whole, three conditions and one outcome: "When a note is added OR a note is edited OR a note is
  deleted, Wordy adds one history entry."

## Marks

`[assumed]` follows a statement no source backs. It is the owner's to confirm or correct, and it
never appears in an adopted file.

Free text goes in `|` blocks or quotes, because ` #` starts a YAML comment and a `: ` in a plain
value breaks it. A comment goes on its own line between two items, since inside a `|` block a `#`
is text. `PRD.md` does not show comments. Every value is strict, so quote a value that must stay text.
