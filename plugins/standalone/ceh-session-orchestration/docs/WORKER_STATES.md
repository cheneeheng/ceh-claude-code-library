# Worker states

What a worker of the orchestrator can be, and what moves it. This is the reference that
`orchestrate-worker-sessions`, the orchestration file's Markdown view and the plugin README
follow. Step numbers name the steps of that skill.

## The states

| State           | What it means                                                                               | Read from the orchestration file                                                                                                                           |
| --------------- | ------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Starting        | The orchestrator has written the worker down and is starting its session                    | `status: starting`                                                                                                                                         |
| Working         | The worker is doing a task                                                                  | `status: busy`, and no landing (below)                                                                                                                     |
| Waiting for you | The worker reported, and the orchestrator waits for your answer                             | `status: idle`, and its newest task that is not a prepare or record task has a report, status `reported`, `accepted` or `rejected`, and no `kept`. Derived |
| Kept            | You kept the worker: it stays open as it is and can take a new task                         | `status: idle`, and that task has `kept: true`. Stored                                                                                                     |
| Landing         | The orchestrator is merging the worker's branch, with the worker preparing and recording it | a prepare or record task of the worker is `sent` or `reported`, whether `status` is `busy` or `idle`. Derived                                              |
| Closed          | The worker's session is stopped and takes no new task; its branch waits for land or remove  | `status: closed`                                                                                                                                           |
| Lost            | The worker's session is gone                                                                | `status: lost`                                                                                                                                             |
| Removed         | The worker, its session, worktree and local branch are gone                                 | the worker is no longer in the file                                                                                                                        |

A prepare task's goal is `Prepare branch <branch> for landing`, and a record task's is
`Record the landing of branch <branch>`. A worker holds one of the worker slots while Starting,
Working, Waiting for you, Kept or Landing: every `status` of `starting`, `busy` or `idle`.

## The diagram

```mermaid
stateDiagram-v2
    state "Waiting for you" as waiting
    [*] --> Starting: task
    Starting --> Working: session is up
    Working --> waiting: report arrives
    waiting --> waiting: accept or reject
    waiting --> Kept: keep
    waiting --> Working: new task or reply
    Kept --> Working: new task
    waiting --> Closed: close
    Kept --> Closed: close
    waiting --> Landing: land
    Kept --> Landing: land
    Closed --> Landing: land
    Landing --> Removed: merge succeeds
    Landing --> waiting: merge stops
    waiting --> Removed: remove
    Kept --> Removed: remove
    Closed --> Removed: remove
    Starting --> Lost: start fails
    Working --> Lost: session disappears
    waiting --> Lost: session disappears
    Kept --> Lost: session disappears
    Landing --> Lost: session disappears
    Lost --> Removed: you are told
    Removed --> [*]
```

## Transitions

The base table, confirmed by the user on 2026-12-16:

| From                            | Event                          | To                             | Holds a slot |
| ------------------------------- | ------------------------------ | ------------------------------ | ------------ |
| Starting                        | session is up                  | Working                        | yes          |
| Working                         | report arrives                 | Waiting for you                | yes          |
| Waiting for you                 | accept or reject               | Waiting for you, verdict saved | yes          |
| Waiting for you                 | keep                           | Kept                           | yes          |
| Waiting for you, or kept        | new task or reply              | Working                        | yes          |
| Waiting for you, or kept        | close                          | Closed                         | no           |
| Waiting for you, kept or closed | land                           | Landing                        | yes          |
| Landing                         | merge succeeds                 | Removed                        | no           |
| Landing                         | merge stops, such as on red CI | Waiting for you                | yes          |
| Waiting for you, kept or closed | remove                         | Removed                        | no           |
| Any state with a session        | session disappears             | Lost                           | no           |

Rows the skill adds, which the base table leaves out:

| From     | Event                                                                    | To                                          | Holds a slot |
| -------- | ------------------------------------------------------------------------ | ------------------------------------------- | ------------ |
| (none)   | a task starts a worker, or a held task starts as a slot frees (4)        | Starting                                    | yes          |
| Starting | the start command fails, or the worker never shows in the list (4.6)     | Lost                                        | no           |
| Lost     | you are told, with a re-brief offered when its task was unfinished (7)   | Removed; a re-brief starts a new worker     | no           |
| Closed   | its session list no longer holds it, seen by a new orchestrator (2)      | Removed                                     | no           |
| Closed   | land at the worker limit (7)                                             | Closed, the land queued                     | no           |
| Working  | a progress note, a handover to a new orchestrator, or a resume (2, 5, 6) | Working                                     | yes          |
| Working  | an idle notice with no report: the worker is asked once for it (6)       | Working                                     | yes          |
| Working  | a later idle notice still with no report, the worker not running (6)     | Working; you are offered ask again or close | yes          |
| Kept     | accept or reject                                                         | Kept, verdict saved                         | yes          |
| Landing  | the prepare report, a conflict answered, the merge, the record task (7)  | Landing                                     | yes          |

## What else each event changes

"Queued tasks" are the `held` entries with `worker` set to this worker, the rest of its chain.

| Event                  | Session                                                         | Branch and worktree                                        | Queued tasks                            |
| ---------------------- | --------------------------------------------------------------- | ---------------------------------------------------------- | --------------------------------------- |
| a task starts a worker | started with `claude --bg`                                      | created                                                    | the rest of its chain held              |
| report arrives         | idle                                                            | as is                                                      | as is                                   |
| accept                 | idle                                                            | as is                                                      | the next one is sent                    |
| reject                 | idle                                                            | as is                                                      | as is                                   |
| keep                   | idle, still running                                             | as is                                                      | the next one is sent                    |
| new task or reply      | running; past 55 minutes idle, a new session in the same folder | as is                                                      | as is                                   |
| close                  | stopped; its workspace branch merged into the main one          | kept                                                       | dropped, and named to you               |
| land                   | prepares, then records; resumed or restarted when closed        | pushed, pull request, merged                               | land is not offered while any is queued |
| merge succeeds         | stopped, workspace merged, `claude rm`                          | merged; local branch deleted; local default fast-forwarded | none left                               |
| merge stops            | idle                                                            | what is public stays: the pushed branch, the pull request  | as is                                   |
| remove                 | stopped, workspace merged, `claude rm`                          | deleted; refused while uncommitted changes remain          | dropped, and named to you               |
| session disappears     | gone                                                            | as is                                                      | dropped, and named to you               |

Tasks that wait for this worker to land, `held` entries with `after`, start as fresh tasks once
it lands. When it is closed, lost or removed instead, you are asked whether to start each now,
keep it waiting (only while the worker is closed in the file) or drop it.

## Task verdicts

A task's `status` records what came back and what you made of it. It moves apart from the
worker's state: accept and reject change no worker state.

| From                               | Event                                                          | To         |
| ---------------------------------- | -------------------------------------------------------------- | ---------- |
| `sent`                             | the worker's report parses and names this task (6)             | `reported` |
| `sent`                             | a report that does not parse, or one the file check blocks (6) | `sent`     |
| `reported`                         | accept, or land, which counts as accepting (7)                 | `accepted` |
| `reported`                         | reject (7)                                                     | `rejected` |
| `reported`                         | reply to a blocked or failed report (7)                        | `answered` |
| `reported`                         | new work sent to the worker with no verdict (7)                | `answered` |
| `accepted`                         | `reject w<n>`                                                  | `rejected` |
| `rejected`                         | `accept w<n>`, or land                                         | `accepted` |
| `reported`, `accepted`, `rejected` | keep: adds `kept: true`, the status stays                      | the same   |
| prepare `reported`                 | the landing goes on, or it stops (7)                           | `accepted` |
| prepare `reported`                 | reply to a blocked report on a conflict (7)                    | `answered` |
| record `reported`                  | `done` with no question, or remove (7)                         | `accepted` |

A landing that stops sets its prepare task `accepted` at once, so the worker reads as Waiting for
you again, with land again, keep and close as its answers. A landing cut short because the
orchestrator's session ended keeps its prepare task `reported`, so a new orchestrator still reads
it as Landing and picks it up (step 7, Pick up a landing).

A verdict always targets the worker's newest task that has a report and is not a prepare or
record task, so a verdict typed during a landing leaves the landing alone.
