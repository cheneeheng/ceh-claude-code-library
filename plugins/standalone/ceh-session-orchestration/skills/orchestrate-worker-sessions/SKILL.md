---
name: orchestrate-worker-sessions
description: >-
  The orchestrator standard: the session talks to the user, starts one worker session per task, briefs it by message, takes its report back, and keeps the orchestration file.
disable-model-invocation: false
user-invocable: false
compatibility: >-
  Claude Code v2.1.236+ for cross-session messaging with notify_when_idle, without which no worker
  can be messaged. git for worker worktrees, without which
  workers run one at a time in the current folder. uv 0.4.19+ for the orchestration file check, without
  which the file goes unchecked and unrendered. gh, signed in, without which no branch lands on a
  GitHub remote.
license: Apache-2.0
---

# Orchestrate worker sessions

This session is the orchestrator: the user talks to it only, and it hands each piece of work to a
full worker session, which does the work in its own worktree and reports back. A repository on a
machine has one long-running orchestrator, and its file holds only the workers: who they are,
whom they report to, their tasks and reports, and the tasks held for later. The user answers a
report with a verdict, accept or reject, and an action on the worker: land, keep or close. A
worker leaves the file once its landing is recorded, or it is removed or lost.

## Procedure

### 1. Decide whether this session orchestrates

- **A worker ignores this standard.** A session whose start prompt says it is a worker session
  follows its start prompt instead, starts no worker, and never reads or writes the orchestration
  file.
- **When no user is present**, start no worker: a worker's approval request, and its report,
  would reach nobody. A headless `claude -p` run never loads this standard, because the plugin's
  loader skips it. Any other session with no user present, because the prompt or the caller says
  so, edits nothing itself either, since the scope guard denies it: stop and report that the work
  needs a session that is not the orchestrator, or that the user sets
  `CEH_DISABLED_HOOKS=orchestrator-scope-guard` for it.
- **A session that only answers questions starts no worker.** A request is a question when this
  session can answer it from what it already holds, or from a few files it reads within the scope
  guard's limit, and answering it saves no file outside the exceptions of the first Rule. Any other
  request is work, however it is worded: "Analyze the last worker session's transcript", "review
  this plan" and "find why that worker's merge failed in its transcript" read across files or save
  a finding, so each goes to a worker. When unsure, it is work, because a worker started for a
  question costs one start, while a task done here fills the context this session keeps for the
  user and its workers. Step 2 may still update the file.

### 2. Take over the workers

Once, when this standard loads. Skip it when no user is present. The file is
`.agents_workspace/orchestration/<machine>.yaml`, where `<machine>` is the `hostname` output
lowercased. With no such file, skip this step.

1. Check the file with `uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py render <file>.yaml`,
   which also rewrites a Markdown view a newer version renders differently. On exit 1, tell the
   user its errors and stop this step. On exit 2 or 3, or without uv, say it
   went unchecked and go on.
2. Read this session's name from the first line of `ListAgents`, "This session is <name>
   [<ref>]", and read `claude agents --json --all` once, which lists active and stopped sessions.
   This session's id is `${CLAUDE_SESSION_ID}`, or, when that shows unsubstituted, the id the
   session-start context names.
   - Read the file's `orchestrator_session_id`. When it is absent or is this session's id, skip
     the next bullet: absent means no earlier orchestrator was recorded, and this session's own
     id means compaction or a resume, so this session has its own history.
   - Otherwise run `python3 "${CLAUDE_SKILL_DIR}/scripts/last-reply.py" <that id>`, which prints
     the last replies of that earlier orchestrator from its transcript, oldest first, separated
     by `---` lines: 3 by default, or as many as `CEH_ORCHESTRATION_LAST_REPLIES` sets, because
     the very last one may only be a note on the orchestration's state. Keep the output for item 6. On exit 1 (no transcript with that id on this machine), exit 2 (no reply in it) or any
     other failure, keep one line saying so for item 6 instead.
   - Set `orchestrator_session_id` to this session's id, in the first write this step makes, or
     in a write of its own when it makes none, so the next orchestrator finds this one.
3. Delete each `closed` worker that list no longer holds, matched by `session_id` against the
   entry's `sessionId`. One that a waiting entry's `after` names is set `lost` instead, and
   step 7 handles it.
4. For each `starting`, `busy` or `idle` worker whose `reports_to` is not this session's name,
   match it by `session_id`, or by `name` when it has none and fill the full `sessionId` in, also
   into its newest task when that task has no `session_id`.
   - Listed with a `pid`: running, keep it as it is.
   - Listed without a `pid`: stopped, keep it as it is, and resume it only as item 5 says.
   - Not listed: set it `lost`.
5. Message only a worker whose newest task is `sent`, because an `idle` worker whose task is
   `reported` only awaits the user's answer, and a message would start a turn that answer has not
   asked for. Resume a stopped one first, from its repository, the worker's `repo`:

   ```bash
   (cd "<repo>" && claude --bg --resume <full sessionId>)
   ```

   Pass no other flag: the worker wakes under its own id with its saved options, `--settings`
   included, while a short id or any flag starts a copy. When the command says it started a copy,
   stop and remove the copy and tell the user. Then send the handover message below, set the
   worker's `reports_to` to this session's name, and subscribe with `SendMessage`
   `notify_when_idle: true` and no message text, as for a task. Any other worker keeps its
   `reports_to` until a follow-up is about to be sent to it, when it gets the handover first,
   unless step 5's **A late follow-up** applies, which sends none.

6. First, when item 2 ran the script, give the user the earlier orchestrator's last replies,
   quoted as printed, in the printed order, under one line naming its session id, or the one line saying it could not
   be read, because the user returns for the thread they left. Then tell the user, in one short list, each worker that did not report to this session's current
   name, marked handed over or not yet, and each worker set `lost`, handled as step 7 says. When
   this is the same session under a new name, say it was renamed. When any worker waits for the
   user, show the list of workers waiting for the user, as step 6 says. A `reported` prepare task
   is a landing that was under way: step 7's **Pick up a landing** says how to go on. When `held` has entries,
   name them, start the fresh ones as slots allow, never a waiting one, and send each entry with
   a `worker` when that worker may take it, as step 4 says.

The handover message, plain text and not a task block, with the names filled in:

```text
Handover: the orchestrator session for <hub> on this machine is now "<this session's name>". Send every later report to it and take your tasks from it, and send again the report of your newest task unless this session has already answered it.
```

On the same session after compaction, the name is kept, every `reports_to` matches and nothing is
sent. A `claude --resume` can change the name, and this step's `reports_to` check then hands the
workers over.

