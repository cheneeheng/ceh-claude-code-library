# Decision log schema

The append-only log `log-decision` keeps at `.agents_workspace/DECISION_LOG.md`, unless the
project `CLAUDE.md` names another path. A new log is a copy of `../assets/decision-log.template.md`,
relative to this file.

A `decision-log/v1` log has counted entries, such as `### Entry 12`, that open with a Type and a
Mode line. Set its `schema:` line to `decision-log/v2` and leave those entries as they are. Every
new entry takes the form below.

## Entries

Each entry goes below the last, and no entry is edited, renumbered or removed.

- **Heading:** `### Entry <YYYYMMDD-HHMM>-<name>`, as in `### Entry 20261224-2320-w190`. The time
  comes from `date +%Y%m%d-%H%M`. The name is a worker's short name, such as `w190`, or for any
  other session the first 8 characters of its session id. A second entry of the same minute adds
  `-2`.
- **Timestamp:** ISO-8601.
- **Task:** a brief description of the task.
- **Context:** the facts that forced the choice: what was ambiguous, or why a choice was needed.
- **Decision:** what was chosen, the options weighed, and why this one won.
- **Impact / Risk:** potential side effects.
- **Outcome:** the observed result, if there is one yet.

Sessions in parallel worktrees append to their own copies, which git later joins line by line. A
counted ID would be taken twice, and a header line that is the same in every entry makes git weave
two entries into one, so add neither.

## Why Markdown and not YAML

People and agents read an entry as text, and no skill or script reads the log field by field. A bad
join in Markdown leaves the other entries readable, while in YAML one misplaced line can stop the
whole log from parsing. YAML would also add a check and a generated Markdown copy to every append.
It pays off once a script reads the fields, such as one that checks part of the understood-by-itself
rule by rejecting an empty Context or Decision.
