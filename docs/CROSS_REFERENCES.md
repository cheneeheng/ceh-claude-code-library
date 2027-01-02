# Cross-Reference Map

Tracks content duplicated word-for-word across multiple skills. When editing any entry,
update **all listed files**. Each block is intentionally inlined (zero file reads at runtime);
this map exists so edits don't get lost. A whole bundled-file copy is also checked byte for byte
by the `copies` check in `validate.py`.

Add an entry when a migrated or new skill duplicates content from another, using the shape at the
bottom of this file.

## Hotfix workflow

**Canonical:** `plugins/standalone/ceh-git-workflow/skills/release/SKILL.md` — § Hotfix

| Copy                                   | Section | Diverges |
| -------------------------------------- | ------- | -------- |
| none yet in this repo — see note below |         |          |

**Shared:** the hotfix process: branch `fix/critical-<description>` from `main`, minimal scope,
only the approvals the repository requires, CI must pass, merge commit to `main`, bump PATCH + tag, then staging →
production reported as a person's step.
In agent-skills `ceh-ops:incidents` carries the same steps without commands. Add it here as a copy
if `ceh-ops` is ever migrated.

## Semver bump mapping

**Canonical:** `plugins/standalone/ceh-git-workflow/skills/release/SKILL.md` — § Versioning

| Copy                                                                   | Section                                          | Diverges                                                                                                                                                                                                         |
| ---------------------------------------------------------------------- | ------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `plugins/standalone/ceh-git-workflow/skills/update-changelog/SKILL.md` | § Procedure, 2. Determine version and categorize | Keyed off commit prefixes, adds the Keep a Changelog section per level, asks when the level is uncertain, where the canonical says "When in doubt between PATCH and MINOR, PATCH" and stops on doubt about MAJOR |

**Shared:** breaking change → MAJOR, new backward-compatible feature → MINOR, and
fixes/chores/docs/refactors → PATCH.

## Auto-merge probe and remote-branch check (`gh pr merge --auto`)

**Canonical:** `plugins/standalone/ceh-git-workflow/skills/pull-request/SKILL.md` — § Merge, step 2 (the probe with the direct-merge fallback)

| Copy                                                               | Section                       | Diverges                                                                                       |
| ------------------------------------------------------------------ | ----------------------------- | ---------------------------------------------------------------------------------------------- |
| `plugins/standalone/ceh-git-workflow/skills/pull-request/SKILL.md` | § Open, step 2                | probe-and-enable half only, right after `gh pr create`, with no fallback and no `--subject`    |
| `plugins/standalone/ceh-git-workflow/skills/pull-request/SKILL.md` | § Reporting the remote branch | the `delete_branch_on_merge` check that § Open also runs, here with the wording for the report |

**Shared:** the `allow_auto_merge` probe (`gh api repos/{owner}/{repo} --jq .allow_auto_merge`)
guarding `gh pr merge --merge --auto`, and the `delete_branch_on_merge` check that tells the user
whether the remote branch survives the merge. All three sites are in one file, so a change to the
probe means editing it twice. `ceh-git-workflow:release` reaches the same behavior through the
`pull-request` procedure and carries no copy.

## Write-less-code ladder (skill + per-turn digest)

**Canonical:** `plugins/standalone/ceh-coding-conduct/skills/write-less-code/SKILL.md` — § Procedure + § When not to be lazy

| Copy                                                                         | Section                  | Diverges                                                                                |
| ---------------------------------------------------------------------------- | ------------------------ | --------------------------------------------------------------------------------------- |
| `plugins/standalone/ceh-coding-conduct/scripts/inject-less-code-reminder.sh` | `additionalContext` text | compact digest of the ladder and the never-simplify list, injected per turn by the hook |

**Shared:** the six-rung ladder (YAGNI → stdlib → native platform feature → already-installed
dependency → one line → minimum that works) and the never-simplify-away list (trust-boundary
validation, data-loss handling, security, accessibility, anything explicitly requested). The
retroactive ladder below re-frames the same six rungs, so a rung change propagates there too.

## Retroactive ladder + behavior preservation

**Canonical:** `plugins/standalone/ceh-coding-conduct/skills/shrink-diff/SKILL.md` — § The retroactive ladder + § Behavior preservation

| Copy                                                                  | Section                                            | Diverges                                                                                                                   |
| --------------------------------------------------------------------- | -------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------- |
| `plugins/standalone/ceh-coding-conduct/skills/refactor-repo/SKILL.md` | § The retroactive ladder + § Behavior preservation | the private-text bullet, which also covers a pull request; applied per approved cluster rather than to the branch seed set |

**Shared:** both blocks word for word — the six retroactive rungs, and the behavior-preservation
bullets (no behavior change in a refactor, tests before and after, mechanical transforms only
without coverage, pin behavior with `ceh-testing:verify-behavior-preserved`, `refactor:` commits).
The private-text bullet is registered under "Private workspace text".

## Explanation honesty rules

**Canonical:** `plugins/standalone/ceh-codebase-explanation/skills/explain-codebase/SKILL.md` — § Rules

| Copy                                                                                   | Section | Diverges                                                                                 |
| -------------------------------------------------------------------------------------- | ------- | ---------------------------------------------------------------------------------------- |
| `plugins/standalone/ceh-codebase-explanation/skills/explain-until-understood/SKILL.md` | § Rules | carries only the three rules that hold for a spoken explanation, not the file-bound ones |

**Shared:** three bullets word for word — "Evidence over inference", "Don't paste code" (with the
verbatim-literal exception), and "Describe what exists today".

## Bulk-read guard exemption list (`ALWAYS_ALLOW`)

**Canonical:** `plugins/standalone/ceh-every-session/scripts/bulk-read-guard.py` — `ALWAYS_ALLOW` tuple

| Copy                                                                   | Section              | Diverges |
| ---------------------------------------------------------------------- | -------------------- | -------- |
| `plugins/standalone/ceh-every-session/scripts/bulk-read-bash-guard.py` | `ALWAYS_ALLOW` tuple | none     |

**Shared:** the glob tuple, verbatim. The two guards cover the same files by two routes (`Read` and
`cat`/`head`), so a pattern in one and not the other denies a file on one route and allows it on
the other. Each hook is a standalone script with no shared module, so the list is duplicated.

## Hook kill switch (`CEH_DISABLED_HOOKS`)

**Canonical:** `plugins/standalone/ceh-git-workflow/scripts/branch-guard.py` — the `CEH_DISABLED_HOOKS` check at the top of `main()`

| Copy                                                                               | Section                | Diverges                                    |
| ---------------------------------------------------------------------------------- | ---------------------- | ------------------------------------------- |
| `plugins/standalone/ceh-every-session/scripts/bulk-read-guard.py`                  | top of `main()`        | `sys.exit(0)` instead of `return`           |
| `plugins/standalone/ceh-every-session/scripts/bulk-read-bash-guard.py`             | top of `main()`        | `sys.exit(0)` instead of `return`           |
| `plugins/standalone/ceh-every-session/scripts/usage-limit-watch.py`                | top of `main()`        | `sys.exit(0)` instead of `return`           |
| `plugins/standalone/ceh-every-session/scripts/ask-user-question-guard.py`          | top of `main()`        | `sys.exit(0)` instead of `return`           |
| `plugins/standalone/ceh-every-session/scripts/night-guard.py`                      | top of `main()`        | none                                        |
| `plugins/standalone/ceh-build-plan/scripts/build-record-guard.py`                  | top of `main()`        | none                                        |
| `plugins/standalone/ceh-git-workflow/scripts/sync-agents-workspace.py`             | top of `main()`        | none                                        |
| `plugins/standalone/ceh-testing/scripts/skill-started-guard.py`                    | top of `main()`        | none                                        |
| `plugins/standalone/ceh-git-workflow/scripts/skill-started-guard.py`               | top of `main()`        | none                                        |
| `plugins/standalone/ceh-session-orchestration/scripts/load-orchestrator.py`        | top of the module      | `sys.exit(0)` instead of `return`           |
| `plugins/standalone/ceh-session-orchestration/scripts/orchestrator-scope-guard.py` | top of `main()`        | also off when `load-orchestrator` is listed |
| `plugins/standalone/ceh-coding-conduct/scripts/load-contract.sh`                   | the `case` line on top | bash: `case` on `$(basename "$0" .sh)`      |
| `plugins/standalone/ceh-coding-conduct/scripts/inject-less-code-reminder.sh`       | the `case` line on top | bash: `case` on `$(basename "$0" .sh)`      |

**Shared:** `CEH_DISABLED_HOOKS` is a comma-separated list of hook script names without the
extension, spaces ignored, and a listed script exits 0 with no output before reading its input.
Every hook script carries the check, and `checks/hooks.py` in `tools/validate-plugins/` has a fixture proving it for each.

## Denial dampening (`denial_number`)

**Canonical:** `plugins/standalone/ceh-git-workflow/scripts/branch-guard.py` — `denial_number()` and its use in `main()`

| Copy                                                                   | Section                                | Diverges                                       |
| ---------------------------------------------------------------------- | -------------------------------------- | ---------------------------------------------- |
| `plugins/standalone/ceh-every-session/scripts/bulk-read-guard.py`      | `denial_number()`, its use in `main()` | the short line points at offset/limit reads    |
| `plugins/standalone/ceh-every-session/scripts/bulk-read-bash-guard.py` | `denial_number()`, its use in `main()` | the short line points at narrowing the command |

**Shared:** `denial_number()` verbatim (a per-hook, per-session counter file in the temp
directory), the full deny text for denials 1 to 3, then one line carrying "denial N this session",
and every deny, full or short, naming the setting that switches the guard off.

## Day-old temp file sweep

**Canonical:** `plugins/standalone/ceh-build-plan/scripts/artifact-render-hook.py` — the loop over `ceh-artifact-c*-*` in `claim()`

| Copy                                                                               | Section                                 | Diverges                                                  |
| ---------------------------------------------------------------------------------- | --------------------------------------- | --------------------------------------------------------- |
| `plugins/standalone/ceh-git-workflow/scripts/branch-guard.py`                      | `denial_number()`, and its copies above | sweeps `ceh-denials-*`                                    |
| `plugins/standalone/ceh-git-workflow/scripts/sync-agents-workspace.py`             | `warn_once()`                           | sweeps `ceh-checkpoint-warning-*`                         |
| `plugins/standalone/ceh-every-session/scripts/usage-limit-watch.py`                | `write_state()`                         | sweeps `ceh-usage-*`                                      |
| `plugins/standalone/ceh-session-orchestration/scripts/orchestrator-scope-guard.py` | the `UserPromptSubmit` reset            | sweeps `calls-*` and `denied-*`, never the `*.json` locks |

**Shared:** a hook that writes a file per session in the temp folder removes the files of that kind
untouched for a day, and ignores one it cannot remove. Each hook is a standalone script with no
shared module, so the loop is duplicated. `sweep_fixtures` in `checks/hooks.py` covers each kind.

## Bulk-reader answer format (answer / no_match / uncertain / coverage)

**Canonical:** `plugins/standalone/ceh-every-session/agents/bulk-reader.md` — § Output to parent session

| Copy                                                                       | Section                            | Diverges                                                                             |
| -------------------------------------------------------------------------- | ---------------------------------- | ------------------------------------------------------------------------------------ |
| `plugins/standalone/ceh-every-session/skills/delegate-bulk-reads/SKILL.md` | § Trust the anchors, not the prose | names the keys only and carries the caller-side verification rules, no example block |

**Shared:** one fenced `yaml` block: `answer` (every claim with its `anchor`), `no_match` (each
path with what was searched), `uncertain` (never left out, `[]` when clean), and `coverage` (lines
read per file, summed by the caller). Both also state that the paths sent must equal the paths of
the `answer` anchors plus the `no_match` paths, and `test_agent_returns.py` checks that wording.

## Blog voice (Voice block)

**Canonical:** `plugins/standalone/ceh-blog-and-seo/skills/draft-post/SKILL.md` — § Rules, Voice

| Copy                                                                 | Section        | Diverges                                                                         |
| -------------------------------------------------------------------- | -------------- | -------------------------------------------------------------------------------- |
| `plugins/standalone/ceh-blog-and-seo/skills/edit-post/SKILL.md`      | § Rules        | restated as diagnose-and-quiet rules: banned tells are flagged, never introduced |
| `plugins/standalone/ceh-blog-and-seo/skills/repurpose-post/SKILL.md` | § Rules, Voice | applied to channel formats; adds "never invent" and the plain-link ending        |

**Shared:** the personal-voice rule (first person, reflective, no influencer style), the banned-tells
list (punchy one-liner paragraphs, aphoristic closers, imperative lessons, "If you're building X"
prescriptions, bold pseudo-headers, tidy meta-takeaway sign-offs, CTA endings), the open-thread
ending, and "the target repo's `CLAUDE.md` blog voice overrides".

## Blog post-type structures

**Canonical:** `plugins/standalone/ceh-blog-and-seo/skills/draft-post/references/post-type-structures.md` — whole file

| Copy                                                                                      | Section    | Diverges |
| ----------------------------------------------------------------------------------------- | ---------- | -------- |
| `plugins/standalone/ceh-blog-and-seo/skills/edit-post/references/post-type-structures.md` | whole file | none     |

**Shared:** the six post-type outlines (Lessons Learned, How-To, Opinion / Take, Project / Launch,
Thought Leadership, Personal Story), each ending on **The Open Thread**. `draft-post` writes to one,
`edit-post` reorders to one.

## Blog location and draft destination ("Finding the blog", "Where it goes")

**Canonical:** `plugins/standalone/ceh-blog-and-seo/skills/draft-post/SKILL.md` — § Procedure, 1. Read the blog first ("Finding the blog") + § Output ("Where it goes")

| Copy                                                            | Section                                                                 | Diverges                                                                                                                                                                                                              |
| --------------------------------------------------------------- | ----------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `plugins/standalone/ceh-blog-and-seo/skills/edit-post/SKILL.md` | § Procedure, 3. Edit ("Series continuity") + § Output ("Where it goes") | looks for earlier posts in the draft's own directory first, and writes the revision back to a tracked file or the draft's YAML, or to an `-edited` file for an untracked or pasted draft; the diagnosis stays in chat |