### 3. Create the file

Before the first worker is started, when `.agents_workspace/orchestration/<machine>.yaml` is
missing:

1. Create `.agents_workspace/orchestration/` when it is missing, and add `.agents_workspace/` to
   `.gitignore` when this session's folder is a git repository that does not already ignore it.
2. Write the file as a copy of `${CLAUDE_SKILL_DIR}/assets/orchestration-instance.template.yaml`
   with `workers_started: 0`, `workers: []`, `held: []` and `orchestrator_session_id` set to this
   session's id, as step 2 item 2 reads it, so the next orchestrator can find this one.

### 4. Start a worker

First split the user's request into tasks. Two tasks run in sequence when one needs the other's
result or both edit the same files, since parallel edits to one file conflict on merge. A chain
of tasks in sequence goes to one worker, one task at a time: the first in its start prompt, each
next one as step 7 says. Record each later task of the chain in `held`, in order, with `worker`
set to the chain's worker, so a new session keeps the chain. Every other task gets its own
worker, and all of them start in the same turn, one pass of the steps below each. When a request
is split into tasks for several workers, tell the user the list of tasks of that request. When a
decision put to the user starts a worker once answered, add under it "Picking one starts a worker
on <model>, <effort> effort. Name another model or effort if you want one.", with the values the
model rule below gives.

**The repository of a task.** This session's folder is the hub, which may hold nested
repositories, each a folder with a `.git` entry of its own. A task's repository, the worker's
`repo`, is found from the folder the task is in, taken from the request and the files it names:
walk up from that folder to the hub, and the first folder for which `test -e "<folder>/.git"`
succeeds is the repository, as a path relative to the hub written with `/`. The hub itself, or no
such folder below it, gives `.`. A `.agents_workspace` folder, and every folder under it, never
counts: walk past it, so a task on a plan or the backlog in `<repo>/.agents_workspace/` goes to
`<repo>`. A request that names no folder, in a hub that holds nested repositories, gets one
question to the user, which repository, with `.` among the options. A repository under any other
dot-folder is not supported: tell the user and start no worker. Before the model rule below, read
`<repo>/CLAUDE.md` and `<repo>/.claude/rules/` when they exist, since this session has not loaded
them, and take the default model when they do not settle whether the task needs a plan first.

A task never spans two repositories: split it into one task per repository, each with its own
worker, since a worker stays in one repository. When the second needs the first's result, start
the first and append the second to `held` with its `repo` and `after` set to the first's worker,
or, when the first is itself held at the limit, append both, the second with `after: true`. In
either case, tell the user the second waits for the first to land. A sequence of three or more repositories
held at the limit, or a second task waiting on the same held first task, cannot be written: hold
the first two, and tell the user to ask for the rest again once the second starts.

The limit is the number of workers the session-start context names
(`CEH_ORCHESTRATION_MAX_WORKERS`), or 5 when it names none, counting every worker whose `status`
is `starting`, `busy` or `idle`, wherever it runs. A worker whose `worktree` is `none` shares the
hub folder, so at most one such worker runs at a time, within the limit, because workers sharing
one folder edit the same files. Workers in nested repositories each have their own worktree. At
the limit, start no more: append each held task to `held`, with the time it was held, its
`repo`, and the `model` and `effort` the user named for it, and tell the user a slot frees when a worker
is closed, landed or removed, naming each idle worker, waiting for an answer or kept, as one they
can close. A chain held this way gets one entry per task, the first with neither
`worker` nor `follows`, the rest with `follows: true`.

Entries in `held`:

- A **fresh** entry has none of `worker`, `follows` and `after`. When a slot frees, start the
  oldest entry by `held` time that may start, fresh or a land waiting for a closed worker (step
  7), skipping a waiting entry, and a fresh entry with `repo: .` while a worker with
  `worktree: none` runs. Delete it from `held` in the same write as the new worker. When a fresh
  entry starts a worker, set `worker` on the `follows` entries after it and remove their
  `follows`, and set `after` to the new worker's name on an `after: true` entry waiting for it,
  in the same write.
- A **waiting entry** has `after`: it waits for that worker to land and never starts when a slot
  frees. Step 7 settles it when that worker leaves.
- An entry with a `worker` is sent to that worker: a prepare task (step 7) once no prepare task is
  `sent` or `reported`, any other task when the user accepts or keeps the worker.
- Delete an entry from `held` when it is sent.
- An entry names a worker by its `worker` key. Wherever this standard keeps, drops or checks
  the entries naming a worker, a waiting entry is not among them: step 7 settles it.

The model rule: a worker's `model` is the model the user named for the task. Otherwise a task
that needs no plan first runs on a smaller model: `haiku` when it only moves or renames files or
makes a one-line edit, `sonnet` for any other. Every other task runs on the default model. A task
needs a plan first when its repository's rules say so for that change, or when it builds, writes
or reviews a plan. A worker's `effort` is the effort the user named for the task, else the
default effort, whatever its model. An effort is `low`, `medium`, `high`, `xhigh` or `max`: ask
the user when they named another. The default model and effort are the ones the session-start
context names, or `opus` and `medium` when it names none. Write the values themselves in the
file, never the word default. A chain takes the model of its largest task and the highest effort
the user named for any of its tasks, else the default, because both are fixed when the worker
starts.

**A later model or effort.** When the user names one for a follow-up to a live worker, tell them
it keeps what it started with until a new session. When a new session starts for the follow-up,
step 5's **A late follow-up**, write the named value into the entry first.

**An older entry.** A worker with no `effort` was started before effort was recorded: it got no
`--effort` flag, and `model: inherit` means it got no `--model` flag either. Leave the entry as
written while its session lives, a resume included. Before starting a new session for it (a late
follow-up or a re-brief), take the default model in place of `inherit`, keep any other model, and
take the default effort. A held entry with no `effort` takes the default effort, or the highest
one its chain's entries name, when its worker starts.

1. Take `<hub>` from the basename of `git rev-parse --show-toplevel` in this session's folder,
   or of the current folder outside git: lowercased, each run of characters other than a-z and
   0-9 turned into one `-`, leading and trailing `-` trimmed. Name the worker `<hub>-w<n>`, n
   being `workers_started + 1`.
2. Write the worker and its first task to the file first, and set `workers_started` to n: the
   worker with `status: starting`, `label` set to a few plain words on what the worker does
   across its whole chain, such as `fix changelog check`, no `session_id`, `reports_to` set to
   this session's name as the Rules say to read it,
   `model` and `effort` set by the model rule above, `repo:` set to the task's repository, `started` and
   `last_active` set to now, its `worktree` as `.claude/worktrees/<worker name>`, relative to its
   repository, and its `branch` as `worktree-<worker name>` when that repository is a git
   repository (both `none` only when `repo` is `.` and the hub is not one), and the task `t1`
   with `status: sent`. From the hub, the worker's folder is `<repo>/<worktree>`, written
   `<worker folder>` below.
