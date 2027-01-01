---
name: review-error-messages
description: >-
  Load this skill when writing or reviewing text a user reads when something goes wrong: exception
  text, validation copy, CLI failures, toasts, HTTP error bodies. Trigger on "improve the error
  messages", "this error is useless", "unhelpful error".
disable-model-invocation: false
user-invocable: false
compatibility: >-
  Checking and rendering the report's YAML needs uv 0.4.19+; without it the report is saved unchecked and
  unrendered.
license: Apache-2.0
---

# Review error messages

Error messages are the most-read and least-reviewed text in any product. They are read at the exact
moment the user is least able to interpret them, and they are almost always written by the person
who least needs them, which is why "an error occurred" survives to production.

This applies to **libraries as much as UIs**. A library's usability _is_ its signatures, its
defaults, and its error text; a `ValueError` with no offending value is the same defect as a toast
saying "failed".
The work is done when every harvested message has a triage row marked rewritten, or left alone with
a stated reason, and the file under Output exists.
When you are writing new error text rather than reviewing what exists, apply the Rules to the
messages you write, and skip the Procedure, the report and Fixing findings.

## Procedure

### 1. Harvest every user-reachable string

Grep the whole surface, then filter to what a user can actually reach. Adapt patterns to the stack:

```bash
# Python
grep -rn "raise \|assert .*,\|logger.error\|HTTPException(" --include='*.py' .
# TypeScript / JS
grep -rn "throw new\|console.error\|toast.error\|setError(" --include='*.ts' --include='*.tsx' .
# Go / Rust
grep -rn "errors.New\|fmt.Errorf\|panic(\|Err(\|bail!\|anyhow!" .
# CLI / shell
grep -rn "echo .*[Ee]rror\|>&2\|exit 1" --include='*.sh' .
```

Also collect the ones grep will not find: framework-generated validation messages, HTTP status
bodies produced by middleware, database constraint violations that reach the surface verbatim, and
third-party library errors you pass through unwrapped. **A pass-through error is your error**: the
user does not know which package produced it.

### 2. Triage into a table

One row per message. Fill the three parts (see The three-part rule) with ✓/✗ before writing any
rewrite: the pattern in the ✗ column usually shows one systemic cause (a shared handler, a wrapper
that swallows detail) worth fixing once instead of thirty times.

| #   | Location            | Current text   | 1   | 2   | 3   | Severity | Rewrite                                                                                       |
| --- | ------------------- | -------------- | --- | --- | --- | -------- | --------------------------------------------------------------------------------------------- |
| 1   | `api/booking.py:88` | `invalid date` | ✗   | ✗   | ✗   | Blocker  | `Couldn't save the booking: "31/02/2026" isn't a real date. Use YYYY-MM-DD, e.g. 2026-02-28.` |

### 3. Rank by recoverability

Severity is **whether the reader can act on the message**, not how ugly it is.

| Severity     | Assigned when                                                                                                                              |
| ------------ | ------------------------------------------------------------------------------------------------------------------------------------------ |
| **Blocker**  | The reader cannot tell what to do, or is told something wrong. Includes silent failures and any message that misreports the system's state |
| **Detour**   | Recoverable, but only by reading source, docs, or logs the message did not point to                                                        |
| **Friction** | Actionable, but slower than it needs to be: vague wording, buried detail, no example                                                       |
| **Polish**   | Correct and actionable; tone or consistency only                                                                                           |

Fix every Blocker before any Polish, and prefer the systemic fix (the shared handler) over the
thirty individual ones.

### 4. Write the triage table down before rewriting

A whole-codebase harvest does not survive in a chat log, and a reviewer reading the diff sees
thirty string changes with no rationale. Write the table to the file described under Output.

### 5. Apply the rewrites on a yes

