# Worker states

What a worker of the orchestrator can be, and what moves it. This is the reference that
`orchestrate-worker-sessions`, the orchestration file's Markdown view and the plugin README
follow. Step numbers name the steps of that skill.

## The states

| State           | What it means                                                                                               | Read from the orchestration file                                                                              |
| --------------- | ----------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| Working         | The worker's session is starting, or it is doing a task                                                     | `status: starting` or `busy`, and no landing (below)                                                          |
| Waiting for you | The worker reported, and the orchestrator waits for your answer                                             | `status: idle`, and no landing, running or queued                                                             |
| Landing         | The orchestrator is merging the worker's branch, with the worker preparing and recording it                 | the newest task is a prepare or record task, `sent`, or `reported` as `done` with `needs_user: none`. Derived |
| Closed          | The worker's session is stopped and holds no slot. Its branch can be landed or removed, and a task wakes it | `status: closed`                                                                                              |
| Lost            | The worker's session is gone. It stays in the file until you are told                                       | `status: lost`                                                                                                |

A worker that landed or was removed is out of the file, which is no state.

A prepare task's goal is `Prepare branch <branch> for landing`, and a record task's is
`Record the landing of branch <branch>`. One that comes back blocked, failed or with a question
makes the worker Waiting for you, whatever else is queued. Otherwise a worker whose prepare task
waits in `held` behind another landing has its answer already, gets no question card, and shows in
the Markdown view as "landing queued, no answer needed". A worker holds one of the worker slots while Working, Waiting for you or Landing:
every `status` of `starting`, `busy` or `idle`.

## The diagram

```mermaid
stateDiagram-v2
    state "Waiting for you" as waiting
    [*] --> Working: task
    Working --> waiting: report with an answer to give
    Working --> Closed: report with nothing to answer or land, or close
    waiting --> Working: answer, change or next task
    waiting --> Closed: close
    waiting --> Landing: land
    Closed --> Working: new task
    Closed --> Landing: land
    Landing --> waiting: merge stops, or a landing task has a question
    Landing --> Working: change
    Landing --> Closed: close
    Landing --> [*]: merge succeeds, or remove
    Working --> [*]: remove
    waiting --> [*]: remove
    Closed --> [*]: remove
    Working --> Lost: start fails or session disappears
    waiting --> Lost: session disappears
    Landing --> Lost: session disappears
    Closed --> Lost: session disappears
    Lost --> [*]: you are told
```

## Transitions

Set by the plan `20261221-210051-one-question-per-worker-report`:

| From                                         | Event                                                                                                                      | To                                          | Holds a slot |
| -------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------- | ------------ |
| (none)                                       | a task starts a worker, or a held task starts as a slot frees (4)                                                          | Working                                     | yes          |
| Working                                      | a report arrives that you can answer (6)                                                                                   | Waiting for you                             | yes          |
| Working                                      | a `done` report arrives with no question, no queued task and nothing to land (6)                                           | Closed, and you are told                    | no           |
| Working                                      | a progress note, a handover, a restarted orchestrator's ask, or a resume (2, 5, 6)                                         | Working                                     | yes          |
| Working                                      | an idle notice with no report: the worker is asked once for it (6)                                                         | Working                                     | yes          |
| Working                                      | a later idle notice still with no report, the worker not running (6)                                                       | Working; you are offered ask again or close | yes          |
| Waiting for you                              | an answer, try again, a change you type, or next task (7)                                                                  | Working                                     | yes          |
| Waiting for you                              | an answer to one of a report's questions, with others still open: it is kept for the task that carries them all (7)        | Waiting for you                             | yes          |
| Waiting for you                              | an answer about a work task that leaves the worker nothing to do (7)                                                       | Waiting for you, or Closed, by step 6       | by state     |
| Any state but Lost                           | close, unless the worker's last branch is in (7)                                                                           | Closed                                      | no           |
| Waiting for you                              | land, or land again (7)                                                                                                    | Landing, or queued behind another landing   | yes          |
| Waiting for you                              | an answer on a prepare or record task (7)                                                                                  | Landing                                     | yes          |
| Queued landing or Landing                    | a change or new work you type before its last branch is in: its landing is called off (7)                                  | Working                                     | yes          |
| Landing, or Waiting for you on a record task | a change you type once its last branch is in: it goes to a fresh worker (7)                                                | as before                                   | yes          |
| Landing, or Waiting for you on a record task | a close once its last branch is in, or an answer on its record task that leaves nothing to do: the landing is finished (7) | out of the file                             | no           |
| Landing                                      | a check outside the required ones is not green, or the permission check refuses a command: you are asked (7)               | Landing                                     | yes          |
| Queued landing                               | the landing before it ends (7)                                                                                             | Landing                                     | yes          |
| Landing                                      | the prepare report, the merge, the record task (7)                                                                         | Landing                                     | yes          |
| Landing                                      | the merge stops, such as on red CI, or a landing task comes back needing an answer (7)                                     | Waiting for you                             | yes          |
| Landing                                      | the merge succeeds and is recorded (7)                                                                                     | out of the file                             | no           |
| Closed                                       | a new task or land, with a slot free (7)                                                                                   | Working, or Landing                         | yes          |
| Closed                                       | a new task or land at the worker limit, or a land while another landing runs (7)                                           | Closed, the task queued                     | no           |
| Closed                                       | its session list no longer holds it, seen by a new orchestrator (2)                                                        | out of the file                             | no           |
| Any state but Lost                           | remove (7)                                                                                                                 | out of the file                             | no           |
| Any state with a session                     | the session disappears, or never starts (4, 6)                                                                             | Lost                                        | no           |
| Lost                                         | you are told, with a re-brief offered when its task was unfinished (7)                                                     | out of the file                             | no           |