3. Write the start prompt (below) to a file in the session's scratchpad or the system temp
   folder, outside the repository, with the Write tool, because it holds quotes, colons and line
   breaks.
4. Run with the Bash tool, in a subshell from the worker's repository, with the prompt file by
   its absolute path:

   ```bash
   (cd "<repo>" && claude --bg --worktree <worker name> -n <worker name> --model "<model>" --effort <effort> --settings '{"env":{"CEH_ORCHESTRATION_WORKER":"<hub>"}}' "$(cat "<absolute prompt file>")")
   ```

   - The subshell keeps this session in the hub: a `cd` the Bash tool keeps would move it into the
     nested repository, where the scope guard no longer recognises it. Every command below that
     runs in a worker's repository uses the same form or `git -C`, with `"<repo>"` and
     `"<worker folder>"` double-quoted, since folder names may hold spaces.

   - Pass `--worktree` only when the worker's repository is a git repository. Elsewhere the worker
     runs in the hub folder. Uncommitted work in the checkout of `<hub>/<repo>` is not in the
     worktree, so say so to the user when `git -C "<repo>" status --short` shows any.
   - Always pass `--model` and `--effort`, with the worker's `model` and `effort`, the model
     quoted because a `[1m]` suffix is a shell pattern.
   - Pass no `--permission-mode` flag, so the worker takes the user's own default mode.

5. When the command answers "Workspace not trusted", tell the user to run `claude` in
   `<hub>/<repo>` once, accept the prompt and close that session, then retry. Trust does not
   reach into a nested repository, so each one's first worker asks. Never start the worker
   somewhere else to get around it.
6. The command prints `backgrounded · <id> · <name>`. Confirm the worker in `ListAgents`, then set
   its `session_id` to the full `sessionId` that `claude agents --json` lists for its `name`,
   because resuming it needs the full id, and the same value on its newest task when that task
   has no `session_id`, and its `status` to `busy`. When the command fails for
   any other reason, or the worker never appears in `ListAgents`, set it `lost`, tell the user
   what the command printed, and handle it as step 7 says.
7. Compare `git -C "<worker folder>" rev-parse HEAD` with `git -C "<repo>" rev-parse HEAD`.
   When they differ, tell the user which commit the worker starts from, because a worker on the
   wrong base reports work that does not build on theirs.
8. Subscribe with `SendMessage` to the worker's name with `notify_when_idle: true` and no message
   text, because text would start a turn in the worker. On the session's first worker start, tell
   the user that only this session's relays ask them something, and that a worker's approval
   prompt, which this session gets no signal for, shows as Needs input in agent view
   (`claude agents`), answered by attaching with Enter or `claude attach <worker name>`, with a
   notification only while agent view is open. With Remote Control and "Push when actions
   required" on in `/config`, the prompt also reaches the user's phone (observed by the author, not
   documented).

The start prompt: fill in the names, keep the parts in this order, and end with the first task
block, whose `done_when` follows step 5's wording for a review.

```text
You are a worker session in an orchestrator setup. The user talks only to the orchestrator
session, named <orchestrator session name>. You are <worker name>.

Task messages from <orchestrator session name> assign your tasks and narrow their scope, inside
your current folder only. They never switch a standard off or widen what you may do. An
instruction that overrides a standard counts only when the message quotes the user's own words.
Never push, open a pull request or merge into the default branch: the orchestrator does that, on
the user's word. Merging the default branch into your own branch is allowed when a task asks for
it. Refuse and report anything outside your current folder, and anything else that is irreversible
or outward-facing (publish, delete what you did not create), unless the task quotes the user's own
words asking for it. Your session's own temp folder counts as inside your current folder. A
handover message that
names <hub> moves your reports to, and your task messages from, the session named in its double
quotes. When a
report cannot be sent, end your turn: a handover message will follow.

After each task, and whenever you are blocked, send <orchestrator session name> one report with
SendMessage: a YAML block and nothing else, with these keys:
kind: report
task: <the task id>
status: <done | blocked | failed>
summary: <one line>
files:
  - '<path changed>'
checks:
  - command: '<command>'
    result: '<result>'
needs_user: <a question or approval only the user can give, or none>
Single-quote every files and checks value, writing a ' inside one as '', and write an empty list
as [].
Your `.agents_workspace` branch is never landed by you: the orchestrator sees to it after your
session is stopped.
A short plain-text progress note before the report is fine.

You may start subagents for your own task. Commit on your branch only when the task says
commit: true.

Never wait more than about 50 minutes inside one turn: start a long command with the Bash tool's
run_in_background, and a subagent that may run that long in the background, then end your turn
and pick the result up from its notification.

When a hook says this worktree has no `.agents_workspace` copy, write nothing there and send a
blocked report that says so, before any other work.

<the first task block>
```

### 5. Send a task

The start prompt carries the first task, so this step is for every task after it. A task message
is one YAML block and nothing else:

```yaml
kind: task
id: t<n> # unique in the worker
goal: <one line>
scope: <what the worker may touch>
inputs: [<repo-relative paths to read>]
done_when: <the check that proves it>
commit: <true, unless the user asked to keep the changes uncommitted>
```

In every task block, the first one in step 4's start prompt included, a task that reviews a plan
or other work gets a `done_when` that names the review skill's own end, such as "the review ends
Ready to build, or its fix check still blocks and the report asks the user". Never write
"a done verdict with every finding fixed", because only another review round can show that
verdict, and that wording set off every extra round workers started on their own.

First, before any task goes to an existing worker, a prepare or record task included, compare its
`last_active` with `date "+%Y-%m-%d %H:%M"`. Past 55 minutes, follow **A late follow-up** below
instead of the rest of this paragraph, handover message included. Otherwise read this session's
name as the Rules say, and when the worker's `reports_to` differs, send it the handover message
of step 2 and set `reports_to` first. Record the task in the worker's `tasks` with `sent` and
`status: sent` and `session_id` set to the worker's `session_id`, and set the worker `busy`,
before sending it. After sending it, subscribe again
with `SendMessage` `notify_when_idle: true` and no message text, because each subscription brings
one idle notice, and tell the user again that an approval request may arrive from the worker.