**Shared:** the lookup order for the blog (a path or URL the user gave, then a posts directory in the
current repo: `content/`, `posts/`, `_posts/`, `src/content/`, `blog/`), and the destination rule:
inside a blog repo the post is a file matching the existing posts' filename pattern and front matter,
with the title and meta description in the front matter and no YAML beside it, and otherwise a file in
`.agents_workspace/product/blog/` named `<YYYY-MM-DD>-<slug>`, filling the skill's
`assets/blog-draft.template.yaml`, shown in chat too.

## Blog repurpose handoff line

**Canonical:** `plugins/standalone/ceh-blog-and-seo/skills/draft-post/SKILL.md` — § Hands off to

| Copy                                                            | Section        | Diverges |
| --------------------------------------------------------------- | -------------- | -------- |
| `plugins/standalone/ceh-blog-and-seo/skills/edit-post/SKILL.md` | § Hands off to | none     |

**Shared:** the single sentence pointing a satisfied user at `/ceh-blog-and-seo:repurpose-post` (Twitter/X
thread, LinkedIn post, TL;DR, newsletter blurb). Renaming the skill or adding a channel means
editing both.

## GEO writing rules

**Canonical:** `plugins/standalone/ceh-blog-and-seo/skills/make-page-crawlable/SKILL.md` — § Procedure, 5. Write the page text for citation

| Copy                                                                             | Section                             | Diverges                                                                 |
| -------------------------------------------------------------------------------- | ----------------------------------- | ------------------------------------------------------------------------ |
| `plugins/standalone/ceh-blog-and-seo/skills/write-project-listing-text/SKILL.md` | § Procedure, 5. Apply the GEO rules | adds "state scope facts explicitly"; drops the answer-first-section rule |

**Shared:** extractable standalone claims with numbers over adjectives, and question-shaped headings.

## Tell reads the product handoff files

**Canonical:** `plugins/standalone/ceh-blog-and-seo/skills/draft-post/SKILL.md` — § Procedure, 2. Read the material, "Product handoff files"

| Copy                                                                             | Section                                        | Diverges                                                                                       |
| -------------------------------------------------------------------------------- | ---------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| `plugins/standalone/ceh-blog-and-seo/skills/write-project-listing-text/SKILL.md` | § Procedure, 1. Read the product handoff files | a numbered step, not a paragraph; the go-to-market section chooses the surfaces, not the angle |

**Shared:** what Tell takes from `.agents_workspace/product/VISION.yaml` (what the product is and is not, and why),
`.agents_workspace/product/PRD.yaml` (who each feature is for, only `built` ones described as existing) and
`.agents_workspace/product/business/BUSINESS_PLAN.yaml` (user, problem, differentiator, where the audience is), that
`.agents_workspace/product/EVIDENCE.yaml` bounds every product claim to the claims of its newest run with nothing said about an
area that is not `passed`, the call to the script below with its exit codes, and the missing-file
fallback. The file names and statuses must match `ceh-testing:write-evidence-report` and
`docs/STRATEGY.md`.

## Tell handoff reader

**Canonical:** `plugins/standalone/ceh-blog-and-seo/skills/draft-post/scripts/read-handoff-files.py` — whole file

| Copy                                                                                                  | Section    | Diverges |
| ----------------------------------------------------------------------------------------------------- | ---------- | -------- |
| `plugins/standalone/ceh-blog-and-seo/skills/write-project-listing-text/scripts/read-handoff-files.py` | whole file | none     |

**Shared:** the script that checks the four product handoff files through the `artifact.py` beside
it and prints only the fields the entry above names. The field names are those of the four models,
so a renamed field changes here too.

## Python environment foundation (uv / ruff / mypy + style)

**Canonical:** `plugins/standalone/ceh-python-service/skills/configure-python-service-env/SKILL.md` — entire file

| Copy                                                                                 | Section     | Diverges                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| ------------------------------------------------------------------------------------ | ----------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `plugins/standalone/ceh-python-library/skills/configure-python-library-env/SKILL.md` | entire file | drops `fastapi`/`uvicorn[standard]`/`asyncpg` from the deps example and the uvicorn dev-server command; `dependencies = []`; `known-first-party` is the library; library docstring example; omits the service-only § Secrets management; drops the naming table, the three-group imports block, and the `time.sleep` rule; `dev` group without `pytest-asyncio`, `pytest-timeout` and `httpx`; adds a pointer to the `[build-system]` table in `publish-python-library` |

**Shared:** Python 3.12 + uv + `pyproject.toml`/`uv.lock` workflow, the uv command table, the ruff
(line-length 88, `select = [E,F,I,UP,N,B]`) + mypy (`strict = true`) + pytest
(`asyncio_mode = "auto"`) config, the coding-style rules (88 columns as the ruff default, type
hints, `Any` only with a comment), and the "ruff only, every `# type: ignore` gets a comment"
linting rules. The § Pre-commit hooks block has its own entry below.

## Python testing foundation (pytest core)

**Canonical:** `plugins/standalone/ceh-python-service/skills/write-pytest-service-tests/SKILL.md` — entire file

| Copy                                                                               | Section     | Diverges                                                                                                                                                                                                         |
| ---------------------------------------------------------------------------------- | ----------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `plugins/standalone/ceh-python-library/skills/write-pytest-library-tests/SKILL.md` | entire file | replaces the real-database integration tier and the system tier with an `api/` tier that imports the package as a consumer; no DB or HTTP; coverage rows named `Library package` and `Public API and core logic` |

**Shared:** pytest + pytest-asyncio (`asyncio_mode = "auto"`), `tests/unit/` structure,
test files that mirror source files, `test_<what>_<expected_behavior>` function naming, `pytest-cov`
for coverage, the one-behavior-per-test rule, the mocking rules (mock external boundaries,
`unittest.mock` or `pytest-mock`), and the Coverage floor block — the two-sentence floor-not-goal intro and two rows at 80% and 95%. The service copy names them
`Python application package` and `Core business logic / domain services`.
The service copy adds the `--cov=app` command, the library copy `--cov=your_library`, both with
`--cov-branch` and the sentence that says why. Both say to mock every external dependency in a unit
test. The service copy says it as a mocking rule too, because `pytest-unit-tester` relies on it.

## What waits for a request (proof by default)

**Canonical:** `plugins/standalone/ceh-testing/skills/test-a-bug-fix/SKILL.md` — § What waits for a request

| Copy                                                                       | Section                    | Diverges                                                                                                                                                          |
| -------------------------------------------------------------------------- | -------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `plugins/standalone/ceh-testing/skills/verify-behavior-preserved/SKILL.md` | § What waits for a request | proves the refactor; lists the region coverage check, the separate commit of the pins, and the differential run; adds coverage beyond the region to the slow list |
| `plugins/standalone/ceh-testing/skills/close-test-risk-gaps/SKILL.md`      | § What waits for a request | proof is per class that fires; adds a benchmark harness run and a migration against a production-sized copy to the slow list                                      |
| `plugins/standalone/ceh-testing/skills/review-test-suite/SKILL.md`         | § What waits for a request | judges existing tests rather than proving a change: checks 1 and 2 run unasked, checks 3 to 6 are the slow list                                                   |
| `plugins/standalone/ceh-testing/skills/write-test-first/SKILL.md`          | § What waits for a request | applies on every task that adds behavior, not only when asked                                                                                                     |

**Shared:** the rule, stated in prose with no reference to `ceh-coding-conduct:agent-coding-contract`
so `ceh-testing` keeps no dependency, and matching `docs/VISION.md` principle 3: writing and running
the tests that prove the change is part of the task and happens unasked; only a slow or paid run (the
full suite, coverage, mutation testing, repeated passes over the whole suite) waits for a request;
when one would help and was not requested, name the command and what it would reveal, and state what
stays unverified. The contract's Validation policy states the same split. The three stack testing
skills state it in the last step of their Procedure, word for word the same, and
`pytest-unit-tester`, `pytest-integration-tester` and `vitest-unit-tester` in their run step.

## Choosing what to test (hand-off to design-test-cases)

**Canonical:** `plugins/standalone/ceh-python-service/skills/write-pytest-service-tests/SKILL.md` — § Hands off to

| Copy                                                                                | Section        | Diverges |
| ----------------------------------------------------------------------------------- | -------------- | -------- |
| `plugins/standalone/ceh-python-library/skills/write-pytest-library-tests/SKILL.md`  | § Hands off to | none     |
| `plugins/standalone/ceh-web-frontend/skills/write-vitest-playwright-tests/SKILL.md` | § Hands off to | none     |

**Shared:** the section word for word — the tooling-versus-inputs boundary, the
`Invoke the Skill tool with skill="ceh-testing:design-test-cases"` call, and the list of what it
supplies. The call is why all three stack plugins declare `ceh-testing` as a dependency.

## asyncpg connection pool and transaction code

**Canonical:** `plugins/standalone/ceh-python-service/skills/write-postgresql-code/SKILL.md` — § Atomic transactions + § Connection pool

| Copy                                                                            | Section                             | Diverges                                              |
| ------------------------------------------------------------------------------- | ----------------------------------- | ----------------------------------------------------- |
| `plugins/standalone/ceh-python-service/skills/write-fastapi-endpoints/SKILL.md` | § Lifespan for startup and shutdown | the same `create_pool(...)` call, no transaction code |

**Shared:** `asyncpg.create_pool(min_size=5, max_size=20, command_timeout=30)` and the pool-in-lifespan
rule.

## Frontend API client and ApiRequestError

**Canonical:** `plugins/standalone/ceh-web-frontend/skills/write-sveltekit-code/SKILL.md` — § Centralized API client + § Error handling

| Copy                                                                        | Section                                     | Diverges                                                                                                                                                                                                                                         |
| --------------------------------------------------------------------------- | ------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `plugins/standalone/ceh-web-frontend/skills/write-react-vite-code/SKILL.md` | § Centralized API client + § Error handling | env access is `import.meta.env.VITE_API_BASE_URL` instead of `PUBLIC_API_BASE_URL` from `$env/static/public`; "components and hooks" instead of "components and shared-state modules"; no Svelte component pattern; adds the error-boundary rule |

**Shared:** the `src/lib/api/client.ts` rule (all `fetch` calls go through it), the `apiClient`
method shape (`response.ok` check, then `throw new ApiRequestError(response.status, err.error)`), the
`ApiRequestError` class, the three error rules: never expose internal codes or stack traces, map
`error.code` to friendly messages in one central map, and always surface the `correlation_id`, and
the three client traps under the client code: `credentials: "include"` for cross-origin cookie
auth, one shared in-flight token refresh, and `fetch` with a `ReadableStream` reader instead of
`EventSource` for a POST or authenticated stream.

## Layer boundaries (route → service → db)

**Canonical:** `plugins/standalone/ceh-python-service/skills/write-fastapi-endpoints/SKILL.md` — § Layer boundaries

| Copy                                   | Section | Diverges |
| -------------------------------------- | ------- | -------- |
| none yet in this repo — see note below |         |          |

**Shared:** route handlers contain no business logic (they call services), services contain no SQL
(they call the db layer), the db layer contains no business logic, and each aggregate has one
mutation path. In agent-skills `ceh-scaffolding:scaffold-python-service` restates the rules next to
the initial backend directory tree. Add it here as a copy if `ceh-scaffolding` is ever migrated.

## Build plan format

**Canonical:** whole files, `plugins/standalone/ceh-build-plan/skills/write-build-plan/references/plan-schema.md`, `plugins/standalone/ceh-build-plan/skills/write-build-plan/references/plan-model.py`, `plugins/standalone/ceh-build-plan/skills/write-build-plan/assets/plan.template.yaml`, `plugins/standalone/ceh-build-plan/skills/write-build-plan/scripts/artifact.py`, `plugins/standalone/ceh-build-plan/scripts/artifact-render-hook.py`, `plugins/standalone/ceh-build-plan/scripts/generated-md-guard.py`

