# audit-plugin-against-prompting-guides

Keeps the `ceh-*` plugins and this repo's own skills aligned with Anthropic's
[prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices).
Each per-model guide on that page is written as a diff from its predecessor, so the tooling only
tracks which guides each plugin has been checked against. It never compares model releases itself.

The entry point is this repo-local skill, `/audit-plugin-against-prompting-guides`, or the weekly
`.github/workflows/audit-plugin-against-prompting-guides.yml`, which calls the same scripts. Both
produce a draft PR (on `audit/<date>` from the workflow, or from the skill when started on `main`). Nothing is merged and no eval runs
without the user.

## Shared files and pinned files

An audit treats a plugin's skills and agents as two kinds, and each kind has its own model and
effort setting.

- Shared files are the skills and agents with no `model:` of their own. They run on whatever model
  the session uses, so an edit must suit every model in use.
- Pinned files are the skills and agents whose frontmatter fixes one `model:`. An edit suits only
  that model.

By default the shared files are audited with Sonnet and the pinned files with Opus, the stronger
pair. When a guide for a new generation appears, meaning a name with no minor version such as
`opus-6`, the shared files get the `pinned-files` pair too, unless a `--shared-files-*` flag was
passed. An older guide pulled in alongside a point release, such as `opus-5` with `opus-5-5`, does
not count as new.

## The repo's own skills

The skills in `.claude/skills/` are audited together, as one more plugin named `repo-skills`:

```text
/audit-plugin-against-prompting-guides --plugins .claude
```

That makes two billed runs for all of them, plus one per skill with a `model:` of its own. A run with
no `--plugins` includes them when they are stale. Two things differ from a plugin:

- Their state is `.claude/prompting-guide-audit.yaml`, because `.claude/` is not a plugin and has no
  `.claude-plugin/` folder.
- `--apply` never edits them. Claude Code protects `.claude/`, and a headless run has nobody to ask,
  so you make the edits you keep by hand, from `repo-skills.md`. They have no version to bump.

The skill's name and its `--plugins` flag say "plugin" although both also cover these skills, which
are not a plugin. Both names are kept on purpose (decided by the user on 2026-12-23).

## Files

Paths are relative to `.claude/skills/audit-plugin-against-prompting-guides/`.

| File                                         | Purpose                                                                                                                      |
| -------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| `scripts/detect.py`                          | No LLM. Fetches the guide names, compares them with `known-model-guides.yaml`, lists stale plugins as JSON.                  |
| `scripts/audit.py`                           | Runs the headless audits in parallel, writes the reports, updates each `prompting-guide-audit.yaml`, validates.              |
| `scripts/context_budget.py`                  | Stdlib-only, no LLM. Per plugin: description characters plus what its context-injecting hooks print, per event.              |
| `assets/config.yaml`                         | The `shared-files` and `pinned-files` pairs of model and effort, and `parallel-plugins`.                                     |
| `assets/known-model-guides.yaml`             | Every guide name seen so far. `detect.py --write` adds new ones.                                                             |
| `assets/models-in-use.yaml`                  | Optional. Guide names (`opus-5-5`) or aliases (`opus` is the newest opus guide). Other guides never trigger audits.          |
| `assets/prompting-guide-audit.template.yaml` | Layout of the state file each plugin gets.                                                                                   |
| `references/prompting-guide-audit-schema.md` | What each key of that state file means.                                                                                      |
| `references/prompting-guide-audit-model.py`  | The same format in code, which both scripts check every state file with.                                                     |
| `references/edit-shared-files.md`            | Prompt for the shared files: general-page fixes, defects, and changes that help one model and hurt none.                     |
| `references/edit-pinned-files.md`            | Prompt for one pinned file, covering the guides from the last one whose edits were accepted up to the one its model runs on. |

```bash
uv run --script .claude/skills/audit-plugin-against-prompting-guides/scripts/detect.py [--write]
python .claude/skills/audit-plugin-against-prompting-guides/scripts/context_budget.py   # also /audit-plugin-against-prompting-guides budget
uv run --script .claude/skills/audit-plugin-against-prompting-guides/scripts/audit.py \
  [--plugins plugins/standalone/ceh-a ...] \
  [--shared-files-model M --shared-files-effort E] \
  [--pinned-files-model M --pinned-files-effort E] [--jobs N] [--apply]
```

