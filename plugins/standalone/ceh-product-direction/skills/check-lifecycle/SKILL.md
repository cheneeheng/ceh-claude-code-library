---
name: check-lifecycle
description: >-
  Use to check whether a project's product documents are in order. It reports which ones of the full
  lifecycle are missing, fail their format check or disagree, and changes nothing. Not for what to
  do next (use ceh-every-session:whats-next).
argument-hint: "[product folder] [skip <document>, ...]"
disable-model-invocation: true
user-invocable: true
disallowed-tools: Edit, Write, NotebookEdit, Agent
compatibility: >-
  Needs uv 0.4.19+, which runs scripts/lifecycle-check.py with Python 3.10+, pydantic 2 and PyYAML.
  Without uv nothing is checked.
license: Apache-2.0
---

# Check the product lifecycle

Show the user one report on the project's product documents, measured against the full lifecycle,
and leave every decision to them. Done means the script's report is in the reply, unchanged.

## Procedure

`$ARGUMENTS` holds an optional product folder, then optionally the word `skip` and the names of the
documents to leave out of this run.

1. From the repository root, run:

   ```bash
   uv run --script "${CLAUDE_SKILL_DIR}/scripts/lifecycle-check.py" "<product folder>" --skip "<names>"
   ```

   - The folder is the one the user typed, else the product folder the repository's `CLAUDE.md`
     names. With neither, leave the argument out.
   - `<names>` is everything the user typed after `skip`, unchanged. Without `skip`, leave `--skip`
     out.

2. Show its output as your reply, as Markdown and not in a code block, and stop.

## Rules

- Pass a misspelled name on as typed: the script reports it as unknown. Never add a skip the user
  did not type, because the report would then hide a document nobody chose to leave out.
- Add nothing to the report: no advice, no ranking, no next step. Start no skill and fix nothing,
  because the user decides what to do with it.

## Stop conditions

- The script exits 2, or uv is missing → say that nothing was checked and why. Do not check by hand,
  because a partial check reads as a pass.
