# Set up and update the plugins

For an agent asked to install or update the `ceh-*` plugins of the `ceh-claude-code-library`
marketplace in a folder. When none of them is installed there, or the user wants another one, follow
[Set up](#set-up). When some are installed and should be brought up to date, follow
[Update](#update).

Do not clone the repository: this file and the files it links are all you need. Run every command
yourself with the `claude plugin` CLI in the user's folder, never with the `/plugin` slash command.

## Set up

1. Ask the user in one round what they are about to do, before you install anything. With no user
   to ask, assume the most likely moment and say which one you assumed.
2. Read the guide at
   https://raw.githubusercontent.com/cheneeheng/ceh-claude-code-library/main/docs/GETTING_STARTED.md
   and follow its steps 1 to 4 for that moment only. Do not install every plugin.
3. Install every plugin at `local` scope, unless the user names another scope.
4. Always install `ceh-every-session` in the guide's step 2, whatever the answer was.
5. Tell the user to run `/reload-plugins`, because the new skills do not load until then.

## Update

1. List what is installed:

   ```
   claude plugin list --json
   ```

   Keep each entry whose `id` ends in `@ceh-claude-code-library` and whose `scope` is `user` or
   whose `projectPath` is this folder. Note its name, `version`, `scope` and `lastUpdated`. The list
   also holds installs of other folders: leave those alone and name them in your report.

2. Read the current versions at
   https://raw.githubusercontent.com/cheneeheng/ceh-claude-code-library/main/docs/PLUGIN_VERSIONS.md.
   Compare them as numbers, so 2.0.9 is below 2.0.20.
3. Pick the rows that apply in [Updates that need an extra step](#updates-that-need-an-extra-step),
   by the versions and dates from step 1. Do this before you update anything, because the update
   overwrites both.
4. Uninstall a plugin that has a replacement without asking. Ask the user once, listing every such
   step, when a picked row uninstalls a plugin with no replacement or changes a file of the user.
   With no user to ask, leave those steps undone and report them: an old plugin keeps working.
5. Refresh the marketplace, every time:

   ```
   claude plugin marketplace update ceh-claude-code-library
   ```

6. Update each plugin that `PLUGIN_VERSIONS.md` lists at a higher version than the installed one, at
   the scope it is installed at:

   ```
   claude plugin update <plugin>@ceh-claude-code-library --scope <scope>
   ```

7. Do the steps of the picked rows. To replace a plugin, uninstall the old one, then install the new
   one at the same scope:

   ```
   claude plugin uninstall <old plugin>@ceh-claude-code-library --scope <scope>
   claude plugin install <new plugin>@ceh-claude-code-library --scope <scope>
   ```

8. Run the command of step 1 again. You are done when every version equals the one in
   `PLUGIN_VERSIONS.md` and no plugin is left that the file does not list, apart from the ones you
   left in step 4. Report what changed, and what you skipped and why. Tell the user to run
   `/reload-plugins` or start a new session, because the old versions stay loaded until then.

With Claude Code 2.1.319 or later, an update also installs a dependency the new version added. With
an older one, install it yourself at the same scope.

When the marketplace was added from a local clone, run `git pull` in that clone before step 5.

## Updates that need an extra step

A plugin with no row that applies needs only steps 5 and 6. The words in the last column:

- **Replace with:** uninstall the plugin and install the named one, as in step 7. A skill keeps its
  name under the new plugin unless the row says otherwise, so `<old plugin>:<skill>` becomes
  `<new plugin>:<skill>`.
- **Renamed** and **Moved:** search the project's `CLAUDE.md`, rules, prompts and workflows for the
  old name, and change each mention to the new one.
- **Dropped:** search the same files, and remove each mention. Nothing took its place.

| Installed plugin                                                                                                         | Applies when                                                                                           | Extra step                                                                                                                                                                                                                                                                                       |
| ------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `ceh-ag-ui`                                                                                                              | below 1.2.0                                                                                            | It no longer brings `ceh-ui-design`. Install that plugin yourself if the project uses `ceh-ui-design:design-ui` for other work.                                                                                                                                                                  |
| `ceh-every-session`                                                                                                      | below 2.11.23, and the environment variable `BULK_READER_MIN_LINES` or `BULK_READER_ALLOW` is set      | Rename them to `CEH_BULK_READER_MIN_LINES` and `CEH_BULK_READER_ALLOW` where they are set. The old names stop working after 2027-03-31.                                                                                                                                                          |
| any                                                                                                                      | `lastUpdated` is before 2026-12-13                                                                     | The file checks need Claude Code 2.1.139, uv 0.4.19 and `python3`, which on Windows must be a real `python3.exe`. Check all three with `claude --version`, `uv --version` and `python3 --version`, on Windows also `where python3`, and tell the user what is missing.                           |
| `ceh-usability-audit`                                                                                                    | installed                                                                                              | Replace with `ceh-usability`. Renamed: `audit-interface` to `ceh-usability:review-interface`, `audit-error-messages` to `ceh-usability:review-error-messages`, `walk-first-run` to `ceh-usability:simulate-newcomer-first-run`, the agent `novice-walker` to `ceh-usability:newcomer-simulator`. |
| `ceh-testing`                                                                                                            | below 2.0.0                                                                                            | Renamed: `audit-test-suite` to `ceh-testing:review-test-suite`.                                                                                                                                                                                                                                  |
| `ceh-workflow-builder`, `ceh-workflow-runner`                                                                            | installed                                                                                              | Uninstall. No replacement.                                                                                                                                                                                                                                                                       |
| `ceh-git-workflow`                                                                                                       | below 3.0.0                                                                                            | Renamed: `review-recent-work` and `write-engineering-retro` to `ceh-git-workflow:write-period-retro`. Below 2.0.0 also `code-review` to `ceh-git-workflow:write-code-review`. Below 1.4.0 also dropped: `branch`.                                                                                |
| any                                                                                                                      | the project has a root `product/` folder these plugins wrote, and its `CLAUDE.md` names no other place | Move each file to the same sub-path under `.agents_workspace/product/`.                                                                                                                                                                                                                          |
| `ceh-session-diagnosis`, `ceh-session-to-skill`                                                                          | installed                                                                                              | Replace with `ceh-session-learning`.                                                                                                                                                                                                                                                             |
| `ceh-blog`, `ceh-seo`                                                                                                    | installed                                                                                              | Replace with `ceh-blog-and-seo`. Renamed: `pitch-project` to `ceh-blog-and-seo:write-project-listing-text`.                                                                                                                                                                                      |
| `ceh-build-planning`, `ceh-build-from-plan`                                                                              | installed                                                                                              | Replace with `ceh-build-plan`.                                                                                                                                                                                                                                                                   |
| `ceh-vision-and-strategy`, `ceh-business-plan`                                                                           | installed                                                                                              | Replace with `ceh-product-direction`.                                                                                                                                                                                                                                                            |
| `ceh-orchestration-lab`, `ceh-git-datastore`                                                                             | installed                                                                                              | Uninstall. No replacement.                                                                                                                                                                                                                                                                       |
| `ceh-coding-conduct`                                                                                                     | below 2.4.0                                                                                            | Dropped: `sketch-design`.                                                                                                                                                                                                                                                                        |
| `ceh-scenario-editorial`, `ceh-scenario-ideation`, `ceh-scenario-library`, `ceh-scenario-service`, `ceh-scenario-webapp` | installed                                                                                              | Uninstall. No replacement. The plugins the bundle brought stay installed.                                                                                                                                                                                                                        |
| `ceh-plan-build-review`                                                                                                  | installed                                                                                              | Replace with `ceh-build-plan` and `ceh-check-build-against-plan`. Renamed: `plan-fullstack-app` to `ceh-build-plan:write-build-plan`, `review-against-plan` to `ceh-check-build-against-plan:check-build-against-plan`. Dropped: `apply-small-fix-to-version`, `patch-built-version`.            |
| `ceh-core`                                                                                                               | installed                                                                                              | Replace with `ceh-every-session`.                                                                                                                                                                                                                                                                |
| `ceh-coding-agent`                                                                                                       | installed                                                                                              | Replace with `ceh-coding-conduct`, and also `ceh-codebase-explanation` if the project uses `explain-codebase`, `explain-until-understood` or `document-architecture`. Moved to `ceh-every-session`: `usage-limit-handoff`, `delegate-bulk-reads`, the agent `bulk-reader`.                       |
| `ceh-web-frontend`                                                                                                       | below 1.1.0                                                                                            | Renamed: `design-ui` to `ceh-ui-design:design-ui`. The new version depends on `ceh-ui-design`.                                                                                                                                                                                                   |
| `ceh-architecture`                                                                                                       | installed                                                                                              | Replace with `ceh-codebase-explanation`. Dropped: `domain-modeling`.                                                                                                                                                                                                                             |