Ask which rows to rewrite, as Fixing findings says. A request such as "improve the error messages"
is already that yes. On shipped work, hand the chosen rows on as that section says, record each as
left with the reason `shipped: handed to <record or plan>`, and stop here. Otherwise, on a yes, apply the chosen rewrites following Writing the replacement and
Placement below, commit them, add a round to the report, and record in the file which rows you
changed and which you left. A row left alone with a stated reason ("the vague wording is
deliberate: auth") is a result; a row that silently vanished between the table and the diff is
not.

**Report other defects, do not fix them.** A security hole or a logic bug found on the way is
reported as a finding, even on a line you are already rewriting, because the user expects the
diff to hold only this skill's edits.

## Rules

### The three-part rule

Every message a user can reach must answer all three. A message missing any one of them is a
finding, and which part is missing names the fix.

| Part                               | Must contain                                       | Failure looks like                                                    |
| ---------------------------------- | -------------------------------------------------- | --------------------------------------------------------------------- |
| **1. What happened**               | The action that failed, in the user's terms        | The exception class name. "Error". "Something went wrong"             |
| **2. What specifically was wrong** | The offending value, quoted, and what was expected | "Invalid input". "Bad request". A message that never says which field |
| **3. What to do next**             | A concrete action, command, or corrected example   | Nothing. Or "see the documentation"                                   |

```
Bad:   ValidationError: invalid date
Good:  Couldn't save the booking: "31/02/2026" isn't a real date.
       Use YYYY-MM-DD, for example 2026-02-28.

Bad:   Error: ENOENT
Good:  Can't read config file "./app.toml": it doesn't exist.
       Create it with `myapp init`, or point somewhere else with --config.

Bad:   raise ValueError("bad argument")
Good:  raise ValueError(f"timeout must be a positive number, got {timeout!r}. "
                        f"Pass timeout=30 for the default.")
```

Part 3 is the one that gets dropped, and it is the one that decides whether the user recovers or
files a ticket. **"See the docs" does not satisfy part 3**: if the fix is one sentence, it belongs
in the message; the reader is already stuck and is not going to go and read a manual.

### Nine rules the three parts do not cover

1. **Quote the offending value, with its type when that is the surprise.** `got "3"` and `got 3` are
   different bugs. Use `!r`/`%q`/`JSON.stringify` so an empty string and whitespace are visible.
2. **Name the thing with the identifier the user typed**, not the internal one. `project "billing"`,
   never `project 4f2a91c3`. Include the internal ID _after_, for support.
3. **Stack traces: never on a non-developer surface, never withheld from a developer surface.**
   A UI shows the message and hides the trace behind a copyable "details"; a library or CLI in a
   terminal keeps the trace and puts the readable message on the last line, where it is seen.
4. **Never blame the user.** "You entered an invalid date" → "That isn't a date we can read". The
   grammatical subject is the system or the value, not the person.
5. **Report the root cause, suppress the cascade.** Ten derived errors from one failed connection is
   nine messages too many. Show the first real cause; collapse the rest behind a count.
6. **Fire at the earliest point the answer is knowable.** A format rule that can be checked on blur
   must not wait for submit. A config error that can be caught at startup must not surface on first
   request.
7. **Say what state the system is in now.** Did the write happen? Partially? "Saved 3 of 5 rows; row
   4 failed and rows 4–5 were not written" is the difference between a retry and data loss.
8. **Make failures distinguishable programmatically, not just visually**: distinct exception types,
   distinct exit codes, a stable `code` field. A caller that must regex your prose is a caller you
   have broken on the next rewrite.
9. **A retryable failure must say so, and say when.** "Try again" on a permanent failure trains
   people to retry forever; a rate limit with no reset time does the same.

### Writing the replacement

- Sentence case, no terminal period on short UI strings, no exclamation marks, no "Oops". The
  reader is already stuck, and cheerfulness reads as not taking that seriously.
- Second person for what the user does; **never** second person for what went wrong.
- The value the user gave, quoted, appears in the message, except a secret such as a password or
  token, and except on auth failures, which follow the last rule in this list.
- One idea per sentence. The action to take is the last thing on the line: that is what gets read.
- Do **not** simplify away precision: exact identifiers, exact numbers, the actual failing value,
  and security-relevant wording stay exact. A friendlier message that drops the offending value is
  a regression, not an improvement.
- **Say less, not vaguer**, on auth failures: "Email or password is incorrect". Never disclose
  which one was wrong, whether the account exists, or whether it is locked.
- Name no `.agents_workspace/` file, by path or by stem, and give no figure, quote or decision that
  stands only there, because the workspace is private and shipped text cannot be taken back. A path
  the program itself reads may be named.

### Placement

The message being right is half of it; the other half is whether the reader sees it.

| Surface    | Put it                                                                                            |
| ---------- | ------------------------------------------------------------------------------------------------- |
| Form field | Beside the field, on blur, and again in a summary on submit if more than one failed               |
| Toast      | Only for transient, non-blocking failures. Never for anything the user must act on: toasts vanish |
| Full-page  | For a failure that ends the flow. Carries the next action as a **control**, not as prose          |
| CLI        | stderr, last line, unprefixed. Exit code distinguishes the class. Keep the trace above it         |
| Library    | The exception message itself: a user of your library never sees your logs                         |
| HTTP       | Stable machine `code` plus a human `message`; the status code alone is not a message              |

## Output

Save the report to
`.agents_workspace/product/review/ux/<YYYYMMDD-HHMMSS>-<target>-error-messages/ERROR_MESSAGES.yaml`.
Start a new one with
`uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py new ${CLAUDE_SKILL_DIR}/assets/error-messages-review.template.yaml .agents_workspace/product/review/ux/STAMP-<target>-error-messages/ERROR_MESSAGES.yaml`,
which prints the path with the time in place of STAMP, then the template to fill. Without uv, take
the time from `date +%Y%m%d-%H%M%S` and read the template. A later run on the
same target first looks for the newest folder in `.agents_workspace/product/review/ux/` matching
`^\d{8}-\d{6}-<target>-error-messages$` and adds a round to its report. An older report in
`.agents_workspace/product/audit/ux/<target>/run-<NNN>/` is read, never edited. Create missing
parents. It fills `${CLAUDE_SKILL_DIR}/assets/error-messages-review.template.yaml`, per the `error-messages-review/v1`
section of `${CLAUDE_SKILL_DIR}/references/error-messages-review-schema.md`: the triage rows and, per row, whether the
rewrite was applied or left with a reason, with each round's `commit` from
`git rev-parse --short HEAD` in the target as read, and the `verdict` the schema defines.

The plugin's hook checks the YAML on each write, renders `ERROR_MESSAGES.md` beside it
and returns each error to fix. When
it says the check could not run, or no `.md` appears, run
`uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py render <dir>/ERROR_MESSAGES.yaml`. Before
editing a saved report, run the same command with `check` and stop on exit 1 with its errors. Never edit the generated `.md`. On exit 2 or 3, or without uv, say
in the reply that the report went unchecked and unrendered.

Two counts belong at the top, because they are what tells you whether the next pass is worth
running: **messages harvested** and **how many satisfied all three parts before you touched
anything**. The second number is the one that moves when a codebase gets better.

## Fixing findings

First tell whether the reviewed work has shipped. It has when it is merged into the default branch,
published or released, or when the user says it is done, unless any part of it is uncommitted or on
an unmerged branch. Check with `git status` and `git log <default-branch> -- <path>`. When the state
cannot be told, as outside a git repository, treat it as not shipped.

On shipped work, fix nothing directly, even when the request itself asks for the change. Ask which
findings to act on, unless the request names them, then hand each chosen one on before any edit: a
bug to `ceh-coding-conduct:find-root-cause`, which writes a fix record, any other change to
`ceh-build-plan:write-build-plan`, each naming this review's file as its source. When that plugin is
not installed, say so and leave the finding open. A finding outside this repository is left for the
user. With no user present, hand nothing on. The rest of this section is for work that has not
shipped.

End by asking the user which findings to fix, once, after the report. Fix only the chosen ones,
directly, with no fix record or plan, because the work has not landed. A request that itself asks
for the change, such as "improve the error messages", counts as the yes for the findings it names.
Commit each fix on the current branch when it is a feature branch that fits the fix, otherwise on a
new fix branch, never on the default branch. Push nothing and open no pull request unless the user
asks, because landing is the user's call. In the commit message, name no `.agents_workspace/` file,
such as this review, and give no figure, quote or decision that stands only there, because the
workspace is private and a pushed message cannot be taken back. Outside a git repository, make the
edits and commit nothing. For a subject inside `.agents_workspace/`, make no branch and leave the
commit to the workspace's own sync. With no user present, fix nothing and report the findings.

This skill fixes every Blocker before any Polish, as step 3 says.

## Stop conditions

- **The message is correct and the underlying behavior is the bug** → report it; do not paper over
  a real defect with better copy.
- **The fix requires exposing information you should not**: internal IDs, why an auth attempt
  failed, another tenant's data → keep the message vague on purpose and say so in the report.
- **A wording change is a public contract change**: a library's exception message or a CLI's stderr
  that callers parse → flag it as a breaking change for whoever owns the release, for example
  `ceh-python-library:publish-python-library` for a Python library.

## Hands off to

- The error is one finding in a wider interface problem: `ceh-usability:review-interface`.
- The wording is fine but the whole product speaks system vocabulary:
  `ceh-usability:write-plain-language`.
- The message is right but nobody reaches it during setup: `ceh-usability:simulate-newcomer-first-run`.
- This is log/metric plumbing, not user-facing text: `ceh-python-service:write-fastapi-endpoints`.
- The rewrite breaks a documented exception or exit code: whoever owns the release, for example
  `ceh-python-library:publish-python-library` for a Python library.