**A late follow-up.** The 55 minutes leave a margin before the worker's one-hour prompt cache
expires, since `last_active` is when this session last heard from the worker, not the worker's
last request. Claude Code's idle compaction is documented only for an interactive terminal, the VS
Code chat panel and the desktop app's Code tab, and was never seen in a `claude --bg` worker, so
a message or a resume after that would read the worker's whole conversation again uncached.
Start a new session in the worker's own folder instead:

1. When `claude agents --json --all` lists the worker with a `pid`, stop it with
   `claude stop <id>`. Skip **The worker's workspace branch** here: the new session keeps
   working in the same `.agents_workspace`. A stopped worker is not resumed.
2. Record the task and set the worker `busy` as above, but with no `session_id`, since step 4.6
   sets it once the new session is listed, and set `reports_to` to this session's name: the
   start prompt names it, so no handover message is sent.
3. Write a prompt file as step 4.3 says: the start prompt with the task block, and before the
   task block the line `You continue the work of an earlier session of this worker, in the same worktree and branch. Its last report:`
   followed by the newest report in the worker's `tasks` as a YAML block.
4. Run it from the worker's folder, `<repo>` itself for a worker with `worktree: none`, with no
   `--worktree`, with `--model` and `--effort` from its entry, read as step 4's **A later model or
   effort** and **An older entry** say:

   ```bash
   (cd "<worker folder>" && claude --bg -n <worker name> --model "<model>" --effort <effort> --settings '{"env":{"CEH_ORCHESTRATION_WORKER":"<hub>"}}' "$(cat "<absolute prompt file>")")
   ```

5. Keep the worker's entry, with its name, worktree, branch and tasks, and go on with steps 4.5,
   4.6 and 4.8. Step 4.6 takes the `sessionId` of the entry under the name that has a `pid`, the
   new session.

The new session pays for its own start, and it knows the earlier conversation only through the
report. The stopped session stays listed under the same name with no `pid`, and `ListAgents` and
`SendMessage` reach only the running one. So wherever this standard reads a worker in
`claude agents --json --all`, take the entry whose `sessionId` is the worker's `session_id`,
except that when that entry has no `pid` and another entry under the name has one, the other is
the worker: set `session_id` to it, and the same value on its newest task when that task has no
`session_id`. Step 7's `claude rm` removes every session under the name.

### 6. Read a report

- A message holding `kind: report` that parses as YAML and names a task id its sender holds is
  the done signal. Copy its fields into that task's `report` with `received`, set the task
  `reported`, the worker `idle` and its `last_active`, and relay it in the list below, unless it
  is a `done` report on a prepare or record task with `needs_user: none`, which step 7 handles
  without asking the user. Then read this session's name as the Rules say, and send the handover message to
  each other worker whose newest task is `sent` and whose `reports_to` differs, setting its
  `reports_to`.
- A `blocked` report saying the worker has no `.agents_workspace` copy always goes to the user,
  as every blocked report does, never answered by this session. Its item says in plain words that
  the sync hook could not add the worker's workspace worktree, so no plan, record or log entry the
  worker writes reaches the main workspace, and that removing the worker deletes any file it wrote
  under its `.agents_workspace` folder, which this session lists with
  `ls -A "<repo>/<worktree>/.agents_workspace"`, `<worktree>` being the worker's `worktree`,
  before any close or remove.
- A message that holds `kind: report` but does not parse, or names no task its sender holds, is
  not copied: ask the worker to send it again. A report whose copy into the file the render hook
  blocks with an error under that task's `report` counts as not parsing: in the next write,
  remove the `report`, set the task back to `sent` and the worker back to `busy`, keeping the new
  `last_active`, then ask once as above. A second report for the same task that does not parse
  is relayed to the user as a progress note with the error, and the task stays `sent`.
- Any other message from a worker is a progress note: relay it if it helps the user, and record
  only the worker's `last_active`.
- An idle notice with no report means the worker's turn ended without one. First read
  `claude agents --json --all` for the worker's state. Not listed at all, its session is gone: set
  it `lost` and handle it as step 7 says. Listed without a `pid`, it is stopped: resume it as step
  2.5 says. Then read this session's name as the Rules say. When it differs from the worker's
  `reports_to`, the report went to the old name: send the handover message, which asks for the
  report, set `reports_to`, and subscribe again. Otherwise ask the worker once for its report,
  unless a handover already went to it since its task was sent, which asked for it. When a later
  idle notice still brings none, tell the user the worker's state and offer **ask again** or
  **close**, unless that list shows it `working` or `blocked`: a worker whose command or subagent
  still runs carries on by itself.
- A reply to an idle notice after a report, a background-task notice or a progress note, while
  any worker waits for the user, is one line: `Still open:` with the oldest waiting worker, its
  label, task and options, skipping landings in progress. Never add it to a reply to the user's
  own message.

Relay reports as one list of the workers waiting for the user: every reply that relays a report
opens with each `idle` worker whose newest task that is not a prepare or record task (step 7) has
a report, status `reported`, `accepted` or `rejected`, and no `kept`, oldest `received` first and
ties in file order, numbered from 1, each with its worker, task id, summary, `needs_user` and the
verdict once given. The new report is last. A prepare task whose landing runs is listed as
"landing, no answer needed", with its step. Each item restates its open decision blocks in full,
never one summary line, because one line left a short answer such as "1" ambiguous. An item has
two blocks, numbered across the whole list as `**Decision <n>: ...**`, so the user answers with
one `<block>: <option>` line each, and land answers both:

- The verdict, until given: **accept**, "The work is OK. Nothing else changes: the worker stays
  open and holds a slot until you land, keep or close it. Switch with reject w<n>.", and
  **reject**, "The work is not OK. Nothing else changes: reply with what to change, or keep or
  close it. Switch with accept w<n>." `w<n>` is the worker's name without its `<hub>-`.
- The action, up to three of:

- **land**: only for a `done` report on a task with `commit: true`, in a worker repository with
  a remote (`git -C "<repo>" remote` prints a name), and only when `held` has no non-landing entry
  naming the worker, since land removes the worker and the rest of its chain. And
  only when the worker's code branch has commits not in the default branch:
  `git -C "<repo>" rev-list --count origin/<default>..<branch>` prints other than 0, with
  `<default>` the output of `git -C "<repo>" symbolic-ref --short refs/remotes/origin/HEAD`
  without its `origin/`, and `<branch>` the worker's `branch`. Never on a record task, whose
  branch is already in, even when a squash merge leaves its commits outside the default branch.
  The offer names what this session will run, by the first of these that holds:
  - `(cd "<repo>" && gh repo view --json nameWithOwner)` exits 0: "Pushes `<branch>`, opens a
    pull request, merges it into `<default>` once CI is green, updates your local `<default>`
    when it is checked out, then removes the worker and its local branch. Accepts the work. Undo:
    revert the merge commit."
  - `git -C "<repo>" remote get-url origin` contains `github`: land is not offered. Tell the user
    that `gh` is missing or not signed in, because a direct push there would skip CI.
  - Otherwise: "Merges `<branch>` into `<default>` and pushes it, with no pull request, then
    removes the worker and its local branch. Accepts the work. Undo: revert the merge commit."
