---
name: commit
description: >-
  Load this skill when making a git commit or writing its message: Conventional Commits type and
  scope, subject line, body, and footers for breaking changes and issue references.
disable-model-invocation: false
user-invocable: true
allowed-tools: Bash(python3 ${CLAUDE_SKILL_DIR}/scripts/check-commit-message.py *)
compatibility: >-
  Requires the git CLI on PATH, a git working tree, and a configured `user.name` / `user.email`.
  The message check needs Python 3 (stdlib only). Without it, the message is checked by hand.
  If the repo installs commit hooks, their interpreters (e.g. Python for pre-commit) must also be
  present - none is assumed by this skill itself.
license: Apache-2.0
---

# Commit

Every commit is one logical change with a Conventional Commits message:

```
<type>(<scope>): <short summary>

[optional body — explain why, not what]

[optional footer — breaking changes, issue refs]
```

## Procedure

1. Stage one logical change: `git add <files>`.
2. Single-line message (subject only):

   ```bash
   python3 "${CLAUDE_SKILL_DIR}/scripts/check-commit-message.py" -m "<type>(<scope>): <short summary>" &&
     git commit -m "<type>(<scope>): <short summary>"
   ```

3. Multi-line (body or footer needed) — write the message to a temp file and commit with `-F`,
   then delete the file:

   ```bash
   # Write the message to msg.txt:
   #   <type>(<scope>): <short summary>
   #
   #   <body — explain why, not what>
   #
   #   <footer — BREAKING CHANGE or Closes #NNN>
   python3 "${CLAUDE_SKILL_DIR}/scripts/check-commit-message.py" msg.txt &&
     git commit -F msg.txt && rm msg.txt
   ```

   Never build a multi-line message with an inline shell heredoc or a PowerShell `@'...'@`
   here-string: the temp-file path avoids all shell quoting and behaves identically in PowerShell
   and Bash.

The check stops the commit and lists each error in the type, the scope's case, the subject's length
and final period, the blank line, the body's width, a revert's body, an `.agents_workspace/` path
(the bare folder goes without the slash) and a fix record or plan named by more than its time stamp.
Fix them and run the command again. Mood, a lowercase first word, what the body explains and whether a figure or
quote is private stay yours to check. When `python3` is missing, run the `git commit` part alone and
check every rule yourself.

## Rules

### Types

`feat`, `fix`, `refactor` (no behavior change), `perf`, `test`, `docs`, `style` (formatting only),
`build`, `ci`, `chore` (anything not covered above), `revert` (body: `Reverts <sha>`).

### Scope

The optional `(<scope>)` names the area of the codebase touched — a module, package, or
component (`auth`, `orders`, `api`). Pick the narrowest noun that covers the change. Omit the
parentheses entirely for repo-wide changes (`chore: bump all dev dependencies`). Keep it
lowercase and consistent with scopes already used in the log (`git log --oneline`).

### Message

- One logical change per commit. Don't mix a refactor with a feature, or two unrelated fixes —
  split them so each can be reviewed and reverted on its own.
- Subject line: imperative mood ("add", not "added"/"adds"), lowercase, no trailing period,
  ≤ 72 characters.
- Body: explain _why_, not _what_ — the diff already shows what changed. Wrap at 72 columns.
  Use `-` bullets for multiple points. Separate it from the subject with one blank line.
- Write only what a reader of this repository can have. Name no `.agents_workspace/` file, by path
  or by stem, and give no figure, quote or decision that stands only there: the workspace is
  private, and a pushed message cannot be taken back. Give the reason in words that stand alone.
  The one link allowed is a footer with the time stamp of the fix record or plan and nothing after
  it: `Refs: fix/20261230-123315` or `Refs: plan/<time stamp>`. A commit inside the workspace
  repository may name its files in full.
- Breaking changes: `BREAKING CHANGE:` footer with migration notes (or a `!` after the
  type/scope: `feat(api)!: ...`).
- Reference issues: `Closes #123` (auto-closes on merge) or `Refs #456` (links only) in footer.
- Attribution: end the commit message with the `attribution.commit` line the session's Git
  instructions supply, verbatim. Never substitute a literal from this skill or from memory. If no
  line is supplied, or the setting is `false` or empty, omit it.

### Workspace

When `.agents_workspace/` is a git repo of its own and the turn wrote files there, commit them in
that repo before the turn ends: `git -C .agents_workspace add <your files>`, then a commit whose
subject names what was written (`docs(plan): add the export plan`), whose body says why, and which
ends with the attribution line. Write it to a temp file as in step 3, and check it with `--workspace`
first, which lets it name workspace files:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/check-commit-message.py" --workspace msg.txt &&
  git -C .agents_workspace commit -F "$PWD/msg.txt" && rm msg.txt
```

Stage only the files this turn wrote. The plugin's Stop hook
commits whatever is left under a generic `chore(workspace): sync ...` subject, which says nothing
about the change.

## Output

```
bad:  fixed bug                          # not imperative, no type/scope, vague
good: fix(orders): reject cancel on shipped orders
```
