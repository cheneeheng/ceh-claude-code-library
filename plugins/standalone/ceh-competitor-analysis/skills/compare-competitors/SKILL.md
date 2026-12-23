---
name: compare-competitors
description: >-
  Load this skill when putting analysed competitors side by side with our own work: one
  comparison.md, also as HTML, by capability, strengths, and positioning. Trigger on "compare them
  with us", "how do we stack up", or after several competitors were analysed.
disable-model-invocation: false
user-invocable: true
license: Apache-2.0
compatibility: >-
  Checking a competitor report and building the HTML page need uv 0.4.19+
  (https://docs.astral.sh/uv/), which runs scripts/artifact.py and scripts/render-page.py. Without it
  each report is read unchecked, the page is not built, and the reply says so.
---

# Compare competitors

Write `.agents_workspace/competitor-analysis/comparison.md`, comparing every analysed competitor
with our work, and render it as `comparison.html` beside it. Done means a reader can see in under a
minute how the options differ and where each one has a gap, every cell traces back to a
per-competitor report or a command run on our side, and the HTML page carries the same content as
the Markdown.

## Procedure

1. **Gather the inputs.** Read every per-competitor report in
   `.agents_workspace/competitor-analysis/`, per `${CLAUDE_SKILL_DIR}/references/competitor-report-schema.md`. A stem
   with a `<slug>.yaml` is a `competitor-report/v2` report: check it first with
   `uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py check <slug>.yaml`, then read it by
   key. On exit 1, stop and report the errors, because a comparison built on a broken report
   carries the error into every cell, unless the only error is a stale `.md`, when you run the same
   command with `render` and go on. On exit 2 or 3, without uv, or when the call is denied, read
   the YAML unchecked and say so in the reply. A `.md` with no `.yaml` beside it is a `v1` report
   only when it has `schema: competitor-report/v1` or opens with a `# Competitor analysis:` title,
   because most `v1` reports have no `schema:` line and the folder also holds `comparison.md`,
   a `CLAUDE.md` and side-by-side notes. Skip any other `.md`. When a competitor the user named has
   no report yet, invoke the Skill tool with skill="ceh-competitor-analysis:analyze-competitor"
   for it first. Do not compare from memory.
2. **Measure our side fresh.** Count our components with commands (`ls`, `find`, `wc -l`) rather
   than copying numbers from our own README, which drifts. Note the date.
3. **Pick the dimensions.** Keep the seven "At a glance" rows of the template named under Output.
   Add rows for any other axis on which the competitors genuinely differ, such as philosophy or
   host platform. Leave out an added row on which all of them are identical.
4. **Build the capability inventory.** Make one row per capability, such as review, testing,
   security, or docs, and one column per repo, ours last. Put each repo's components in its cells,
   with `—` where it has nothing. Choose the capability rows from the union of everything every
   repo ships, so that a gap on any side is visible.
5. **Score each capability.** Give every repo a 1-to-5 score per capability row, where 1 is
   nothing and 5 is the strongest seen across the repos, and put the evidence in the same cell:
   the per-competitor report section, file, or command behind the score. A score with no evidence
   is `?`, never a guess. Add no total or average: a composite hides the gaps the table exists to
   show.
6. **Write the comparison** in the shape under Output.
7. **Render the HTML page.** Invoke the Skill tool with skill="ceh-ui-design:design-ui" for the
   theme and its review pass, with the same theme file the per-competitor pages link
   (`themes/<theme>.css`, the theme's `theme.css` copied once, Meridian unless the user names
   another). A `themes/` file with no `--background` is an older theme copy: replace it with
   the new `theme.css` of the same name. Then run
   `uv run --script ${CLAUDE_SKILL_DIR}/scripts/render-page.py .agents_workspace/competitor-analysis/comparison.md`,
   which checks the Markdown's sections, columns and score cells and writes `comparison.html` beside
   it, with the `<head>` and CSS of `${CLAUDE_SKILL_DIR}/assets/report-page.html` and a link to every
   page in the folder. It uses the one theme in `themes/`, or the one `--theme <name>` names.
   It then rebuilds the folder's other pages from their own sources, so each links the comparison.
   Name in the reply each page it prints as not rebuilt, with the reason. On exit 1, fix the Markdown each line names and rerun. On exit 2 or 3, or without uv, say in the
   reply that the page was not built, with the message. Never write or edit the page by hand: a
   content fix goes into the Markdown, a CSS fix into the template, and a markup fix into
   `comparison_body()` in `render-page.py`, then rerun. Rerun it whenever the Markdown changes.

## Rules

- **This is a comparison, not a roadmap.** Do not rank what to adopt or write a "next steps"
  section unless the user asks for one. The per-competitor reports already carry the adoption
  tables.
- **Treat our work the way you treat a competitor.** Name our weaknesses as plainly as theirs. A
  comparison that flatters us is useless for deciding anything.
- **Every cell must trace** to a per-competitor report, a file, or a command. When the reports
  disagree on a number, rerun the measurement rather than picking one.
- **Use the same word for the same concept across columns**, such as "skill", "agent", and "hook",
  even where a competitor uses its own term. Note the mapping once below the table.
- **Write for a glance first.** Use tables first, keep each cell to a few words, and keep each
  strongest and weakest entry to one line. No mermaid diagrams.

## Output

`comparison.md` fills `${CLAUDE_SKILL_DIR}/assets/competitor-comparison.template.md`, per
`${CLAUDE_SKILL_DIR}/references/competitor-comparison-schema.md`.

## Hands off to

- Invoke the Skill tool with skill="ceh-ui-design:design-ui" for the HTML page's theme and review
  pass (step 7).