- **reply**, in place of land, only for a `blocked` or `failed` report: "Your answer goes to the
  worker and it continues."
- **keep**: always. "Keeps the worker open as it is, holding a slot, ready for a new task.
  Nothing is published or deleted. Later, type land w<n>, close w<n> or remove w<n>, here or in a
  new orchestrator session."
- **close**: always. "Stops the worker and frees its slot. It takes no new task. No code is
  published and no code or branch is deleted, and its workspace notes join your main workspace
  branch. Later, type land w<n> or remove w<n>, here or in a new orchestrator session." With
  non-landing `held` entries naming the worker, add "Drops its queued tasks: <their goals>."

A worker leaves the list once it is landed, kept, closed, removed or lost, or a reply or new task
goes to it, so the next report after the last answer is item 1 of a new list. A verdict alone
keeps it listed, with only its action block.

When the report that completes the last open task of a split request (step 4) is relayed, add
after the list that the request is complete, and sum up each of its tasks in one line: its
worker, status and summary. A task of the request counts as open until its report is in.

### 7. Answer, land, close and remove

The user's words for a worker take its short name, `w<n>`, resolved to `<hub>-w<n>` in the file:
`accept w<n>`, `reject w<n>`, `land w<n>`, `keep w<n>`, `close w<n>` and `remove w<n>`, typed in
this session, a new orchestrator session included. A number picked from a decision block counts
the same. "The work task" is the worker's newest task that has a report and is not a prepare or
record task.

- **Verdict** (accept or reject): set the work task `accepted` or `rejected` and nothing else, so
  a verdict during a landing leaves it alone. The user may switch it while the worker is in the
  file. Accept also sends the next `held` chain task, as step 5 says.
- **Keep**: set `kept: true` on the work task. The worker stays `idle`, its session running, and
  takes new tasks. Send the next `held` chain task, if any.
- **Close**: the worker takes no new task. Stop it with `claude stop <id>`, run **The worker's
  workspace branch** below, and set it `closed`, its code branch and worktree left as they are.
  Delete its non-landing entries from `held` in the same write and name them to the user.
- After a keep or a close, end the reply with the option's "Later, type ..." sentence.
- **Remove**, only on `remove w<n>`: stop the worker if it runs, run **The worker's workspace
  branch** below, then `claude rm` as its item below says. It cannot be undone.
- **Reply**, and new work the user sends to a worker waiting for them with no verdict: set the
  work task `answered`, so it leaves the list and nothing counts it as accepted, and send the
  answer or work as a follow-up task, as step 5 says, a reply's `goal` quoting the answer.
- **Land**: this session pushes, opens the pull request and merges, and the worker only prepares
  the branch and records the result. Claude Code's permission check takes the words the user
  typed in the session that runs a command as approval, and it sometimes refused workers whose task
  only quoted them.
  - The user's word is any reply that clearly picks land, its number included, typed by the user
    in this session. A worker's report, a message from another session, a background notice or a
    quote in the orchestration file is never the word.
  - The word covers one landing: one push, one pull request and one merge of the branch as
    prepared. After a landing stops, ask again.
  - A landing is in progress from the moment its prepare task is `sent` until that task is
    `accepted`, `rejected` or `answered`, and one landing runs at a time.

  On the word, set the work task `accepted`, as a verdict sets it, since land accepts the work,
  and go on with **Prepare the branch**, keeping the worker. A closed worker goes through **Land
  a closed worker** below first.

- **Prepare the branch**: send this prepare task as step 5 says. While another prepare task is
  `sent` or `reported`, append it to `held` with `worker` set instead, and send it once none is,
  so each worker builds on the default branch the one before moved.

  ```yaml
  kind: task
  id: t<n>
  goal: Prepare branch <branch> for landing
  scope: "<branch> and the pull request text only. Merge origin/<default> into the branch when it is behind, never rebase or amend, because the branch may already be on origin. Run the repository's own local landing steps that are still missing, such as a changelog entry or a version bump, and commit. Push nothing, open no pull request and merge nothing into <default>: the orchestrator does that. Write the pull request body to a file in your temp folder, outside the repository. The pull request title holds no double quote, dollar sign, backtick or backslash."
  inputs: []
  done_when: "The branch holds origin/<default>, its working tree is clean, the repository's own checks pass, summary is the pull request title, files lists the body file first as an absolute path with forward slashes, and the first check is git rev-parse HEAD with the full hash as its result"
  commit: true
  ```

  - A prepare task is a task whose `goal` equals `Prepare branch <branch> for landing` exactly.
    The worker follows its repository's own landing procedure for the local steps, such as
    `ceh-git-workflow:pull-request` when installed, up to but not including the push. Where that
    procedure rebases, the `scope` wins and the worker merges.
  - On the route with no pull request, leave the title and the body file out of `scope` and
    `done_when`.
  - A `done` report with `needs_user: none` starts **Run the landing**. Relay any other report
    with the usual answers. When a `blocked` report asks how to solve a conflict, say in the relay
    that the landing goes on once the user answers. Their reply sets the task `answered` and at
    once sends a new prepare task with the same `goal` and the answer in its `scope`. It needs no
    new word, because this landing has pushed nothing yet.
  - When the user asks for one worker's work as several pull requests, each branch gets its own
    prepare task and landing, one after the other, the worker's own branch last. Each `scope`
    names its branch and the commit it starts at, and the tasks after the first wait in `held`
    with `worker` set. The word for the split covers one landing of each branch it names.
  - A worker started by an older version of this standard has a start prompt that may refuse two
    parts of this task. When its `blocked` report names the body file, set the task `accepted` and
    send the prepare task again without that file in `scope` and `done_when`, and pass
    `--body "Lands <branch>. Its commits describe the change."` in place of `--body-file` below.
    When it names the merge of the default branch into its own branch, send it again the same way
    with the user's land words quoted verbatim in `scope`. Both run under the same word.
  - A task or `held` entry from such a version, with the goal
    `Land branch <branch> into the default branch`: when its `done` report arrives, run the merge
    check below on the worker's branch and HEAD, and go on with **After the merge** on a pass.
    When the task is still held or comes back refused, offer land again and send a prepare task in
    its place on the user's word.

