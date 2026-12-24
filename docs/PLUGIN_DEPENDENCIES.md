# Plugin Dependencies

The current dependency graph between `ceh-*` plugins: every declared edge, the reference that
forces it. The rules for an edge are in
`.claude/rules/decision-plugin-dependencies.md`; this page holds the graph as it stands and the evidence behind each edge.

## How dependencies behave

- **Declared in `plugin.json` only.** The platform also accepts them in the `marketplace.json`
  entry, with no documented precedence when both are set, so this repo keeps one source of truth
  and `marketplace.json` mirrors only version and description.
- **Bare strings, no version ranges.** Ranges resolve against per-plugin `{name}--v{version}` tags,
  and this repo has no tags.
- **Installed and enabled automatically and transitively.** There is no optional dependency, and
  `defaultEnabled: false` does not keep a dependency out. The only way to not install a plugin is to
  leave it out of every `dependencies` list on the path.

## The graph

Arrow = "the left plugin cannot do its job unless the right plugin is installed".

```
ceh-python-service       ──► ceh-testing
ceh-python-library       ──► ceh-testing
ceh-web-frontend         ──► ceh-testing, ceh-ui-design
ceh-competitor-analysis  ──► ceh-ui-design
```

`ceh-testing` and `ceh-ui-design` are leaves. The worst-case closure is three plugins
(`ceh-web-frontend` → `ceh-testing` + `ceh-ui-design`). The Core rule holds: `ceh-testing` is Core
and depends on nothing.

No plugin exists only to install others. The scenario bundles that did were retired on 2026-10-10,
and `docs/GETTING_STARTED.md` now says which plugins to install for each stage.

`ceh-usability` declares no dependency. Its references to `ceh-web-frontend`, `ceh-ui-design`,
`ceh-documentation`, `ceh-blog-and-seo`, `ceh-python-service` and `ceh-python-library` skills are all
conditional hand-offs or negative routing, which stay prose.

`ceh-ag-ui` declares none since 2026-12-23. Its canvas uses three CSS files of
`ceh-ui-design:design-ui`, which `build-ag-ui` bundles as registered copies (see
`docs/CROSS_REFERENCES.md`), so no skill loads `design-ui` for them.

## Edge evidence

| From                                          | To            | Forcing reference                                                                                                                                                                                                                                                                                                                                                       |
| --------------------------------------------- | ------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `ceh-python-service` ──► `ceh-testing`        | every run     | `skills:` preload of `ceh-testing:design-test-cases` in `pytest-{unit,integration,system}-tester`, and an explicit invocation in `write-pytest-service-tests`                                                                                                                                                                                                           |
| `ceh-python-library` ──► `ceh-testing`        | every run     | Explicit invocation of `ceh-testing:design-test-cases` in `write-pytest-library-tests`                                                                                                                                                                                                                                                                                  |
| `ceh-web-frontend` ──► `ceh-testing`          | every run     | `skills:` preload of `ceh-testing:design-test-cases` in `vitest-{unit,integration}-tester` and `playwright-system-tester`, and an explicit invocation in `write-vitest-playwright-tests`                                                                                                                                                                                |
| `ceh-competitor-analysis` ──► `ceh-ui-design` | every run     | Explicit invocation of `ceh-ui-design:design-ui` in `analyze-competitor` (step 9) and `compare-competitors` (step 7), which copy its `theme.css`: every report and comparison is rendered as an HTML page. A Shape plugin installing a Build plugin goes against vision principle 6, kept by user decision (2026-11-17) until design is something every skill can reach |
| `ceh-web-frontend` ──► `ceh-ui-design`        | **exception** | No skill invokes it. Kept by user decision (2026-10-07) when `design-ui` moved out of `ceh-web-frontend`, so installing the web stack still installs the design skill. Do not cite it as precedent                                                                                                                                                                      |

## Rules for an edge

`.claude/rules/decision-plugin-dependencies.md` holds the first three. The validator enforces the last one.

1. **The reference fires on every run of the skill or agent.** A conditional handoff stays prose.
2. **Negative routing never counts.** It names an alternative, and an edge would install what the
   user steered away from.
3. **A Core plugin depends only on Core plugins.** This keeps the graph layered. The Core list is
   the Core row of the stage table in `docs/VISION.md`.
4. **An explicit invocation needs its edge.** `Invoke the Skill tool with skill="ceh-x:y"` must
   target a skill in the same plugin or a declared dependency, and the target must not set
   `disable-model-invocation: true`. A call to such a target fails silently.

Do not convert every backtick-quoted skill name into an invocation. Most references are advisory,
and a sweep would pull a multi-plugin closure into a single install.

References that look like edges but deliberately are not:

| Reference                                                                                                                                                                                | Why it stays prose                                                                                                                           |
| ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------- |
| `ceh-coding-conduct:shrink-diff` / `refactor-repo` → `ceh-testing:verify-behavior-preserved`                                                                                             | Conditional, only past a mechanical transform                                                                                                |
| `ceh-coding-conduct:shrink-diff` / `refactor-repo` → `ceh-git-workflow` (`write-code-review`, `pull-request`)                                                                            | Negative routing and advisory pointers                                                                                                       |
| `ceh-codebase-explanation:document-architecture` → `ceh-python-service:write-postgresql-code`                                                                                            | Advisory ("mirrors"), and a cross-cutting plugin cannot depend on a stack plugin                                                             |
| `ceh-testing:verify-behavior-preserved` → `ceh-coding-conduct:shrink-diff` / `refactor-repo`                                                                                             | Advisory pointer to the skills it pairs with                                                                                                 |
| `ceh-testing:design-test-cases` → the three stack testing skills                                                                                                                         | Names the owner of the tooling. An edge would create a cycle                                                                                 |
| `ceh-usability` → `ceh-web-frontend`, `ceh-ui-design`, `ceh-documentation`, `ceh-blog-and-seo`, `ceh-git-workflow`, the two Python plugins                                               | Conditional hand-offs and negative routing, for example WCAG only when there is a UI                                                         |
| `ceh-documentation` → `ceh-git-workflow:update-readme`, `ceh-codebase-explanation:document-architecture` / `explain-codebase`                                                            | Negative routing                                                                                                                             |
| `ceh-blog-and-seo:write-project-listing-text` → `ceh-git-workflow:update-readme`                                                                                                         | Negative routing                                                                                                                             |
| `ceh-build-plan` ↔ `ceh-check-build-against-plan`                                                                                                                                        | Conditional hand-offs between stages ("when installed") and negative routing. An edge would install every stage for a user who enters at one |
| `ceh-check-build-against-plan` → `ceh-git-workflow:write-code-review`, `ceh-testing:explore-app-for-bugs`                                                                                | Negative routing                                                                                                                             |
| `ceh-build-plan:implement-from-plan` → `ceh-testing:write-test-first`                                                                                                                    | Conditional, "when `ceh-testing` is installed"                                                                                               |
| `ceh-python-library` → `ceh-python-service` (testing and environment skills)                                                                                                             | Negative routing                                                                                                                             |
| `ceh-web-frontend:visualize-graph-cytoscape` → `ceh-codebase-explanation:document-architecture`                                                                                          | Negative routing                                                                                                                             |
| `ceh-product-direction:write-product-requirements` → `ceh-build-plan` (`write-build-plan`, `write-technical-design`)                                                                     | Negative routing and advisory hand-offs                                                                                                      |
| `ceh-product-direction:write-functional-architecture` → `ceh-codebase-explanation:document-architecture`, `ceh-build-plan:write-technical-design`, `ceh-every-session:review-anything`   | Negative routing and advisory hand-offs                                                                                                      |
| `ceh-codebase-explanation:document-architecture`, `ceh-build-plan:write-technical-design` → `ceh-product-direction:write-functional-architecture`                                        | Negative routing                                                                                                                             |
| `ceh-build-plan:write-technical-design` ↔ `ceh-codebase-explanation:document-architecture`                                                                                               | Negative routing                                                                                                                             |
| `ceh-testing:test-a-bug-fix` → `ceh-coding-conduct:find-root-cause`                                                                                                                      | Negative routing                                                                                                                             |
| `ceh-build-plan:write-build-plan` → `ceh-product-direction:write-functional-architecture`                                                                                                | A conditional hand-off: it fires only when a plan changes a state in `FUNCTIONAL_ARCHITECTURE.yaml`                                          |
| `ceh-product-direction:find-product-market-fit` → the `ceh-build-plan` plan format                                                                                                       | It reads plans with its own copy of the format (see `docs/CROSS_REFERENCES.md`, "Build plan format")                                         |
| `ceh-product-direction` (`write-product-requirements`, `write-vision-and-strategy`, `find-product-market-fit`) → the `ceh-testing` evidence and `ceh-competitor-analysis` report formats | Each file is read only when it exists                                                                                                        |
| `ceh-product-direction:write-product-requirements` → `ceh-testing:test-a-bug-fix`                                                                                                        | Advisory hand-off, for an open issue that is a bug                                                                                           |

## Checking and changing the graph

```bash
# Every declared edge
grep -H '"dependencies"' plugins/*/*/.claude-plugin/plugin.json

# Every cross-plugin agent preload
grep -A6 '^skills:' plugins/standalone/*/agents/*.md | grep -- '- ceh-'

# Resolution, acyclicity, and rule 4
python tools/validate-plugins/validate.py
```

Adding or removing a `dependencies` entry is a **MINOR** bump for that plugin, in both `plugin.json`
and `.claude-plugin/marketplace.json`. Update this page in the same commit.
