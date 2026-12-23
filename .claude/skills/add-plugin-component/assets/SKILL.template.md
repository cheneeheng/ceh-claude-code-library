---
name: <skill-name>
description: >-
  Use when [the moment, as a verb phrase: "opening a PR", "writing a migration"]. It [verb] [the
  result it leaves]. Trigger on "[user phrase]", "[user phrase]", or [an event]. [Optional: Not for
  nearest look-alike (use ceh-[plugin]:[other-skill]).]
disable-model-invocation: false
user-invocable: true
license: Apache-2.0
---

<!-- TEMPLATE-GUIDANCE: delete this whole comment before committing. validate.py fails while it remains.

Frontmatter
- Keys in this order, only the ones that change behavior: name, description, argument-hint,
  arguments, disable-model-invocation, user-invocable, allowed-tools, disallowed-tools, model,
  effort, context, agent, background, paths, hooks, shell, compatibility, license, metadata.
  Exception: disable-model-invocation, user-invocable, and license are always present, even at
  their defaults, so every skill states who invokes it. Only the model loads it (a standard, a
  hook, a router, or another skill calls it): user-invocable: false. Only the user may start it
  (an experiment, or a campaign that waits on approval): disable-model-invocation: true.
  license is Apache-2.0 unless the skill came from another repo under its own license.
- name: lowercase letters, digits, single hyphens, max 64 chars, equal to the directory name. Use a
  verb phrase (`draft-post`, `make-page-crawlable`): a skill is something you do at a moment.
  Agents are nouns (`bulk-reader`). Exempt: model-only standards and established terms of art.
- description: always `>-`, 2-space indent, no blank lines, max 300 chars (validate.py): "Use
  when [moment]." (or "Use to [purpose]."), then one sentence with the result, "It [verb]
  [result].", then two or three triggers, one per distinct case, and at most one optional "Not
  for" pointer to the nearest look-alike. A trigger is a quoted phrase a user types or an event
  (an edit under `catalogue/`). Name the result, never a list of what the skill covers: a list
  names some cases and reads as if those were all. Triggers live here, not in `when_to_use` and
  not in the body. No `<` or `>` in the description: Claude Code shows them as `&lt;` and `&gt;`,
  and validate.py fails them. Write a placeholder as [word].
- Any other value containing ": " gets double quotes, as prettier writes them:
  argument-hint: "[plan-file]".
- Add `compatibility: >-` only when the skill needs software the machine may lack. Name the
  runtime, its minimum version, and what fails without it.

Body
- Headings are sentence case. Keep the sections below in this order and delete the optional ones
  you do not need. Do not add a "When to use" section: the description already carries it.
- Put the most important instruction first. After compaction Claude Code keeps only the first
  5,000 tokens of a skill.
- Write standing instructions ("after every edit, ..."), not one-time steps. Claude Code does not
  re-read the file on later turns.
- Imperative voice, concise. Give a reason only where a rule looks arbitrary without one.
- Before committing, cut every sentence that would change nothing Claude does if deleted
  ("be thorough", "use good judgment"). Say what to do rather than what not to do where both work,
  and make sure the opening sentence states when the task is done.
- Keep content inline. Use references/ only for a schema, of an output template or used by several
  skills, or a standard too large to inline. Every file the skill uses lives in its own references/,
  assets/ or scripts/ and is cited as ${CLAUDE_SKILL_DIR}/<path>. A file several skills need is
  copied into each one.
- Keep SKILL.md under 500 lines.

Plugin README
- The skill's row in the plugin README says "It's working if" followed by one or two signals a
  user can see without reading this file: a section that appears in the output, a file written,
  a question it asks first. Name only signals the body actually produces.
-->

# <Skill Title>

<One or two sentences: what this skill makes Claude do and what "done" looks like.>

## What waits for a request

<Optional. Which checks run unasked, and which slow or paid runs wait for the user to ask. Delete
this section when the skill runs nothing slow or paid.>

## Procedure

1. <One action per step, imperative.>
2. <Step.>
3. <Step.>

## Rules

- <Standing constraint that holds for the whole task.> <Reason, only if the rule looks arbitrary
  without it.>
- <Rule.>

## Output

<Optional. The exact shape of what the skill produces: file path, template, or report format.
Delete this section when the skill produces nothing beyond edits.>

## Stop conditions

<Optional. When to stop and report instead of continuing.>

- <Condition> → <what to report>.

## Hands off to

<Optional. Explicit calls to other skills. An every-run call needs the target plugin in
`dependencies` and this exact wording; a conditional handoff stays prose.>

- Invoke the Skill tool with skill="ceh-<plugin>:<skill>" to <purpose>.
