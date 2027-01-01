---
name: log-decision
description: >-
  Use when you just made a choice the user did not specify, or settled unclear intent. It adds one
  decision log entry the user understands by itself. Trigger on "log this decision", "add a decision
  log entry". Not for a project rule (use ceh-every-session:record-project-decisions).
disable-model-invocation: false
user-invocable: false
license: Apache-2.0
---

# Log a decision

Append one entry to the project's decision log for the choice you just made. Done means a reader who
opens only that entry, weeks later, knows what was chosen and why.

When you opened this file with Read, its variables are not filled in: `CLAUDE_SKILL_DIR` is the folder
that holds this file, and `echo "$CLAUDE_CODE_SESSION_ID"` in Bash prints the session id.

## Procedure

1. **Check that it needs an entry.** Log a choice only when you resolved genuine ambiguity or the user
   did not specify it. Straightforward execution of a clearly scoped task gets no entry.
2. **Find the log.** A subagent in a worktree with no `.agents_workspace` creates no log there,
   because the caller would never read it. It drafts the entry as step 4 says, returns its fields in
   the block its prompt asks for, or in its final report when the prompt asks for none, and skips
   the other steps. For everyone else the log is `.agents_workspace/DECISION_LOG.md`, or the
   `DECISION_LOG.md` path the project `CLAUDE.md` names. Create the file and any missing parent
   folder: creating and appending to this log is pre-authorized and never a scope violation. A new
   log is a copy of `${CLAUDE_SKILL_DIR}/assets/decision-log.template.md`. An existing log without
   the template's `schema:` line, or with an older version in it, gets the template's frontmatter at
   the top, and its entries stay as they are.
3. **Take the entry ID.** It is the time from `date +%Y%m%d-%H%M`, then `-` and your worker name
   (`w190`) or, for any other session, the first 8 characters of the session id
   `${CLAUDE_SESSION_ID}`. Never count up from the last entry, because parallel sessions would take
   the same number.
4. **Draft the entry** in the form of the template, per
   `${CLAUDE_SKILL_DIR}/references/decision-log-schema.md`. Read the draft as the user would and fix
   what breaks a rule below, because an entry in the log is not edited.
5. **Append it** below the last entry.

## Rules

- **Every entry is understood by itself.** The reader has no other entry, no session and no code
  open. Context states the facts that forced the choice, and Decision states what was chosen, the
  options weighed and why this one won. A task ID, finding number, plan phase or "as before" never
  stands in for what it refers to: write out what it says, then name it if that helps.
- **Point only at context too large to write out,** such as a long table or a whole module, and never
  for the decision or its reason. A pointer gives the path and line, names the commit it is true at,
  and says in one clause what the reader finds there: "`src/billing/retry.py:41` at `5610aea9`, the
  table of retry delays per provider". Lines move, and the commit keeps the pointer right. Text that
  is in no commit cannot be pointed at, so quote the part that matters. For a file in an
  `.agents_workspace` that is a repository of its own, the commit is that repository's, and the
  pointer says so.
- **A log kept outside `.agents_workspace/` is published with the repository,** unless git ignores it.
  In it, point at no file of that workspace, by path or by stem, and give no figure or quote that
  stands only there, because the workspace is private and a pushed file cannot be taken back. Carry a
  decision over in words that stand alone.
- **Write the entry when you make the decision,** not reconstructed at the end. A commit message, PR
  or chat summary does not replace it: those serve one change's reviewers, and the log is the record
  that lasts across sessions. Explaining a judgment call in a commit body is the signal that it also
  belongs here.
- When the user does not want the log committed to the project's repository, its path goes in
  `.gitignore`.