## What else each event changes

"Queued tasks" are the `held` entries with `worker` set to this worker: the rest of its chain, a
queued landing, or a task for a closed worker.

| Event                  | Session                                                | Branch and worktree                                        | Queued tasks                                           |
| ---------------------- | ------------------------------------------------------ | ---------------------------------------------------------- | ------------------------------------------------------ |
| a task starts a worker | started with `claude --bg`                             | created                                                    | the rest of its chain held                             |
| report arrives         | idle                                                   | as is                                                      | as is                                                  |
| next task              | running                                                | as is                                                      | the next one is sent                                   |
| a change or new task   | running; resumed when closed                           | as is; a pushed branch and open pull request stay          | queued landings dropped, their branches named to you   |
| an answer to a report  | running                                                | as is                                                      | as is                                                  |
| close                  | stopped; its workspace branch merged into the main one | as is                                                      | all dropped, and named to you                          |
| land                   | prepares, then records; resumed when closed            | pushed, pull request, merged                               | land is not offered while a chain task is queued       |
| merge succeeds         | stopped, workspace merged, `claude rm`                 | merged; local branch deleted; local default fast-forwarded | none left                                              |
| merge stops            | idle                                                   | what is public stays: the pushed branch, the pull request  | queued landings dropped, and queued anew by land again |
| remove                 | stopped, workspace merged, `claude rm`                 | deleted; refused while uncommitted changes remain          | dropped, and named to you                              |
| session disappears     | gone                                                   | as is                                                      | dropped, and named to you                              |

Tasks that wait for this worker to land, `held` entries with `after`, start as fresh tasks once
it lands. When it is closed, lost or removed instead, you are asked whether to start each now,
keep it waiting (only while the worker is closed in the file) or drop it.

## Task statuses

A task's `status` records whether its report came back and was answered.

| From       | Event                                                                                 | To         |
| ---------- | ------------------------------------------------------------------------------------- | ---------- |
| `sent`     | the worker's report parses and names this task (6)                                    | `reported` |
| `sent`     | a report that does not parse, or one the file check blocks (6)                        | `sent`     |
| `sent`     | a report from a closed worker, or on a task that is no longer its worker's newest (6) | `answered` |
| `reported` | you answer about it: land, close, next task, try again, a reply, a change (7)         | `answered` |
| `reported` | you answer one of the report's questions while another is open (7)                    | `reported` |
| `reported` | the orchestrator closes the worker with no question (6)                               | `answered` |
| `reported` | prepare task: the branch is in, the landing stops, or you answer it (7)               | `answered` |
| `reported` | record task: `done` with no question, or you answer it (7)                            | `answered` |

A landing that stops sets its prepare task `answered` at once, so the worker reads as Waiting for
you again, with land again and close as its answers. A landing cut short because the
orchestrator's session ended keeps its prepare task `reported`, so a new orchestrator still reads
it as Landing and picks it up (step 7, Pick up a landing). A prepare task still `sent` when its
worker is closed stays `sent` until a late report comes, and holds up no other landing: only a
worker's newest task counts, and the worker is woken only for a task that can be sent at once.

A file written up to plugin version 1.0.37 may hold other task statuses. They read as `answered`,
and an idle worker with one waits for you.