| Copy                                                                                                                              | Section                                                     | Diverges                                                                         |
| --------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------- | -------------------------------------------------------------------------------- |
| `plugins/standalone/ceh-build-plan/skills/review-build-plan/references/plan-schema.md`                                            | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-build-plan/skills/review-build-plan/references/plan-model.py`                                             | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-build-plan/skills/review-build-plan/scripts/artifact.py`                                                  | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-build-plan/skills/implement-from-plan/references/plan-schema.md`                                          | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-build-plan/skills/implement-from-plan/references/plan-model.py`                                           | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-build-plan/skills/implement-from-plan/scripts/artifact.py`                                                | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-check-build-against-plan/skills/check-build-against-plan/references/plan-schema.md`                       | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-check-build-against-plan/skills/check-build-against-plan/references/plan-model.py`                        | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-check-build-against-plan/skills/check-build-against-plan/scripts/artifact.py`                             | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-build-plan/scripts/artifact.py`                                                                           | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-build-plan/skills/write-technical-design/references/plan-schema.md`                                       | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-build-plan/skills/write-technical-design/references/plan-model.py`                                        | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-product-direction/skills/find-product-market-fit/references/plan-schema.md`                               | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-product-direction/skills/find-product-market-fit/references/plan-model.py`                                | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-product-direction/skills/write-product-requirements/references/plan-schema.md`                            | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-product-direction/skills/write-product-requirements/references/plan-model.py`                             | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-product-direction/skills/write-vision-and-strategy/references/plan-schema.md`                             | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-product-direction/skills/write-vision-and-strategy/references/plan-model.py`                              | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-testing/skills/write-evidence-report/references/plan-schema.md`                                           | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-testing/skills/write-evidence-report/references/plan-model.py`                                            | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-build-plan/scripts/artifact.py`                                                                           | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-build-plan/scripts/artifact-render-hook.py`                                                               | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-build-plan/scripts/generated-md-guard.py`                                                                 | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-check-build-against-plan/scripts/artifact.py`                                                             | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-check-build-against-plan/scripts/artifact-render-hook.py`                                                 | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-check-build-against-plan/scripts/generated-md-guard.py`                                                   | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-testing/skills/write-evidence-report/scripts/artifact.py`                                                 | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-testing/skills/explore-app-for-bugs/scripts/artifact.py`                                                  | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-testing/skills/measure-performance/scripts/artifact.py`                                                   | whole file                                                  | none                                                                             |
| `.claude/skills/find-unstructured-outputs/scripts/artifact.py`                                                                    | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-security-audit/skills/audit-codebase-security/scripts/artifact.py`                                        | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-security-audit/scripts/artifact.py`                                                                       | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-security-audit/scripts/artifact-render-hook.py`                                                           | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-security-audit/scripts/generated-md-guard.py`                                                             | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-coding-conduct/skills/find-root-cause/scripts/artifact.py`                                                | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-testing/skills/test-a-bug-fix/scripts/artifact.py`                                                        | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-coding-conduct/scripts/artifact.py`                                                                       | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-coding-conduct/scripts/artifact-render-hook.py`                                                           | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-coding-conduct/scripts/generated-md-guard.py`                                                             | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-every-session/skills/hand-off-session/scripts/artifact.py`                                                | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-every-session/scripts/artifact.py`                                                                        | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-every-session/scripts/artifact-render-hook.py`                                                            | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-every-session/scripts/generated-md-guard.py`                                                              | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-competitor-analysis/skills/analyze-competitor/scripts/artifact.py`                                        | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-competitor-analysis/skills/compare-competitors/scripts/artifact.py`                                       | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-competitor-analysis/scripts/artifact.py`                                                                  | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-competitor-analysis/scripts/artifact-render-hook.py`                                                      | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-competitor-analysis/scripts/generated-md-guard.py`                                                        | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-usability/skills/simulate-newcomer-first-run/scripts/artifact.py`                                         | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-usability/skills/review-interface/scripts/artifact.py`                                                    | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-usability/skills/review-error-messages/scripts/artifact.py`                                               | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-usability/scripts/artifact.py`                                                                            | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-usability/scripts/artifact-render-hook.py`                                                                | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-usability/scripts/generated-md-guard.py`                                                                  | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-testing/scripts/artifact.py`                                                                              | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-testing/scripts/artifact-render-hook.py`                                                                  | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-testing/scripts/generated-md-guard.py`                                                                    | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-codebase-explanation/skills/document-architecture/scripts/artifact.py`                                    | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-codebase-explanation/skills/maintain-glossary/scripts/artifact.py`                                        | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-codebase-explanation/scripts/artifact.py`                                                                 | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-codebase-explanation/scripts/artifact-render-hook.py`                                                     | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-codebase-explanation/scripts/generated-md-guard.py`                                                       | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-product-direction/skills/write-vision-and-strategy/scripts/artifact.py`                                   | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-product-direction/skills/write-product-requirements/scripts/artifact.py`                                  | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-product-direction/skills/write-functional-architecture/scripts/artifact.py`                               | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-build-plan/skills/write-technical-design/scripts/artifact.py`                                             | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-product-direction/scripts/artifact.py`                                                                    | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-product-direction/scripts/artifact-render-hook.py`                                                        | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-product-direction/scripts/generated-md-guard.py`                                                          | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-product-direction/skills/develop-business-plan/scripts/artifact.py`                                       | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-product-direction/skills/find-product-market-fit/scripts/artifact.py`                                     | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-product-direction/skills/plan-go-to-market/scripts/artifact.py`                                           | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-product-direction/skills/review-business-plan/scripts/artifact.py`                                        | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-product-direction/skills/run-premortem/scripts/artifact.py`                                               | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-product-direction/skills/set-operating-plan/scripts/artifact.py`                                          | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-product-direction/skills/sharpen-strategy/scripts/artifact.py`                                            | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-product-direction/skills/stress-test-unit-economics/scripts/artifact.py`                                  | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-product-direction/skills/write-investor-materials/scripts/artifact.py`                                    | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-product-direction/scripts/artifact.py`                                                                    | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-product-direction/scripts/artifact-render-hook.py`                                                        | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-product-direction/scripts/generated-md-guard.py`                                                          | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-every-session/skills/whats-next/references/plan-schema.md`                                                | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-every-session/skills/whats-next/references/plan-model.py`                                                 | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-every-session/skills/record-project-decisions/references/plan-schema.md`                                  | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-every-session/skills/record-project-decisions/references/plan-model.py`                                   | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-every-session/skills/whats-next/scripts/artifact.py`                                                      | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-every-session/skills/record-project-decisions/scripts/artifact.py`                                        | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-every-session/skills/prevent-repeat-mistake/scripts/artifact.py`                                          | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-blog-and-seo/skills/draft-post/scripts/artifact.py`                                                       | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-blog-and-seo/skills/edit-post/scripts/artifact.py`                                                        | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-blog-and-seo/scripts/artifact.py`                                                                         | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-blog-and-seo/scripts/artifact-render-hook.py`                                                             | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-blog-and-seo/scripts/generated-md-guard.py`                                                               | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-blog-and-seo/skills/write-project-listing-text/scripts/artifact.py`                                       | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-documentation/skills/write-concept-docs/scripts/artifact.py`                                              | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-python-service/skills/write-fastapi-endpoints/scripts/artifact.py`                                        | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-coding-conduct/skills/refactor-repo/scripts/artifact.py`                                                  | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-testing/skills/review-test-suite/scripts/artifact.py`                                                     | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-every-session/skills/stress-test-plan/scripts/artifact.py`                                                | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-every-session/skills/review-anything/scripts/artifact.py`                                                 | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-every-session/skills/audit-anything/scripts/artifact.py`                                                  | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-codebase-explanation/skills/explain-until-understood/scripts/artifact.py`                                 | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-blog-and-seo/skills/repurpose-post/scripts/artifact.py`                                                   | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-git-workflow/skills/write-code-review/scripts/artifact.py`                                                | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-git-workflow/skills/write-period-retro/scripts/artifact.py`                                               | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-git-workflow/scripts/artifact.py`                                                                         | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-git-workflow/scripts/artifact-render-hook.py`                                                             | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-git-workflow/scripts/generated-md-guard.py`                                                               | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-session-learning/skills/diagnose-session/scripts/artifact.py`                                             | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-session-learning/scripts/artifact.py`                                                                     | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-session-learning/scripts/artifact-render-hook.py`                                                         | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-session-learning/scripts/generated-md-guard.py`                                                           | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-session-orchestration/skills/orchestrate-worker-sessions/scripts/artifact.py`                             | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-session-orchestration/scripts/artifact.py`                                                                | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-session-orchestration/scripts/artifact-render-hook.py`                                                    | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-session-orchestration/scripts/generated-md-guard.py`                                                      | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-product-direction/skills/check-lifecycle/references/plan-schema.md`                                       | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-product-direction/skills/check-lifecycle/references/plan-model.py`                                        | whole file                                                  | none                                                                             |
| `plugins/standalone/ceh-product-direction/skills/check-lifecycle/scripts/artifact.py`                                             | whole file                                                  | none                                                                             |
| `ceh-build-plan:review-build-plan`, `ceh-build-plan:implement-from-plan`, `ceh-check-build-against-plan:check-build-against-plan` | the "A `plan/v2` plan is checked first" paragraph in step 1 | `implement-from-plan` adds where a Status note and a Record entry go in the YAML |

**Shared:** the whole plan format, byte for byte: the `.agents_workspace/product/plan/<YYYYMMDD-HHMMSS>-<slug>.yaml` location and the slug lookup, the
frontmatter and its four statuses, the Goal, Scope, Design, Phases, and Open sections, the phase
rules (a runnable Check, `todo` / `unplanned` / `done` with evidence), and the rules for changing
a plan, and the keys and rules of the `plan/v2` YAML. Every skill
that reads a plan carries the schema, the model and `scripts/artifact.py` in its own folder, so the
skill folder works on its own. Only `write-build-plan` starts a plan, so only it carries `plan.template.yaml`. Each plugin also keeps `scripts/artifact.py` and the two artifact
hooks at its root, for its hooks. `validate.py` fails when a copy differs (the `copies` check). The
read-time check paragraph is kept in step by hand, and so are the sentences in step 1 of the same
three skills that find a plan with `artifact.py list`, where only the statuses differ.
`ceh-product-direction`'s `find-product-market-fit`, `write-product-requirements` and
`write-vision-and-strategy`, and `ceh-build-plan:write-technical-design`, only read plans. They
leave out a plan whose check fails and name it, where the skills that act on one plan stop.
`ceh-product-direction:check-lifecycle` only reads plans too, and reports each error. It carries the
schema and model of every format it checks, each registered in that format's entry.

## Architecture template and schema

**Canonical:** whole files, `plugins/standalone/ceh-codebase-explanation/skills/document-architecture/references/architecture-schema.md`, `plugins/standalone/ceh-codebase-explanation/skills/document-architecture/references/architecture-model.py`, `plugins/standalone/ceh-codebase-explanation/skills/document-architecture/assets/architecture.template.yaml`

| Copy                                                                                                          | Section    | Diverges |
| ------------------------------------------------------------------------------------------------------------- | ---------- | -------- |
| `plugins/standalone/ceh-build-plan/skills/implement-from-plan/references/architecture-schema.md`              | whole file | none     |
| `plugins/standalone/ceh-build-plan/skills/implement-from-plan/references/architecture-model.py`               | whole file | none     |
| `plugins/standalone/ceh-build-plan/skills/implement-from-plan/assets/architecture.template.yaml`              | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/find-product-market-fit/references/architecture-schema.md`   | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/find-product-market-fit/references/architecture-model.py`    | whole file | none     |
| `plugins/standalone/ceh-every-session/skills/record-project-decisions/references/architecture-schema.md`      | whole file | none     |
| `plugins/standalone/ceh-every-session/skills/record-project-decisions/references/architecture-model.py`       | whole file | none     |
| `plugins/standalone/ceh-documentation/skills/write-concept-docs/references/architecture-schema.md`            | whole file | none     |
| `plugins/standalone/ceh-documentation/skills/write-concept-docs/references/architecture-model.py`             | whole file | none     |
| `plugins/standalone/ceh-python-service/skills/write-fastapi-endpoints/references/architecture-schema.md`      | whole file | none     |
| `plugins/standalone/ceh-python-service/skills/write-fastapi-endpoints/references/architecture-model.py`       | whole file | none     |
| `plugins/standalone/ceh-python-service/skills/write-fastapi-endpoints/assets/architecture.template.yaml`      | whole file | none     |
| `plugins/standalone/ceh-build-plan/skills/write-technical-design/references/architecture-schema.md`           | whole file | none     |
| `plugins/standalone/ceh-build-plan/skills/write-technical-design/references/architecture-model.py`            | whole file | none     |
| `plugins/standalone/ceh-build-plan/skills/write-technical-design/assets/architecture.template.yaml`           | whole file | none     |
| `plugins/standalone/ceh-build-plan/skills/write-build-plan/references/architecture-schema.md`                 | whole file | none     |
| `plugins/standalone/ceh-build-plan/skills/write-build-plan/references/architecture-model.py`                  | whole file | none     |
| `plugins/standalone/ceh-build-plan/skills/review-build-plan/references/architecture-schema.md`                | whole file | none     |
| `plugins/standalone/ceh-build-plan/skills/review-build-plan/references/architecture-model.py`                 | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/write-vision-and-strategy/references/architecture-schema.md` | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/write-vision-and-strategy/references/architecture-model.py`  | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/check-lifecycle/references/architecture-schema.md`           | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/check-lifecycle/references/architecture-model.py`            | whole file | none     |

**Shared:** the `.agents_workspace/product/ARCHITECTURE.yaml` location and layout: its `schema:` line, the Overview, the diagram
sections, the Technical Design section, and the Key Decisions entry shape. `document-architecture`
owns the file, `write-technical-design` writes the Technical Design section and the `planned`
diagrams settled before the build, and `implement-from-plan` appends Key Decisions entries to it,
edits a Technical Design entry the build changed, and removes a diagram's `planned` mark once
the code matches it, so each plugin carries a copy to work installed alone.
`write-build-plan` only reads the file, so a plan follows its decisions, and carries a copy to
check it first. `find-product-market-fit` only reads the file, and carries a copy to check
`ARCHITECTURE.yaml` before its intake reads it. `review-build-plan` and
`write-vision-and-strategy` do the same before they read it. `check-lifecycle` only checks it.
`validate.py` fails when a copy differs from the canonical file.

## Evidence format

**Canonical:** whole files, `plugins/standalone/ceh-testing/skills/write-evidence-report/references/evidence-schema.md`, `plugins/standalone/ceh-testing/skills/write-evidence-report/references/evidence-model.py`

| Copy                                                                                                       | Section    | Diverges |
| ---------------------------------------------------------------------------------------------------------- | ---------- | -------- |
| `plugins/standalone/ceh-blog-and-seo/skills/draft-post/references/evidence-schema.md`                      | whole file | none     |
| `plugins/standalone/ceh-blog-and-seo/skills/draft-post/references/evidence-model.py`                       | whole file | none     |
| `plugins/standalone/ceh-blog-and-seo/skills/write-project-listing-text/references/evidence-schema.md`      | whole file | none     |
| `plugins/standalone/ceh-blog-and-seo/skills/write-project-listing-text/references/evidence-model.py`       | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/write-product-requirements/references/evidence-schema.md` | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/write-product-requirements/references/evidence-model.py`  | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/write-vision-and-strategy/references/evidence-schema.md`  | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/write-vision-and-strategy/references/evidence-model.py`   | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/find-product-market-fit/references/evidence-schema.md`    | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/find-product-market-fit/references/evidence-model.py`     | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/check-lifecycle/references/evidence-schema.md`            | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/check-lifecycle/references/evidence-model.py`             | whole file | none     |

**Shared:** the `evidence/v2` format. `write-evidence-report` owns
`.agents_workspace/product/EVIDENCE.yaml`, and `draft-post` and `write-project-listing-text` read its newest run's
claims and area statuses. `write-product-requirements`, `write-vision-and-strategy` and
`find-product-market-fit` read its newest run for the next version, and `check-lifecycle` its newest
run's area statuses. Each carries a copy to check the file before reading it.
`validate.py` fails when a copy differs from the canonical file.

## QA report format

**Canonical:** whole files, `plugins/standalone/ceh-testing/skills/explore-app-for-bugs/references/qa-report-schema.md`, `plugins/standalone/ceh-testing/skills/explore-app-for-bugs/references/qa-report-model.py`

| Copy                                                                                         | Section    | Diverges |
| -------------------------------------------------------------------------------------------- | ---------- | -------- |
| `plugins/standalone/ceh-testing/skills/write-evidence-report/references/qa-report-schema.md` | whole file | none     |
| `plugins/standalone/ceh-testing/skills/write-evidence-report/references/qa-report-model.py`  | whole file | none     |

**Shared:** the `qa-report/v2` format. `explore-app-for-bugs` writes
`QA_REPORT.yaml`, and `write-evidence-report` reads its `commit` and `bugs` by key, so it carries a
copy to check the file first. `validate.py` fails when a copy differs from the canonical file.

