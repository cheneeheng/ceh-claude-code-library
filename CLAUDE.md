# CEH Claude Code Library

Plugin repo for the `ceh-*` Claude Code plugins — guidance for autonomous agents, delivered as
skills, subagents, and hooks. Each plugin is a standalone, self-contained **use case**. The plugins
were migrated from [agent-skills](https://github.com/cheneeheng/agent-skills). One left there
arrives the same way, through `add-plugin-component`, only if it passes the scope test in the
vision.

`docs/VISION.md` says why the repo works the way this file describes: agents first and humans
second, the product-lifecycle scope, and the principles that settle a decision. Every change must
hold up against it, per `.claude/rules/decision-vision-governs.md`.

The project's decisions live in `.claude/rules/decision-<topic>.md`, one file each, and this file
describes the repo and its procedures. A new decision gets its own file, through
`ceh-every-session:record-project-decisions`, never a paragraph here.

## Organizing Principle

The repo has three levels: a **stage** holds plugins, a **plugin** is one use case, and a
**skill** is one moment. The stage table, the levels, and the moment test a new skill must pass
are in `docs/VISION.md`, "Scope: the product lifecycle" and "How the library is cut". The stage
table's Core row is the list `validate.py` checks Core dependencies against. The rules for
splitting are in `decision-plugin-boundaries.md`, `decision-no-bundles.md`,
`decision-every-session-admission.md`, and `decision-shared-standards-duplication.md`.
`docs/GETTING_STARTED.md` is the install entry point for people, and
`docs/SET_UP_AND_UPDATE_PLUGINS.md` the entry point for agents.

## Structure

```
.agents_workspace/            # Session artifacts, git-ignored in full, laid out per decision-artifact-locations.md
.claude/rules/                # Project decisions, one decision-<topic>.md each
.claude/skills/               # Repo-local skills — add-plugin-component (scripts/, assets/), audit-plugin-against-prompting-guides (scripts/, references/, assets/), evaluate-plugin (scripts/, references/, assets/), find-unstructured-outputs (scripts/, references/, assets/)
.claude/prompting-guide-audit.yaml # audit-plugin-against-prompting-guides state of the repo-local skills, written by their first audit
.claude-plugin/               # Marketplace manifest (marketplace.json)
archive/                      # Retired plugins or plugin contents — unpublished, not validated
.github/workflows/            # validate.yml — runs validate.py on push and PR; docs.yml — tests and builds docs/starlight/ on a PR that touches its sources, and publishes it from main; audit-plugin-against-prompting-guides.yml — audit draft PR, started by hand while its weekly schedule is off
docs/                         # GETTING_STARTED.md (user-facing install guide), SET_UP_AND_UPDATE_PLUGINS.md (what an agent follows to install or update the plugins), CATALOG.md (every skill and agent), and maintainer docs — VISION.md, STRATEGY.md, CROSS_REFERENCES.md, PLUGIN_DEPENDENCIES.md, ENVIRONMENT_VARIABLES.md, TESTING_WORKFLOW.md, RETRO_WORKFLOW.md, REVIEW_AND_AUDIT_SKILLS.md, PLUGIN_VERSIONS.md, IDEAS.md (open and rejected ideas), IDEAS_DONE.md (built ideas)
docs/starlight/               # The docs site (Astro Starlight) — generates its pages from README.md, some of docs/ and the plugin READMEs
plugins/                      # All plugins — one directory per plugin, no stage subfolders
└── standalone/
    └── ceh-<plugin-name>/
        ├── .claude-plugin/           # plugin.json — version and dependencies live here; prompting-guide-audit.yaml — audit-plugin-against-prompting-guides state
        ├── agents/                   # Optional — subagents, one <name>.md each
        ├── docs/                     # Optional — maintainer docs for this plugin (architecture, test records), not loaded by any skill
        ├── hooks/                    # Optional — hooks.json wiring scripts via ${CLAUDE_PLUGIN_ROOT}, and a mod's hooks module under `modules`
        ├── tests/                    # Optional — a mod's *.test.tsx, run by `claude plugin test`, not by validate.py
        ├── types/                    # Optional — a mod's state contract, named by plugin.json `types`
        ├── output-styles/            # Optional — output style .md files
        ├── scripts/                  # Optional — scripts hooks and agents run; nothing else at the plugin root
        └── skills/
            └── <skill-name>/
                ├── SKILL.md               # Required — frontmatter + full body, all content inline
                └── references/            # Sparingly — see Skills below (same for assets/, scripts/); every file the skill uses lives here, copies included
tools/
├── audit-plugin-against-prompting-guides/ # README.md pointer only — the tools live in the .claude/skills/ folder of the same name
├── setup/                     # setup.py — installs the tools, plugins and settings a machine needs, after asking; own README.md
├── skills-sync/               # Copies skills into a project's .claude/skills/ — one Python script, own README.md
└── validate-plugins/          # The CI gate — stdlib-only Python, own README.md
```

## Plugins

Each plugin's domain is in the root `README.md` Plugins table and its own `plugin.json`
`description`.

## Skills and Frontmatter

Skill and agent authoring rules (templates, `references/` policy, naming, frontmatter conventions)
live in `.claude/rules/` files scoped to `plugins/**` and `.claude/skills/**`, listed in
`plugins/CLAUDE.md`, which explains how they are checked and loads when working under `plugins/`.

## Plugin Dependencies

When a reference earns a dependency, and where it is declared, is in
`.claude/rules/decision-plugin-dependencies.md`. `validate.py` rejects an
`Invoke the Skill tool with skill="..."` call whose target does not resolve, is not a declared
dependency, or sets `disable-model-invocation: true`. The current graph and the evidence for each
edge live in `docs/PLUGIN_DEPENDENCIES.md`.

## Adding a Component

The repo-local skill `.claude/skills/add-plugin-component/` is the single checklist for adding or
changing a skill, agent, hook, script, or a whole new plugin. It auto-loads when a `SKILL.md` or
`agents/*.md` is created; load it explicitly if it has not.

Whatever else gets skipped, these four land in the **same commit**. CI fails when any of
them is missing:

1. A row in `docs/CATALOG.md` (Skills or Agents).
2. A row in `plugins/standalone/ceh-<plugin>/README.md`.
3. A version bump in **both** `plugins/standalone/ceh-<plugin>/.claude-plugin/plugin.json` and
   `.claude-plugin/marketplace.json` — level per `decision-version-levels.md`.
   `.claude/skills/add-plugin-component/scripts/bump_version.py` writes both. CI checks that the
   two match and that a changed plugin's version is above the one on `origin/main`.
4. `python tools/validate-plugins/validate.py` green.

The PR also carries its `CHANGELOG.md` entry and `docs/PLUGIN_VERSIONS.md` rows, per
`decision-changelog-sections.md`.

## Commands

```bash
# Validate the whole repo — CI runs this too
# (no arguments, whole repo only; CI uses Python 3.13)
python tools/validate-plugins/validate.py

# Unit tests for the validator and the setup script — CI runs these after validate.py
python -m unittest discover -s tools/validate-plugins/tests
python -m unittest tools/setup/test_setup.py

# Build plans in the local .agents_workspace, which CI never sees (needs uv)
uv run --script tools/validate-plugins/check_local_plans.py

# Strict YAML parse check of one plugin's skills and agents
claude plugin validate plugins/standalone/ceh-<plugin>
```

`validate.py` fails on any `ceh-<plugin>:<name>` mention, prose included, that no longer resolves,
so renaming a skill means grepping for its old name. It shellchecks `scripts/*.sh` only when
`shellcheck` is installed. CI has it, so a local green run on Windows can still fail CI.

The pre-commit hook (`pre-commit install` once per clone) runs ruff-format, prettier, and shfmt and
**aborts the commit when it reformats a file**, which any Markdown table edit can trigger. Re-stage
and commit again, and chain the push with `&&`, never `;`, so a failed commit does not push.

## Evaluation

Which tools, and when to run them, is in `.claude/rules/decision-evaluation.md`. A mod's own tests run
free with `claude plugin test plugins/standalone/ceh-<plugin>`. Two paid options, by scope:

- **One skill:** the `skill-creator:skill-creator` plugin, which runs a with/without comparison
  inside a session from a skill's own `evals/evals.json`.
- **A whole plugin:** `claude plugin eval` run from the plugin root, per
  [Test plugins with evals](https://code.claude.com/docs/en/plugin-evals). `claude plugin eval init`
  writes the cases to `evals/` (one directory per case: `prompt.md` plus `graders/`), and
  `claude plugin eval .` runs each case three times with and without the plugin and reports the
  difference. It needs Claude Code v2.1.269+ (v2.1.299+ for the skill below) and git 2.31+ if git is
  installed, and every run and judge grader is a real model call on your account. Pass
  `--no-publish` to keep the report local. In CI, add `--threshold`, `--json`, `--trust-plugin`,
  `--max-cost-usd`, and a pinned `--model` and `--judge-model`, so scores stay comparable.

The two tools do not read each other's case files. The repo-local skill
`.claude/skills/evaluate-plugin/` is the procedure: it writes plugin-eval cases for skills, hooks,
agents, and MCP servers, fixes one gap per round, and hands description fixes to skill-creator (by
hand on native Windows) and long tuning runs to `/claude-api hillclimb` through its converter script.
Its `README.md` explains the tools and the Windows limits to a person.

## Versioning

Version levels, the no-releases rule, and the changelog shape are in
`.claude/rules/decision-version-levels.md`, `decision-no-releases.md`, and
`decision-changelog-sections.md`.

### Landing a branch

Follow `ceh-git-workflow:pull-request` (open, merge, land), with these differences for this repo.
Where they conflict, this section wins:

- **Changelog step:** start `ceh-git-workflow:update-changelog` as the step says, but write the
  entry as `decision-changelog-sections.md` says, never under `## [Unreleased]`.
- **Version bumps ride in the PR.** The skill's "needs a version bump or tag → switch to
  `ceh-git-workflow:release`" does not apply: the bump rides in the PR's commit, per
  `decision-version-levels.md` and `decision-changelog-sections.md`, and nothing is tagged or
  released, per `decision-no-releases.md`.
- **Commit step:** expect the pre-commit hook to abort on reformatted Markdown, see Commands.

## Key Files

| File                                                         | Purpose                                                                        |
| ------------------------------------------------------------ | ------------------------------------------------------------------------------ |
| `plugins/standalone/ceh-<plugin>/.claude-plugin/plugin.json` | Plugin version, metadata, dependencies                                         |
| `.claude-plugin/marketplace.json`                            | Marketplace listing (all plugins)                                              |
| `README.md`                                                  | User-facing overview — Plugins and lifecycle-stage tables, install steps       |
| `docs/CATALOG.md`                                            | Every skill and agent, grouped by plugin, with its Invoke cell                 |
| `CONTRIBUTING.md`                                            | Repo tools, the local CI gate, and pre-commit formatting                       |
| `docs/GETTING_STARTED.md`                                    | First-time install route: the core, then one plugin per stage reached          |
| `docs/SET_UP_AND_UPDATE_PLUGINS.md`                          | What an agent follows to install or update the plugins, and every extra step   |
| `docs/VISION.md`                                             | Identity, scope, goals, and principles: why the rules here are what they are   |
| `docs/STRATEGY.md`                                           | How the plugins form one system: stages, handoff files, how work is chosen     |
| `docs/CROSS_REFERENCES.md`                                   | Content duplicated across skills: canonical source and every copy              |
| `docs/PLUGIN_DEPENDENCIES.md`                                | Current dependency graph: every edge with its evidence                         |
| `docs/ENVIRONMENT_VARIABLES.md`                              | Every environment variable any plugin reads: plugin, reader, default, effect   |
| `docs/TESTING_WORKFLOW.md`                                   | How `ceh-testing`, the stack testing skills, and the tester agents route       |
| `docs/REVIEW_AND_AUDIT_SKILLS.md`                            | Every review-style and audit-style skill and agent, with its folder and scale  |
| `docs/RETRO_WORKFLOW.md`                                     | How the three retro skills route issues and where their reports are saved      |
| `docs/PLUGIN_VERSIONS.md`                                    | Every plugin's current version, and the changelog date that set it             |
| `CHANGELOG.md`                                               | One section per PR-open date, each with a `### Plugin versions` table          |
| `.claude/skills/add-plugin-component/assets/`                | `SKILL.template.md` and `agent.template.md` — the base for every new component |
| `.claude/rules/decision-*.md`                                | One file per project decision, loaded in every session unless it sets `paths`  |
| `.agents_workspace/DECISION_LOG.md`                          | Agent decision log — **git-ignored, local only**, append-only                  |
