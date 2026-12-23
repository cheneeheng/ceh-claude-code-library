# Functional architecture schema

The functional architecture: how a product's features work together and what each item the
product keeps can become, with no component, library or code. It goes in
`.agents_workspace/product/FUNCTIONAL_ARCHITECTURE.yaml` in the target repo, with its Markdown
rendered beside it, unless the repo's `CLAUDE.md` names another location, because later sessions
read it, and users of the product do not. A reference to it names the `.yaml`. There is one per
repo, revised in place. `ceh-product-direction:write-functional-architecture` writes it. This file
is copied word for word into every skill that reads a functional architecture.

## functional-architecture/v1: YAML with generated Markdown

A `functional-architecture/v1` file is `FUNCTIONAL_ARCHITECTURE.yaml` beside the
`FUNCTIONAL_ARCHITECTURE.md` it renders, a copy of `functional-architecture.template.yaml`. The
template is in the `assets/` folder of the skill that owns this format. A skill without it does not
need it: this file and the model hold the whole format. The Markdown is
generated and saved beside it: nobody edits it, and it opens with
`generated_from: FUNCTIONAL_ARCHITECTURE.yaml` and a do-not-edit `generated_note`. The renderer
writes the section numbers, the tables and the headings, so the YAML holds none of them. The format in code is `functional-architecture-model.py` beside this file, and
`scripts/artifact.py` in the skill checks and renders it through uv:

```bash
uv run --script scripts/artifact.py check .agents_workspace/product/FUNCTIONAL_ARCHITECTURE.yaml   # errors, or a stale .md
uv run --script scripts/artifact.py render .agents_workspace/product/FUNCTIONAL_ARCHITECTURE.yaml  # check, then write the .md
```

Exit `0` is valid, `1` lists each error as `<path>: <field path>: <error>`, `2` is any other
failure, and `3` means no model for that version. Field paths count from 0, so `features.0` is the
first feature. A rule across keys is reported at the top level, and its message names the feature
or the item.

**Keys**, each required unless marked optional, and no other key allowed:

- `schema`: `functional-architecture/v1`.
- `status`: `draft` while any `[assumed]` remains or the owner has not confirmed the file,
  `adopted` once they have. `updated`: the date of the last change, unquoted.
- `product`: the product's name, one line, for the sentences and headings the renderer writes.
- `summary`: one paragraph on what the document covers. It names the files that hold the
  requirements (`PRD.yaml`) and the technical architecture (`ARCHITECTURE.yaml`).
- `system`: the whole system in one picture.
  - `how_to_read`: what the colours, the boxes and the numbers of the diagram mean. The renderer
    adds a sentence per feature that is not drawn.
  - `diagram`: the source of one Mermaid `flowchart`, with no code fence, since the renderer adds
    it. A front-matter block or a directive may come before the `flowchart` line.
  - `not_drawn`: `[]` when every feature is in the diagram. Otherwise `id` and a one-line
    `reason` per feature left out. It ends the sentence "F04 is not drawn, because", so it starts
    in lower case and ends with a full stop.
- `features`: at least one, in the order the data flows, not by number. Each has:
  - `id`: the feature's id in `PRD.yaml`, such as `F01`. Unique.
  - `name`: a short form of its name in the PRD that fits a box of the diagram, one line, with
    no em dash.
  - `summary`: one or two sentences on what the feature is for.
  - `mirrors` (optional): the id of the feature this one is the twin of. `summary` then opens "The
    twin of F01:", `does` holds what differs, and renders first as "Differs from F01 in", and
    `user_steps_in` is `as in F01.` when it is the same. The other keys below are optional, each
    one given holding only what differs.
  - `takes_in`, `does`, `passes_on`, `user_steps_in`: what the feature takes in, what it does,
    what it passes on and to which feature, and where the user steps in. Each is the
    text of a bullet after its label, so it starts in lower case. `user_steps_in` is `nowhere.`
    when the user does nothing, and that bullet always shows. Another key with nothing to say is
    `Nothing.`, which leaves its bullet out of the Markdown, so a reader of the YAML can tell it
    from a gap.
  - `cases`: `[]` when none. Otherwise one entry per case or rule the four keys do not cover:
    something missing, failing or too much, a limit, or what the feature never touches. `when` is
    the bullet's label, one line, such as `When the file is missing`, `On a no` or `Never
touches`. `then` says what happens, in lower case like the four keys. `after` (optional) is
    the key whose bullet the case follows: `takes_in`, `does`, `passes_on` or `user_steps_in`,
    and `passes_on` when left out.
- `states`: `[]` for a product that keeps nothing. Otherwise one entry per item the product
  keeps, such as a saved record, a session or a question. Each has:
  - `item`: its name, one line, with no em dash. Unique.
  - `note` (optional): the text before the first table, such as what the item is.
  - `kinds` and `answers` (optional, both or neither): only for the item that is a question to the
    user. `kinds` has one entry per kind of question: `kind`, one line, `asks`, what is asked,
    `no_answer`, what a "no" or no answer does, and `features`, the ids of the features that ask
    it, at least one. `answers` has `note`, the sentence before its table, and `rows`, one per way
    to answer, no answer included: `answer`, one line, and `taken_as`, what the product takes it
    as.
  - `rows_note` (optional): text between the tables above and the table of states.
  - `rows`: at least one. `state` is one line. `how` says how the item gets there, and `next`
    what happens next. A state that is a wanted end says so in `next`. A value saved in a file
    the user sees is in code style. No table cell ends with a full stop.

A product that asks its user something has one item for the question, with `kinds` and `answers`.

**Rules across keys**, the first one broken reported:

1. A feature `id` is used once, and a state `item` once.
2. `mirrors` names another feature of the file, never the feature itself. A feature without
   `mirrors` has all of `takes_in`, `does`, `passes_on` and `user_steps_in`. One with
   `mirrors` has `does`. `user_steps_in` is never `Nothing.`.
3. A `not_drawn` id names a feature of the file.
4. Every `F` id anywhere in the file's text, the diagram included, names a feature of the file.
   A feature the PRD retired to `non_goals` or `replaced` has no section, so the text names it
   by its name, never its id.
5. Every feature is named in `system.diagram` or listed in `system.not_drawn`.
6. `system.diagram` holds no code fence, and a line that starts with `flowchart`.
7. No text holds `§` followed by a digit. The renderer numbers the sections and the numbers
   move, so a text names a feature by its id and an item as `§[its name]`, such as
   `§[A saved count]`, which the renderer turns into the number. The name is an `item` of the
   file.
8. `status: adopted` allows no `[assumed]` anywhere in the file.

Not checked, so the skill checks them by reading: whether a section agrees with the feature's
requirements in `PRD.yaml`, whether every PRD feature has a section, and whether the file names a
component, a library or code.

**Free text goes in `|` blocks**, as the template writes it, or in quotes. In a plain YAML value,
` #` starts a comment, so `reason: see issue #12` would keep only `see issue`. `artifact.py`
reports a plain value followed by a comment as an error, never a silent loss. Every value is
strict: `yes` is a bool and `1.10` a number, so quote a value that must stay text.

## Marks

`[assumed]` marks a statement no source backs. The owner's answer removes it, and a file that
still holds one stays `draft`.
