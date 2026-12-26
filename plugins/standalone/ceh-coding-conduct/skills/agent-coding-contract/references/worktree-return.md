# Worktree subagent return

A subagent dispatched with `isolation: "worktree"` has no `.agents_workspace`, so it ends its
report with one fenced `yaml` block of what the caller writes there for it.

## Fields

- `decisions`: a list, each with `timestamp`, `task`, `context`, `decision`, `impact_risk` and
  `outcome`, the fields of an entry of `ceh-coding-conduct:log-decision`. Each is understood by
  itself, as that skill says. When you are the caller, load the skill before you write them to the
  log, because it holds the log's path, the entry form and the ID, which you add:
  Invoke the Skill tool with skill="ceh-coding-conduct:log-decision".
- `records`: a list, each a new workspace file as `path` and `content`.

## Style

Block style, every free-text value double-quoted, `content` a `|` literal block, an empty list
`[]`. A change to an existing workspace file stays a described change in the prose, which the
caller applies with Edit.

## Check

Write the block to a scratch file outside the repo and run
`uv run --no-project --with "pyyaml>=6,<7" python -c "<check>" <file>`, a `yaml.safe_load` check that exits 1
naming the first fault: keys other than these, a `path` not under `.agents_workspace/`, or a
`path` that already exists. Without uv, read the block by eye for the same faults, and say in the
summary that the parse was skipped.

## Faults

On a fault or no block, send the subagent one SendMessage quoting it and asking for the block
alone, an existing path as a described change. On a second fault, write the entries from its prose
and say so. Write nothing to the workspace until the block parses.