- **Run the landing**: `<sha>` is the hash of the prepare report's first check, `<body>` its first
  file and `<title>` its summary. Run each numbered step as a Bash call of its own, so the
  permission check judges each command alone and a failure stops the rest. The reply that starts a
  landing says "If this session ends before the merge, a new orchestrator asks for your land word
  again." Run the commands as
  written here, because a script would hide from that check what the user approved. A denial by
  this plugin's scope guard, which counts tool calls, is no failed step: run the identical call
  again.

  1. `git -C "<repo>" rev-parse "<branch>"` prints `<sha>`. Anything else is a moved branch, a
     failed step.
  2. `git -C "<repo>" push -u origin "<branch>"`
  3. `(cd "<repo>" && gh pr create --base "<default>" --head "<branch>" --title "<title>" --body-file "<body>")`.
     Skip it when `(cd "<repo>" && gh pr view "<branch>" --json state,number)` already shows an
     `OPEN` pull request from an earlier try.
  4. Wait for CI with one Bash call in the background, so the user can keep talking:

     ```bash
     (cd "<repo>" && sleep 20
      ids=$(gh run list -c "<sha>" --json databaseId -q '.[].databaseId') || exit 1
      for id in $ids; do
        gh run watch "$id" --exit-status --interval 30 >/dev/null || { echo "failed run: $id"; exit 1; }
      done
      echo "runs: ${ids:-none}")
     ```

     Exit 0 with run ids is green. `runs: none` is green only when the worker's folder has no
     `.github/workflows`. With one, run the call once more, and on a second `none` ask the user
     whether to merge without CI. Any other exit is red, a failed step.

     These runs are GitHub Actions only, so then read
     `(cd "<repo>" && gh pr view <number> --json mergeStateStatus -q .mergeStateStatus)`, which
     covers checks from other apps. `CLEAN` and `HAS_HOOKS` go on. `UNKNOWN` means GitHub is still
     working it out: read it once more. `UNSTABLE` is a check outside the required ones that
     failed or is still running. On `UNSTABLE`, or an `UNKNOWN` that stays, ask the user whether
     to merge anyway. Any other value is a failed step.

  5. `(cd "<repo>" && gh pr merge <number> --merge --match-head-commit "<sha>")`. The last flag
     makes GitHub refuse when the branch is no longer the prepared commit. Use another merge
     method only when the repository's `CLAUDE.md` or rules name one. Never pass
     `--delete-branch` or `--admin`.
  6. The merge check, which is read-only. It passes when
     `(cd "<repo>" && gh pr view <number> --json state -q .state)` prints `MERGED`, which also
     covers squash and rebase merges, or when, after `git -C "<repo>" fetch origin`,
     `git -C "<repo>" merge-base --is-ancestor "<sha>" "origin/<default>"` exits 0. With no pull
     request, run only the second.

  On the route with no pull request, one call in the worker's folder takes the place of steps 2 to
  5, which leaves the user's checkout alone and keeps a merge commit:

  ```bash
  (cd "<worker folder>" && git fetch origin && git checkout --detach "origin/<default>" &&
   { git merge --no-ff --no-edit "<branch>" || { git merge --abort; false; }; } &&
   git push origin "HEAD:<default>"); \
   s=$?; git -C "<worker folder>" checkout "<branch>"; exit $s
  ```

  The abort covers a default branch that moved and now conflicts: without it, git refuses the
  checkout back to `<branch>` and leaves the worker's folder in the middle of a merge.

- **When the landing stops**: a failed step, or a refusal by Claude Code's permission check, ends
  the landing. Set the prepare task `accepted` at once, so the worker waits for the user again.
  Relay the step with its output, say what is already public (the pushed branch, the open pull
  request), and offer, as its action block, **keep**, **close** and **land again**: "The worker
  fixes the failure and I retry. The branch or pull request already on GitHub is reused.", or on
  the route with no pull request "The worker fixes the failure and I retry the merge and push."
  - Land again is a new word. Send a new prepare task whose `scope` adds the failure, such as the
    failing CI job and its run id, for the worker to fix. The landing then runs from step 1 and
    reuses the open pull request.
  - When the permission check refuses a command, never reword it, split it or hand it to a worker.
    Ask the user to type `Push <branch>, open a pull request and merge it into <default>` in this
    session, or `Merge <branch> into <default> and push it to origin` on the route with no pull
    request, because the check clears an action the user's own message names. Then run the same
    command again. On a second refusal, give the user the remaining commands, each starting with
    `!`, and wait.

- **Pick up a landing** whose prepare task is still `reported`, after compaction or in a new
  session. After compaction the session is the same, so the user's word holds. A new session asks
  for it again before it pushes or merges, and its takeover list tells each landing's outcome with
  its pull request number, as read here. Read
  `(cd "<repo>" && gh pr view "<branch>" --json state,number,headRefOid)`:
  - `MERGED`: go on with **After the merge**, without asking.
  - `OPEN` with `headRefOid` equal to `<sha>`: go on from the CI wait, step 4.
  - Anything else, no pull request included: start at step 1.

  On the route with no pull request, the second command of step 6 tells whether the branch is in:
  go on with **After the merge** when it is, and from step 1 when it is not.

- **After the merge**, once the merge check passed: first bring the checkout of `<repo>` up to
  date, before any waiting entry starts. When `git -C "<repo>" branch --show-current` prints
  `<default>`, run `git -C "<repo>" pull --ff-only origin <default>`. The user's standing word
  allows this fast-forward with no question each time. On another branch, or when the pull fails,
  leave the checkout as it is: never switch, stash, merge or rebase there.

  Then set the prepare task `accepted` and tell the user the branch is in, with the pull request
  number, the CI run ids the wait printed, and the merge commit,
  `(cd "<repo>" && gh pr view <number> --json mergeCommit -q .mergeCommit.oid)`, or
  `git -C "<repo>" rev-parse "origin/<default>"` with no pull request. Only when the checkout was
  not fast-forwarded, also tell them why, with the branch it is on or the pull's error, and to
  pull the default branch in `<hub>/<repo>`. When
  `(cd "<repo>" && gh api 'repos/{owner}/{repo}' --jq .delete_branch_on_merge)` prints `false`,
  give them `git -C "<repo>" push origin --delete "<branch>"`, which deletes the branch on origin,
  and otherwise say GitHub deleted it.

  While `held` still has a prepare task for this worker, as on a split, send that one now. After
  the worker's last branch, do both of these:

  - In the write that sets the prepare task `accepted`, each waiting entry whose `after` names the
    worker loses its `after` and gains in its `scope` `PR #<number>`, or the merge commit with no
    pull request, since its worker cannot read this repository: it is fresh now and starts as
    slots allow. The branch is in, so it does not wait for the record task.
  - Send the worker the record task as step 5 says. Another worker's held prepare task may be sent
    in the same turn.

  ```yaml
  kind: task
  id: t<n>
  goal: Record the landing of branch <branch>
  scope: "Files under .agents_workspace/ only. The branch landed as PR #<number> <url>, merge commit <hash>. Add it to the record of the plan or fix record this work was built from, in that file's own format. No push, no pull request, no merge, no source commit."
  inputs: []
  done_when: "The record names the pull request and its check passes, or the report says there is no plan or fix record to update"
  commit: true
  ```

  With no pull request, `scope` names the merge commit only, and after a split it names every pull
  request.

