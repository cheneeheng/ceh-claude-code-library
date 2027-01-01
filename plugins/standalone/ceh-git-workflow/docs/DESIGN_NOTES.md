# ceh-git-workflow design notes

Maintainer detail moved out of the plugin README on 2026-11-24, when the README was rewritten for
the person installing the plugin. The site does not publish this file.

## Where update-changelog and update-readme live

> `update-changelog` and `update-readme` live here because both fire at the same git moment, a
> change about to land, and read git to do it (`git describe --tags`, `git log`, `git diff`).
> `update-readme` was the standalone `ceh-readme` plugin in agent-skills.

## Prerequisites per skill

Each skill declares what it needs in its `compatibility` frontmatter.

## Hook wiring

The plugin ships hooks (`hooks/hooks.json`) that activate automatically when the plugin is enabled.

| Hook                                        | Event                                                                                                                                       | Script                                             | Default |
| ------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------- | ------- |
| [Branch guard](#branch-guard)               | `PreToolUse` (`Edit`, `Write`, `MultiEdit`, `NotebookEdit`)                                                                                 | `branch-guard.py`                                  | on      |
| [Workspace sync](#workspace-sync)           | `SessionStart`, `PreToolUse` (`Bash`, `PowerShell`), `PostToolUse` (`EnterWorktree`), `Stop`, `SessionEnd`, `SubagentStart`, `SubagentStop` | `sync-agents-workspace.py`                         | on      |
| [Skill-started guard](#skill-started-guard) | `PreToolUse` (`Bash`, `PowerShell`, `Edit`, `Write`, `MultiEdit`)                                                                           | `skill-started-guard.py`                           | on      |
| [Artifact hooks](#artifact-hooks)           | `PostToolUse` and `PreToolUse` (`Edit`, `Write`, `MultiEdit`)                                                                               | `artifact-render-hook.py`, `generated-md-guard.py` | on      |

## Branch guard

This turns "branch before implementing" from an instruction the model can forget into one it
cannot skip.

The guard covers the file tools only: a `Bash` write (`sed -i`, `>`) on the default branch still
goes through, so it is a nudge with teeth rather than a sandbox. After three full denials in a
session it sends one line with the denial's number, because repeating an identical block pushes
the model into loops.

## Workspace sync

Brings a project's nested `.agents_workspace` git repo (decision log, handoffs, notes) into a git
worktree. A worktree is a fresh checkout of tracked files, so without it a worktree session sees no
workspace. A link would not do: Claude Code's worktree isolation refuses Edit and Write through a
link to a folder outside the worktree. Every event takes the session's checkout from the hook's
`cwd`, and a `cwd` inside a checkout's own `.agents_workspace`, where a `cd` in Bash leaves a
session, counts as that checkout. A `cd` can also leave a worktree session in its main checkout,
often in that checkout's workspace. A `cwd` there counts as the linked worktree that
`CLAUDE_PROJECT_DIR` names, because the variable stays where the session started. A session that
entered its worktree mid-session keeps the main checkout in that variable, so this miss stays open
for it.

- **Session start in a worktree, or `EnterWorktree`:** adds `<worktree>/.agents_workspace` as a git worktree of the main
  checkout's workspace repo, on the branch `ceh-ws/<X>/<worktree folder>`, where `<X>` is the branch
  the main workspace has checked out. A branch left by an earlier worktree of the same name is
  reused.
- **After every turn:** commits the worktree's workspace changes to that branch, so removing the
  worktree loses only what changed since the last turn. The commit's subject is
  `chore(workspace): sync worktree <worktree folder>`.
- **After every turn in a main checkout:** commits the main workspace's pending changes, after any
  PR checkpoint below, with the subject `chore(workspace): sync session <first 8 characters of
the session id>` and the changed paths in the body. It skips while a merge, an autostash or an
  index lock is in progress, and warns once per session when the commit fails. Each turn's files
  are committed at its end, so an agent that wants a subject naming what it wrote commits the
  workspace itself before the turn ends. At `SessionStart` the hook tells the agent to do so, and
  the `commit` skill's Workspace section says how.
- **Attribution:** every workspace commit the hook makes ends with your `attribution.commit` line,
  read from `.claude/settings.local.json` in the main checkout, then the project's
  `.claude/settings.json`, then `settings.json` in `$CLAUDE_CONFIG_DIR` or `~/.claude`. The first
  file that sets the key decides, and `false` or `""` leaves the line out. Managed settings and
  `--settings` are not read.
- **Session end:** starts a background process and returns at once, because `SessionEnd` hooks get
  1.5 s that a plugin cannot raise. In a worktree, the process commits once more and merges the
  branch into `<X>`, autostashing uncommitted changes in the main workspace. When the hook takes
  the main checkout at exit, because Claude Code reports it and `CLAUDE_PROJECT_DIR` names no
  linked worktree of it, it catches up as below. `DECISION_LOG.md` merges with git's
  `union` driver, so two sessions appending both keep their lines. Other files merge normally.
- **Session start in a main checkout:** merges every `ceh-ws/<X>/` branch left over, for example
  when a session crashed or its background merge was killed, deletes merged branches no worktree
  holds, and tells the agent which branch failed to merge and how to merge it by hand.

Before a `gh pr merge` command, the hook records its PR number, URL or branch as pending,
without calling GitHub. At Stop it checks pending entries for that checkout. Once GitHub confirms
a recent merge, it makes an empty commit with a subject such as
`chore(workspace): checkpoint source pr #123` and a body containing the PR URL and merge commit.
The checkpoint holds no files, staged or not, so it never files unrelated work under a PR's name.
Uncommitted workspace changes go into the same Stop's `chore(workspace): sync ...` commit. Several confirmed PRs share one checkpoint commit. Repeated merge events are cleared when
Git history already holds that PR and merge commit. The commit stays local.

Pending entries live in the main workspace's `.git/ceh-checkpoint-pending/`. An open PR stays
pending even if its merge command was denied or failed. A queued auto-merge is checked at a later
Stop in the same checkout, so its checkpoint commit is made at that later time. Closed
PRs, older merges and entries older than 14 days are cleared without a checkpoint. Merges made
only in a browser are not recorded. Commands targeting another repo with `-R` or `--repo` are
ignored. Lookup or commit failures keep the entry and show a message once per session and reason,
naming the pending folder. Ordinary sync failures remain silent.

After `start`, `commit`, `subagent-end` and `end-worker`, a main workspace branch ahead of its
upstream is pushed. `end-worker` pushes inline, and the other events start a detached
`push-worker` only when the branch is ahead, so a Stop with nothing to push starts no process.
A rejected push fetches only the upstream branch, because one `agents-workspace` remote holds a
branch per project, then merges `FETCH_HEAD` and pushes once more. That merge runs only on a
clean working tree with no merge, autostash or index lock in progress, so it never stashes a
file the session is editing, and the hook aborts it on a conflict. Push and fetch run with
`GIT_TERMINAL_PROMPT=0`, `GCM_INTERACTIVE=never` and, unless set, `ssh -o BatchMode=yes`, and a
60 s timeout. A branch with no upstream is never pushed, which makes the upstream the switch
(`decision-workspace-sync-push.md`). The detached worker prints nothing, so SessionStart reads
the ahead count before its own catch-up and push, and notes a branch still ahead.

It never aborts a merge it did not start, and a sync hook must never stop a session.
It does nothing without a `.agents_workspace` git repo in the main
checkout, when that repo is on a detached `HEAD`, or in a bare repo. A subagent with
`isolation: "worktree"` gets the same workspace on `SubagentStart`, and on `SubagentStop` its
workspace is committed, its PR checkpoints made, and its branch merged into the main workspace
before the hook returns, retried while parallel subagents hold the index. The subagent's report
can reach the caller before that merge, so read its records once its completion notice arrives.
The merge stashes the main workspace's uncommitted changes and reapplies them, so an edit landing
in between can stay in the stash: `git -C .agents_workspace stash list` shows it. A subagent
without isolation shares the caller's checkout and changes nothing here. On Windows, a job object that
kills its children and forbids breakaway would kill the background merge; the next session start
then merges. `CEH_DISABLED_HOOKS` with `sync-agents-workspace` switches it off.

### Git starts

Each git call is a process start, 0.1 to 0.2 s on Windows, and every hook event makes several. Since
3.0.29 the script reads a file in git's folder where that gives git's own answer: `HEAD` for the
branch, `MERGE_HEAD` for an open merge, `refs/heads/<branch>` for a commit. Git still answers when the
file does not, as for a detached `HEAD`, a packed branch or a reftable repo. A Stop with nothing to
commit starts three git processes in a main checkout whose workspace has no upstream, and four with
one, where it was five.

Two calls stay on purpose: the one that finds the checkout and the one that checks the workspace.
They also make git refuse an invalid repo or one owned by another user, which a file read would not.
`create()` always runs `add -A` and `commit`, because `git status` can hide an untracked plan
(`status.showUntrackedFiles=no`).

One known difference: with a tag named like the workspace's branch, `git merge` takes the tag, while
the script compares the branch. Nothing here makes such a tag.

### Worktree add time limit

What happened (2026-12-18): worker worktrees of an orchestrator could not be cleaned up. Their
workspace worktree was listed as `locked initializing`, so `git worktree prune` skipped it after
the folder was deleted, and `git branch -d` refused its merged `ceh-ws/` branch as still checked
out. The cause: `git worktree add` writes a `locked` file with the reason `initializing` before it
checks out, and deletes it only when it finishes. The hook ran the add with the 10 s timeout every
git call has, and a checkout of a workspace of about 1,500 files took 4.9 s on an idle machine, so
under load (several workers starting at once, a virus scanner) it passed 10 s and git was killed
with its lock left behind. On Windows the kill reaches only `git.exe`: its checkout child keeps
running and finishes the folder, so the worktree looked whole and nobody noticed until cleanup.

The first fix, in 3.0.21, gave the add 25 s of its own and removed the half-made worktree after a
timeout. It did not hold: see the next section, which describes what the script does now.

Checks run on Windows with git 2.56.0.windows.4, in throwaway repos:

- After a kill of `git.exe` alone, the checkout child kept writing: one test folder grew from 1
  file to 3,900 over 9 s. A `worktree remove --force --force` run during that write failed
  (`Directory not empty`), and the folder, the record and the branch stayed. After a tree kill the
  same remove exited 0 and left no record, lock or folder, in three of three runs.
- A side finding: the old add returned only after the child ended, 16 s for a 10 s timeout,
  because the child held the captured output pipes open.

### Cut-off workspace copies

What happened (2026-12-20 and 2026-12-22): the start hook of workers w115, w122, w123 and w124 was
stopped by Claude Code at its 30 s limit. Their transcripts hold a `hook_cancelled` entry with
`timedOut: true` after 31 to 37 s. The add's own 25 s limit never fired, because it counted from the
start of the add, and the add began 8 to 12 s into the hook, after Python, the first git calls and
the commit of the main workspace. The add then wrote about 50 files a second, a sixth of its idle speed. Claude Code stops
the whole process tree and discards the output, so the copy stayed half made and nobody was told.

Why that loses files: git writes the index of a new worktree last. In a half-made copy the index is
missing, so every file not written yet reads as deleted. Only the leftover `index.lock` stops a
commit. In w115 it was removed by hand, and the next hook committed and merged the deletion of the
last 205 of 1,522 files (`f3b4e923` in the workspace repo).

What the script does now:

- The start hook makes no copy itself since 2026-12-26. It starts a detached `copy-worker`, which
  commits the main workspace and adds the copy, and waits for it until `HOOK_BUDGET` (20 s from the
  hook's own start) ends. A copy that is whole by then gives the usual note. Otherwise the session is
  told to wait, with a Bash command that ends once the copy is whole, and the worker goes on. Before
  that the hook killed the add at its budget: on a loaded machine one start alone got 341 of
  1,805 files, because 12 s were gone before the add began and it wrote about 40 files a second.
- The worker has `COPY_TIME` (10 minutes), so a hung git ends some day. Past it, it kills git's
  process tree and keeps the half-made copy, which `repair()` goes on with. While git runs, the worker
  touches the hold every `BEAT` (10 s), so no other hook takes the copy for a cut-off one.
- The hooks reference allows a process that outlives its hook when its stdout and stderr are
  redirected, which `detach()` does. It does not say what happens to such a process when the hook
  itself times out, so the hook must end before Claude Code's 30 s.
- `create()` writes a hold, `.git/ceh-held/<branch hash>` in the main workspace, before the add and
  removes it once the copy is whole. The hold names the commit the copy started from. A copy is
  half made while its hold exists, or when git still locks it as `initializing` or it has no index,
  which covers copies cut off by older versions. No event commits or merges from one, and
  `catch_up()` holds its branch back. Filling the index, clearing git's lock, or removing the
  worktree does not release the branch. An older version wrote no hold, so the first event that sees
  such a copy writes it: one in the worktree, or a start in the main checkout when the branch has
  commits not merged yet.
- `repair()` runs before each event in the worktree, so at the next Stop too, once the locks and
  the hold are 60 s old, longer than any hook runs. It reads the index from `HEAD`, writes the files
  that are missing or cut short, and takes in what the main workspace committed since. The last
  file written can be cut short (0 bytes in w123 and w124). A file counts as cut short when it is
  the beginning of the committed one and was written within 60 s of the start of an add or repair.
- The copy stays held, with the files named to the session, in two cases: a commit made in it
  changed or deleted a file that existed before, or a file lacks lines the committed version has.
  The second also catches a worker's own deletion of lines, because it looks the same as text
  written over a missing file. Putting the lines or files back releases the copy at the next event.
  The message also gives the command that releases it as it is. The missing files are written
  first, or the next commit after a release would delete them.
- The check of commits counts only what the branch would change in the main workspace. Once the main
  branch was merged into the copy, the main workspace's own edits are not the copy's, and the
  message names the version that holds them.
- A copy on another branch than the main workspace expects is not repaired. A git command that keeps
  failing is named together with a way to start over.
- After a repair that used up the time, Stop leaves the commit to the next event, and `subagent-end`
  leaves commit and merge to a detached `end-worker`. Claude Code's 30 s stop then cannot land
  inside either one.
- `prune()` unlocks a cut-off record whose folder is gone, so `git branch -d` works again.
- The add uses `checkout.workers=8`. In throwaway repos on the busy machine, 1,540 files took 26.3 s
  with one worker and 14.9 s with eight, and 500 files took 9.1 and 15.8 s against 5.8 and 3.7 s.

The first version of this fix, never released, trusted git's lock and compared files only by their
beginning. A review on 2026-12-22 reproduced four ways that could still delete or empty a file in
the main workspace: a missing file committed as a rename, a short file committed by hand, text
appended to a missing or short file, and a removed worktree whose branch was then merged. The hold
and the two checks above close them. A second review the same day found two more, both reached by
following the script's own message: removing a copy that an older version left, and restoring files
the main workspace had changed since.

Not covered: a worker that removes the end of a file within 60 s of the add or of a repair gets it
back. A copy an older version left is not held if its worktree is removed before any hook of this
version ran there or in the main checkout.

### A worktree with no workspace copy

What a session did without its copy, checked on 2026-12-18 in a throwaway project whose
`.gitignore` lists `.agents_workspace/`, as this repo's does: the start hook gave the usual note
to commit workspace files, and nothing else. A file written to `.agents_workspace/` made a plain
folder inside the source worktree. `git -C .agents_workspace add` failed there because the source
repo ignores the path, and `git -C .agents_workspace commit` committed whatever source file was
staged, on the source branch. Stop and session end committed and merged nothing, and the next
start found the plain folder, so `create()` returned and the worktree was never added. Removing
the worktree deletes the folder and the files in it.

Since then a start in a linked worktree that ends with no workspace repo at
`<worktree>/.agents_workspace`, after a failed add or with a plain folder in the way,
replaces the commit note with one that says the copy is missing, to write nothing there, and to
tell the user, a worker session by a blocked report. `orchestrate-worker-sessions` relays that
report to the user. The note goes out on `SessionStart`, `PostToolUse` (`EnterWorktree`) and
`SubagentStart`, as `additionalContext`, which the hooks reference documents for all three. No
restart of the add is built (backlog row 113).

Not proven: that the note reaches a `claude --bg` worker, which the docs do not cover, though a
`--bg` worker received this hook's commit note by the same route on 2026-12-18.

## Skill-started guard

A skill another skill's steps only name ("following `commit`") still has to be started: that
wording is how all three were skipped in one session.

## Artifact hooks

`artifact-render-hook.py` (PostToolUse) checks a written code review (`code-review/v4`) or period
retro (`period-retro/v3`) YAML against its model and renders its Markdown.
`generated-md-guard.py` (PreToolUse) denies a hand edit to the generated Markdown, which the next
render would overwrite.

## Scripts

| Script                                                             | Purpose                                                                                                                                                                                                                         |
| ------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `scripts/branch-guard.py`                                          | `PreToolUse` hook: deny file edits on the default branch (see [Branch guard](#branch-guard))                                                                                                                                    |
| `scripts/sync-agents-workspace.py`                                 | Workspace sync and PR checkpoint hook on `SessionStart`, `PreToolUse` (`Bash`, `PowerShell`), `PostToolUse` (`EnterWorktree`), `Stop`, `SessionEnd`, `SubagentStart` and `SubagentStop` (see [Workspace sync](#workspace-sync)) |
| `scripts/skill-started-guard.py`                                   | `PreToolUse` hook: deny a commit, changelog or README edit until its skill was started (see [Skill-started guard](#skill-started-guard))                                                                                        |
| `scripts/artifact-render-hook.py`, `scripts/generated-md-guard.py` | The artifact hooks (see [Artifact hooks](#artifact-hooks))                                                                                                                                                                      |
| `scripts/artifact.py`, `skills/<skill>/scripts/artifact.py`        | Check a code review or period retro YAML against its model, or render its Markdown, through uv                                                                                                                                  |
| `skills/update-changelog/scripts/check-semver.py`                  | Validate `CHANGELOG.md` — semver format, date order, no duplicates; accepts `-` or `—` date separators (used by `update-changelog`)                                                                                             |
| `skills/update-changelog/scripts/collect-changes.py`               | Print the commits since the last tag by changelog section, with the bump level and next version                                                                                                                                 |
| `skills/write-period-retro/scripts/collect-period-history.py`      | Print a period's commits by group, merges, churn, reverts, fixes of a fix, and pull request times and sizes                                                                                                                     |
| `skills/commit/scripts/check-commit-message.py`                    | Check a commit message's type, scope, lengths, blank line, final period and workspace names                                                                                                                                     |

```bash
python3 skills/update-changelog/scripts/check-semver.py CHANGELOG.md
```

`tools/validate-plugins/tests/test_git_workflow_scripts.py` tests the last three. The landing and
cleanup commands of `pull-request` have no script on purpose: each one pushes, merges, rebases,
switches a branch or deletes, and a script would show the permission check one `python3` call in
place of them.

## History

Since 2026-11-14 this plugin saves and reads product files in `.agents_workspace/product/`.