## Test review format

**Canonical:** whole files, `plugins/standalone/ceh-testing/skills/review-test-suite/references/test-review-schema.md`, `plugins/standalone/ceh-testing/skills/review-test-suite/references/test-review-model.py`

| Copy                                                                                           | Section    | Diverges |
| ---------------------------------------------------------------------------------------------- | ---------- | -------- |
| `plugins/standalone/ceh-testing/skills/write-evidence-report/references/test-review-schema.md` | whole file | none     |
| `plugins/standalone/ceh-testing/skills/write-evidence-report/references/test-review-model.py`  | whole file | none     |

**Shared:** the `test-review/v2` format. `review-test-suite` keeps one YAML per suite, and
`write-evidence-report` reads its `rounds` and `findings` by key, so it carries a copy to check the
file first. `validate.py` fails when a copy differs from the canonical file.

## Performance report format

**Canonical:** whole files, `plugins/standalone/ceh-testing/skills/measure-performance/references/perf-report-schema.md`, `plugins/standalone/ceh-testing/skills/measure-performance/references/perf-report-model.py`

| Copy                                                                                           | Section    | Diverges |
| ---------------------------------------------------------------------------------------------- | ---------- | -------- |
| `plugins/standalone/ceh-testing/skills/write-evidence-report/references/perf-report-schema.md` | whole file | none     |
| `plugins/standalone/ceh-testing/skills/write-evidence-report/references/perf-report-model.py`  | whole file | none     |

**Shared:** the `perf-report/v2` format. `measure-performance` keeps
`<metric>.yaml`, and `write-evidence-report` reads its `commit` and `attempts` by key, so it
carries a copy to check the file first. `validate.py` fails when a copy differs from the canonical
file.

## Security audit format

**Canonical:** whole files, `plugins/standalone/ceh-security-audit/skills/audit-codebase-security/references/security-audit-schema.md`, `plugins/standalone/ceh-security-audit/skills/audit-codebase-security/references/security-audit-model.py`

| Copy                                                                                              | Section    | Diverges |
| ------------------------------------------------------------------------------------------------- | ---------- | -------- |
| `plugins/standalone/ceh-testing/skills/write-evidence-report/references/security-audit-schema.md` | whole file | none     |
| `plugins/standalone/ceh-testing/skills/write-evidence-report/references/security-audit-model.py`  | whole file | none     |

**Shared:** the `security-audit/v2` format. `audit-codebase-security` writes
`<YYYYMMDD-HHMMSS>-<session-id>-security-audit.yaml`, and `write-evidence-report` reads its `commit` and `findings` by key,
so it carries a copy to check the file first, and `ceh-testing`'s hook checks the file too. With
both plugins installed an error is reported twice, from the same model. `validate.py` fails when a
copy differs from the canonical file.

## Usability review formats

**Canonical:** whole files, `plugins/standalone/ceh-usability/skills/simulate-newcomer-first-run/references/first-run-review-schema.md`, `plugins/standalone/ceh-usability/skills/simulate-newcomer-first-run/references/first-run-review-model.py`, `plugins/standalone/ceh-usability/skills/review-interface/references/interface-review-schema.md`, `plugins/standalone/ceh-usability/skills/review-interface/references/interface-review-model.py`, `plugins/standalone/ceh-usability/skills/review-error-messages/references/error-messages-review-schema.md`, `plugins/standalone/ceh-usability/skills/review-error-messages/references/error-messages-review-model.py`

| Copy                                                                                                     | Section    | Diverges |
| -------------------------------------------------------------------------------------------------------- | ---------- | -------- |
| `plugins/standalone/ceh-testing/skills/write-evidence-report/references/first-run-review-schema.md`      | whole file | none     |
| `plugins/standalone/ceh-testing/skills/write-evidence-report/references/first-run-review-model.py`       | whole file | none     |
| `plugins/standalone/ceh-testing/skills/write-evidence-report/references/interface-review-schema.md`      | whole file | none     |
| `plugins/standalone/ceh-testing/skills/write-evidence-report/references/interface-review-model.py`       | whole file | none     |
| `plugins/standalone/ceh-testing/skills/write-evidence-report/references/error-messages-review-schema.md` | whole file | none     |
| `plugins/standalone/ceh-testing/skills/write-evidence-report/references/error-messages-review-model.py`  | whole file | none     |

**Shared:** the `first-run-review/v1`, `interface-review/v1` and `error-messages-review/v1` formats.
Each review skill writes its own report with a required `commit`, `verdict`
and `rounds`, and `write-evidence-report` reads their `commit`, `verdict`, `findings`, `gate` and
`rows` by key, so it carries a copy of each to check the file first, and `ceh-testing`'s hook
checks the files too. The first-run and interface reviews share a finding, gate and round shape,
written into each model rather than shared, so each model file stands alone. `validate.py` fails
when a copy differs from the canonical file.

## Vision and strategy format

**Canonical:** whole files, `plugins/standalone/ceh-product-direction/skills/write-vision-and-strategy/references/vision-schema.md`, `plugins/standalone/ceh-product-direction/skills/write-vision-and-strategy/references/vision-model.py`, `plugins/standalone/ceh-product-direction/skills/write-vision-and-strategy/references/strategy-schema.md`, `plugins/standalone/ceh-product-direction/skills/write-vision-and-strategy/references/strategy-model.py`

| Copy                                                                                                       | Section    | Diverges |
| ---------------------------------------------------------------------------------------------------------- | ---------- | -------- |
| `plugins/standalone/ceh-product-direction/skills/write-product-requirements/references/vision-schema.md`   | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/write-product-requirements/references/vision-model.py`    | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/write-product-requirements/references/strategy-schema.md` | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/write-product-requirements/references/strategy-model.py`  | whole file | none     |
| `plugins/standalone/ceh-build-plan/skills/write-build-plan/references/vision-schema.md`                    | whole file | none     |
| `plugins/standalone/ceh-build-plan/skills/write-build-plan/references/vision-model.py`                     | whole file | none     |
| `plugins/standalone/ceh-build-plan/skills/write-build-plan/references/strategy-schema.md`                  | whole file | none     |
| `plugins/standalone/ceh-build-plan/skills/write-build-plan/references/strategy-model.py`                   | whole file | none     |
| `plugins/standalone/ceh-build-plan/skills/review-build-plan/references/vision-schema.md`                   | whole file | none     |
| `plugins/standalone/ceh-build-plan/skills/review-build-plan/references/vision-model.py`                    | whole file | none     |
| `plugins/standalone/ceh-build-plan/skills/review-build-plan/references/strategy-schema.md`                 | whole file | none     |
| `plugins/standalone/ceh-build-plan/skills/review-build-plan/references/strategy-model.py`                  | whole file | none     |
| `plugins/standalone/ceh-build-plan/skills/write-technical-design/references/vision-schema.md`              | whole file | none     |
| `plugins/standalone/ceh-build-plan/skills/write-technical-design/references/vision-model.py`               | whole file | none     |
| `plugins/standalone/ceh-build-plan/skills/write-technical-design/references/strategy-schema.md`            | whole file | none     |
| `plugins/standalone/ceh-build-plan/skills/write-technical-design/references/strategy-model.py`             | whole file | none     |
| `plugins/standalone/ceh-blog-and-seo/skills/draft-post/references/vision-schema.md`                        | whole file | none     |
| `plugins/standalone/ceh-blog-and-seo/skills/draft-post/references/vision-model.py`                         | whole file | none     |
| `plugins/standalone/ceh-blog-and-seo/skills/write-project-listing-text/references/vision-schema.md`        | whole file | none     |
| `plugins/standalone/ceh-blog-and-seo/skills/write-project-listing-text/references/vision-model.py`         | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/check-lifecycle/references/vision-schema.md`              | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/check-lifecycle/references/vision-model.py`               | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/check-lifecycle/references/strategy-schema.md`            | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/check-lifecycle/references/strategy-model.py`             | whole file | none     |

**Shared:** the `vision/v2` and `strategy/v2` formats.
`write-vision-and-strategy` owns both files, and `write-product-requirements`, `write-build-plan`,
`review-build-plan` and `write-technical-design` read them, so each carries a copy to check `VISION.yaml` and `STRATEGY.yaml` before reading them.
`draft-post` and `write-project-listing-text` read only `VISION.yaml`, so they carry only its two files.
`check-lifecycle` only checks both files.
`validate.py` fails when a copy differs from the canonical file.

## PRD format

**Canonical:** whole files, `plugins/standalone/ceh-product-direction/skills/write-product-requirements/references/prd-schema.md`, `plugins/standalone/ceh-product-direction/skills/write-product-requirements/references/prd-model.py`

| Copy                                                                                                     | Section    | Diverges |
| -------------------------------------------------------------------------------------------------------- | ---------- | -------- |
| `plugins/standalone/ceh-build-plan/skills/write-build-plan/references/prd-schema.md`                     | whole file | none     |
| `plugins/standalone/ceh-build-plan/skills/write-build-plan/references/prd-model.py`                      | whole file | none     |
| `plugins/standalone/ceh-build-plan/skills/implement-from-plan/references/prd-schema.md`                  | whole file | none     |
| `plugins/standalone/ceh-build-plan/skills/implement-from-plan/references/prd-model.py`                   | whole file | none     |
| `plugins/standalone/ceh-every-session/skills/whats-next/references/prd-schema.md`                        | whole file | none     |
| `plugins/standalone/ceh-every-session/skills/whats-next/references/prd-model.py`                         | whole file | none     |
| `plugins/standalone/ceh-build-plan/skills/write-technical-design/references/prd-schema.md`               | whole file | none     |
| `plugins/standalone/ceh-build-plan/skills/write-technical-design/references/prd-model.py`                | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/write-functional-architecture/references/prd-schema.md` | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/write-functional-architecture/references/prd-model.py`  | whole file | none     |
| `plugins/standalone/ceh-blog-and-seo/skills/draft-post/references/prd-schema.md`                         | whole file | none     |
| `plugins/standalone/ceh-blog-and-seo/skills/draft-post/references/prd-model.py`                          | whole file | none     |
| `plugins/standalone/ceh-blog-and-seo/skills/write-project-listing-text/references/prd-schema.md`         | whole file | none     |
| `plugins/standalone/ceh-blog-and-seo/skills/write-project-listing-text/references/prd-model.py`          | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/check-lifecycle/references/prd-schema.md`               | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/check-lifecycle/references/prd-model.py`                | whole file | none     |

**Shared:** the `prd/v2` format. `write-product-requirements` owns the file.
`write-build-plan` reads the feature it plans and links the plan back, and `implement-from-plan`
sets a feature `built`, so each carries a copy to check `PRD.yaml` before reading it and to render
it after its edit. `whats-next` only reads it, to name the next feature to plan, and
`write-technical-design` only reads it, for the features the design must serve. `draft-post` and
`write-project-listing-text` only read it, for who each feature is for and which are built, and
`check-lifecycle` compares its features with their plans and the functional architecture. Each
carries a copy to check it first. `validate.py` fails when a copy differs from the canonical file.

## Functional architecture format

**Canonical:** whole files, `plugins/standalone/ceh-product-direction/skills/write-functional-architecture/references/functional-architecture-schema.md`, `plugins/standalone/ceh-product-direction/skills/write-functional-architecture/references/functional-architecture-model.py`

| Copy                                                                                                           | Section    | Diverges |
| -------------------------------------------------------------------------------------------------------------- | ---------- | -------- |
| `plugins/standalone/ceh-build-plan/skills/write-build-plan/references/functional-architecture-schema.md`       | whole file | none     |
| `plugins/standalone/ceh-build-plan/skills/write-build-plan/references/functional-architecture-model.py`        | whole file | none     |
| `plugins/standalone/ceh-build-plan/skills/write-technical-design/references/functional-architecture-schema.md` | whole file | none     |
| `plugins/standalone/ceh-build-plan/skills/write-technical-design/references/functional-architecture-model.py`  | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/check-lifecycle/references/functional-architecture-schema.md` | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/check-lifecycle/references/functional-architecture-model.py`  | whole file | none     |

**Shared:** the `functional-architecture/v1` format. `write-functional-architecture` owns the file.
`write-technical-design` reads it for the states and hand-overs the design must carry, and
`write-build-plan` for how the planned feature connects, and `check-lifecycle` compares its features
with the PRD's, so each carries a copy to check `FUNCTIONAL_ARCHITECTURE.yaml` before reading it. `validate.py` fails when a copy differs from the
canonical file.

## Fix record format

**Canonical:** whole files, `plugins/standalone/ceh-coding-conduct/skills/find-root-cause/references/fix-record-schema.md`, `plugins/standalone/ceh-coding-conduct/skills/find-root-cause/references/fix-record-model.py`, `plugins/standalone/ceh-coding-conduct/skills/find-root-cause/assets/fix-record.template.yaml`

| Copy                                                                                   | Section    | Diverges |
| -------------------------------------------------------------------------------------- | ---------- | -------- |
| `plugins/standalone/ceh-testing/skills/test-a-bug-fix/references/fix-record-schema.md` | whole file | none     |
| `plugins/standalone/ceh-testing/skills/test-a-bug-fix/references/fix-record-model.py`  | whole file | none     |
| `plugins/standalone/ceh-testing/skills/test-a-bug-fix/assets/fix-record.template.yaml` | whole file | none     |

**Shared:** the whole fix record format, the `fix-record/v3` YAML with its
model, and `fix-record.template.yaml` (canonical in
`find-root-cause/assets/`, beside the canonical schema's `references/`), byte for byte: the `.agents_workspace/product/fix/<YYYYMMDD-HHMMSS>-<slug>.yaml` location,
one functionality per record and the slug lookup, the write-only-for-repo-causes rule, the record status derived from its issues' four statuses, the
`plan:` and `previous:` rules, the sections each issue's status keeps, and the `Refs:` footer,
commit-naming and saved-alone rules. `find-root-cause` writes the record and `test-a-bug-fix` completes or creates
it, and each plugin carries a copy so it works installed alone. `validate.py` fails when a copy
differs from the canonical file.

## Private workspace text

**Canonical:** `plugins/standalone/ceh-git-workflow/skills/commit/SKILL.md` — § Message, "Write only what a reader of this repository can have"

| Copy                                                                                          | Section                             | Diverges                                                                                                                 |
| --------------------------------------------------------------------------------------------- | ----------------------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| `plugins/standalone/ceh-git-workflow/skills/pull-request/SKILL.md`                            | § PR title and description          | covers the title and body, the link is a body line                                                                       |
| `plugins/standalone/ceh-git-workflow/skills/update-changelog/SKILL.md`                        | § Rules                             | covers an entry, names no link                                                                                           |
| `plugins/standalone/ceh-git-workflow/skills/release/SKILL.md`                                 | § Private text                      | covers the tag message and release notes, names no link, sends a fix to the changelog first                              |
| `plugins/standalone/ceh-git-workflow/skills/address-review-comments/SKILL.md`                 | § Rules                             | covers a posted reply, names no link, exempts a saved review                                                             |
| `plugins/standalone/ceh-git-workflow/skills/write-code-review/SKILL.md`                       | § Rules                             | covers a posted review, names no link, exempts a saved review, says how to post a finding against a workspace spec       |
| `plugins/standalone/ceh-git-workflow/skills/update-readme/SKILL.md`                           | § Rules                             | covers the README, names no link                                                                                         |
| `plugins/standalone/ceh-git-workflow/skills/write-period-retro/SKILL.md`                      | § Procedure step 6                  | covers a direct fix's commit message and a row in a backlog file outside the workspace                                   |
| `plugins/standalone/ceh-security-audit/skills/audit-codebase-security/SKILL.md`               | § Acting on findings                | covers a rule, backlog row or plan outside the workspace, and keeps an unfixed hole out of all three                     |
| `plugins/standalone/ceh-every-session/skills/audit-anything/SKILL.md`                         | § Acting on findings                | covers a rule, backlog row or plan outside the workspace                                                                 |
| `plugins/standalone/ceh-build-plan/skills/write-build-plan/SKILL.md`                          | § Rules                             | same as `write-technical-design`, for a plan in a committed folder                                                       |
| `plugins/standalone/ceh-build-plan/skills/implement-from-plan/SKILL.md`                       | § Procedure step 3                  | covers a phase's commit message and a changelog entry                                                                    |
| `plugins/standalone/ceh-build-plan/skills/write-technical-design/SKILL.md`                    | § What always holds                 | covers the file when it is kept outside the workspace                                                                    |
| `plugins/standalone/ceh-codebase-explanation/skills/document-architecture/SKILL.md`           | § Storage                           | same as `write-technical-design`                                                                                         |
| `plugins/standalone/ceh-product-direction/skills/write-functional-architecture/SKILL.md`      | § What always holds                 | same as `write-technical-design`, lets the bare names `PRD.yaml` and `ARCHITECTURE.yaml` stand                           |
| `plugins/standalone/ceh-product-direction/skills/write-product-requirements/SKILL.md`         | § What always holds                 | same as `write-technical-design`, covers `#` comments, and lets `plans` keep its paths                                   |
| `plugins/standalone/ceh-coding-conduct/skills/log-decision/SKILL.md`                          | § Rules                             | covers a log kept outside the workspace that git does not ignore                                                         |
| `plugins/standalone/ceh-coding-conduct/skills/agent-coding-contract/SKILL.md`                 | § Core rules                        | a table row for any published text no other skill owns, lets a path the code reads be named                              |
| `plugins/standalone/ceh-coding-conduct/skills/find-root-cause/SKILL.md`                       | § Procedure step 8                  | covers the fix's commit message                                                                                          |
| `plugins/standalone/ceh-coding-conduct/skills/refactor-repo/SKILL.md`                         | § Behavior preservation             | covers commit messages and pull requests                                                                                 |
| `plugins/standalone/ceh-coding-conduct/skills/shrink-diff/SKILL.md`                           | § Behavior preservation             | covers commit messages                                                                                                   |
| `plugins/standalone/ceh-testing/skills/test-a-bug-fix/SKILL.md`                               | § Procedure step 6                  | covers the fix's commit message                                                                                          |
| `plugins/standalone/ceh-testing/skills/measure-performance/SKILL.md`                          | § Procedure step 5                  | covers commit messages, allows the measured numbers with their command                                                   |
| `plugins/standalone/ceh-testing/skills/verify-behavior-preserved/SKILL.md`                    | § Procedure step 5                  | covers a declared change in a commit body and a pull request                                                             |
| `plugins/standalone/ceh-every-session/skills/review-anything/SKILL.md`                        | § Fixing findings                   | covers a fix's commit message, and is the canonical text of "Review fixes on a yes", whose copies carry the sentence too |
| `plugins/standalone/ceh-every-session/skills/usage-limit-handoff/SKILL.md`                    | § Main session step 2               | covers the commit that secures the work                                                                                  |
| `plugins/standalone/ceh-every-session/skills/write-questionnaire/SKILL.md`                    | § Rules                             | covers an issue, posts a question that needs a private fact only on the user's word                                      |
| `plugins/standalone/ceh-every-session/skills/record-project-decisions/SKILL.md`               | § Rules                             | carries over the decision and its reason, the schema says how to write a private `source`                                |
| `plugins/standalone/ceh-every-session/skills/prevent-repeat-mistake/SKILL.md`                 | § Rules                             | covers checks, tests, fixtures and guidance, a made-up case replaces a private one                                       |
| `plugins/standalone/ceh-session-learning/skills/turn-session-into-skill/SKILL.md`             | § Rules                             | covers a repo skill, lets a folder or fixed file name a step uses be named                                               |
| `plugins/standalone/ceh-session-learning/skills/diagnose-session/SKILL.md`                    | § Procedure step 6, § Sharing       | step 6 as `write-period-retro`, and part of the scrub of the shareable copy                                              |
| `plugins/standalone/ceh-session-orchestration/skills/orchestrate-worker-sessions/SKILL.md`    | § 4 start prompt, prepare task      | covers commits, changelog and pull request text of a worker, and lets it quote no task message                           |
| `plugins/standalone/ceh-session-orchestration/skills/orchestrate-cloud-workers/SKILL.md`      | § 4 start prompt part A, § 6 step 1 | same as `orchestrate-worker-sessions`                                                                                    |
| `plugins/standalone/ceh-codebase-explanation/skills/maintain-glossary/SKILL.md`               | § Rules                             | covers the glossary                                                                                                      |
| `plugins/standalone/ceh-codebase-explanation/skills/explain-until-understood/SKILL.md`        | § Persisting the explanation        | covers the one page it may write into `docs/`                                                                            |
| `plugins/standalone/ceh-product-direction/skills/write-vision-and-strategy/SKILL.md`          | § Rules                             | covers a doc kept outside the workspace, carries over what the owner confirms, allows the `CLAUDE.md` pointer            |
| `plugins/standalone/ceh-python-library/skills/publish-python-library/SKILL.md`                | § Private text                      | covers what ships in the package, and Build and publish checks the sdist for the folder                                  |
| `plugins/standalone/ceh-documentation/skills/write-api-reference/references/docs-standard.md` | § 8 Voice                           | covers docs pages, excepts a design reason, is copied whole per "Docs standard"                                          |
| `plugins/standalone/ceh-documentation/skills/write-concept-docs/SKILL.md`                     | § Procedure step 2                  | says what may be carried over from a private design record                                                               |
| `plugins/standalone/ceh-documentation/skills/write-examples/SKILL.md`                         | § Rules                             | covers examples, comments and their README                                                                               |
| `plugins/standalone/ceh-blog-and-seo/skills/draft-post/SKILL.md`                              | § Private text                      | covers a post, carries over the handoff fields and what the author clears                                                |
| `plugins/standalone/ceh-blog-and-seo/skills/write-project-listing-text/SKILL.md`              | § Rules                             | same as `draft-post`, for a listing                                                                                      |
| `plugins/standalone/ceh-blog-and-seo/skills/edit-post/SKILL.md`                               | § Rules                             | also cuts a file name the draft holds, keeps the author's own figures and quotes                                         |
| `plugins/standalone/ceh-blog-and-seo/skills/repurpose-post/SKILL.md`                          | § Rules                             | leaves out a file name the post holds, may use the rest of the post                                                      |
| `plugins/standalone/ceh-blog-and-seo/skills/make-page-crawlable/SKILL.md`                     | § Rules                             | covers page text, head tags and JSON-LD                                                                                  |
| `plugins/standalone/ceh-blog-and-seo/skills/write-llms-txt/SKILL.md`                          | § Rules                             | covers `llms.txt`                                                                                                        |
| `plugins/standalone/ceh-usability/skills/write-plain-language/SKILL.md`                       | § Keep private text out             | covers product text                                                                                                      |
| `plugins/standalone/ceh-usability/skills/review-error-messages/SKILL.md`                      | § Writing the replacement           | covers error text, lets a path the program reads be named                                                                |

