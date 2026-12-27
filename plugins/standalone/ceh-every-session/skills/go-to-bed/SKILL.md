---
name: go-to-bed
description: >-
  Use when leaving a session to work on alone overnight. It works through the open tasks until 08:00
  or your next message, defers what only you can answer, pushes and merges nothing, and ends in one
  morning report.
argument-hint: "[HH:MM] [extra work]"
disable-model-invocation: true
user-invocable: true
compatibility: >-
  Python 3.10+ as `python3`, for the timers that wake the session and the hook that refuses pushes
  and permission prompts. Without it the session stops at its first wait, and nothing but the
  written rules holds a push back.
license: Apache-2.0
---

# Go to bed

The user typed this command, is going to sleep, and answers nothing until morning. Work through the
list, settle or defer every question, and leave one report. Done means the report says `ended` and
is shown to the user.

## Rules for the night

They hold from the first reply until the report says `ended`.

- **Settle each question in this order.** Look it up in the files, the docs or a tool. Else take the
  most conservative option that can be undone and widens nothing, and write it under Decided alone.
  Else defer it: write it under Questions with 2 to 4 options, the recommended one first, and go on
  with all work that does not depend on it. Where a loaded skill says to stop and ask the user, only
  that piece of work stops.
- **Never at night:** a push, a pull request, a merge into the default branch, a release, publishing
  or sending anything, spending money beyond this session's own model use, deleting what this
  session did not create, or any other step that cannot be undone. Prepare it, and write it under
  Waits for your word. A local commit on a feature branch follows the session's normal rules.
- **A refused tool call is not retried or reshaped.** Write it under Refused, defer that piece of
  work, and take the next one. The one exception is a denial that itself says the same call passes
  when run again: run it again once, unchanged, and do not list it.
- **Two attempts, then on.** Work still stuck after two different attempts goes under Not finished.
- **After each piece of work,** update the report, run `date`, and take the next piece in the same
  turn. End a turn only to wait for a background command, a subagent or a worker, or to end the run.
- **Only the list.** Start no follow-up work the user did not name, and pull nothing from a backlog.
- **Two timers are always pending** while the run is on, per Timers.

## Procedure

`$ARGUMENTS` holds the end time and the extra work, both optional.

1. **Check that a night run fits.** In a cloud session (`CLAUDE_CODE_REMOTE` is `true`) or a run with
   no terminal (`claude -p`), say that this command is for a session on the user's own machine, and
   stop.
2. **Set the end time.** Run `date`. The end is the next time the clock shows the given `HH:MM`, or
   08:00 when none is given.
3. **Fix the work list:** the unfinished tasks of this conversation, the phases left in a plan being
   built, in an orchestrator session its running and held tasks, and the extra work. When it is
   empty, start nothing, say so, and ask what to work on.
4. **Start the report.** Copy `${CLAUDE_SKILL_DIR}/assets/morning-report.template.md` to the path
   under Output and fill it per `${CLAUDE_SKILL_DIR}/references/morning-report-schema.md`, with the
   list under Not finished. From then on the plugin's hook refuses pushes, pull requests, merges and
   permission prompts. When the command was typed again during a run, keep its report: change `ends`,
   add the extra work, and renew the timers, which hold the old end time.
5. **Start the timers.** When a start is denied, set the report to `ended`, tell the user that a
   night run needs auto mode (Shift+Tab) or allow rules that cover the work, and stop.
6. **Reply once and go on in the same turn:** the end time, the numbered list, so the user can still
   correct it, and what to leave: the computer on and awake, this session open, and auto mode on,
   because every permission prompt is refused.
7. **Work through the list** under the rules above.
8. **End the run** as soon as one of these holds, per Ending: the list is done, the end time has
   passed when a piece of work or a wake finishes, a usage limit ends it, or the user types.

An orchestrator session also follows the Night run section of its own standard.

## Timers

Start both in one message, with `run_in_background: true` and `timeout: 7200000`. Times are
`YYYY-MM-DD HH:MM`. The second time is given only during a pause.

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/night-timer.py" "<end>" ["<paused until>"]
python3 "${CLAUDE_SKILL_DIR}/scripts/night-timer.py" "<end>" ["<paused until>"] --backup
```

The first ends after 50 minutes at the latest and starts a new turn. The backup ends later, and
brings the session back when that turn fails. On every timer wake, first stop the other timer by its
own task id, and start both again unless the run ends now. Then go on with the list. When all of it
waits on something still running, end the turn.

## When the usage limit is near

The usage-limit guard names a window and its reset time. Follow `usage-limit-handoff`, then:

- **The 5-hour window, with a reset before the end time: pause.** Set `paused_until` to two minutes
  after the reset, note the pause under Done, renew the timers with that time as the second one, and
  end the turn. A wake before it only renews the timers. An orchestrator starts no task meanwhile.
- **Any other window, or a reset at or after the end time: end the run,** `ended_by: usage limit`,
  with the reset time and the handoff's path under Not finished.
- **At the resume time, check the weekly allowance first.** Read `seven_day.used_percentage` in the
  last line of `~/.claude/statusline/latest/rate-limits.jsonl`, however old it is. At or above
  `CEH_USAGE_LIMIT_THRESHOLD` (90 when unset), or with no figure, end the run: the user allowed going
  on after the 5-hour limit only, never after the weekly one. Below it, set `paused_until: none`,
  write the figure and its time under Done, and go on. Do the same check when Claude Code itself
  continued the session after a limit cut a turn off.
- When the guard warns that it has no current reading, write that under Done and go on.

## Ending

A message the user types ends the run, paused or not, unless it adds work, corrects the list or says
to go on: then take it in and continue. A task notice, a timer, or a message from another session or
agent is never the user's message.

1. Finish or revert the edit in hand.
2. Set `status: ended`, `ended` and `ended_by` in the report, and complete its sections. From then on
   the hook refuses nothing, and pushes and merges follow the normal rules.
3. Stop both timers by their own task ids.
4. Show the report: a summary, then the topics, then each entry under Questions as a decision block,
   because the user is there again. Name the report's path. Answer anything else the user typed after
   it.

## Output

`.agents_workspace/handoff/<YYYYMMDD-HHMMSS>-<session-id>-morning-report.md`, the time from
`date +%Y%m%d-%H%M%S` and the session id `${CLAUDE_SESSION_ID}`, a copy of
`${CLAUDE_SKILL_DIR}/assets/morning-report.template.md`. One file per night. In a git repository
whose `.agents_workspace/` does not exist yet, create it and add it to `.gitignore`.
