---
name: hand-off-session
description: >-
  Load this skill when a session's working state must survive into a later one: save writes a
  handoff file, load reads one back and resumes. Trigger on "save where we are", "write a handoff",
  "I'll continue this tomorrow", "load the handoff", "pick this up".
argument-hint: "[save [--file <path>] | load [path]]"
disable-model-invocation: false
user-invocable: true
compatibility: >-
  Checking and rendering the handoff's YAML needs uv 0.4.19+; without it the handoff is saved unchecked
  and unrendered.
license: Apache-2.0
---

# Hand off session

Save turns this session's working state into one file a later session can resume from cold. Load
reads that file back and continues from it. The file replaces the transcript: everything needed is
in context _now_, and reconstructing it later from a transcript costs far more than writing it.
A save is done when the file is written, its path and content are in the reply, and the older
handoffs are dealt with as its last step says. A load is done when the file has been compared with
the repo and work continues from its first Open item.

Pick the mode from `$ARGUMENTS` or the request: `save` when the state must outlive the session,
`load` when a new session starts from one. With no clear mode, saving is the default, because a
spare handoff file costs nothing and a missing one loses the state.

## Save

1. **Leave nothing half-applied.** Finish the edit or command in flight, or revert it and record it
   as open. Do not start new work to make the snapshot look tidier.
2. **Describe the working tree, do not change it.** Commit uncommitted changes only if committing
   was already authorized. Saving a handoff authorizes no commit, stash, or push. The one
   exception is the deletion the last step asks about.
3. **Carry the older handoffs' open work forward.** Load reads only the newest handoff, so an
   item left in an older one is lost to it. With `--file`, skip this step. Otherwise read, in one
   call, the Open, In flight and Decisions pending of every other `*-handoff.*` or older
   `HANDOFF-*` in `.agents_workspace/handoff/`, the `.yaml` where a stem has both. Leave an item
   out only when you can name what settled it: a commit, a merged PR, a file, a backlog row, or the
   user's words. Check that with read-only commands. Every other item goes into the new file, in
   `open` after this session's own items or in `decisions_pending`, once even when several files
   hold it. An In flight entry that still describes unfinished work goes in `open`. Each ends with
   one note, `(from <time>, rechecked)` or `(from <time>, not rechecked)`, where `<time>` is copied
   from the name of the oldest handoff known to hold it. An item that already has a note keeps its
   time. When a caller's header names a usage window, recheck nothing and carry every item over.
4. **Write the handoff file** to
   `.agents_workspace/handoff/<YYYYMMDD-HHMMSS>-<session-id>-handoff.yaml` in the working
   directory, filling `${CLAUDE_SKILL_DIR}/assets/handoff.template.yaml` in the `handoff/v2` format in
   `${CLAUDE_SKILL_DIR}/references/handoff-schema.md`, quoting values as its Quoting rule says. Create the directory if
   needed. Start it with
   `uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py new ${CLAUDE_SKILL_DIR}/assets/handoff.template.yaml .agents_workspace/handoff/STAMP-${CLAUDE_SESSION_ID}-handoff.yaml`,
   which prints the path with the time in place of STAMP, then the template to fill. Without uv,
   take the time from `date +%Y%m%d-%H%M%S` and read the template. The `session` field keeps the first 8
   characters of the session id. In every field, write a path under the home folder with `~`
   (`repo: '~/work/proj'`), never the full home path: it names the user, and a handoff can sync
   to a remote. This covers a path inside a sentence or a command (`cd ~/work/proj`), where `~`
   stays outside quotes so the shell expands it. A path outside the home folder keeps its full
   form. A caller that passes its own header lines (a usage window, a reason)
   gets them in `header`. With `--file <path>`, the YAML is that path with its suffix replaced by
   `.yaml`, overwritten, so a calling program keeps its state under a fixed name and still reads
   the rendered Markdown at the path it named. Before writing it, delete the old Markdown at that
   path, so a save that cannot render leaves no stale file to resume from.
   - **Caller fields:** a caller may name extra fields and their values in its request, for example
     "save --file jobs/J/state.md with fields Plan: .agents_workspace/product/plan/x.yaml, PR: none yet". Write each
     as a `fields` item, in the order named. They render as `**<Field>:** <value>` lines after
     `**Session:**`.
   - **A place for decisions:** when the caller names one (a file or a skill), set `forks_go_to`
     to it, and list each pending fork in `decisions_pending` as usual.

   The plugin's hook checks the YAML on each write, renders the `.md` beside it and returns each
   error to fix. When it says the check could not run, or no `.md` appears, run
   `uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py render <file>.yaml`. Never edit the
   generated `.md`. On exit 2 or 3, or without uv, say in the reply that the handoff went unchecked and
   unrendered.

