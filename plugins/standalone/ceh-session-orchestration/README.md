# ceh-session-orchestration

Talk to one Claude Code session and let it run the others. With this plugin, the session you
start becomes an orchestrator: it starts a full worker session for each piece of work, in its own
git worktree, sends it a task, takes its report back, and, when you say land, merges the worker's
branch into the default branch and then removes the worker. A repository on a machine has one long-running orchestrator,
and every worker, task, report and held task is written to one checked file for that machine, so
the orchestrator still knows its workers after compaction or in a new session.

## Install

See [Getting started](../../../docs/GETTING_STARTED.md). No other plugin depends on this one, and
it depends on none. It needs Claude Code v2.1.236+ for cross-session messaging, git for the worker worktrees, `python3` on
`PATH` for the hooks, and `uv` to check and render the orchestration file. Landing
a branch on a GitHub remote needs `gh`, signed in, and without it land is not offered there. Without uv the agent is told once per session that the file went unchecked.
The role label needs a Claude Code build with mods, and without one no label shows.

Every session you start where the plugin is enabled becomes an orchestrator, so enable it in the
scope where you want that, such as one project. A repository on a machine has only one
orchestrator: while it runs, a second session there does not become one, and its startup line
names the orchestrator. To make the second session the orchestrator, close the first, then run
`/clear` in the second. An ordinary session, with `CEH_DISABLED_HOOKS=load-orchestrator` set for
it as [Settings](#settings) says, never counts as the orchestrator.

You can move the orchestrator to the background and open it again from the list of sessions: Claude
Code gives the conversation a new session there, and the role moves with it once the session has a
message. Before the first message there is no conversation to move: Claude Code starts an empty
background session, which is not an orchestrator and shows no label, so send a message first. A
`/fork` copy does not take the role while the original runs.

In a Claude Code cloud session, no session becomes an orchestrator by itself. Ask for it, as
[In a cloud session](#in-a-cloud-session) says.

## Skills

| Skill                         | Say or type                                                                                              | What it does                                                                                                                                                                                                                                 |
| ----------------------------- | -------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `orchestrate-worker-sessions` | Nothing: it loads at session start                                                                       | The orchestrator standard: when to delegate, how to start and brief a worker, the task and report blocks, the orchestration file, landing and closing                                                                                        |
| `orchestrate-cloud-workers`   | "orchestrate this", "start a worker for this", or `/ceh-session-orchestration:orchestrate-cloud-workers` | The same way of working in a Claude Code cloud session, where each worker is a cloud session of its own. It's working if a session titled `<repo>-cloud-w1 (...)` appears in the Claude app and its report comes back as one question to you |

## Agents

This plugin has no agents.

## Hooks

Six hooks run by themselves while the plugin is enabled. [Settings](#settings) turns them off,
except the role label, which has no switch of its own: the `orchestrator` label goes with
`load-orchestrator` off, and a worker keeps its label.

| Hook                 | What it does for you                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| -------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Orchestrator loader  | At session start, after compaction and when a session with a message moves to the background, makes the session load the orchestrator standard and prints a line saying so, unless another orchestrator already runs in the repository, which the line then names. A worker session skips it, and so do a headless `claude -p` run, a cloud session and a session started in the background                                                                                                                                                                                                                                                                                                                                                                                                           |
| Scope guard          | Stops the orchestrator editing project files, other than its own workspace files and the backlog, or starting subagents itself, and says to start a worker. A file it denied is also denied outside the repository, by name, until the next message. It also counts the orchestrator's Read, Grep, Glob, Bash and PowerShell calls on each message you or a worker send and, past its limit, denies each one unless it is run again, which passes once, so a look that grows into a task goes to a worker. In a cloud session it starts when the session loads `orchestrate-cloud-workers`. Workers and other sessions are not affected                                                                                                                                                               |
| File check           | Checks each written orchestration file and renders its Markdown beside it                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| Generated-file guard | Stops a hand edit to the generated Markdown, which the next render would overwrite                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| Role label           | On a Claude Code build with mods, the footer shows `orchestrator` in the orchestrator session and `worker` in a worker session, beside any other mode labels, so you can tell which session to talk to. A session with neither role, such as one the loader refused because another session orchestrates the repository, shows no label. Terminal and desktop only                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| Idle compaction      | On a Claude Code build with mods, compacts the orchestrator or a worker once it has sat 55 minutes with no turn, when its conversation holds at least 200,000 tokens, and prints one dim line such as `idle compaction after 55 idle minutes: 250000 -> 6000 tokens`. The one-hour prompt cache would otherwise expire, and the next message would write the whole conversation to the cache again. A worker that ran a long command in the background is compacted while it waits. A compaction from elsewhere, such as Claude Code's own idle compaction or `/compact`, stops the wait, which starts again at the next turn end. Claude Code documents its own idle compaction only for interactive sessions, and the mod also covers background workers. A session with neither role is left alone |

## Settings

Set a variable under `env` in a Claude Code settings file. The
[environment variables page](../../../docs/ENVIRONMENT_VARIABLES.md) shows which file and how to
undo it.

| Variable                                    | Default              | Effect                                                                                                                                                                                                                                                                                                                     |
| ------------------------------------------- | -------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `CEH_ORCHESTRATION_DEFAULT_MODEL`           | `opus`               | The model a worker runs on when neither you nor the [model rules](#which-model-and-effort-a-worker-runs-on) pick one: an alias or a full model name. Any other value gives `opus`, and the startup line says so                                                                                                            |
| `CEH_ORCHESTRATION_DEFAULT_EFFORT`          | `medium`             | The effort every worker runs at unless you name one: `low`, `medium`, `high`, `xhigh` or `max`. Any other value gives `medium`, and the startup line says so                                                                                                                                                               |
| `CEH_ARTIFACT_CHECK`                        | unset (check on)     | `off` turns the file check and the generated-file guard off                                                                                                                                                                                                                                                                |
| `CEH_DISABLED_HOOKS`                        | unset (all hooks on) | Comma-separated hook names to skip: `load-orchestrator`, `orchestrator-scope-guard`, `artifact-render-hook`, `generated-md-guard`, `idle-compact`. `load-orchestrator` keeps the session from becoming an orchestrator. A headless `claude -p` run skips it by itself                                                      |
| `CEH_ORCHESTRATION_MAX_WORKERS`             | `5`                  | The most workers one orchestrator runs at once. A value that is not a whole number of at least 1 gives 5, and the startup line says so                                                                                                                                                                                     |
| `CEH_ORCHESTRATION_IDLE_COMPACT_MINUTES`    | `55`                 | How long the orchestrator or a worker sits with no turn before idle compaction runs. Any number above 0, decimals allowed. Any other value gives 55. Set it in the `env` block of your user settings, `~/.claude/settings.json`, so workers get it too: a background worker does not take it from the orchestrator's shell |
| `CEH_ORCHESTRATION_IDLE_COMPACT_MIN_TOKENS` | `200000`             | The smallest conversation, in tokens, that idle compaction compacts. A whole number of at least 1. Any other value gives 200000. Set it in the user settings as the line above says                                                                                                                                        |
| `CEH_ORCHESTRATION_LAST_REPLIES`            | `3`                  | How many of the previous orchestrator's last replies a new orchestrator shows when it takes over. A value that is not a whole number of at least 1 gives 3                                                                                                                                                                 |
| `CEH_ORCHESTRATION_WORKER`                  | unset                | Set by the orchestrator on each worker it starts, to the name of its own folder. Any value makes the session a worker, which does not load the orchestrator standard. Not for you to set                                                                                                                                   |
| `CLAUDE_CODE_ENTRYPOINT`                    | set by Claude Code   | With `CLAUDE_CODE_SESSION_ATTENDED=0`, `cli` marks a background session, which keeps the orchestrator role when it was moved there with a message in it. Any other value marks a headless run (observed, not documented). Not for you to set                                                                               |
| `CLAUDE_CODE_REMOTE`                        | set by Claude Code   | `true` marks a cloud session, which never becomes the orchestrator by itself. Not for you to set                                                                                                                                                                                                                           |
| `CLAUDE_CODE_SESSION_ATTENDED`              | set by Claude Code   | `0` marks a background session or a headless `claude -p` run, and a headless run never becomes the orchestrator (observed, not documented). Not for you to set                                                                                                                                                             |
| `CLAUDE_PID`                                | set by Claude Code   | The process id the loader and the scope guard use to recognise the orchestrator session. Not for you to set                                                                                                                                                                                                                |
| `TMPDIR`, `TEMP`, `TMP`                     | set by the system    | The temp folder where the role label finds which session is the orchestrator, the first one set. Not for you to set                                                                                                                                                                                                        |

## How it works

### One task, start to finish

1. You give the orchestrator a task. It adds a worker to the machine's orchestration file, then
   starts it with `claude --bg --worktree`, named `<hub>-w<n>` after the orchestrator's folder,
   whose start prompt says it is a worker and what the orchestrator may ask of it.
2. The worker does the task in `.claude/worktrees/<worker>` of its repository and sends back a
   YAML report: status,
   summary, files changed, checks run, and each question only you can answer, with the answers it
   allows.
3. The orchestrator relays the report with the worker's own questions, one card each, or else with
   at most one question about the worker. To change
   something, type it instead of picking an option, and it goes to the worker as its next task.

   | The report                                   | What you are asked                                                                                   |
   | -------------------------------------------- | ---------------------------------------------------------------------------------------------------- |
   | Questions only you can answer                | Those questions alone, one card each. The worker continues once you have answered all of them        |
   | Blocked or failed, with no question          | Try again or close                                                                                   |
   | Done, with a next task queued for the worker | Next task or close                                                                                   |
   | Done, with new commits that can land         | Land or close                                                                                        |
   | Done, with nothing to land                   | Nothing. The orchestrator closes the worker and says so, with the reason when the branch has commits |
   - Land pushes the branch, opens a pull request, merges it once CI is green, updates your local
     default branch and removes the worker and its branch. You can still undo this after the merge,
     by reverting it. [Landing a branch](#landing-a-branch) goes through it step by step.
   - Close stops the worker and frees its slot. Nothing is published and its branch stays. Its
     workspace notes join your main workspace branch, and its queued tasks and landings are
     dropped and named to you. You can land or remove it later, and a new task wakes it with its
     conversation.
   - A worker whose start found no `.agents_workspace` copy reports blocked before any work,
     because nothing it wrote there would reach your main workspace.

   A report on finished work looks like this:

   ```markdown
   Reported: w4 (export orders as CSV) is done. Waiting: w2.1, w4.1.

   **Decision w4.1: Land the CSV order export?**

   1. Land: push, open a pull request, merge into `main` on green CI, update your local `main`, remove the worker and its branch. You can still undo this after the merge, by reverting it. (recommended)
   2. Close: stop the worker and free its slot. Nothing is published. Its branch stays, to land, remove or continue later.
   ```

   [Reading the replies](#reading-the-replies) explains the line, the card and what you can type.

   `w<n>` is the worker's number, as in `land w101`. You can also type `land w<n>`, `close w<n>` or
   `remove w<n>` in the orchestrator session, a new one included. `remove w<n>` deletes the
   worker's branch and worktree: it cannot be undone, and it is refused while the worktree has
   uncommitted changes.

### Reading the replies

When something happens on its own, such as a report or a merge, the orchestrator replies with one
short line: what happened, then `Waiting:` with every question still open.

```markdown
Merged: version bump script (#628). Waiting: w174.1, w182.2.
```

The line opens with one of seven words: `Started:`, `Reported:`, `Merged:`, `Closed:`, `Held:` (it
waits for a slot or another worker), `Failed:` or `No change:`.

A question to you is a card. Its name, such as `w182.2` for the second question of worker 182,
never changes. A card that needs explaining has three quoted lines above its options:

```markdown
**Decision w182.2: Keep the old catalog file next to the new one for a month?**

> _About:_ the new catalog is a YAML file, and the old Markdown one still has readers.
> _Example:_ a user who follows last year's guide opens the Markdown file and finds the list.
> _Waits on it:_ the landing of the catalog change.

1. Keep it for a month, then a backlog row removes it (recommended)
2. Delete it now, so that link breaks today
```

A card is shown in full once. Later lines only name it, so you never read the same question twice
to see that nothing changed. You can type:

| Type                                        | What happens                                                                                                                       |
| ------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| `w182.2: 1`                                 | Answers that card with option 1. Several answers go one per line. A number alone works only while one card is open                 |
| `w182.2?`                                   | Shows that card again as the newest reply                                                                                          |
| `w182?`                                     | Tells what the worker does, its state, its last report, its open questions, and details the short lines leave out, such as CI runs |
| `w182 add the customer's email as a column` | Sends the worker a change instead of an answer                                                                                     |

Each card is kept in the orchestration file, so `w182.2?` still works after compaction and in a new
session. With the folded replies of `ceh-every-session` you can press a name instead of typing it.

### Landing a branch

The orchestrator runs the push, the pull request and the merge itself, because Claude Code's
permission check takes only words you typed in the session that runs a command as approval. After
you say land:

1. The worker brings its branch up to date with the default branch, finishes the repository's own
   landing steps, such as a changelog entry, and writes the pull request text.
2. The orchestrator pushes the branch, opens the pull request, waits for CI in the background, so
   you can keep talking, and merges. When a check outside the required ones fails or is still
   running, it asks you before merging. When CI is green, it first ticks the pull request's "All CI
   checks pass" box, if the body has one.
3. Once a merge check confirms the branch is in, it fast-forwards the default branch in your
   checkout of the repository. When your checkout is on another branch, or the fast-forward fails,
   it leaves the checkout as it is and tells you why and to pull.
4. The worker adds the pull request to the record of the plan or fix record it worked from, when
   there is one.
5. The orchestrator stops the worker, removes it with `claude rm`, clears the workspace worktree
   record and branch that removal leaves, and deletes the worker from the file, with no second
   question. A workspace branch that is not merged is kept, and deleting it takes your word.

Once the branch is in, the `Merged:` line gives you the pull request. Ask `w<n>?` for the rest: the
CI run ids, the merge commit, the local branch removed, the workspace merge and whether the
workspace branch was deleted or kept.

Your word covers one landing. When a step fails, such as red CI or a refused merge, the orchestrator
stops, tells you what is already public, and pushes or merges nothing again until you say so. The
worker then waits for you again, with two options. Land again has the worker fix the failure, and
the orchestrator retries with the branch and pull request already on GitHub. Close stops the
worker and leaves both there. When one worker's work lands as several branches, a failed one also
calls off the ones after it, and land again queues them anew. Closing the worker or typing a change
before the merge also calls the landing off. When the permission check refuses a command, the
landing waits: the orchestrator asks you to type one sentence that names the push, the pull request
and the merge, and then tries that command again. A new orchestrator session that takes over a
landing asks for your word again.

A remote that is not on GitHub gets no pull request: the orchestrator merges the branch in the
worker's folder and pushes the default branch. The offer says which of the two it will do.

### In a cloud session

A Claude Code cloud session refuses `claude --bg --worktree` with "Workspace not trusted", so there
each worker is a new cloud session with its own container and its own clone of your repository. Say
"orchestrate this", and the session starts one per task, up to five at once.

- A worker clones from GitHub, so commit and push what it must see. When `.agents_workspace` is
  a second repository, the worker attaches and clones that one too.
- A worker pushes its own code branch and your workspace branch, because its container is deleted
  when it closes. The orchestrator asks you once before the first worker, unless your repository's
  rules already allow it. The pull request and the merge still wait for you to type land.
- The orchestrator edits nothing itself, as in a local session: the scope guard starts when you ask
  for orchestration. It may write only a handoff, the decision log and the backlog, and it asks you
  before it pushes them. To work in that session yourself, start a new one.
- There is no orchestration file and no `orchestrator` label. The session list in the Claude app is
  the record of the workers, and a task waiting for a free slot is only in the conversation. Ask for
  a handoff before you move to a new session.
- A worker's permission prompt shows in that worker's own session in the Claude app.
- After a landing, delete the worker's branch on GitHub yourself unless the repository deletes
  merged branches: a cloud session may not delete another session's branch.

The plugin must be installed in the cloud environment, for example by its setup script. The
default model and effort are the ones below, and the `CEH_ORCHESTRATION_*` settings have no effect.
Landing through the GitHub REST API has not been run end to end yet.

### Which model and effort a worker runs on

By default a worker runs on **Opus at effort medium**, whatever the orchestrator itself runs on.
The orchestrator passes both as `--model` and `--effort` and writes both into the orchestration
file.

- **Model:** the one you name for the task. Otherwise a task that needs no plan first runs on a
  smaller model, `haiku` for moves, renames and one-line edits and `sonnet` for the rest, and
  every other task runs on the default model.
- **Effort:** the one you name for the task, else the default effort, on every model.
- **Changing the default:** set `CEH_ORCHESTRATION_DEFAULT_MODEL` or
  `CEH_ORCHESTRATION_DEFAULT_EFFORT`, per [Settings](#settings).

A worker keeps its model and effort for its whole session. The file shows the flags passed, which
is not always the level run: a `CLAUDE_CODE_EFFORT_LEVEL` you set overrides `--effort`, and a
level a model does not support falls back to a lower one. A resumed worker is expected to keep its
effort, which has not been checked live. A worker started before 1.0.14 shows no effort, and
gets the default when a new session is started for it.

### Several tasks at once

The orchestrator splits a request into tasks and starts one worker per task that can run in
parallel, up to `CEH_ORCHESTRATION_MAX_WORKERS`. Tasks that must run in order, because one needs
another's result or both edit the same files, go to one worker, one task after another, each with
its own report. At the limit, the orchestrator writes the tasks it holds to the file, so a new
session still has them, and starts each as a worker closes. In a folder that is no git repository
it runs one worker there at a time, since those workers share one folder. The branches of two
workers that finish together are landed one after the other.

Each line about an event ends with every question still open, oldest first, so you never scroll back
to find what waits for you. A question leaves the line once you land or close its worker, or send it
an answer, a change or its next task. When the last report of a request split over several workers
is in, the line says the request is complete.

Worker reports and idle notices show in your chat as blocks from another session. You do not
answer those: the orchestrator relays each one, and only its relay asks you something.

A worker may ask you for a permission approval directly, and the orchestrator gets no signal for
it. In agent view (`claude agents`), the worker's row moves to Needs input. Attach to it with Enter
or the right arrow on the row, or run `claude attach <worker name>`, answer, and press the left
arrow on an empty prompt to go back. Claude Code sends a notification only while agent view is
open. With Remote Control and "Push when actions required" turned on in `/config`, a background
worker's approval prompt reaches your phone. That is what the author observed, and Claude Code does
not document it.

### Overnight

Type `/ceh-every-session:go-to-bed` in the orchestrator session before you leave it, with
[`ceh-every-session`](../ceh-every-session/README.md) installed. The orchestrator then starts its
held tasks as slots free up, settles or defers each worker's question, and shows one report in the
morning with every open question.

- Nothing lands at night. The report lists each finished branch with the `land w<n>` to type.
- To free a slot it may close an idle worker that is done and asks nothing. The branch and worktree
  stay.
- A worker started during the night has its permission prompts denied and reports them. A worker that
  was already running keeps an open prompt until you answer it, and the report names it.

### Running from a hub

A hub is a folder, a git repository or a plain one, that holds the nested repositories you work
on, git-ignored by the hub. Start the orchestrator in the hub, and it starts each worker inside
the repository its task belongs to: the nearest folder above the task's files that holds a `.git`
entry, or the hub itself. A `.agents_workspace` folder never counts, so a task on a plan goes to
the code repository around it. The worker's worktree and branch are made in that repository, its
git checks run there, and the orchestration file records it as the worker's `repo`. A request
that names no repository gets one question. A task that spans two repositories is split into one
worker each, and when the second needs the first's result, it waits in the file and starts once
the first has landed. If the first ends any other way, the orchestrator asks you what to do with
the second.

- Keep no `CLAUDE.md` in the hub: a session in a nested repository loads every `CLAUDE.md` above
  it. A hub's `.claude/rules/` does not load in a nested repository.
- Each nested repository's first worker stops at "Workspace not trusted", because trust does not
  reach into a nested repository. Run `claude` in that repository once, accept, and close that
  session, since with the plugin on it becomes that repository's orchestrator.
- A nested worker gets its own repository's settings and plugins and your user-level ones,
  never the hub's.
- The orchestrator's scope guard covers the nested repositories too, so their edits always go to a
  worker.

### What the orchestrator does not do

It edits no project file and starts no subagent: anything that edits files goes to a worker. Its
own files are the exceptions: the orchestration file, handoffs, the decision log, the backlog
(`.agents_workspace/BACKLOG.md`), its `.gitignore` line, the merge of a stopped worker's
workspace branch into the main workspace branch, which it never pushes, the delete of that merged
branch once the worker is removed, the landing of a worker's branch on your word, and the
fast-forward of the default branch in your checkout after it. It runs no task skill itself: a skill that
does a task, such as `ceh-session-learning:diagnose-session`, is named in a worker's brief. It
never pushes or merges a code branch without your word typed in its own session, and it never
deletes a worktree with uncommitted changes, which it leaves to you. A headless `claude -p` run, such as a scheduled job, never becomes the
orchestrator, so it does its work as an ordinary session. The `orchestrator-scope-guard` hook
enforces this section: it denies the orchestrator's own edits in the repository and its subagent
calls, also after its working folder has moved, such as into `.agents_workspace`. Until the next message, it also denies a file of the same name written outside the
repository, so a denied edit is not finished in the scratchpad instead. It also stops a quick look growing into the task: it counts the orchestrator's Read, Grep,
Glob, Bash and PowerShell calls on each incoming message and, past its limit, denies each one
unless it is run again, which passes once, telling it to start a worker with what it has found.

### Starting a new session

When a new session becomes the orchestrator, because no other orchestrator runs in the repository,
it reads the machine's file at your first message,
of any kind, and takes over every worker that reports to another session. Until then a worker
whose report could not be sent waits for the handover. It resumes each stopped worker that still has a task out
and sends it a handover message, so later reports come to the new session, then lists the
workers it took over. A worker that is gone is marked lost, and it offers to send that worker's
unfinished task to a fresh worker. A worker leaves the file once it is removed or reported lost,
so the file holds only workers that still exist.

An orchestrator that restarts under the same name takes no worker over, but a report sent while it
was away never reached it. So it subscribes again to each worker that still has a task out, and
asks for the report of each one that is not working or holding a permission prompt. The same check
runs after compaction.

The file also records which orchestrator session took it over last. When that was another
session and its transcript is on this machine, the new orchestrator opens its take-over list with
that session's last replies, 3 unless `CEH_ORCHESTRATION_LAST_REPLIES` sets another number, so
you pick up where you left off. More than one, because the very last reply may only be a note on
the orchestration's state. Below them it shows each open question's card in full once.

Closing the orchestrator's terminal ends the orchestrator. Claude Code's docs say a session started
with `claude` "is tied to that terminal and ends when it closes, unless you send it to the
background", and that background tasks, such as the orchestrator's wait for CI, are cleaned up
when it exits. A landing under way stops at the step it reached. To leave the orchestrator
running, type `/bg` (or `/background`) first: the docs say its background shell commands keep
running there. A new orchestrator picks a stopped landing up and tells you its outcome with its
pull request. It goes on without asking when the pull request is already merged, and otherwise
asks for your land word again before any push or merge. Not documented, and not checked: what a
push or merge running at the moment the terminal closes does, whether the orchestrator's
subscriptions to its workers survive `/bg`, and whether an ended orchestrator still counts as
running when the next session starts, which would make that session refuse the role.

### Reusing a worker

A follow-up in the same area, such as a change you ask for before answering a report, goes to the
same worker while it is idle, closed or preparing a landing. A closed one wakes with its
conversation when a slot is free, and until then the task waits in the file. A new unrelated task still gets a fresh worker.

A worker idle for 55 minutes with at least 200,000 tokens in its conversation is compacted by the
[idle compaction](#hooks) hook, so a later follow-up reads a short summary rather than writing
the whole conversation to the cache again. A smaller worker is left as it is, and a follow-up
after its one-hour prompt cache expires writes its conversation to the cache once more.

### Worker states

[Worker states](docs/WORKER_STATES.md) draws every state a worker can be in, and lists each event
that moves it, with what becomes of its slot, session, branch and queued tasks. The Status line
of each worker in the orchestration file's Markdown view uses these words:

- **working on t1**: the worker is starting on or doing task t1.
- **waiting for you**: the worker reported, and its question waits for your answer.
- **landing**: the orchestrator is merging the worker's branch, and needs no answer while its
  session runs. **landing queued** means another landing goes first.
- **closed**: the worker's session is stopped and holds no slot. You can land it, remove it or
  give it a new task.
- **lost**: the worker's session is gone.

A worker that lands or is removed leaves the file.

A task's own status is `sent` (out to the worker), `reported` (its report came back) or
`answered` (you answered about it, or the orchestrator settled it without needing you).

## Not this plugin

- Delegating to subagents inside one session: Claude Code's own `Agent` tool.
- A repository's own steps before a landing, such as its changelog, version and pull request text:
  the worker follows the repository's procedure, such as `ceh-git-workflow:pull-request`, up to the
  push.

## Where its files live

Each machine's file is `.agents_workspace/orchestration/<machine>.yaml`, named by the machine's
hostname, with its Markdown rendered beside it. The orchestrator adds `.agents_workspace/` to `.gitignore` when the
repo does not ignore it. Workers live in `<repo>/.claude/worktrees/<worker>`, `<repo>` being the
worker's repository inside the hub, on the branch `worktree-<worker>`.