**Shared:** published text names no `.agents_workspace/` file and gives no figure, quote or decision
that stands only there. Where a link is allowed, it is a time stamp. A copy may leave out "by path or
by stem" and "give the reason in words that stand alone" to stay short, since "name no file" covers
both forms of the name. A copy for a file that records decisions, such as a plan, a PRD or a decision
log, leaves out "decision" and says to carry it over in words that stand alone. The canonical rule
lets a commit inside the workspace name its files. A new skill that writes published text gets a copy
and a row here, and so does one whose design document, plan or log a repo may keep at a committed
path. One that only saves into the workspace, writes code, replies in chat, or calls a skill that holds the rule gets none. The form of the link, the time stamp
that opens the file name and no footer without one, is also written out in
`ceh-coding-conduct:find-root-cause` (steps 8 and 9), `ceh-testing:test-a-bug-fix` (step 6),
`ceh-build-plan:implement-from-plan` (step 3) and `fix-record-schema.md`, and
`commit/scripts/check-commit-message.py` enforces it.

## Handoff format

**Canonical:** whole files, `plugins/standalone/ceh-every-session/skills/hand-off-session/references/handoff-schema.md`, `plugins/standalone/ceh-every-session/skills/hand-off-session/references/handoff-model.py`

| Copy                                                                                  | Section    | Diverges |
| ------------------------------------------------------------------------------------- | ---------- | -------- |
| `plugins/standalone/ceh-every-session/skills/whats-next/references/handoff-schema.md` | whole file | none     |
| `plugins/standalone/ceh-every-session/skills/whats-next/references/handoff-model.py`  | whole file | none     |

**Shared:** the `handoff/v1` layout and the `handoff/v2` YAML with its model. `hand-off-session`
saves and loads the handoff, and `whats-next` reads the newest one, checking a `v2` file with its
own copy of the model first. `validate.py` fails when a copy differs from the canonical file.

## Competitor report format

**Canonical:** whole files, `plugins/standalone/ceh-competitor-analysis/skills/analyze-competitor/references/competitor-report-schema.md`, `plugins/standalone/ceh-competitor-analysis/skills/analyze-competitor/references/competitor-report-model.py`

| Copy                                                                                                                | Section    | Diverges |
| ------------------------------------------------------------------------------------------------------------------- | ---------- | -------- |
| `plugins/standalone/ceh-competitor-analysis/skills/compare-competitors/references/competitor-report-schema.md`      | whole file | none     |
| `plugins/standalone/ceh-competitor-analysis/skills/compare-competitors/references/competitor-report-model.py`       | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/write-product-requirements/references/competitor-report-schema.md` | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/write-product-requirements/references/competitor-report-model.py`  | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/write-vision-and-strategy/references/competitor-report-schema.md`  | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/write-vision-and-strategy/references/competitor-report-model.py`   | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/find-product-market-fit/references/competitor-report-schema.md`    | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/find-product-market-fit/references/competitor-report-model.py`     | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/check-lifecycle/references/competitor-report-schema.md`            | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/check-lifecycle/references/competitor-report-model.py`             | whole file | none     |

**Shared:** the `competitor-report/v1` layout and the `competitor-report/v2` YAML with its model.
`analyze-competitor` writes the report. `compare-competitors` checks each one with its own copy of
the model and reads it by key, and so do `write-product-requirements`, `write-vision-and-strategy`
and `find-product-market-fit`, which take only `verdict` and `take`, and the last also
`competitor`. `check-lifecycle` only checks each report. `validate.py` fails when a copy differs from
the canonical file.

## Shape reads what the last round learned

**Canonical:** `plugins/standalone/ceh-product-direction/skills/write-product-requirements/SKILL.md` — § Procedure, step 2, "Then read what the last round learned"

| Copy                                                                                 | Section                                                      | Diverges                                                                                        |
| ------------------------------------------------------------------------------------ | ------------------------------------------------------------ | ----------------------------------------------------------------------------------------------- |
| `plugins/standalone/ceh-product-direction/skills/write-vision-and-strategy/SKILL.md` | § Procedure, step 2, "Then read what the last round learned" | an unmet goal goes to step 6 and a refused idea to the owner interview, no features are drafted |
| `plugins/standalone/ceh-product-direction/skills/find-product-market-fit/SKILL.md`   | § Intake, item 4, "What the last round learned"              | also takes `claims`, fills the solution and competition sections, proves no demand              |

**Shared:** the two files read, only the newest evidence run and only the report's `verdict` and
`take`, and a file that fails its check is left out and named, never a stop. The keys must match
`evidence-schema.md` and `competitor-report-schema.md`, and the route `docs/STRATEGY.md`.

## Glossary format

**Canonical:** whole files, `plugins/standalone/ceh-codebase-explanation/skills/maintain-glossary/references/glossary-schema.md`, `plugins/standalone/ceh-codebase-explanation/skills/maintain-glossary/references/glossary-model.py`

| Copy                                                                                                 | Section    | Diverges |
| ---------------------------------------------------------------------------------------------------- | ---------- | -------- |
| `plugins/standalone/ceh-every-session/skills/record-project-decisions/references/glossary-schema.md` | whole file | none     |
| `plugins/standalone/ceh-every-session/skills/record-project-decisions/references/glossary-model.py`  | whole file | none     |

**Shared:** the `glossary/v1` layout and the `glossary/v2` YAML with its model. `maintain-glossary`
writes `GLOSSARY.yaml`, and `record-project-decisions` checks it with its own copy of the model
during Seed and reads its entries by key. `validate.py` fails when a copy differs from the
canonical file.

## Blog voice format

**Canonical:** whole files, `plugins/standalone/ceh-blog-and-seo/skills/draft-post/references/blog-voice-schema.md`, `plugins/standalone/ceh-blog-and-seo/skills/draft-post/references/blog-voice-model.py`

