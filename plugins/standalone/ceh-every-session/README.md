# ceh-every-session

Help that holds however you use Claude Code: coding, writing, research, or ops. Nothing here
assumes a repository or code.

What it does for you:

- **Keeps a session's state.** Save where you are to a file, load it in a later session, and stop
  cleanly before the account usage limit cuts the session off.
- **Works while you sleep.** One command before bed, and one report in the morning.
- **Keeps large files out of the context.** A small, cheap agent reads them and returns only the
  answer.
- **Gets answers.** Research a question with cited sources, send questions to someone outside the
  session, or ask which skill fits what you want to do next.
- **Checks work.** Question a plan before anyone acts on it, review work that is not done yet, or
  audit work that is.
- **Keeps what you learn.** Turn a repeated mistake into a fix that stops it, and write a decision
  down as a rule every later session follows.
- **Shapes every reply.** A summary first, an honest status per topic, and a decision block when
  the choice is yours.

## Install

See [Getting started](../../../docs/GETTING_STARTED.md). Some parts need more installed:

| Needs                                  | For                                                                   | Without it                                                                                              |
| -------------------------------------- | --------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------- |
| `python3` on PATH                      | Every hook, and the timers of `go-to-bed`                             | Not tested. A hook that fails blocks no work, and a night run stops at its first wait                   |
| [uv](https://docs.astral.sh/uv/)       | Checking saved files such as a handoff or a plan against their format | The file is read unchecked, and the agent says so                                                       |
| A Claude Code build with mods          | Folded replies                                                        | Replies show as plain text                                                                              |
| A statusline export of the rate limits | The usage-limit guard, see [Usage-limit guard](#usage-limit-guard)    | The guard does nothing, and warns once per session if you set its variables or the export folder exists |

## Skills

| Skill                      | Say or type                                                                                                                      | What it does                                                                                                                                                                                                                                                                                                                                                                                                  |
| -------------------------- | -------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `hand-off-session`         | "save where we are", "pick this up", `/ceh-every-session:hand-off-session save` or `load [path]`                                 | Save writes the goal, what is done, what is open and the pending decisions to `.agents_workspace/handoff/`, copies in what older handoffs left open, and asks before deleting those. Load checks the newest one against the repo and resumes from its first open step.                                                                                                                                        |
| `go-to-bed`                | Only by typing `/ceh-every-session:go-to-bed [HH:MM] [extra work]`                                                               | Works through the session's open tasks until 08:00, or the time you give, and shows one morning report. Pushes, pull requests and merges wait for you. See [A night run](#a-night-run). It's working if the first reply names the end time and a numbered work list.                                                                                                                                          |
| `write-questionnaire`      | "make a questionnaire for the team", "read the answers back", `/ceh-every-session:write-questionnaire write` or `read [path]`    | Turns the session's open questions into one file someone outside the session can answer, each with its context and a recommended default. Later it reads the answers back and lists what is still open. It can post to a GitHub issue instead with `--issue`.                                                                                                                                                 |
| `write-research-note`      | "research how X handles Y", `/ceh-every-session:write-research-note <question>`                                                  | A background agent reads primary sources and writes one note to `.agents_workspace/research/` with every claim cited. The session then checks the citations the answer rests on.                                                                                                                                                                                                                              |
| `whats-next`               | "what's next?", "which skill do I use", `/ceh-every-session:whats-next [what you want to do]`                                    | Reads the project, a repo or any plain folder, and the newest handoff, then suggests one to three installed skills or agents, each with the reason and how to start it. When nothing installed fits, it suggests up to two plugins not yet installed, with their install command. It runs none of them.                                                                                                       |
| `stress-test-plan`         | "grill me on this plan", "poke holes in this", `/ceh-every-session:stress-test-plan [plan-file]`                                 | Lists every open decision and untested assumption in a plan, looks up what the files can answer, and asks you the rest in rounds of at most four, each with a recommended answer, ending in a verdict: `Done` when no question is left.                                                                                                                                                                       |
| `review-anything`          | "review docs/pricing.md against the vision", `/ceh-every-session:review-anything [subject] [criteria]`                           | For work not yet marked done: a reader who has not seen the session checks it against the criteria, and the review is saved with a verdict of `Done`, `Not yet` or `Cannot judge`. Only the findings you choose are fixed, committed on a feature or fix branch. Say "review and fix" to have it also fix what blocks and check the fixes, for up to three rounds or the number you name, before it asks you. |
| `audit-anything`           | "audit docs/ against the vision", `/ceh-every-session:audit-anything [subject] [criteria]`                                       | For work already done or shipped: the same independent reader, with the findings saved worst first in a new file on every run.                                                                                                                                                                                                                                                                                |
| `prevent-repeat-mistake`   | "you did X again", "make sure this never happens again", `/ceh-every-session:prevent-repeat-mistake [the mistake]`               | Names the mistake from quoted evidence, picks the strongest fix that would have caught it (a setting or a check before written guidance), proves it on the real mistake, and drafts the change for your approval.                                                                                                                                                                                             |
| `explain-action`           | "why didn't you use X", "why did you do that", `/ceh-every-session:explain-action [the action]`                                  | Finds the turn in this session's transcript, quotes the instruction that applied and what the agent did instead, and names the cause. It changes nothing, and ends by asking whether to run `prevent-repeat-mistake`.                                                                                                                                                                                         |
| `record-project-decisions` | "we decided to use SvelteKit", "from now on we use Y", `/ceh-every-session:record-project-decisions [record <decision> \| seed]` | Writes each decision as its own rule file, `.claude/rules/decision-<topic>.md`, which Claude Code loads in every session. `seed` collects the decisions a new project still has open and asks them up front.                                                                                                                                                                                                  |
| `find-available-guide`     | Loads by itself when the work first names a framework, library, or service                                                       | Looks the name up in a list of installable skills, plugins and MCP servers, and adds one line with the install command below the reply. It installs nothing and says nothing on a miss.                                                                                                                                                                                                                       |
| `usage-limit-handoff`      | Loads by itself when the usage-limit guard fires                                                                                 | Finishes the current step, starts nothing new, saves a handoff, and ends the turn.                                                                                                                                                                                                                                                                                                                            |
| `delegate-bulk-reads`      | Loads by itself before the `bulk-reader` agent is used                                                                           | Tells the session how to ask `bulk-reader` one clear question and how to check its answer before acting on it.                                                                                                                                                                                                                                                                                                |

## Agents

| Agent                | What it does                                                                                                                                                                                                            |
| -------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `bulk-reader`        | Reads large or many files and returns a short answer to one question, with line numbers. It runs on the small `haiku` model, which is the saving, and can miss facts, so the session checks its answer. It never edits. |
| `independent-reader` | Checks a piece of work against criteria as a reader who has not seen the session that wrote it. `review-anything` and `audit-anything` use it on every run. It never edits.                                             |

## Hooks

Five guards run by themselves while the plugin is enabled. A guard never blocks work because of its
own error. [Settings](#settings) tunes or turns them off.

| Guard                                                 | What it does for you                                                          | Default                                |
| ----------------------------------------------------- | ----------------------------------------------------------------------------- | -------------------------------------- |
| [Usage-limit guard](#usage-limit-guard)               | Stops the session cleanly, with a handoff, before the usage limit cuts it off | Acts once a statusline export feeds it |
| [Bulk-read guards](#bulk-read-guards)                 | Send whole-file reads of large files to `bulk-reader`                         | Off until you set a line threshold     |
| [Question guard](#question-guard)                     | Turns a question dialog into a decision block at the end of the reply         | On                                     |
| [Handoff render and guard](#handoff-render-and-guard) | Checks each saved handoff and keeps its readable Markdown copy in step        | On                                     |
| [Night guard](#night-guard)                           | Refuses pushes, merges and permission prompts while you sleep                 | Acts only during a night run           |

### Usage-limit guard

After every tool call, the guard reads how much of the account usage limit is used, taking
whichever of the 5-hour and weekly windows is closest to its cap. At 90% it tells the agent to stop
starting new work and save a handoff. The reading covers the whole account: claude.ai on the web,
desktop and mobile, and Claude Code all draw from one pool.

Claude Code gives the rate limits only to the statusline, not to hooks, so the guard needs a
statusline that exports them.
[`statusline-hook`](https://github.com/cheneeheng/claude-code-command-center/tree/main/tools/statusline-hook)
does that by default from `slh-v0.3.0` on, and `C4_STATUSLINE_DISABLE_EXPORT=1` turns its export
off. Any other statusline can feed the guard by writing
`~/.claude/statusline/latest/rate-limits.jsonl`, one line `{"session_id", "ts", "data": <payload>}`
that each turn overwrites, where `data` is the `rate_limits` payload Claude Code gives the
statusline.

Without the export the guard does nothing, and the rest of the plugin works unchanged. It warns
once per session that it is inactive when `CEH_USAGE_LIMIT_THRESHOLD` or
`CEH_USAGE_STALE_MINUTES` is set, or when the export folder exists. A value that is not a number,
such as `90%`, gives the default, and the guard says so once per session. If the agent carries on past
the threshold, the guard fires again every 5 further points of usage.

### Bulk-read guards

The two guards stop a whole-file read of a file at or above a line threshold, and point the agent
at `bulk-reader` instead. They do nothing until you set the threshold in `~/.claude/settings.json`:

```json
{ "env": { "CEH_BULK_READER_MIN_LINES": "350" } }
```

- `350` is a reasonable start. Below roughly 200, handing the read over costs more than it saves.
- A read of part of a file always passes, and so do lockfiles, minified assets, images and
  archives, on top of any patterns you set in `CEH_BULK_READER_ALLOW`.
- The old names without `CEH_`, `BULK_READER_MIN_LINES` and `BULK_READER_ALLOW`, still work until
  2027-03-31. When both are set, the new name wins.
- The guards make the handover happen, but nothing checks that the summary was right. That is why
  the session checks the cited lines before acting on them.
- They cover the Read tool and the common dump commands in Bash and PowerShell, such as `cat` and
  `Get-Content`, on any line of a script.
- They are a nudge, not a sandbox: other commands can still read a file.

### Question guard

The guard stops every question dialog and has the agent end its reply with a decision block
instead. A dialog holds the turn open, so a background task that finishes while it waits goes
unread until you answer. A decision block ends the turn, so the agent can act on that result.

### Handoff render and guard

`hand-off-session` saves a handoff as a YAML file with a Markdown copy beside it for reading. One
hook checks the YAML on every write and renders the Markdown, or reports the errors back to the
agent. The other stops a hand edit to that generated Markdown and names the YAML to edit instead.
The same pair covers the other files this plugin's skills save or check, such as reviews, audits
and plans.

### Night guard

While the session's morning report says `status: running`, the guard refuses two things in the
session and its subagents:

- `git push`, opening, merging or marking ready a pull request, and `gh release create`, whether
  through `git`, `gh` or a GitHub MCP tool. Another route, such as `gh api`, is held back only by the
  skill's written rules.
- Every permission prompt, because an open prompt would hold the session until morning. Only an edit
  of the report itself is allowed.

It stops by itself when the run ends, or one hour after the end time at the latest.

## Settings

Set a variable under `env` in a Claude Code settings file. The
[environment variables page](../../../docs/ENVIRONMENT_VARIABLES.md) shows which file and how to
undo it.

| Variable                    | Default              | Effect                                                                                                                                                                                                     |
| --------------------------- | -------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `CEH_DISABLED_HOOKS`        | unset (all hooks on) | Comma-separated hook names to skip: `usage-limit-watch`, `bulk-read-guard`, `bulk-read-bash-guard`, `ask-user-question-guard`, `artifact-render-hook`, `generated-md-guard`, `night-guard`                 |
| `CEH_USAGE_LIMIT_THRESHOLD` | `90`                 | The usage percentage at which the usage-limit guard fires, and the weekly percentage at which a paused night run ends                                                                                      |
| `CEH_USAGE_STALE_MINUTES`   | `15`                 | A usage reading older than this is treated as unknown                                                                                                                                                      |
| `CEH_BULK_READER_MIN_LINES` | unset (guards off)   | The line count from which a whole-file read is sent to `bulk-reader`. `999999` suspends the guards for a session                                                                                           |
| `CEH_BULK_READER_ALLOW`     | unset                | File patterns the bulk-read guards never stop, such as `*.lock:*/migrations/*`, separated by `;` on Windows                                                                                                |
| `CEH_ARTIFACT_CHECK`        | unset (check on)     | `off` turns the handoff render and guard off                                                                                                                                                               |
| `CEH_USER_RULES_DIR`        | `~/.claude/rules/`   | Where `record-project-decisions` writes a decision that binds all your projects. Set it to keep those rules in a git-tracked folder. The skill then adds one import line per rule to `~/.claude/CLAUDE.md` |
| `CLAUDE_PROJECT_DIR`        | set by Claude Code   | The folder where the night guard looks for the session's morning report. Not for you to set                                                                                                                |

## How it works

### A night run

Type `/ceh-every-session:go-to-bed` in the session you are in before you leave it, for example
`/ceh-every-session:go-to-bed 07:30 also update the docs`.

- The session needs auto mode, or permission rules that cover the work, because every prompt is
  refused. Leave the computer on and awake, and the session open.
- A question it can settle with a choice that can be undone is settled and recorded. Any other
  question waits in the report, and the rest of the work goes on.
- Your next message ends the run and shows the report, unless you add work, correct the list or say
  to go on.
- When the 5-hour limit is near, the run saves a handoff, pauses, and goes on after the reset. The
  weekly limit ends it. Without the [usage export](#usage-limit-guard), it sees neither limit coming.
- The [`ceh-git-workflow`](../ceh-git-workflow/README.md) sync hook still pushes an
  `.agents_workspace` branch that already has an upstream, at night too.

An orchestrator of [`ceh-session-orchestration`](../ceh-session-orchestration/README.md) takes the
same command and keeps its workers going.

### Reply format

While the plugin is enabled, every reply follows its output style, `CEH Every Session`. It replaces
any output style you set yourself. If several enabled plugins force an output style, Claude Code
uses the first one loaded.

- A reply with two or more topics opens with a numbered summary, each topic with an honest status
  such as done, verified or assumed.
- The work comes before the explanation.
- A question only you can answer closes the reply as a `**Decision: <question>**` block with
  numbered options, the recommended one first. Several blocks are numbered, `**Decision 1: ...**`,
  and you answer one line each, as in `1: 3` for block 1, option 3. A skill may give a block a name
  in place of the number, as the orchestrator of `ceh-session-orchestration` does: you answer
  `**Decision w182.2: ...**` with `w182.2: 1`.
- A question that needs explaining has three quoted lines above its options: what it is about, one
  example, and what waits on your answer.
- The agent says "I don't know" plainly, and separates what it verified from what it assumed.

### Folded replies

On a Claude Code build with mods, the plugin also redraws these replies:

| What you see         | How it works                                                                                                                                                                                                                                                                                                                                                          |
| -------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Folded topics        | The summary shows in a box, and each topic below it as a folded box that a click opens.                                                                                                                                                                                                                                                                               |
| Decision options     | Each decision block shows as a box of options, titled `Decision:`, or `Decision 1:` and on when there are several. A sentence after the question, on its line or under it, shows dimmed below the title. A press fills the prompt box, unsent, with your pick in the form you would type it.                                                                          |
| Named decisions      | A block with a name, such as `w182.2`, shows the name in its title and its explaining lines under `About this decision`, which a click opens, with an empty row before the options. Quoted lines, `> _About:_ ...`, fold the same way in a block with no name. A press adds `w182.2: 1` to what the prompt box already holds, so answers from several replies add up. |
| Event lines          | A one-line reply of the orchestrator, such as `Merged: ... Waiting: w174.1.`, shows its first word in a color, red for a failure. A press on a name in it fills `w174.1?`, which shows that question again, or `w174?`, which asks about the worker.                                                                                                                  |
| `/details on \| off` | `on` opens every topic and every named decision's lines, `off` folds them again, and `/details` alone toggles. The setting lasts for the session.                                                                                                                                                                                                                     |

Only the drawing changes. The reply itself stays whole, and ctrl+o shows the raw text.

## Not this plugin

- Reviewing a build plan: `ceh-build-plan:review-build-plan`. Reviewing a pull request:
  `ceh-git-workflow:write-code-review`.
- Audits with their own skill, such as security or usability: `ceh-security-audit` and
  `ceh-usability`.

## Where its files live

The plugin saves and reads its files in `.agents_workspace/`, and product files such as reviews and
audits in `.agents_workspace/product/`. `hand-off-session` also adds one entry per handoff to
`~/.claude/handoff/index.yaml`, so a handoff can be found from any folder. A project with a root
`product/` folder moves each file to the same sub-path under `.agents_workspace/product/`, or
names its own location in `CLAUDE.md`.
