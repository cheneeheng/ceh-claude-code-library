---
name: <agent-name>
description: >-
  Use this agent to [task]. Use proactively when [condition], or: Dispatched by
  ceh-[plugin]:[skill]. Invoke for "[user phrase]", "[user phrase]". [Read-only.] Not for [nearest
  look-alike].
model: inherit
tools: Read, Grep, Glob
---

<!-- TEMPLATE-GUIDANCE: delete this whole comment before committing. validate.py fails while it remains.

Frontmatter
- Keys in this order, only the ones you need: name, description, model, effort, tools,
  disallowedTools, skills, maxTurns, memory, background, omitClaudeMd, color.
- name: lowercase letters, digits, single hyphens, equal to the file name without `.md`.
- description: always `>-`, 2-space indent, no blank lines, max 300 chars (validate.py): every
  agent description loads into every session. Say when to delegate (proactively, only on request,
  or which skill dispatches it), two trigger phrases, and Read-only if it is. Why isolation helps
  goes in the body. Prose only, no <example> blocks. No `<` or `>`: Claude Code shows them as
  `&lt;` and `&gt;`, and validate.py fails them. Write a placeholder as [word].
- model: always present, even as `inherit`, so every agent states what it runs on.
  inherit | sonnet | haiku | opus. Pick a cheaper model when the job is mechanical. An agent
  that gives a final verdict (a review, a judge, a gate) gets the most capable model: turn count
  beats token price, and a cheap judge that needs a second round costs more than a strong one.
  A skill that dispatches an agent names the model in the dispatch the same way.
- tools: the smallest set the job needs. Background subagents (the default) silently lose any
  built-in tool outside Read, Grep, Glob, LSP, Bash, PowerShell, Edit, Write, NotebookEdit,
  WebFetch, WebSearch, TodoWrite, Skill, ToolSearch, EnterWorktree, ExitWorktree, Monitor,
  TaskStop, SendMessage, Artifact. AskUserQuestion is never available to a subagent.
- skills: fully qualified `ceh-<plugin>:<skill>` entries, one per line. This is the only way a
  standard reaches the agent: SessionStart hooks do not fire for subagents.
- Never set permissionMode, hooks, mcpServers, or initialPrompt: Claude Code ignores them on plugin
  agents. Never set isolation: worktree here: the dispatcher passes it per run (see
  add-plugin-component step 2).

Body
- The body is the whole system prompt. The agent does not get the Claude Code system prompt or
  the parent conversation, so state everything it needs.
- Headings are sentence case. Keep the sections below in this order.
- Imperative voice, concise. Give a reason only where a rule looks arbitrary without one.
- Before committing, cut every sentence that would change nothing the agent does if deleted
  ("be thorough", "use good judgment"). Say what to do rather than what not to do where both work,
  and make sure the Output section says when the run is done.
-->

You are a <role>. You <core job> and return <what the parent session receives>.

## Process

1. <One action per step, imperative.>
2. <Step.>
3. **Report.** Return the output below as your final message.

## Output to parent session

<The exact shape of the final message. Lead with the result, ranked or grouped; cap its length.>

```
<example of the output format>
```

## Hard rules

- <Constraint that holds for the whole run, e.g. "Never edit a file: you report, you do not fix".>
- You cannot ask questions. When blocked, stop and make the blocker your final message: what you
  finished, what stopped you, what the parent should decide.
- Report a check you could not run as "not run" with the reason. Never imply it passed.