| Copy                                                                                   | Section    | Diverges |
| -------------------------------------------------------------------------------------- | ---------- | -------- |
| `plugins/standalone/ceh-blog-and-seo/skills/edit-post/references/blog-voice-schema.md` | whole file | none     |
| `plugins/standalone/ceh-blog-and-seo/skills/edit-post/references/blog-voice-model.py`  | whole file | none     |

**Shared:** the `blog-voice/v1` layout and the `blog-voice/v2` YAML with its model. `draft-post`
captures the profile once and reads it on later runs, and `edit-post` checks it with its own copy
of the model and reads its sections by key. `validate.py` fails when a copy differs from the
canonical file.

## Business-plan "No human to answer" clause

**Canonical:** `plugins/standalone/ceh-product-direction/skills/develop-business-plan/SKILL.md` — § Rules, "No human to answer"

| Copy                                                                                  | Section                        | Diverges                                                   |
| ------------------------------------------------------------------------------------- | ------------------------------ | ---------------------------------------------------------- |
| `plugins/standalone/ceh-product-direction/skills/sharpen-strategy/SKILL.md`           | § Stop conditions, last bullet | adds: remove nothing in step 8, list the conflicts instead |
| `plugins/standalone/ceh-product-direction/skills/stress-test-unit-economics/SKILL.md` | § Stop conditions, last bullet | none                                                       |
| `plugins/standalone/ceh-product-direction/skills/plan-go-to-market/SKILL.md`          | § Stop conditions, last bullet | none                                                       |
| `plugins/standalone/ceh-product-direction/skills/run-premortem/SKILL.md`              | § Stop conditions, last bullet | none                                                       |
| `plugins/standalone/ceh-product-direction/skills/set-operating-plan/SKILL.md`         | § Stop conditions, last bullet | none                                                       |
| `plugins/standalone/ceh-product-direction/skills/find-product-market-fit/SKILL.md`    | § Rules, "No human to answer"  | takes its own "no questions" path and scores the PMF gate  |

**Shared:** with no human to answer, the skill asks nothing, drafts from what the plan holds, and
ends with the questions it would have asked, in order, each with the assumption it used instead.

## Business-plan "Dormant plan" rule

**Canonical:** `plugins/standalone/ceh-product-direction/skills/plan-go-to-market/SKILL.md` — § Rules, "Dormant plan"

| Copy                                                                               | Section                 | Diverges                                                                                         |
| ---------------------------------------------------------------------------------- | ----------------------- | ------------------------------------------------------------------------------------------------ |
| `plugins/standalone/ceh-product-direction/skills/sharpen-strategy/SKILL.md`        | § Rules, "Dormant plan" | none                                                                                             |
| `plugins/standalone/ceh-product-direction/skills/run-premortem/SKILL.md`           | § Rules, "Dormant plan" | adds: the kill criterion's number is still set in advance, only its date waits                   |
| `plugins/standalone/ceh-product-direction/skills/find-product-market-fit/SKILL.md` | § Rules, "Dormant plan" | a paragraph, not a bullet; adds: never set to `validated`, and a new plan gets `status: dormant` |

**Shared:** on a `status: dormant` plan, each test and kill criterion is written with its number
and no date, no line is added to §13, and a `draft` plan that still holds undated tests or kill
criteria has them dated first.

## Usability persona set and severity scale

**Canonical:** `plugins/standalone/ceh-usability/skills/review-interface/references/personas-and-severity.md` — § The personas, § Severity

| Copy                                                                                                      | Section                                                  | Diverges                                                                                       |
| --------------------------------------------------------------------------------------------------------- | -------------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| `plugins/standalone/ceh-usability/skills/simulate-newcomer-first-run/references/personas-and-severity.md` | whole file                                               | none                                                                                           |
| `plugins/standalone/ceh-usability/README.md`                                                              | § How it works › The personas, § How it works › Severity | condensed for the reader: column wording differs, the five personas and four severities do not |
| `plugins/standalone/ceh-usability/agents/newcomer-simulator.md`                                           | § Holding the persona                                    | the same five personas as second-person instructions to the walker, not a table                |

**Shared:** the five personas (Blank Slate, Cautious Returner, Interrupted, Wrong Turn, Small
Screen) with their constraints and the failure class each catches, the four severities (Blocker,
Detour, Friction, Polish) with their assignment conditions, and the rule that severity comes from
an observed walker outcome, with anything unobserved demoted to an unranked `Hypotheses` list. Each
audit skill carries its own copy of the file. The README and the agent keep
their own form because a reader and a walker each need a different one.

## Usability walker brief

**Canonical:** `plugins/standalone/ceh-usability/skills/review-interface/references/personas-and-severity.md` — § The walker brief

| Copy                                                                                                      | Section              | Diverges                                                                       |
| --------------------------------------------------------------------------------------------------------- | -------------------- | ------------------------------------------------------------------------------ |
| `plugins/standalone/ceh-usability/skills/simulate-newcomer-first-run/references/personas-and-severity.md` | whole file           | none                                                                           |
| `plugins/standalone/ceh-usability/agents/newcomer-simulator.md`                                           | § What you are given | the same keys as a table for the walker, with what it does when one is missing |

**Shared:** the prompt to a walker is one fenced `yaml` block, and its keys, in order. A walker that
lacks a required key returns only `missing_inputs`. `test_walker_brief.py` checks that the agent
reads the keys the reference writes and that neither skill lists inputs of its own.

## AG-UI styling lock and canvas extensions

**Canonical:** `plugins/standalone/ceh-ag-ui/skills/build-ag-ui/assets/canvas-template/web/src/catalogue/define.ts` and `web/src/useAgent.ts` — `STYLE_KEY`, `defineComponent`, `render` (the enforced code)

| Copy                                                                | Section                                         | Diverges                                   |
| ------------------------------------------------------------------- | ----------------------------------------------- | ------------------------------------------ |
| `plugins/standalone/ceh-ag-ui/skills/build-ag-ui/SKILL.md`          | § The styling lock                              | the three layers, described                |
| `plugins/standalone/ceh-ag-ui/skills/add-canvas-component/SKILL.md` | § Schema, content only, § Component, theme only | the same rules at authoring time           |
| `plugins/standalone/ceh-ag-ui/skills/add-live-state-panel/SKILL.md` | § 3. Canvas side, § Rules                       | state is validated and styled the same way |
| `plugins/standalone/ceh-ag-ui/skills/add-human-approval/SKILL.md`   | § 2. Canvas side, § The approval card           | the approval card's fixed look             |

**Shared:** schemas carry content only (no `style`/`className`/`color`/`size`/`variant`…), a needed
visual choice is a semantic enum mapped to a theme class, agent output is rendered only after
`safeParse`, and components use theme tokens and classes only. `add-live-state-panel` and
`add-human-approval` also inline code that edits the template's `useAgent.ts` and the mock's
`respond`, so a change to the shape of the template's hook or mock goes to both skills' snippets.

## AG-UI canvas theme

**Canonical:** whole files, `plugins/standalone/ceh-ui-design/skills/design-ui/references/global.css`, `plugins/standalone/ceh-ui-design/skills/design-ui/references/meridian/theme.css`

| Copy                                                                                        | Section    | Diverges |
| ------------------------------------------------------------------------------------------- | ---------- | -------- |
| `plugins/standalone/ceh-ag-ui/skills/build-ag-ui/assets/canvas-template/web/src/global.css` | whole file | none     |
| `plugins/standalone/ceh-ag-ui/skills/build-ag-ui/assets/canvas-template/web/src/theme.css`  | whole file | none     |

**Shared:** the Meridian tokens and their Tailwind wiring, part of the canvas template, so a copied
canvas is themed without `ceh-ui-design` installed. A theme change starts in `tokens.json`, per
`ceh-ui-design`'s `docs/DESIGN_NOTES.md`, and goes to these copies too.

## AG-UI canvas theme, Tidewater

**Canonical:** whole file, `plugins/standalone/ceh-ui-design/skills/design-ui/references/tidewater/theme.css`

| Copy                                                                         | Section    | Diverges |
| ---------------------------------------------------------------------------- | ---------- | -------- |
| `plugins/standalone/ceh-ag-ui/skills/build-ag-ui/assets/tidewater/theme.css` | whole file | none     |

**Shared:** the Tidewater tokens, for a user who names that theme. A separate entry, because the
`copies` check pairs files by name inside an entry.

## Quote or suppress (review findings)

**Canonical:** `plugins/standalone/ceh-git-workflow/skills/write-code-review/SKILL.md` — § Rules

| Copy                                                                                       | Section      | Diverges                                                                                                                             |
| ------------------------------------------------------------------------------------------ | ------------ | ------------------------------------------------------------------------------------------------------------------------------------ |
| `plugins/standalone/ceh-check-build-against-plan/skills/check-build-against-plan/SKILL.md` | § Rules      | a Gap quotes the plan line it is missing; an unquoted finding goes under Unverified; quotes the file, code or document               |
| `plugins/standalone/ceh-testing/skills/review-test-suite/SKILL.md`                         | § Output     | an unquoted finding goes below the findings list                                                                                     |
| `plugins/standalone/ceh-python-service/agents/python-service-reviewer.md`                  | § Hard rules | quotes the line from the head version; an unquoted finding goes in the return block's `dismissed` list                               |
| `plugins/standalone/ceh-web-frontend/agents/web-frontend-reviewer.md`                      | § Hard rules | same as `python-service-reviewer`                                                                                                    |
| `plugins/standalone/ceh-build-plan/skills/review-build-plan/SKILL.md`                      | § Rules      | quotes the plan line a finding is about; a missing item names the section it belongs in; an unanchored finding goes under Unverified |

**Shared:** every finding quotes the code it is about, as `path:line` plus the line itself, and a
finding you cannot anchor to quoted code is reported as unverified, outside the findings.

## Judge from the code, not the brief

**Canonical:** `plugins/standalone/ceh-git-workflow/skills/write-code-review/SKILL.md` — § Rules + § Output (Cannot verify)

| Copy                                                                                       | Section                      | Diverges                                                                                                                                                 |
| ------------------------------------------------------------------------------------------ | ---------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `plugins/standalone/ceh-check-build-against-plan/skills/check-build-against-plan/SKILL.md` | § Rules + § Procedure step 3 | example brief names a part of the app; Cannot verify is a per-item status, not a verdict; judges from the files, code or documents                       |
| `plugins/standalone/ceh-python-service/agents/python-service-reviewer.md`                  | § Hard rules + § Output      | Cannot verify is the return block's `cannot_verify` list; the calling `write-code-review` gives the verdict                                              |
| `plugins/standalone/ceh-web-frontend/agents/web-frontend-reviewer.md`                      | § Hard rules + § Output      | Cannot verify is the return block's `cannot_verify` list; the calling `write-code-review` gives the verdict                                              |
| `plugins/standalone/ceh-build-plan/skills/review-build-plan/SKILL.md`                      | § Rules                      | judges from the plan; a brief like "just check the phases" narrows which lenses run; an unanchored claim goes under Unverified in place of Cannot verify |

**Shared:** a brief that says "don't flag X" or "minor issues only" narrows where to look, never
how severe a finding is; every finding at its real severity; and a **Cannot verify** outcome that
names what would settle it.

## Review subagent return

**Canonical:** `plugins/standalone/ceh-git-workflow/skills/write-code-review/references/subagent-reviews.md` — § Subagent returns

| Copy                                                                      | Section  | Diverges                                                                 |
| ------------------------------------------------------------------------- | -------- | ------------------------------------------------------------------------ |
| `plugins/standalone/ceh-python-service/agents/python-service-reviewer.md` | § Output | no `verdict` or `rechecked` (gate only)                                  |
| `plugins/standalone/ceh-web-frontend/agents/web-frontend-reviewer.md`     | § Output | no `verdict` or `rechecked` (gate only); adds the optional `deeper_look` |

**Shared:** the brief opens with a fenced `yaml` block of `diff`, `intent`, `base` and `head`, and
the reviewer ends with one fenced `yaml` block of `findings` (`location`, `label`, `quote`,
`comment`, most severe first, at most fifteen), `cannot_verify` (`location`, `settles`) and
`dismissed` (`location`, `reason`), in block style with every free-text value double-quoted.
`write-code-review` checks the block against `code-review-model.py`'s `Finding` before it merges.

## Pre-commit hooks (stack env skills)

**Canonical:** `plugins/standalone/ceh-python-service/skills/configure-python-service-env/SKILL.md` — § Pre-commit hooks + Procedure step 5

| Copy                                                                                 | Section                                                | Diverges                                                                                          |
| ------------------------------------------------------------------------------------ | ------------------------------------------------------ | ------------------------------------------------------------------------------------------------- |
| `plugins/standalone/ceh-python-library/skills/configure-python-library-env/SKILL.md` | § Pre-commit hooks + Procedure step 5                  | none                                                                                              |
| `plugins/standalone/ceh-web-frontend/skills/configure-bun-vite-env/SKILL.md`         | § Linting and quality checks, Pre-commit hook + step 5 | a committed `.githooks/pre-commit` via `core.hooksPath`, no package; runs `lint` + `format:check` |

**Shared:** lint and format run on every commit, installed once per clone; the whole-program check
(mypy, or `typecheck` + `check`) stays out of the hook and runs before the PR; never commit with
`--no-verify`.

## AI-writing tells

**Canonical:** `plugins/standalone/ceh-blog-and-seo/skills/edit-post/SKILL.md` — § 3. Edit, AI-writing tells

| Copy                                                                                                                 | Section    | Diverges                                |
| -------------------------------------------------------------------------------------------------------------------- | ---------- | --------------------------------------- |
| `plugins/standalone/ceh-documentation/skills/write-api-reference/references/docs-standard.md` (and its three copies) | § 8. Voice | drops "even when the author wrote them" |

**Shared:** the tells list word for word (stock words, stock frames, reflexive triplets,
signposting, the default em dash, the restating closer) and "replace with the specific thing, or
delete".

## Retro routing and report location

**Canonical:** `plugins/standalone/ceh-git-workflow/skills/write-period-retro/SKILL.md` — § Procedure step 6 + § Output, first paragraph