5. **Append one entry to the global index** at `~/.claude/handoff/index.yaml`, creating it with
   the entry if absent. The file is a top-level YAML list in block style, every value in double
   quotes, and `file` is the path of the `.yaml`:

   ```yaml
   - saved: "<YYYY-MM-DD HH:MM>"
     cwd: "<cwd>"
     branch: "<branch, or no git>"
     state: "<one-line state>"
     file: "<path of the .yaml>"
   ```

   Appending a whole entry keeps the list valid. Then check the file, and fix the entry you just
   wrote when it exits 1:

   ```bash
   uv run --no-project --with "pyyaml>=6,<7" python -c '
   import sys, yaml
   d = yaml.safe_load(open(sys.argv[1], encoding="utf-8"))
   if not isinstance(d, list):
       sys.exit("fault: not a list")
   for e in d:
       if not isinstance(e, dict) or set(e) != {"saved", "cwd", "branch", "state", "file"} or not all(isinstance(v, str) for v in e.values()):
           sys.exit(f"fault: entry {e}")
   print("ok")
   ' ~/.claude/handoff/index.yaml
   ```

   The index is what finds the file days later without remembering which directory it was in.
   With `--file`, skip this step: the caller knows where its file is, and a line per save would
   grow without bound.

6. **Report the file path and its content** as your message, so the handoff is readable without
   opening the file.

7. **Ask before deleting the older handoffs.** With `--file`, skip this step. List each item you
   left out and what settled it. When no user is present, another session assigned your task, or a
   caller's header names a usage window, say which older files remain and stop here. Otherwise run
   `git -C .agents_workspace/handoff rm --dry-run -- <file names>` for each handoff step 3 read, in
   one shell loop that prints each exit code. The names are bare, its `.yaml` and `.md`, whichever
   exist, because `-C` makes them relative to that folder. Exit 0 means git holds a committed,
   unchanged copy. A handoff with any other exit stays, and you say so. Ask once about the ones
   that passed, naming them: delete them and commit the deletion (recommended), or keep them, for
   example because another session still works from one. Ask even when the user has said they prefer
   to keep files: that is no answer to this question, and it does not change the recommended option,
   because git keeps every copy that passed. A request that asked for the cleanup is already the
   yes. On a yes, run the same command without `--dry-run` on the files you named, and no others. In
   a workspace that is a git repository of its own, commit only the deleted paths there. In any
   other repository, leave the deletion staged and uncommitted, and say so.

Saving does not end the session. Keep working afterwards if the user asks, and save again later:
each save is a new file, never an edit of an old one, except with `--file`, which overwrites its
one file.

## Load

1. **Find the file.** Use the path given. Otherwise take the newest `*-handoff.*` or older `HANDOFF-*` in
   `.agents_workspace/handoff/` by the timestamp in its name, `.yaml` and `.md` alike. If there is
   none, take the newest index entry whose `cwd` matches, comparing `saved` across
   `~/.claude/handoff/index.yaml` and the older `~/.claude/handoff/index.md`, which older
   plugin copies append to. Split an `index.md` line on `—`, take the time and cwd from
   the left and the file path from the right, so an em dash in its state cannot shift the path.
   If several plausible files exist and none was named, list the newest few with their one-line
   state and take the newest, saying so. Whichever path you took, when a `.yaml` of the same stem exists
   beside it, that YAML is the handoff: run
   `uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py check <file>.yaml` and stop on exit 1
   with its errors, then read it by key, `open.0` as the next step. A `.md` with no `.yaml` beside
   it is a `handoff/v1` file: read its Markdown sections directly. On exit 2 or 3, or without uv, say that the handoff
   went unchecked and read the YAML anyway.
2. **Read it in full**, then check it against the world before trusting it: the branch exists and
   is checked out, files named under Done exist, `git log` and `git status` match the described
   state. Report every mismatch. The file is a snapshot and the repo may have moved on.
3. **State what you are resuming:** the goal, each caller field after `**Session:**`, and the
   first Open item as the next step.
4. **Continue from the first Open item.** A Decisions pending entry that blocks that step goes to
   the user before any work on it. When the line ends `, forks go to <place>`, send each such fork
   there instead: write it to the file named, or invoke the skill named with it.

## Rules

- Write for a reader with none of this context: exact file paths, branch names, commands. A line
  that only makes sense with the transcript open is a line to rewrite.
- Keep the file a bounded snapshot, short enough to read in full on load, never a log.
- Mark what was validated and what was not. Load treats an unmarked Done item as unverified.
- Resume by loading the file in a fresh session, not by replaying the old one with `--resume`.
  The replay pays again for the context the file exists to compress.

## Output

The handoff file fills `${CLAUDE_SKILL_DIR}/assets/handoff.template.yaml`, per the `handoff/v2`
section of `${CLAUDE_SKILL_DIR}/references/handoff-schema.md`, and its `.md` is rendered from it.
