---
schema: decision-rule/v2
decided: 2026-11-07
source: ".agents_workspace/product/plan/skill-local-files.yaml"
paths:
  - "plugins/**"
  - ".claude/skills/**"
---

# Skill bundled files

Each skill is self-contained with inline content. `references/` holds only two kinds of file, and
output templates live in `assets/` instead:

- A schema: the schema of an output template, or one used by several skills, and for a YAML
  format its `<schema>-model.py` beside it (`decision-output-templates.md`). Every file a skill
  reads, copies or runs lives in that skill's own `assets/`, `references/` or `scripts/`, cited as
  `${CLAUDE_SKILL_DIR}/<folder>/<file>`, so a skill folder works wherever it is copied. A file
  several skills need, in one plugin or several, is copied word for word into each, registered in
  `docs/CROSS_REFERENCES.md`, and kept byte-identical by the `copies` check. A plugin root holds
  only `scripts/` for its hooks and agents.
- A standards set too large to inline.

Never general reference material a model already knows. A rule that applies on every run stays
inline. Exceptions: `ceh-ui-design:design-ui` and `ceh-web-frontend:visualize-graph-cytoscape`
keep their catalog files, the second also its `assets/template.html` and `scripts/to-elements.js`,
a new catalog skill argues its own exception in its PR, and scaffold or
script bundles a skill executes or copies are allowed (`ceh-ag-ui`, `ceh-product-direction`, which
includes `review-business-plan`'s `scripts/add-round.py`,
`scripts/render-page.py` in `ceh-competitor-analysis`'s `analyze-competitor` and
`compare-competitors`, `ceh-git-workflow:update-changelog`'s `scripts/check-semver.py` and
`scripts/collect-changes.py`, `ceh-git-workflow:commit`'s `scripts/check-commit-message.py`,
`ceh-git-workflow:write-period-retro`'s `scripts/collect-period-history.py`,
`ceh-testing:measure-performance`'s `scripts/time-command.py`,
`ceh-codebase-explanation:explain-codebase`'s `scripts/list-uncovered-files.py`,
`ceh-session-orchestration:orchestrate-worker-sessions`'s `scripts/last-reply.py`,
`ceh-testing:write-evidence-report`'s `scripts/collect.py`,
`scripts/read-handoff-files.py` in `ceh-blog-and-seo`'s `draft-post` and
`write-project-listing-text`, `make-page-crawlable`'s `scripts/check-page-head.py`,
`write-llms-txt`'s `scripts/check-llms-txt.py`,
`ceh-every-session:go-to-bed`'s `scripts/night-timer.py`, and
`scripts/artifact.py` in each skill that carries a YAML format's model, except a format only
scripts read, which the script that loads it checks (`decision-output-templates.md`), and the
scripts of the repo-local skills `add-plugin-component`, `audit-plugin-against-prompting-guides`,
`evaluate-plugin` and `find-unstructured-outputs`).

Why: a model can skip a link and never see it, so only what a run reads in part leaves the body.
The two catalog skills stay because each is a catalog a run reads only part of: `design-ui`
installs one of its two themes, and `visualize-graph-cytoscape` opens the topic file its task
touches.
