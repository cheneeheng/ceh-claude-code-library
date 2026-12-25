# Personas and severity

Shared by `simulate-newcomer-first-run` and `review-interface`. Both dispatch walkers under these personas and
rank what the walkers report on this scale.

## The personas

Five constraints, each catching a distinct failure class. Pass the constraint to the walker
verbatim.

| Persona               | Holds this constraint the whole way                                                                                                                                                                                          | Catches                                                                                                  |
| --------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------- |
| **Blank Slate**       | Knows the audience baseline and nothing beyond it: no domain vocabulary, no prior knowledge of this product. Reads only what is on the screen or page. Assumes nothing is safe to click until told. _(the 5-year-old proxy)_ | Undefined jargon, invisible affordances, "obvious" next steps that are not, assumed prerequisites        |
| **Cautious Returner** | Will not take any action whose outcome is not stated in advance. Needs to see what happened after every action. Afraid of losing work. _(the 95-year-old proxy)_                                                             | Missing confirmation, silent success, irreversible actions, no undo, no way to check state               |
| **Interrupted**       | Leaves for ten minutes mid-task and may close the tab or terminal. Comes back and must resume.                                                                                                                               | Lost state, expired sessions/tokens, multi-step flows with no progress marker or resume path             |
| **Wrong Turn**        | Does the wrong thing first: wrong button, wrong value, skips a required step, then tries to recover.                                                                                                                         | Dead ends, unrecoverable errors, blame copy, no back, validation that fires too late                     |
| **Small Screen**      | 360px viewport, slow link, or an 80-column terminal. Keyboard only.                                                                                                                                                          | Offscreen primary action, layout collapse, hover-only affordances, no loading feedback, truncated output |

`Small Screen` covers the _environment_, not conformance. WCAG mechanics, contrast ratios, ARIA,
focus traps, belong to `ceh-web-frontend:make-ui-accessible`; delegate rather than re-deriving
them, and say in the report that you did.

## The walker brief

The prompt to each walker is this one fenced `yaml` block and nothing else. The walker reads it by
key, so keep every key.

```yaml
persona: "<name from the table above>"
constraint: "<its constraint from the table, verbatim>"
goal: "<one observable outcome>"
milestones:
  - milestone: "M1"
    checkpoint: "<what the walker can observe once it is reached>"
    budget: <most actions it should take>
baseline: "<what the audience already knows>"
entry_point: "<path, command, or file holding a page's text or screenshot>"
allowlist:
  - "<path, command, or file holding a page's text or screenshot>"
may_change_state: <true | false>
setup:
  - "<command that makes the walker's own copy of the target>"
copy_code_blocks: <true | false>
```

- Write every brief out in full. A walker sees nothing of this session, so a word that stands for
  text you wrote elsewhere, such as `SHARED_BRIEF`, reaches it as that word.
- Add no return format and no rule of your own. The walker's definition holds both, and a second
  return format replaces the keys you read the walk by.
- **milestones:** in walking order, the last one the goal itself. A goal with no milestones is one
  `M1` row whose `checkpoint` is the goal.
- **may_change_state:** whether the walker may run commands that write, install or start something.
- **setup:** run before the walk and not counted as actions, `[]` when there is nothing to set up.
  Point `entry_point` and `allowlist` into the copy it makes.
- **copy_code_blocks:** `true` makes the walker paste each code block on its path unedited and
  report each one that does not do what the doc shows.

A walker that could not start returns a block with the one key `missing_inputs`, naming the keys
that were absent, empty or unusable. It is no walk and no finding: correct those keys and dispatch
a new walker with the whole brief.

## Severity

Severity comes from what actually happened to a walker, never from how bad something looks to the
auditor.

| Severity     | Assigned when                                                                                                |
| ------------ | ------------------------------------------------------------------------------------------------------------ |
| **Blocker**  | A persona could not complete the goal, or completed it wrongly believing it was right                        |
| **Detour**   | Completed it, but only after backtracking, guessing between options, or looking outside what they were given |
| **Friction** | Completed it, but with avoidable doubt: "did that work?"                                                     |
| **Polish**   | No effect on any walker's completion                                                                         |