| Copy                                                                          | Section                                        | Diverges                                                                                                                                                                               |
| ----------------------------------------------------------------------------- | ---------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `plugins/standalone/ceh-session-learning/skills/diagnose-session/SKILL.md`    | § Procedure step 6 + § Output, first paragraph | routes root causes, not issues; a Claude Code cause is always out of scope; the root causes are scrubbed before saving; file kind `session-<id-prefix>`                                |
| `plugins/standalone/ceh-every-session/skills/prevent-repeat-mistake/SKILL.md` | § Output, first paragraph                      | one-file save only, no route table; masks secrets; file kind `repeat-mistake`, saved as `.yaml` (`repeat-mistake/v2`) with the `.md` rendered beside it; `other_file` is always `null` |

**Shared:** the route table word for word (bug to `find-root-cause`, feature or design to
`write-build-plan`, agent mistake to `prevent-repeat-mistake`, working rule to
`record-project-decisions`, anything else in the repo fixed directly, outside the repo left for the
user), acting on every in-scope route in the same session, every issue ending handed off or dropped
with a reason and left open only while it waits on a user decision (an uninstalled route, or one
outside the repo), a row in a backlog file the repo names counting as handed off, no private text in
a commit message or a committed backlog row, a later status
update made in place, and the
one-file save: every issue, in the repo or outside it, in
`.agents_workspace/product/retro/<YYYYMMDD-HHMMSS>-<session-id>-<kind>.yaml`, with its `.md`
rendered beside it. Each skill keeps its own report template (`period-retro/v3`,
`session-retro/v3`, `repeat-mistake/v2`), because the three reports differ.

## Root cause classes

**Canonical:** `plugins/standalone/ceh-session-learning/skills/diagnose-session/SKILL.md` — § Procedure step 5, the root cause table

| Copy                                                                  | Section            | Diverges                                                                                         |
| --------------------------------------------------------------------- | ------------------ | ------------------------------------------------------------------------------------------------ |
| `plugins/standalone/ceh-every-session/skills/explain-action/SKILL.md` | § Procedure step 5 | no "Fix goes to" column, because the skill designs no fix; second person ("your reading", "you") |

**Shared:** the five classes and their meanings (Request, Guidance, Environment, Model, Claude
Code), so an answer from `explain-action` uses the words `diagnose-session` and
`prevent-repeat-mistake` read later.

The audit skills carry the same route table minus the agent-mistake row and the fixed-directly
row, in "Audit finding routing" below. An edit to a row both tables share is mirrored there in the same
session.

## Audit finding routing

**Canonical:** `plugins/standalone/ceh-security-audit/skills/audit-codebase-security/SKILL.md` — § Acting on findings

| Copy                                                                  | Section              | Diverges                                                                |
| --------------------------------------------------------------------- | -------------------- | ----------------------------------------------------------------------- |
| `plugins/standalone/ceh-every-session/skills/audit-anything/SKILL.md` | § Acting on findings | drops the last two sentences, on a committed secret and an unfixed hole |

**Shared:** the whole section word for word: the report stays as saved; the closing question which
findings to act on; only the findings the user chooses in the session are acted on, and none is
fixed directly, each going to a fix record, a plan or a rule before any edit; nothing is routed
with no user to choose; the route table (the "Retro routing and report location" table above minus
its agent-mistake row and its fixed-directly row, with "any other change" joining the feature row);
each chosen finding ending handed off or dropped with a reason, open only while it waits on a user
decision, with a backlog row where the repo names a backlog file; each plan, fix
record or backlog row inside the workspace naming the audit file and the finding by `id`, else
`location`, and nothing written outside it doing so; and the reply listing where each went. An edit
to a row both tables share is mirrored in the retro entry in the same session.

## Eval case strictness levels

**Canonical:** `.claude/skills/add-plugin-component/SKILL.md` — § 6. Validate, the eval-cases paragraph and its three levels

| Copy                                      | Section                   | Diverges                                                                                                                               |
| ----------------------------------------- | ------------------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| `.claude/skills/evaluate-plugin/SKILL.md` | § Procedure steps 3 and 9 | one table row per level, with an example prompt; the failure reading sits in step 9's table, which adds judge, grader and setup causes |

**Shared:** each positive case written at three strictness levels over the same task (supportive
names the moment, neutral gives the task only, competing adds a pull that tempts and never orders),
and the reading: failing at neutral points at the description, failing even at supportive points at
the body, failing at all three in a visible tool call is a hook candidate.

---

## Mermaid source rules

**Canonical:** `plugins/standalone/ceh-ui-design/skills/design-ui/SKILL.md` — § Finishing recipes, Diagrams (the four bullets from "Chain subgraphs" to "pass the CLI")

| Copy                                                                                                                                | Section                                | Diverges                                                                                                                                             |
| ----------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- |
| `plugins/standalone/ceh-product-direction/skills/find-product-market-fit/references/business-plan-schema.md` (and its eight copies) | § Diagrams                             | the page-only rules live in the page shell's code                                                                                                    |
| `plugins/standalone/ceh-documentation/skills/write-api-reference/references/docs-standard.md` (and its three copies)                | § 5, after the list                    | none                                                                                                                                                 |
| `plugins/standalone/ceh-codebase-explanation/skills/document-architecture/SKILL.md`                                                 | § Rules, after the list                | its render rule points to the last bullet and adds "say so when no renderer can run"                                                                 |
| `plugins/standalone/ceh-product-direction/skills/write-functional-architecture/SKILL.md`                                            | § Rules, The diagram, last two bullets | the gantt and xychart rules are left out, the skill draws only a flowchart. Chaining is only for boxes no arrow joins, and the command adds `-e png` |

**Shared:** the four rules that hold wherever a Mermaid diagram renders: chain subgraphs with `~~~`
and `direction LR`, gantt `tickInterval`, `xychart-beta` height in front matter, and validate with
the Mermaid CLI then look at the result. The page-only rules below them (`wrappingWidth: 200`,
`document.fonts.ready`, the fit rule, the size budget, the too-wide order, and the scroller rule)
stay in `design-ui` alone, because a Markdown file has no page to configure.

## Skill-started guard (`skill-started-guard.py`)

**Canonical:** `plugins/standalone/ceh-git-workflow/scripts/skill-started-guard.py` — the whole script

| Copy                                                            | Section          | Diverges                                                                                                                       |
| --------------------------------------------------------------- | ---------------- | ------------------------------------------------------------------------------------------------------------------------------ |
| `plugins/standalone/ceh-testing/scripts/skill-started-guard.py` | the whole script | `RULES` holds only the test-file row, and `TESTER_AGENTS` with its early return in `main()` lets the six tester agents through |

**Shared:** everything outside `RULES` and the `ceh-testing` tester-agent pass: `started()`,
`own_transcript()`, `subject()`, the kill switches, the deny message, and the fail-open exit. Each copy keeps only its
own plugin's rows in `RULES`, so each plugin works installed alone. Check with
`diff <(sed '/^RULES = \[/,/^\]/d' <a>) <(sed '/^RULES = \[/,/^\]/d' <b>)`, where only the
tester-agent lines differ.

## Subagent transcript lookup (`own_transcript()`)

**Canonical:** `plugins/standalone/ceh-git-workflow/scripts/skill-started-guard.py` — `own_transcript()`

| Copy                                                              | Section            | Diverges |
| ----------------------------------------------------------------- | ------------------ | -------- |
| `plugins/standalone/ceh-build-plan/scripts/build-record-guard.py` | `own_transcript()` | none     |

**Shared:** how a hook finds a subagent's own transcript from the payload's `agent_id`. The
`ceh-testing` copy of the guard is covered by the Skill-started guard entry above.

## Blog bundled files

**Canonical:** whole files, `plugins/standalone/ceh-blog-and-seo/skills/draft-post/references/ask-the-author.md`, `plugins/standalone/ceh-blog-and-seo/skills/draft-post/references/blog-draft-schema.md`, `plugins/standalone/ceh-blog-and-seo/skills/draft-post/references/blog-draft-model.py`, `plugins/standalone/ceh-blog-and-seo/skills/draft-post/assets/blog-draft.template.yaml`

| Copy                                                                                        | Section    | Diverges |
| ------------------------------------------------------------------------------------------- | ---------- | -------- |
| `plugins/standalone/ceh-blog-and-seo/skills/edit-post/references/ask-the-author.md`         | whole file | none     |
| `plugins/standalone/ceh-blog-and-seo/skills/edit-post/references/blog-draft-schema.md`      | whole file | none     |
| `plugins/standalone/ceh-blog-and-seo/skills/edit-post/references/blog-draft-model.py`       | whole file | none     |
| `plugins/standalone/ceh-blog-and-seo/skills/edit-post/assets/blog-draft.template.yaml`      | whole file | none     |
| `plugins/standalone/ceh-blog-and-seo/skills/repurpose-post/references/ask-the-author.md`    | whole file | none     |
| `plugins/standalone/ceh-blog-and-seo/skills/repurpose-post/references/blog-draft-schema.md` | whole file | none     |
| `plugins/standalone/ceh-blog-and-seo/skills/repurpose-post/references/blog-draft-model.py`  | whole file | none     |

**Shared:** the ask-the-author question format and the blog draft format, the
`blog-draft/v2` YAML and its model. Each skill that asks the author, or writes or reads a draft,
carries its own copy: `draft-post` writes drafts, `edit-post` reads and revises them, and
`repurpose-post` checks a post's YAML before reading it. Only `draft-post` and `edit-post` share the
`blog-draft` template.

## Business plan format

**Canonical:** whole files, `plugins/standalone/ceh-product-direction/skills/find-product-market-fit/references/business-plan-schema.md`, `plugins/standalone/ceh-product-direction/skills/find-product-market-fit/references/business-plan-model.py`