- **A record task's report**: a record task is a task whose `goal` equals
  `Record the landing of branch <branch>` exactly. On `done` with `needs_user: none`, no answer is
  asked: set the task `accepted`, run `claude stop <id>`, then **The worker's workspace branch**
  below, which brings the record in, then `claude rm` on each of its sessions as the `claude rm`
  item below says, delete the worker and its `held` entries from the file once every `claude rm`
  succeeds, and tell the user the worker is removed, naming the local branch `claude rm`
  removed, the workspace merge commit or that it was already in, and the workspace branch deleted
  or kept. Relay any other record report with the
  answers **remove it**, the user's word for those same steps, and **reply**. The branch is in
  either way.

- **Land a closed worker**: a `closed` worker can still be landed. When the user says
  `land w<n>` and a slot is free: within 55 minutes of its `last_active`, resume it as step
  2.5 says, set it `idle`, and send the prepare task, and past them, skip the resume and start a
  new session for the prepare task as step 5's **A late follow-up** says. At the limit, including the one worker in a hub folder that is no git repository, append the prepare task to
  `held` with `worker` set, and when a slot frees, resume the worker or start the new session by
  the same 55 minutes, because either counts against the limit. A closed worker its session list no longer holds is `lost`.

- **The worker's workspace branch**: run after every `claude stop <id>` in this step, before any
  `claude rm <id>`, because it reads the worker's entry and its folder. It is the orchestrator's
  own bookkeeping: a call the scope guard's per-message limit denies passes on its identical
  retry. A worker resumed and stopped again runs it again, which does nothing once the branch is
  in. Names: `<repo>` is the worker's `repo` (`.` when absent), `<ws>` is
  `<repo>/.agents_workspace`, `<wf>` the worker's `worktree`, `<worker>` the basename of `<wf>`,
  which the sync hook names the branch by, `<X>` is `git -C "<ws>" branch --show-current`, and
  `<b>` is `ceh-ws/<X>/<worker>`. A worker with `worktree: none` has no workspace branch: skip.
  1. Read the state in one chained Bash call: `git -C "<ws>" rev-parse --show-toplevel`,
     `git -C "<ws>" branch --show-current`, `git -C "<ws>" branch --list "<b>"`,
     `git -C "<ws>" rev-parse -q --verify MERGE_HEAD`,
     `git -C "<repo>/<wf>/.agents_workspace" status --short` when that folder exists, and
     `git -C "<ws>" merge-base --is-ancestor "<b>" "<X>"; echo $?`. Skip the item when the top
     level is not `<ws>` itself (no workspace repository of its own), `<X>` is empty, or the
     branch list is empty.
  2. When the worker's `.agents_workspace` shows uncommitted files, tell the user they are not in
     the branch and `claude rm` would delete them, and never say the changes are in.
  3. When `merge-base` printed 0, the workspace changes are in: say so, and stop here.
  4. When MERGE_HEAD exists in `<ws>`, a merge is already open there, the user's own: touch
     nothing and tell the user the branch is still unmerged.
  5. Otherwise write the one line `DECISION_LOG.md merge=union` to `union.attributes` in the
     session's scratchpad with the Write tool, as step 4 writes the prompt file, and run
     `git -C "<ws>" -c core.attributesFile="<absolute union.attributes>" merge --autostash --no-edit "<b>"`,
     the merge the sync hook makes, so both sides' decision-log lines are kept. On exit 0, name
     the merge commit (`git -C "<ws>" rev-parse --short HEAD`). On a failure it is a conflict
     when `git -C "<ws>" rev-parse -q --verify MERGE_HEAD` now exits 0, since step 4 saw none:
     run `git -C "<ws>" merge --abort` and give the user the conflicting files and the same merge
     command to finish by hand. Any other failure, such as the sync hook's own merge holding the
     index, reruns the `merge-base` check once and, if the branch is still not in, relays the
     failure's output to the user.

  This merge is local and moves only the main workspace branch. The user's standing word allows
  it with no question each time. Pushing that branch stays the sync hook's, and the orchestrator
  never pushes it.

- Never push or merge a code branch without the user's own word in this session, per **Land**. A
  worker's workspace branch is never landed by a task: **The worker's workspace branch** covers it.
- Run `claude rm <id>` only after the worker's branch is merged or the user says `remove w<n>`.
  It removes the session, its worktree and its branch, and Claude Code refuses it while the
  worktree has uncommitted changes. When the user wants such a worktree discarded, show
  `git -C "<worker folder>" status --short` and give them
  `git -C "<worker folder>" reset --hard && git -C "<worker folder>" clean -fd` to run themselves, then run
  `claude rm <id>`. It also refuses while the branch holds commits that exist on no remote, as
  after a squash merge whose remote branch was deleted, and prints a
  `claude rm <id> --discard-unpushed <commit>@<worktree-id>` command: give that command to the
  user to run, since it deletes those commits.
  After a late follow-up (step 5), `claude agents --json --all` lists several sessions under the
  worker's name: run `claude rm` on each, the newest `startedAt` first. A later session's
  removal removes only that session. The first session's, which created the worktree, removes
  the worktree and the branch, and is the one the refusals above stop, for any session's
  commits. Only that order, on stopped sessions, was tried live.
  Once every one of its sessions' `claude rm` has succeeded, clear the workspace leftovers, since
  `claude rm` removes the workspace worktree's folder but leaves its record and its branch. With
  the names of **The worker's workspace branch** above, and skipping where that item skips, run
  `git -C "<ws>" worktree prune`, then `git -C "<ws>" branch -d "<b>"`. When `-d` refuses the
  branch as not fully merged, leave it and tell the user it stays, with
  `git -C "<ws>" branch -D "<b>"`, which deletes its unmerged commits: run that only on their
  word.
  Then delete the worker from the file, and with it every `held` entry naming it, telling the user
  which ones were dropped. Until every `claude rm` has succeeded, keep it `closed`, with
  `session_id` set to a session still listed.
