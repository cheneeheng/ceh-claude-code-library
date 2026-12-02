---
name: find-unstructured-outputs
description: >-
  Load this skill when checking which outputs of a skill, agent or plugin in this repo other code
  or agents read field by field: trace each to its reader, give a verdict, save a YAML audit.
  Trigger on "which outputs should be structured", "should this be YAML", "find
  unstructured outputs in <plugin>".
argument-hint: "<skill | agent | plugin path> ..."
disable-model-invocation: false
user-invocable: true
compatibility: >-
  Needs uv with Python 3.10+, pydantic 2 and PyYAML, which uv fetches, to check and render the
  saved audit. Without uv the audit is saved unchecked and unrendered.
license: Apache-2.0
---

# Find unstructured outputs

Find every output a skill or agent produces that code or another agent reads and acts on field by
field, and that is not YAML or JSON. Done when every output of every component in scope has a
reader with `file:line` and one verdict, every should-be-structured row has its reader opened and
its failure history searched, and the audit is saved and rendered. The skill changes nothing in
the subject: a later agent takes the saved YAML to implement the fixes.

## What waits for a request

A subject of one path runs unasked, since it costs about what reading the component costs. A
subject of several paths dispatches subagents: ask once first, in one question showing the paths,
their total line count (`cat` of every `SKILL.md` and `agents/*.md` in scope piped to `wc -l`),
and the subagents' model. With no human present, run only a one-path subject and report a
several-path request as not run, with its line count.

## The test

The test is about the reader, not taste.

- **Code or another agent reads it and acts on fields of it**: it should be structured.
- **Only a person reads it**: prose is right. Say so, so the row is not audited again.
- **Code reads it only to re-display it to a person** (a mod that folds a reply): prose is
  right, and a parse failure there is fixed with a more tolerant parser, because the person is
  still the reader.
- For saved files, apply `.claude/rules/decision-artifact-validation.md` and
  `decision-output-templates.md` as written: a format with a `<schema>-model.py` in a skill's
  `references/` is already structured.
- The repo converts a format on evidence, not principle (`docs/VISION.md` principle 7), so a
  should-be-structured verdict reports the evidence and never designs the new format.

## Verdicts

| Verdict   | When                                                                                                                                                                |
| --------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `already` | A YAML format with a model, the YAML frontmatter Claude Code reads, or a fixed token a command matches (a git trailer, an `@` import)                               |
| `should`  | An agent or code reads named fields of it. Give the fields, the line where the reader interprets prose, the shape it has today, and the failures and variance found |
| `prose`   | Only a person reads it, or a model reads it as guidance text (a rule body)                                                                                          |
| `unclear` | No reader found in the repo, or the writer of the fields is a person. Say what would settle it                                                                      |

Rank should-be-structured rows by two things: no defined shape beats a defined line grammar, and
observed variance or a recorded failure beats none. The renderer sorts them so.

## Procedure

1. Read `docs/VISION.md` and the two rule files the test names.
2. List the subject: `find <path> -type f` per path, excluding `evals/`. Note which formats have a
   `<schema>-model.py`: those rows are `already` without further reading. Record
   `git rev-parse --short HEAD` as `code_ref`.
3. With several paths, dispatch subagents now, per "Several paths". With one, go on yourself.
4. Read every `SKILL.md` and `agents/*.md` in full, never only its Output section, because outputs
   hide in steps. List every output under these headings: a file it saves, a file it edits (a plan
   record, a PRD status), what a subagent it dispatches returns, what it returns to a skill that
   invoked it, a message to another session, a commit message or trailer, and the reply. Ask two
   more questions on each:
   - For every subagent it dispatches: does the component say what the subagent returns, or only
     what the caller saves? A return with no defined shape that the caller merges into a file is
     the strongest kind of should-be-structured row.
   - For every edit of a file the component does not own: does that file's format have
     a place for what is written? Prose sections written into a YAML plan, for one, have none.
5. Read each plugin's `hooks/hooks.json` and the head of each script it runs, and of any mod
   (`hooks/*.ts`, `*.tsx`), to see which parse an output a skill or agent writes.
6. Find each output's reader by grep over `plugins/`, `tools/` and `.claude/skills/`, for the
   output's path, its distinctive line shape, and the name of the component that writes it. A
   reader named only as "a calling program" or "the caller", with no match there, is marked
   unclear up front, since a repo grep cannot find a caller outside the repo.
7. Give each output one verdict and one reader location.
8. For each `should` and `unclear` row, grep the failure history in
   `.agents_workspace/product/fix/`, `.agents_workspace/product/retro/` and
   `.agents_workspace/BACKLOG.md`, with patterns built from the output's own name, path and the
   component that reads it, plus `parse|misread`. Then look for saved samples of the output (a
   retro's `outputs/` folder, transcripts saved beside a retro) and count how many shapes they
   take. Put each failure and each count in `evidence`.
9. Verify: open the cited reader of every `should` row yourself, including rows a subagent
   returned, and confirm it reads that output. Set `verified: true` only on a row you opened.
10. Save, per Output, then run
    `uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py render <file>.yaml`, which checks
    the file, counts the verdicts in code and writes the `.md` beside it. Fix the YAML for each
    error it lists and run it again until it exits 0. Never count verdicts by hand.

## Several paths

Dispatch one `general-purpose` subagent per plugin, and one more for all the loose skills and
agents together, in parallel, because the method needs full reads and repo-wide grep. Pass `model`
on every dispatch: the one the invocation names, otherwise this session's own model, because an
Agent call with no `model` takes the configured default subagent model. Each brief holds:

- The sections The test and Verdicts, and steps 4 to 8, copied in full.
- Its paths and the `code_ref`.
- An order to write no file and edit nothing, because `general-purpose` has write tools.
- What the subagent returns: one fenced YAML block holding a list of `outputs` items in the
  format's own keys, every key of the schema except `id`, with `verified: false` on every
  `should` row, and one fenced list of `not_covered` lines.

Merge the returned rows in subject order, number them from 1, then run step 9 on every `should`
row before saving.

## Rules

- Change nothing in the subject and route no finding: the skill only reports. The fix is a later
  agent's, from the saved YAML.
- Every row cites a location the session or a subagent read, never a guess. A reader not opened
  stays `verified: false`.
- Keep the user's home path out of the saved file: write repo-relative paths.

## Output

A `structured-output-audit/v1` file, a copy of
`${CLAUDE_SKILL_DIR}/assets/structured-output-audit.template.yaml`, saved to
`.agents_workspace/product/audit/structured-output/<YYYYMMDD-HHMMSS>-${CLAUDE_SESSION_ID}-<target>.yaml`,
the time from one `date +%Y%m%d-%H%M%S` call, with its `.md` rendered beside it by `artifact.py
render` in the layout of `${CLAUDE_SKILL_DIR}/assets/structured-output-audit.template.md`. Every
key, the target label and the per-verdict keys are in
`${CLAUDE_SKILL_DIR}/references/structured-output-audit-schema.md`. Without uv, say that the audit
went unchecked and unrendered.

Reply with the counts per verdict, the strongest should-be-structured rows with their readers,
the unclear rows, and the file path.

## Stop conditions

- A subject path does not exist or holds no `SKILL.md` or `agents/*.md` → name it and stop.
- A several-path subject with no human present → report it as not run, with its line count.