### Arguments

`/audit-plugin-against-prompting-guides` passes its arguments to `audit.py` unchanged. With none, it
audits every stale plugin with the pairs in `assets/config.yaml` and edits no plugin file.

| Argument                    | What it does                                                                                                                                                                                                                                                                                                                          | Default                         |
| --------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------- |
| `--plugins <path> ...`      | Audits only these plugins, each given as its path from the repo root (`plugins/standalone/ceh-every-session`, or `.claude` for the repo's own skills), stale or not. It ignores what was already checked, so every guide in use is audited again, and it proposes edits again for a pinned file whose last proposal was not accepted. | every stale plugin              |
| `--shared-files-model <m>`  | Model for the two runs on the shared files. It also wins over the stronger pair a new generation would otherwise get.                                                                                                                                                                                                                 | `shared-files.model`, `sonnet`  |
| `--shared-files-effort <e>` | Effort for the same runs: `low`, `medium`, `high`, `xhigh` or `max`. Like `--shared-files-model`, it turns off the stronger pair for a new generation.                                                                                                                                                                                | `shared-files.effort`, `medium` |
| `--pinned-files-model <m>`  | Model for the run on each pinned file, and for the shared-file runs of a new generation.                                                                                                                                                                                                                                              | `pinned-files.model`, `opus`    |
| `--pinned-files-effort <e>` | Effort for the same runs as `--pinned-files-model`.                                                                                                                                                                                                                                                                                   | `pinned-files.effort`, `high`   |
| `--jobs <n>`                | Plugins audited in parallel. It is capped because every run shares one account rate limit.                                                                                                                                                                                                                                            | `parallel-plugins`, `3`         |
| `--apply`                   | Lets each run edit files under its plugin's directory, never the repo's own skills. Without it, proposed edits exist only in the reports. Either way, `prompting-guide-audit.yaml` is updated.                                                                                                                                        | off: reports only               |

`detect.py --write` adds newly published guide names to `known-model-guides.yaml`. Without it, the
detector only reports.

Both scripts need uv 0.4.19 or later, which installs the two packages they use. `audit.py` also
needs Claude Code v2.1.353 or later, which returns the answers of every turn of a run and not only
the last, so no report loses its list of changes. The bundled `/claude-api` skill must stay enabled: do not list it in `skillOverrides` or set `disableBundledSkills`. Every audit is
a real model call on your account.

## Per-plugin `.claude-plugin/prompting-guide-audit.yaml`

`audit.py` creates it on a plugin's first audit. A missing file means nothing has been checked.

```yaml
schema: prompting-guide-audit/v1
shared-files-checked-against:
  - opus-5
  - opus-5-5
  - sonnet-5
  - sonnet-5-5
shared-files-last-audited: 2026-10-06
shared-files-model: sonnet-5-5
shared-files-effort: medium
claude-code-version: 2.1.291
pinned-files:
  - file: agents/newcomer-simulator.md
    runs-on: sonnet-5-5
    edits-accepted-for: null
    edits-proposed-for: sonnet-5-5
    edits-proposed-by-model: opus-5-5
    edits-proposed-by-effort: high
```

A plugin is stale when `shared-files-checked-against` misses a guide in use, or when the guide a
pinned file's `model:` resolves to now differs from both its `edits-accepted-for` and its
`edits-proposed-for`. `runs-on` records what it resolved to at the last audit. `edits-accepted-for`
is the one key you set, after accepting the edits to a pinned file, and `audit.py` never changes it.
Every key is explained in
[`references/prompting-guide-audit-schema.md`](references/prompting-guide-audit-schema.md), and the
layout is [`assets/prompting-guide-audit.template.yaml`](assets/prompting-guide-audit.template.yaml).

Both scripts refuse a malformed file and name the key, before any billed call, so run `detect.py`
after editing one by hand. They refuse an unusable `known-model-guides.yaml` or `models-in-use.yaml`
the same way, and `audit.py` an unusable `config.yaml`. The state file passes
`claude plugin validate <plugin-dir> --strict`.

## How a plugin is audited

Which guides: each guide in use brings its same-generation predecessors, because a guide only lists
what changed since the one before it. `opus-5-5` brings `opus-5`, but not `opus-4-8`, which belongs
to an older generation and is treated as superseded. Guides already in
`shared-files-checked-against` are skipped.

1. `/doctor prompt-audit plugins/standalone/<plugin>`, saved raw as `<plugin>.doctor.md`.
2. The shared-files pass starts from that report, adds anything it missed, and keeps a change only
   when the general page backs it, or a model guide says it benefits that model and no other
   in-use guide says it hurts theirs, or it fixes a missing reference or contradiction, or it cuts
   prose that changes no behavior. Changes written for one model only are left out. General-page techniques are
   added only where the file's task needs them, and where a page disagrees with the `/doctor`
   report on the same instruction, the report wins. The report lists kept changes only.
3. A pinned-files pass for each stale pinned file. It adapts the file to the general page and to its
   model's guides, and model-specific wording is allowed there.
4. `claude plugin validate <plugin-dir> --strict`, then `validate.py` once for the repo.

The report and the state file are written after step 2 and after each pinned file, so when a run
fails, the next audit repeats only what did not finish.

Both passes also look for files outside the plugin that still carry the wording an edit replaced,
and list them under Copies to update. With `--apply`, a reply without its list of edits fails the
plugin, because the edits may already be in its files with no reason saved.

Each run of both passes replies with one YAML block, which `audit.py` checks and writes into the
report as Markdown. When the block is missing, cut off or malformed, the report keeps the reply as
received, and `SUMMARY.md` shows a `WARNING` row with the reason: under Copies to update, and for the
shared-files pass under Items left to the owner too. With `--apply` that second row also says that an
item left to the owner may have been applied, so look through that plugin's diff yourself.

To audit a plugin again whose Sonnet report looked weak, use
`--plugins <plugin-path> --shared-files-model opus`. The effort levels are those `claude --help`
lists. Which levels each model honours is not checked here.

Calibrate before trusting the default. Audit the same 2–3 plugins with both models, using
`--plugins ... --shared-files-model sonnet` and then `--shared-files-model opus`, and compare the
issues Opus finds that Sonnet misses against the edits Sonnet proposes that you would reject. If
they are close, keep Sonnet. Otherwise change `config.yaml`. A second audit of a plugin on the same
day is saved beside the first, as `<plugin>-2.md` and `<plugin>-2.doctor.md`.

## Reviewing the PR

`.agents_workspace/product/audit/prompting-guide/<date>/SUMMARY.md` is the PR body and
carries the checklist, as tick boxes: keep or drop edits, bump versions and write the changelog for
kept edits, set `edits-accepted-for` for accepted edits to pinned files, and optionally run
`claude plugin eval`. Two tables are there when a run found something for them. Items left to the
owner lists what `/doctor` left for you to decide, each as applied, with the old and new wording, or
not applied, with the reason. The shared-files pass may apply such an item, so read this table before
you keep the edits. An item reads "changed by a later run" when `--apply` let a pinned-file run edit
its line after the reason was written: check in the diff whether that settles it. Text added beside
an unchanged line does not count, so such an item still reads not applied. Copies to update names the other files to change along with a kept edit. Either
table has a `WARNING` row when a reply that feeds it could not be read, or when a report has its
heading with no bullet and more than "None." under it, or with a numbered list or a table beside the
bullets: read that report. Its Run cost table lists every headless run with its turns, input,
output, cache read and cache write tokens, and cost, plus a total, so you can see where the usage
went. A run that used several models, such as a smaller one for helper calls, has one row per model.
A second run on the same day merges into
that day's `SUMMARY.md`: the row of a plugin it re-audits is replaced and links the newer report,
all other rows stay, and the Run cost table and its total cover both.

The workflow uploads the report folder as an artifact of its run, which the PR body links, because
the folder is git-ignored. It stops before any billed call when `audit/<date>` already exists.

Reports from before the skill was renamed stay in `.agents_workspace/product/audit/model/<date>/`.
