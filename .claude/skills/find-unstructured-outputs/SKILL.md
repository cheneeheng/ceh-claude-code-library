---
name: find-unstructured-outputs
description: >-
  Load this skill when checking which outputs of a skill, agent or plugin in this repo other code
  or agents read field by field: trace each to its reader, give a verdict, save a YAML audit.
  Trigger on "which outputs should be structured", "should this be YAML", "find
  unstructured outputs in [plugin]".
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
their total line count, and the subagents' model. The line count is `wc -l` of the files step 4
reads in full. A subagent reports no count. With no human present, run only a one-path subject
and report a several-path request as not run, with its line count.

## The test

The test is about the reader, not taste. The reader is whoever acts on the content.

- **Code or another agent reads it and acts on fields of it**: it should be structured. A model
  that takes named values out of prose to act on (hook `additionalContext`) reads fields, and a
  model that reads it as guidance (a rule body) does not.
- **Only a person reads it**: prose is right. Say so, so the row is not audited again.
- **Code or an agent that only passes an output on to a person**, whole or folded (a mod that
  folds a reply, a session relaying a worker's report): prose is right unless the text says it
  acts on fields, because the person is still the reader. A parse failure there is fixed with a
  more tolerant parser.
- For saved files, apply `.claude/rules/decision-artifact-validation.md` and
  `decision-output-templates.md`: a format with a `<schema>-model.py` in a skill's `references/`
  is already structured in its keys, not in the free text inside them. A free-text value a reader
  picks named parts out of (a plan record's `details`, a report's `needs_user`) is its own row.
- A defined shape with no model that an agent or code reads fields of (a fixed-column Markdown
  table, a Markdown template with a schema, a modeled format's legacy write path, Conventional
  Commits, a fixed stop sentence) is `should` with `shape: grammar`.
- An output whose format is owned outside this repo (code and config written into the user's
  project, files under a public spec such as a sitemap or `llms.txt`, an outside tool's config,
  CSS custom-property names, a row in the target repo's own backlog) is not judged: write one
  `not_covered` line per kind and component, naming the owner.
- The repo converts a format on evidence, not principle (`docs/VISION.md` principle 7), so a
  should-be-structured verdict reports the evidence and never designs the new format.

## Verdicts

| Verdict   | When                                                                                                                                                                                                                                    |
| --------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `already` | A YAML format with a model, the YAML frontmatter Claude Code reads, or a fixed token a command matches (a git trailer, an `@` import), when step 6 finds that command or a named outside tool (git, GitHub, Claude Code) is the matcher |
| `should`  | An agent or code reads named fields of it. Give the fields, the line where the reader interprets prose, the shape it has today, and the failures and variance found                                                                     |
| `prose`   | Only a person reads it, or a model reads it as guidance text (a rule body)                                                                                                                                                              |
| `unclear` | No reader found in the repo, or the writer of the fields is a person. Say what would settle it                                                                                                                                          |

Rank should-be-structured rows by two things: no defined shape beats a defined line grammar, and
observed variance or a recorded failure beats none. The renderer sorts them so.

## Procedure

1. Read the two rule files the test names.
2. List the subject: `find <path> -type f` per path, excluding `evals/`. Note which formats have a
   `<schema>-model.py`: those rows are `already` without further reading. Record
   `git rev-parse --short HEAD` as `code_ref`.
3. With several paths, dispatch subagents now, per "Several paths". With one, go on yourself.
4. Read every `SKILL.md` and `agents/*.md` in full, never only its Output section, and every file
   under its `references/` and `assets/` that the body cites, because outputs hide in steps and
   in those files. List every output: what the component's text makes exist outside the step
   that writes it, for someone else to read: a file saved or edited, a return to its caller, a
   brief to a subagent or another session, a message, a commit, the stdout of a script it runs
   that an agent reads, a value it is told to record, and the reply. Not outputs: its inputs,
   what it holds for its own later steps, and the Markdown generated from a YAML it saves, which
   the YAML's row covers. A row belongs to the component whose text defines the content: an
   agent's return to the agent file when that file defines it, otherwise to the dispatcher.
   Parts that different readers read (a written `SKILL.md`'s frontmatter and body) take
   one row per part. A block copied word for word into several components is one row, on the
   first in subject order, naming the copies in `note`. Two forms the text allows (write the
   report, or return findings) are a row each. A value told to be recorded with no place named takes the
   ordering line as `written_at`, saying so in `note`, and a value a reader needs that no output
   carries goes in the `note` of the output that should carry it. Ask two more questions on each:
   - For every subagent it dispatches: does the component say what the subagent returns, or only
     what the caller saves? A return with no defined shape that the caller merges into a file is
     the strongest kind of should-be-structured row.
   - For every edit of a file the component does not own: does that file's format have
     a place for what is written? Prose sections written into a YAML plan, for one, have none.
5. Read each plugin's `hooks/hooks.json` and the head of each script it runs, and of any mod
   (`hooks/*.ts`, `*.tsx`), to see which parse an output a skill or agent writes. The hooks' and
   scripts' own outputs (hook JSON, deny reasons, lock files) are rows too, with `component`
   written `<plugin>:<script path>`.
6. Find each output's reader by grep over `plugins/`, `tools/` and `.claude/skills/`, for the
   output's path, its distinctive line shape, and the name of the component that writes it. A
   file that only names the component, to list, install, route to, or check that it ran, is not
   a reader. A reader named only as "a calling program" or "the caller", with no match there, is
   marked unclear up front, since a repo grep cannot find a caller outside the repo.
7. Give each output one row, one verdict and one reader location. When several read it, the
   reader whose use decides the verdict fills `reader` and `read_at`, code before an agent before
   a person, and the others go in `note`. For a reader in another session, `read_at` is the line
   of the text that tells it to read. On a row that is not `should`, `read_at` is null when the
   reader is a person or a tool outside the repo, named in `reader`.
8. Skip this step when no row is `should` or `unclear`. For each such row, grep
   `.agents_workspace/` as one path, never a brace glob over its folders, for the output's name,
   path and component, plus `parse|misread`, and judge a match by its content, since file names
   (retros) need not name the component. `evidence` holds only failures to read this output's
   content, as `<path>: <what failed>`, and the shape count of its samples. A sample is a copy a
   real run wrote in the form the component writes: a quoted example is not one, and a copy a
   caller reshaped counts for the caller's output. A message lost to a stale session name is a
   delivery failure, not evidence. Count shapes as the number of distinct sets of fields or
   headings across the samples. `evidence: []` is the expected result for a component that runs
   in other repos, whose samples this workspace does not hold.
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

- The path `${CLAUDE_SKILL_DIR}/SKILL.md` and the sections to follow in it, The test, Verdicts
  and steps 4 to 8, never a copy.
- Its paths and the `code_ref`.
- An order to write no file and edit nothing, because `general-purpose` has write tools, and to
  run one git command per Bash call, from the repo root, with no `git -C` and no `&&`, because
  the worktree guard refuses both.
- What the subagent returns: one fenced YAML block holding a list of `outputs` items in the
  format's own keys, every key of the schema except `id`, with `verified: false` on every
  `should` row, and one fenced list of `not_covered` lines. For a line grammar, `fields` names
  each field in the writer's own words.

Merge the returned rows in subject order, number them from 1, then run step 9 on every `should`
row before saving.

## Rules

- Change nothing in the subject and route no finding: the skill only reports. The fix is a later
  agent's, from the saved YAML.
- Every row cites a location the session or a subagent read, never a guess. A reader not opened
  stays `verified: false`.
- Keep the user's home path out of the saved file: write repo-relative paths.

## Output

A `structured-output-audit/v1` file, saved to
`.agents_workspace/product/audit/structured-output/<YYYYMMDD-HHMMSS>-${CLAUDE_SESSION_ID}-<target>.yaml`,
with its `.md` rendered beside it by `artifact.py render` in the layout of
`${CLAUDE_SKILL_DIR}/assets/structured-output-audit.template.md`. Start it with
`uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py new ${CLAUDE_SKILL_DIR}/assets/structured-output-audit.template.yaml .agents_workspace/product/audit/structured-output/STAMP-${CLAUDE_SESSION_ID}-<target>.yaml`,
which prints the path with the time in place of STAMP, then the template to fill. Without uv, take
the time from `date +%Y%m%d-%H%M%S` and read the template. Every key, the target label and the per-verdict keys are in
`${CLAUDE_SKILL_DIR}/references/structured-output-audit-schema.md`. Without uv, say that the audit
went unchecked and unrendered.

Reply with the counts per verdict, the strongest should-be-structured rows with their readers,
the unclear rows, and the file path.

## Stop conditions

- A subject path does not exist or holds no `SKILL.md` or `agents/*.md` → name it and stop.
- A several-path subject with no human present → report it as not run, with its line count.