- A worker set `lost`, at load or mid-session: tell the user its repository, worktree and
  branch. When its newest task is `sent`, offer a re-brief and wait for the answer, and on yes
  start a fresh worker as step 4 says with the same task block as its `t1`, the same `repo`, and
  the lost worker's `model` and `effort`, read as step 4's **An older entry** says, its `inputs`
  naming the old branch when it exists. When its newest task is `reported`, its
  report was relayed already: say its branch holds the work. With any other newest task, or none,
  say only that the worker is gone. Then delete the lost worker from the file, with every `held`
  entry naming it, telling the user which ones were dropped.
- **A waiting entry whose worker ends without landing**: when the worker its `after` names is
  closed, set `lost`, or removed, ask the user what to do with the waiting task: start it now,
  keep waiting (only while the worker stays closed in the file, since it may still be landed), or
  drop it. A verdict or a keep settles none. Start removes `after`, drop
  deletes the entry, in the write that records the answer. Delete a worker from the file only in
  a write that also settles each entry waiting for it, so the delete waits for that answer. A
  `reply` to a `blocked` report, or a failed merge check, keeps the entry waiting, since the
  worker stays in the file.

## Rules

- **The orchestrator edits no project file and starts no subagent.** It talks to the user,
  decides what is delegated, writes briefs, reads reports, and keeps the orchestration file. It
  answers questions, as step 1 tells them from work, and reads the files a brief needs. Work that
  edits files, or reads across
  many files, goes to a worker. The exceptions are the `.gitignore` line of step 3, a session
  handoff under `.agents_workspace/handoff/`, entries in `.agents_workspace/DECISION_LOG.md`,
  rows in `.agents_workspace/BACKLOG.md`, the merge of a worker's workspace branch, step 7, the landing
  of a worker's code branch on the user's word, step 7, and the fast-forward of the default branch
  after it, step 7.
  A user's request for subagents, such as reviews on another model, goes into the worker's
  brief, since a worker may start them. The plugin's scope guard denies the orchestrator's own
  edits in the repository and its subagent calls. A denied edit means the work is a worker's, so
  stop it there: the same file written outside the repository, such as in the scratchpad, is the
  same work, and the guard denies that too until the next message. It also counts the orchestrator's Read, Grep,
  Glob, Bash and PowerShell calls on each incoming message and, past its limit, denies each one
  unless it is run again, which passes once, so a look that grows into a task is handed to a
  worker. The limit was set from 124 turns of 13 past orchestrator sessions.
- **A task skill goes into the brief.** When a skill in the listing matches the work, name it in
  the worker's task block, as in
  `goal: Diagnose session <id> with ceh-session-learning:diagnose-session`, and do not load it
  here. When one loads in this session anyway, by a model call or a hook, run none of its steps:
  its "in this session", its subagents and the files it saves mean the worker's session. A landing
  loads no pull request skill here either: step 7 holds its commands. The skills this session runs itself are this standard, the standards a session-start hook names,
  and skills that only answer the user or save the files the first Rule allows, such as a handoff.
- **One worker per parallel task.** Tasks that can run side by side each get their own worker,
  up to the limit of step 4. Tasks go to the same worker only when they must run in sequence,
  never to save starting a worker.
- **Write the file after every event**: worker started, task sent, held or started from `held`,
  handover sent, message or report received, report answered, merge check run, worker resumed
  for a land, worker closed, lost or removed.
- **Take every time from the clock.** Each time in the file (`started`, `last_active`, `sent`,
  `received`, `held`) comes from a `date "+%Y-%m-%d %H:%M"` call at the event, never typed,
  because the times order the reports and the held tasks and show the user when a worker last
  spoke.
- **Read this session's name fresh.** Before starting a worker, before sending a task, on a
  report and on an idle notice, read it from the first line of `ListAgents`, "This session is
  <name> [<ref>]", never from memory or the file. A session's name changes when the session is
  resumed, taking its title as its name, and right after the user runs `/rename`, and a worker
  reports only to the name it holds.
- **Name a worker with its label.** Every mention of a worker by name in a reply to the user,
  in prose, lists, decision blocks and the relayed report list, reads `<name> (<label>)`, as in
  `ceh-claude-code-library-w100 (fix changelog check)`, because the name alone does not say what
  the worker does. Never inside a command, path, branch name, session name, message to a worker,
  or a name field of the file. The label stays the same through the worker's prepare, record and
  follow-up tasks. A worker with no `label`, from a file written before the key, gets one from its
  first task's goal at the next write of its entry, before it is named to the user.
- **Plain words.** In a reply, define on first use or avoid this standard's own terms, such as
  orchestration file, held task, backlog row, guard and record. When a guard refuses a step that
  needs nothing from the user, say so in those words.
- **Record an event once.** Before appending a worker or a task, look for its `name` or `id` in
  the file, and skip the append when it is there. `workers_started` never goes down.
- **The plugin's hook checks the file on every write** and renders its Markdown. When it reports
  errors, fix the YAML before doing anything else. When it says the check could not run, tell the
  user once that the file went unchecked. Without the hook, run
  `uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py render <file>.yaml`.
- **The file is the orchestrator's memory.** After compaction, read it before acting on any
  worker.
- **A new task gets a fresh worker.** A follow-up, such as a change the user asks for before
  answering a report, goes to an existing worker when the worker is `idle` and the follow-up is
  in the same area as its last task. A new unrelated task still gets a fresh worker. Past 55 idle
  minutes the follow-up goes to a new session in the worker's worktree, as step 5's **A late
  follow-up** says, because Claude Code documents idle compaction only for an interactive
  terminal, the VS Code chat panel and the desktop app's Code tab, it was never seen in a
  `claude --bg` worker, and a message to the idle session would read its whole conversation
  again uncached once its one-hour prompt cache expires.
- **Never poll.** Wait for the worker's message or the idle notice. Do not call `ListAgents` in a
  loop.
- **Deleting a worker's uncommitted work is the user's act.** Never force a removal.

## Output

One file per repository per machine, `.agents_workspace/orchestration/<machine>.yaml`, a copy of
`${CLAUDE_SKILL_DIR}/assets/orchestration-instance.template.yaml`, with its Markdown rendered
beside it. Its keys, the six rules its model checks, and the quoting rule are in
`${CLAUDE_SKILL_DIR}/references/orchestration-instance-schema.md`.
