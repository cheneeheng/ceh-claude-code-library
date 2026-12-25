# Plugin Versions

The current version of every plugin, and the `CHANGELOG.md` section that last changed it.

Each plugin has its own semantic version in `plugin.json`, mirrored in
`.claude-plugin/marketplace.json`, and that version drives auto-update. The repo has no releases.
`CHANGELOG.md` groups changes into one section per date a PR was opened (`YYYY-MM-DD`).

`plugin.json` stays the source of truth. Update this file in the same PR that bumps a plugin: set
**Version** and set **Changed in** to the PR's changelog section date. A new plugin gains a row, and
a removed plugin loses its row.

## Standalone plugins

| Plugin                         | Version | Changed in   |
| ------------------------------ | ------- | ------------ |
| `ceh-ag-ui`                    | 1.2.0   | `2026-12-24` |
| `ceh-blog-and-seo`             | 2.0.35  | `2026-12-25` |
| `ceh-build-plan`               | 2.1.33  | `2026-12-25` |
| `ceh-product-direction`        | 2.2.13  | `2026-12-25` |
| `ceh-check-build-against-plan` | 1.1.39  | `2026-12-25` |
| `ceh-codebase-explanation`     | 1.3.41  | `2026-12-25` |
| `ceh-coding-conduct`           | 2.5.37  | `2026-12-25` |
| `ceh-competitor-analysis`      | 1.2.35  | `2026-12-25` |
| `ceh-documentation`            | 1.0.26  | `2026-12-25` |
| `ceh-every-session`            | 2.11.42 | `2026-12-25` |
| `ceh-git-workflow`             | 3.0.36  | `2026-12-25` |
| `ceh-python-library`           | 1.0.8   | `2026-12-24` |
| `ceh-python-service`           | 1.1.27  | `2026-12-25` |
| `ceh-security-audit`           | 1.1.33  | `2026-12-25` |
| `ceh-session-learning`         | 2.0.27  | `2026-12-25` |
| `ceh-session-orchestration`    | 1.1.8   | `2026-12-25` |
| `ceh-testing`                  | 2.0.18  | `2026-12-25` |
| `ceh-ui-design`                | 1.0.25  | `2026-12-24` |
| `ceh-usability`                | 2.0.16  | `2026-12-25` |
| `ceh-web-frontend`             | 1.3.15  | `2026-12-24` |
