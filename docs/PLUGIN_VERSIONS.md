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
| `ceh-ag-ui`                    | 1.1.10  | `2026-12-03` |
| `ceh-blog-and-seo`             | 2.0.18  | `2026-12-04` |
| `ceh-build-plan`               | 2.1.18  | `2026-12-04` |
| `ceh-product-direction`        | 2.1.15  | `2026-12-04` |
| `ceh-check-build-against-plan` | 1.1.28  | `2026-12-04` |
| `ceh-codebase-explanation`     | 1.3.28  | `2026-12-04` |
| `ceh-coding-conduct`           | 2.5.25  | `2026-12-04` |
| `ceh-competitor-analysis`      | 1.2.23  | `2026-12-04` |
| `ceh-documentation`            | 1.0.20  | `2026-12-04` |
| `ceh-every-session`            | 2.11.20 | `2026-12-04` |
| `ceh-git-workflow`             | 3.0.18  | `2026-12-04` |
| `ceh-python-library`           | 1.0.6   | `2026-11-24` |
| `ceh-python-service`           | 1.1.19  | `2026-12-04` |
| `ceh-security-audit`           | 1.1.23  | `2026-12-04` |
| `ceh-session-learning`         | 2.0.15  | `2026-12-04` |
| `ceh-session-orchestration`    | 1.0.23  | `2026-12-05` |
| `ceh-testing`                  | 2.0.4   | `2026-12-04` |
| `ceh-ui-design`                | 1.0.21  | `2026-12-04` |
| `ceh-usability`                | 2.0.3   | `2026-12-04` |
| `ceh-web-frontend`             | 1.3.10  | `2026-12-03` |
