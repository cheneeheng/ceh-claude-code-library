# Prompting-guide audit schema

What one plugin was checked against, saved at
`<plugin>/.claude-plugin/prompting-guide-audit.yaml`. The repo's own skills in `.claude/skills/`
count as one plugin here, with `.claude/` as its folder and its file at
`.claude/prompting-guide-audit.yaml`. `audit.py` creates it on the plugin's first
audit and rewrites it on each later one, and `detect.py` reads it to decide whether the plugin is
stale. A missing file means nothing has been checked. Its layout is
`../assets/prompting-guide-audit.template.yaml`, relative to this file.

Only those two scripts read it, so it has no generated Markdown. The format in code is
`prompting-guide-audit-model.py` beside this file. Both scripts check every file they need with it
before the first billed call, and stop with one `FAIL: <path>: <key>: <error>` line per error.
Running `detect.py` is therefore the check after an edit by hand. In an error, list positions count
from 0, so `pinned-files.0` is the first pinned file.

## Keys

Every key is required, and no other key is allowed.

- `schema`: `prompting-guide-audit/v1`.
- `shared-files-checked-against`: the guides the plugin's shared files were audited against, at
  least one, each by its name on Anthropic's page, such as `opus-5-6`. A plugin is stale when a
  guide in use is missing here.
- `shared-files-last-audited`: the date of that audit, unquoted.
- `shared-files-model`: the model that ran it, read from the run's `modelUsage`.
- `shared-files-effort`: `low`, `medium`, `high`, `xhigh` or `max`, as passed to `claude`. The CLI
  does not report the effort it applied, so this is the requested one.
- `claude-code-version`: the Claude Code version that ran it, such as `2.1.355`.
- `pinned-files`: one item per pinned file, `[]` when the plugin has none, each file once:
  - `file`: `agents/<name>.md` or `skills/<name>/SKILL.md`, relative to the plugin.
  - `runs-on`: the guide its frontmatter `model:` resolved to at the last audit. An alias such as
    `sonnet` resolves to the newest `sonnet-*` guide. A model with no guide keeps its alias, and no
    edits are proposed for it. Both scripts resolve `model:` again on every run and never read this
    key, so a new Sonnet guide makes the file stale.
  - `edits-accepted-for`: the guide whose edits the user last accepted, or `null`. Only the user
    sets it, to the value of `runs-on`. `audit.py` never changes it.
  - `edits-proposed-for`: the guide of the last proposal, or `null`. A file whose value equals the
    guide its `model:` resolves to now is not stale, so a proposal the user rejected or has not reviewed is not made again.
  - `edits-proposed-by-model` and `edits-proposed-by-effort`: the model that ran and the effort
    passed for that proposal, or `null`. The three `edits-proposed-*` keys are all set or all `null`.
