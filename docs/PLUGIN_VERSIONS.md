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
| `ceh-ag-ui`                    | 1.1.11  | `2026-12-15` |
| `ceh-blog-and-seo`             | 2.0.24  | `2026-12-23` |
| `ceh-build-plan`               | 2.1.25  | `2026-12-23` |
| `ceh-product-direction`        | 2.2.3   | `2026-12-23` |
| `ceh-check-build-against-plan` | 1.1.32  | `2026-12-23` |
| `ceh-codebase-explanation`     | 1.3.33  | `2026-12-23` |
| `ceh-coding-conduct`           | 2.5.29  | `2026-12-22` |
| `ceh-competitor-analysis`      | 1.2.26  | `2026-12-22` |
| `ceh-documentation`            | 1.0.22  | `2026-12-23` |
| `ceh-every-session`            | 2.11.31 | `2026-12-22` |
| `ceh-git-workflow`             | 3.0.24  | `2026-12-22` |
| `ceh-python-library`           | 1.0.6   | `2026-11-24` |
| `ceh-python-service`           | 1.1.20  | `2026-12-22` |
| `ceh-security-audit`           | 1.1.26  | `2026-12-22` |
| `ceh-session-learning`         | 2.0.19  | `2026-12-23` |
| `ceh-session-orchestration`    | 1.1.1   | `2026-12-23` |
| `ceh-testing`                  | 2.0.9   | `2026-12-22` |
| `ceh-ui-design`                | 1.0.22  | `2026-12-13` |
| `ceh-usability`                | 2.0.7   | `2026-12-22` |
| `ceh-web-frontend`             | 1.3.10  | `2026-12-03` |