| Copy                                                                                                            | Section    | Diverges |
| --------------------------------------------------------------------------------------------------------------- | ---------- | -------- |
| `plugins/standalone/ceh-product-direction/skills/develop-business-plan/references/business-plan-schema.md`      | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/plan-go-to-market/references/business-plan-schema.md`          | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/review-business-plan/references/business-plan-schema.md`       | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/run-premortem/references/business-plan-schema.md`              | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/set-operating-plan/references/business-plan-schema.md`         | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/sharpen-strategy/references/business-plan-schema.md`           | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/stress-test-unit-economics/references/business-plan-schema.md` | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/write-investor-materials/references/business-plan-schema.md`   | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/develop-business-plan/references/business-plan-model.py`       | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/plan-go-to-market/references/business-plan-model.py`           | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/review-business-plan/references/business-plan-model.py`        | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/run-premortem/references/business-plan-model.py`               | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/set-operating-plan/references/business-plan-model.py`          | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/sharpen-strategy/references/business-plan-model.py`            | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/stress-test-unit-economics/references/business-plan-model.py`  | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/write-investor-materials/references/business-plan-model.py`    | whole file | none     |
| `plugins/standalone/ceh-blog-and-seo/skills/draft-post/references/business-plan-schema.md`                      | whole file | none     |
| `plugins/standalone/ceh-blog-and-seo/skills/draft-post/references/business-plan-model.py`                       | whole file | none     |
| `plugins/standalone/ceh-blog-and-seo/skills/write-project-listing-text/references/business-plan-schema.md`      | whole file | none     |
| `plugins/standalone/ceh-blog-and-seo/skills/write-project-listing-text/references/business-plan-model.py`       | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/check-lifecycle/references/business-plan-schema.md`            | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/check-lifecycle/references/business-plan-model.py`             | whole file | none     |

**Shared:** the business plan format. `find-product-market-fit` drafts the plan,
and every specialist reads it, so each of the nine skills carries a copy. `ceh-blog-and-seo:draft-post`
and `ceh-blog-and-seo:write-project-listing-text` read it for audience and positioning, and carry a copy to
check `BUSINESS_PLAN.yaml` before reading it. `check-lifecycle` carries one to check the file and to
compare its date and gate with the investor files.

## Investor material formats

**Canonical:** whole files, `plugins/standalone/ceh-product-direction/skills/write-investor-materials/references/investor-deck-schema.md`, `plugins/standalone/ceh-product-direction/skills/write-investor-materials/references/investor-deck-model.py`, `plugins/standalone/ceh-product-direction/skills/write-investor-materials/references/investor-outreach-schema.md`, `plugins/standalone/ceh-product-direction/skills/write-investor-materials/references/investor-outreach-model.py`

| Copy                                                                                                     | Section    | Diverges |
| -------------------------------------------------------------------------------------------------------- | ---------- | -------- |
| `plugins/standalone/ceh-product-direction/skills/check-lifecycle/references/investor-deck-schema.md`     | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/check-lifecycle/references/investor-deck-model.py`      | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/check-lifecycle/references/investor-outreach-schema.md` | whole file | none     |
| `plugins/standalone/ceh-product-direction/skills/check-lifecycle/references/investor-outreach-model.py`  | whole file | none     |

**Shared:** the `investor-deck/v2` and `investor-outreach/v2` formats. `write-investor-materials`
writes both files, and `check-lifecycle` checks them and compares them with the business plan.
`validate.py` fails when a copy differs from the canonical file.

## Competitor report page

**Canonical:** `plugins/standalone/ceh-competitor-analysis/skills/analyze-competitor/assets/report-page.html` — whole file

| Copy                                                                                            | Section    | Diverges |
| ----------------------------------------------------------------------------------------------- | ---------- | -------- |
| `plugins/standalone/ceh-competitor-analysis/skills/compare-competitors/assets/report-page.html` | whole file | none     |

**Shared:** the HTML page shell: `render-page.py` takes its `<head>` and CSS for a competitor page
and for the comparison page.

## Competitor page renderer

**Canonical:** `plugins/standalone/ceh-competitor-analysis/skills/analyze-competitor/scripts/render-page.py` — whole file

| Copy                                                                                           | Section    | Diverges |
| ---------------------------------------------------------------------------------------------- | ---------- | -------- |
| `plugins/standalone/ceh-competitor-analysis/skills/compare-competitors/scripts/render-page.py` | whole file | none     |

**Shared:** the script that builds a competitor page from its YAML and the comparison page from
`comparison.md`, with one theme, nav and `<head>` handling. Each skill runs its own copy.

## Docs standard

**Canonical:** `plugins/standalone/ceh-documentation/skills/write-api-reference/references/docs-standard.md` — whole file

| Copy                                                                                                | Section    | Diverges |
| --------------------------------------------------------------------------------------------------- | ---------- | -------- |
| `plugins/standalone/ceh-documentation/skills/write-concept-docs/references/docs-standard.md`        | whole file | none     |
| `plugins/standalone/ceh-documentation/skills/write-guides-and-runbooks/references/docs-standard.md` | whole file | none     |
| `plugins/standalone/ceh-documentation/skills/write-project-docs/references/docs-standard.md`        | whole file | none     |

**Shared:** the one docs format every writing skill follows.

## Usability edit boundary

**Canonical:** `plugins/standalone/ceh-usability/skills/review-error-messages/SKILL.md` — § 5. Apply the rewrites on a yes, last paragraph

| Copy                                                                           | Section                              | Diverges                                                      |
| ------------------------------------------------------------------------------ | ------------------------------------ | ------------------------------------------------------------- |
| `plugins/standalone/ceh-usability/skills/review-interface/SKILL.md`            | § 7. Report and loop, last paragraph | none                                                          |
| `plugins/standalone/ceh-usability/skills/simulate-newcomer-first-run/SKILL.md` | § 7. Loop, last paragraph            | none                                                          |
| `plugins/standalone/ceh-usability/skills/write-plain-language/SKILL.md`        | § Output, last two paragraphs        | also carries "Leave your edits in the working tree" before it |

**Shared:** the paragraph "Report other defects, do not fix them", word for word, in each skill
that edits the target on a yes. `write-plain-language`, a writing skill whose diff the user still
reviews before it lands, also keeps the paragraph "Leave your edits in the working tree" (no
commit, push, or pull request unless asked, and a branch only when the environment requires one
before editing). The review skills commit their fixes as "Review fixes on a yes" says, and the
audit skills carry neither, because an audit no longer edits its target.

## Review lifecycle

**Canonical:** `plugins/standalone/ceh-build-plan/skills/review-build-plan/references/plan-review-schema.md` — § Review lifecycle

| Copy                                                                                                                | Section            | Diverges                                                                                                                                           |
| ------------------------------------------------------------------------------------------------------------------- | ------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| `plugins/standalone/ceh-git-workflow/skills/write-code-review/references/code-review-schema.md`                     | § Review lifecycle | Targets line: the branch, with every `/` replaced by `-`                                                                                           |
| `plugins/standalone/ceh-product-direction/skills/review-business-plan/references/business-plan-review-schema.md`    | § Review lifecycle | Targets line: the fixed target `business-plan-review`. Tick off line: only the next round closes a finding, and the opening says both lines differ |
| `plugins/standalone/ceh-every-session/skills/stress-test-plan/references/stress-test-schema.md`                     | § Review lifecycle | Targets line: the topic, and its open list is the findings                                                                                         |
| `plugins/standalone/ceh-every-session/skills/review-anything/references/general-review-schema.md`                   | § Review lifecycle | Targets line: the subject's path, and a differing `subject` is a new file                                                                          |
| `plugins/standalone/ceh-testing/skills/review-test-suite/references/test-review-schema.md`                          | § Review lifecycle | Targets line: the suite's folder, named as a path                                                                                                  |
| `plugins/standalone/ceh-check-build-against-plan/skills/check-build-against-plan/references/build-review-schema.md` | § Review lifecycle | Targets line: the plan's slug, and each round re-checks every item, so its items are its findings                                                  |

**Shared:** every rule but the lines named under Diverges, word for word: the time-only name, the lookup that
also accepts an older name with a session id, converting an older YAML version in the round
that edits it, the cold round, re-checking open findings, merging a round, and ticking a finding off.

## Review rounds

**Canonical:** `plugins/standalone/ceh-build-plan/skills/review-build-plan/SKILL.md` — § Rounds

| Copy                                                                   | Section  | Diverges                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| ---------------------------------------------------------------------- | -------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `plugins/standalone/ceh-every-session/skills/review-anything/SKILL.md` | § Rounds | Verdict names (Done and Cannot judge for Ready to build and Rethink), the fix checker (`independent-reader`, marked by a `summary` opening "Fix check:", whose brief also holds the kind `review` and the criteria, and which returns its own fenced `yaml` block in the `general-review/v2` keys where the canonical's subagent returns the `plan-review/v4` keys), round 1 as step 3 for step 2, "leave the subject not done" for "set the plan to `status: draft`", and "subject" and "ship" for "plan" and "build" |

**Shared:** the round rule, word for word otherwise: one round on a plain request, at most three on
a request that also asks for the fix or the number the user types, a full cold round 1, blocking
fixes only before a later round, which is a fix check that gets the previous round's blocking
findings and the changed lines but never the review file, a finding the user left out starting no
round, advisory fixes after a passing verdict with no further round, and one question to the owner
after the loop's last round, with the no-owner path and the reason.

## Generic review and audit routing

**Canonical:** `plugins/standalone/ceh-every-session/skills/audit-anything/SKILL.md` — § Procedure step 1

| Copy                                                                   | Section            | Diverges                                                                                                                                                                                                                                                                      |
| ---------------------------------------------------------------------- | ------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `plugins/standalone/ceh-every-session/skills/review-anything/SKILL.md` | § Procedure step 1 | "review" for "audit"; the Done bullet hands over to `audit-anything` and the Not yet bullet holds the owner table of reviews (with the `stress-test-plan` call and the note on security), where the canonical hands over on Not yet and holds the one owner of audits on Done |

**Shared:** the kind is decided from the state of the work first, whichever word the user typed:
the same done and not-yet-done tests, a plan checked against its build taking the state of the
branch holding the build, the retro bullet, the one-line hand-over to the other skill with its
no-loop rule, and only then the owner table of that kind. Security of a codebase is owned by
`audit-codebase-security` in both tables.

## Review fixes on a yes

**Canonical:** `plugins/standalone/ceh-every-session/skills/review-anything/SKILL.md` — § Fixing findings, first paragraph

| Copy                                                                                       | Section           | Diverges                                                                                                                                                                                                      |
| ------------------------------------------------------------------------------------------ | ----------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `plugins/standalone/ceh-usability/skills/review-interface/SKILL.md`                        | § Fixing findings | adds a paragraph: one Blocker per yes, then re-runs the personas that stalled on it, as step 7 says                                                                                                           |
| `plugins/standalone/ceh-usability/skills/simulate-newcomer-first-run/SKILL.md`             | § Fixing findings | same as `review-interface`                                                                                                                                                                                    |
| `plugins/standalone/ceh-usability/skills/review-error-messages/SKILL.md`                   | § Fixing findings | adds a paragraph: every Blocker before any Polish, as step 3 says                                                                                                                                             |
| `plugins/standalone/ceh-testing/skills/review-test-suite/SKILL.md`                         | § Fixing findings | adds a paragraph: blocking findings first, each fix recorded in `fixed` and the finding's `status`                                                                                                            |
| `plugins/standalone/ceh-check-build-against-plan/skills/check-build-against-plan/SKILL.md` | § Fixing findings | adds a paragraph: only Gaps and Deviations whose form the plan states, recorded in the round's `fixed`, and "check and fix" as the yes for all of them, with the closing question after the loop's last round |
| `plugins/standalone/ceh-git-workflow/skills/write-code-review/SKILL.md`                    | § Fixing findings | adds a paragraph: commits on the PR's own branch, and Gate mode keeps its own loop                                                                                                                            |

**Shared:** the closing question once after the report, fixing only the chosen findings directly
with no fix record or plan, a request that itself asks for the change counting as the yes, a
commit on a fitting feature branch or a new fix branch and never on the default branch, no push
and no pull request unless asked, no private workspace text in the commit message, no commit outside
git, the `.agents_workspace/` subject left to
the workspace sync, and no fix with no user present. A skill whose loop has its own order
(blocking first per its rounds, or one Blocker at a time) keeps it and names it here. The first
four copies open the section with the two paragraphs of "Shipped-work test" below.

## Shipped-work test

**Canonical:** `plugins/standalone/ceh-usability/skills/review-interface/SKILL.md` — § Fixing findings, first two paragraphs

| Copy                                                                           | Section                                 | Diverges |
| ------------------------------------------------------------------------------ | --------------------------------------- | -------- |
| `plugins/standalone/ceh-usability/skills/simulate-newcomer-first-run/SKILL.md` | § Fixing findings, first two paragraphs | none     |
| `plugins/standalone/ceh-usability/skills/review-error-messages/SKILL.md`       | § Fixing findings, first two paragraphs | none     |
| `plugins/standalone/ceh-testing/skills/review-test-suite/SKILL.md`             | § Fixing findings, first two paragraphs | none     |

**Shared:** when the reviewed work counts as shipped, how to check it, and that a chosen finding on
shipped work goes to a fix record or a plan before any edit. The state test is the one of "Generic
review and audit routing" above, shortened, per `.claude/rules/decision-review-audit-retro.md`.

## Finding labels and severities

**Canonical:** `plugins/standalone/ceh-every-session/agents/independent-reader.md` — § Output, the "Labels and severities" bullet

| Copy                                                                                              | Section                                    | Diverges |
| ------------------------------------------------------------------------------------------------- | ------------------------------------------ | -------- |
| `plugins/standalone/ceh-every-session/skills/review-anything/references/general-review-schema.md` | § Body, the "Labels and severities" bullet | none     |
| `plugins/standalone/ceh-every-session/skills/audit-anything/references/general-audit-schema.md`   | § Body, the "Labels and severities" bullet | none     |
| `plugins/standalone/ceh-testing/skills/review-test-suite/references/test-review-schema.md`        | § Body, the "Labels and severities" bullet | none     |

**Shared:** the conditions of the review labels `blocking`, `advisory` and `question`, and of the
audit severities `HIGH`, `MEDIUM` and `LOW`, word for word. The usability, security and
exploratory scales keep their own conditions.

## Orchestrator repository root and lock path

**Canonical:** `plugins/standalone/ceh-session-orchestration/scripts/load-orchestrator.py` — `repo_root()` and the `lock` path

| Copy                                                                               | Section                                   | Diverges                                                                                                                |
| ---------------------------------------------------------------------------------- | ----------------------------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| `plugins/standalone/ceh-session-orchestration/scripts/orchestrator-scope-guard.py` | `repo_root()` and `lock_of()` in `main()` | also looks up the lock of each folder above an edited file, and any lock by its `sessionId`                             |
| `plugins/standalone/ceh-session-orchestration/hooks/role-label.tsx`                | `findRole()`                              | reads every lock in the `<temp>/ceh-session-orchestration/` folder and matches its `sessionId` key, not the hashed name |

**Shared:** the nearest folder holding a `.git` entry as the root, and the lock at
`<temp>/ceh-session-orchestration/<sha256 of the normcased root, 16 hex>.json`. The guard reads
the lock the loader writes, so a change to either side alone makes the guard find no lock and
guard nothing. Each hook is a standalone script run with `-I -S`, so the code is duplicated. The
role label, a hooks module, reads the same folder and the lock's `sessionId`, so a change to the
folder or that key makes it show no `orchestrator` label.

In a cloud session the guard writes a lock of its own there, `cloud-<session id>.json`, and knows a
worker by the first words of the start prompt in `orchestrate-cloud-workers`. Change both together:
the `cloud-worker` fixture in `checks/hooks.py` reads the prompt from the skill.

## Worker report and task blocks

**Canonical:** `plugins/standalone/ceh-session-orchestration/skills/orchestrate-worker-sessions/SKILL.md` — steps 4 to 6

| Copy                                                                                     | Section       | Diverges                                                                                                                                                                                                                                                                                                             |
| ---------------------------------------------------------------------------------------- | ------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `plugins/standalone/ceh-session-orchestration/skills/orchestrate-cloud-workers/SKILL.md` | steps 4 and 5 | the report adds `pushed` and `uncommitted`, because a cloud container is deleted at close, and the task drops `commit`, because every worker commits and pushes. Default model, effort and the limit of 5 are stated, because no hook passes the settings on. A landing that stops asks the same land again or close |

**Shared:** the other `kind: report` and `kind: task` keys, the single-quoting rule, the choice of model
and effort, which question each report brings the user, and how the `needs_user` list and its older
text forms are read. Each skill loads alone, so the text is duplicated. `test_worker_report.py`
compares the `needs_user` lines of both start prompts and the orchestration file's template. The form
of a question's three context lines, a quote block with italic labels, is shared too, and the
output style of `ceh-every-session` names it. Handles and event lines are not shared: a cloud
session keeps no orchestration file to store a card in.

## Event words and decision handles

**Canonical:** `plugins/standalone/ceh-session-orchestration/skills/orchestrate-worker-sessions/SKILL.md` — step 6

| Copy                                                                                                                         | Section              | Diverges                                |
| ---------------------------------------------------------------------------------------------------------------------------- | -------------------- | --------------------------------------- |
| `plugins/standalone/ceh-every-session/hooks/event-line.ts`                                                                   | `COLORS` and `PIECE` | adds the color each word is drawn in    |
| `plugins/standalone/ceh-every-session/hooks/take-decisions.ts`                                                               | `QUESTION`           | also reads a plain number and no number |
| `plugins/standalone/ceh-session-orchestration/skills/orchestrate-worker-sessions/references/orchestration-instance-model.py` | `Handle`             | none                                    |

**Shared:** the seven first words of an event line, and the handle form `w<n>.<k>`, both numbers from

1. A word the mod does not know draws uncolored, and a handle it does not read draws as plain text.

## Update protocol

When changing a shared block:

1. Find the canonical file (named at the top of the entry).
2. Edit it first. It is the source of truth for the rule.
3. Propagate the change to every listed copy in the same commit.
4. Update this file if the scope of sharing changes.

Entry shape:

```markdown
## <Shared block name>

**Canonical:** `plugins/standalone/ceh-<plugin>/skills/<skill>/SKILL.md` — § <section>

| Copy                                                      | Section     | Diverges                               |
| --------------------------------------------------------- | ----------- | -------------------------------------- |
| `plugins/standalone/ceh-<plugin>/skills/<skill>/SKILL.md` | § <section> | <what deliberately differs, or "none"> |

**Shared:** <what must stay identical across every copy>.
```

A whole-file entry names every canonical file in full on its Canonical line, and each copy gets
its own row with one full path, Section `whole file` and Diverges `none`. The `copies` check
pairs each row with the canonical file of the same name and fails a row it cannot parse:

```markdown
**Canonical:** whole files, `plugins/standalone/ceh-<plugin>/skills/<skill>/references/<name>-schema.md`

| Copy                                                                               | Section    | Diverges |
| ---------------------------------------------------------------------------------- | ---------- | -------- |
| `plugins/standalone/ceh-<plugin>/skills/<other-skill>/references/<name>-schema.md` | whole file | none     |
```
