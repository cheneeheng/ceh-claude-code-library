Review the plugin or skills folder at `{plugin_dir}`, starting from the `/doctor prompt-audit`
report at `{raw_report}`.

The shared files there, the skills and agents with no `model:` of their own, run on every
in-use model, so a change must fit all of them. Fetch every page below before judging anything.

General best practices, which apply to every model:

- {general_page}

New model guides to act on. Each is written as the differences from its predecessor:

{guide_urls}

Other in-use model guides, which a change must not hurt:

{other_guide_urls}

Read the report and the files it cites, then the other skill and agent files there. Add any
change the pages call for that the report missed. Keep a change when one of these holds:

1. The general page backs it. Removals, rewrites, and additions all count, but add a technique
   only where the file's task shows the need that section describes: a parallel-calls rule
   belongs in an agent that makes independent tool calls, not in every file.
2. A model guide says it benefits that model, and no other guide above says it hurts its model.
   If a guide is silent on the instruction, treat that model as unaffected.
3. It fixes a model-independent defect: a reference to a missing file or command, or two
   instructions that contradict each other.
4. It cuts prose that changes no behavior, model-independent too: a sentence whose deletion
   changes nothing the model does ("be thorough", "use good judgment"), a negative instruction
   rewritten as the positive one it implies where both say the same, or a missing statement of
   when the task is done, added to the file's opening.

Where a page above and the `/doctor` report disagree on the same instruction, follow the report.
Its patterns are written for current models, while the general page's sample prompts can use
phrasing the report removes, such as CAPS or "you MUST".

Leave out everything else, including any change that helps one model but a guide says hurts
another, and any change written for one model only, such as "on Sonnet, do X". Quote the statement that
backs every kept change, with its URL. Ignore these pinned files, which are edited separately:
{pinned_files}

{apply_instruction}

A change can leave the same rule worded the old way elsewhere. For each kept change, look for its
file and section in `docs/CROSS_REFERENCES.md`, which lists text several files share, and search
`plugins/`, `docs/` and `.claude/skills/` for the wording it replaces. Make a matching file under
`{plugin_dir}` a kept change of its own. List every other match, the text in
`docs/CROSS_REFERENCES.md` included, under `copies-to-update`.

Do not run `validate.py` or any other validator, because the caller runs them after your reply.

A script reads your reply. Reply with only one fenced YAML block, with exactly these three keys and
the fields shown, all of them required:

```yaml
kept-changes:
  - where: <file>:<line>
    rule: 1
    why: |-
      "<backing quote>" <its URL>
    before: |-
      <old wording>
    after: |-
      <new wording>
items-left-to-the-owner:
  - status: applied
    where: <file>:<line>
    item: |-
      <the item in a few words>
    detail: |-
      <the old wording and the new wording>
  - status: not applied
    where: <file>:<line>
    item: |-
      <the item in a few words>
    detail: |-
      <the reason>
copies-to-update:
  - where: <file>:<line>
    old: |-
      <the old wording it still has>
    new: |-
      <the new wording it needs>
```

- `kept-changes`: one entry per change. `rule` is the rule it keeps under, 1 to 4. For rule 2, `why`
  also names the models it benefits and why the others are unaffected.
- `items-left-to-the-owner`: one entry for every item the `/doctor` report leaves to the owner
  instead of proposing an edit, whether or not you kept a change for it. `status` is `applied` when
  you edited a file for it, and for an item applied in part, `detail` adds what is still open. It is
  `not applied` in every other case, with a reason such as "needs a decision on who commits",
  "pinned file, edited separately", or "proposed under kept-changes, no file edited".
- `copies-to-update`: one entry per place outside `{plugin_dir}`.

Write `[]` for a list with no entry, as in `copies-to-update: []`. Keep every free text in a `|-`
block as shown, indented under its key, so quotes, colons and code need no escaping. When the first
line of a wording starts with a space, write `|2-` in place of `|-`.
