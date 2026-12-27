---
schema: decision-rule/v2
decided: 2026-11-20
source: "CLAUDE.md (0ee2394)"
paths:
  - "CHANGELOG.md"
  - "docs/PLUGIN_VERSIONS.md"
---

# Changelog sections

Every PR adds its own `CHANGELOG.md` entry, in the PR's own commit, under a section headed by the
date the PR is opened, `## YYYY-MM-DD`. PRs opened on the same day share that day's section, and a
new one goes at the top, below the intro. A section holds prose on what changed and why, a
`### Plugin versions` table of every plugin bumped (merged with any table already there), then
`### Added` / `### Changed` / `### Fixed`. In the same commit, `docs/PLUGIN_VERSIONS.md` gets the
new version and the section date on every bumped plugin's row. A change that needs more from a user
than `claude plugin update`, such as a renamed plugin, skill or environment variable, also adds a
row at the top of the table in `docs/SET_UP_AND_UPDATE_PLUGINS.md`, with the new version as its
condition. A row is never removed for age.

Why: with no releases, the dated sections are how a change is announced and traced.
