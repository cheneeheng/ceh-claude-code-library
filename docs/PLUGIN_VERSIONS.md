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
| `ceh-blog-and-seo`             | 2.0.17  | `2026-12-03` |
| `ceh-build-plan`               | 2.1.14  | `2026-12-03` |
| `ceh-product-direction`        | 2.1.13  | `2026-12-03` |
| `ceh-check-build-against-plan` | 1.1.26  | `2026-12-02` |
| `ceh-codebase-explanation`     | 1.3.27  | `2026-12-03` |
| `ceh-coding-conduct`           | 2.5.23  | `2026-11-24` |
| `ceh-competitor-analysis`      | 1.2.21  | `2026-12-03` |
| `ceh-documentation`            | 1.0.19  | `2026-12-03` |
| `ceh-every-session`            | 2.11.15 | `2026-12-03` |
| `ceh-git-workflow`             | 3.0.13  | `2026-12-03` |
| `ceh-python-library`           | 1.0.6   | `2026-11-24` |
| `ceh-python-service`           | 1.1.18  | `2026-12-03` |
| `ceh-security-audit`           | 1.1.22  | `2026-12-02` |
| `ceh-session-learning`         | 2.0.12  | `2026-11-30` |
| `ceh-session-orchestration`    | 1.0.17  | `2026-12-02` |
| `ceh-testing`                  | 2.0.2   | `2026-12-02` |
| `ceh-ui-design`                | 1.0.20  | `2026-12-03` |
| `ceh-usability`                | 2.0.2   | `2026-12-03` |
| `ceh-web-frontend`             | 1.3.10  | `2026-12-03` |
