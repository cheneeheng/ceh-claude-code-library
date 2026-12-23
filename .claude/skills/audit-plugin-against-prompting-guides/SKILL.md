---
name: audit-plugin-against-prompting-guides
description: >-
  Audit the ceh-* plugins and this repo's own skills against Claude's per-model prompting guides and
  open the results as a draft PR. Trigger on "/audit-plugin-against-prompting-guides", "audit the
  plugins for the new model". User-invoked only: every audit is a billed model call.
argument-hint: "[budget] | [--plugins plugins/standalone/ceh-a ...] [--shared-files-model M --shared-files-effort E] [--pinned-files-model M --pinned-files-effort E] [--apply]"
disable-model-invocation: true
user-invocable: true
compatibility: >-
  Needs python 3, uv 0.4.19+, git, gh (authenticated), and Claude Code v2.1.353+, because an older
  version can lose a report's list of changes. The bundled `/claude-api` skill must stay enabled.
  Without uv neither detect.py nor audit.py starts, and without the rest audit.py errors out.
license: Apache-2.0
---

# Audit plugins against the prompting guides

Run the audit scripts and hand the results over as one draft PR, so the user reviews that PR and
nothing else. The scripts, their arguments, and their state files are in
`${CLAUDE_SKILL_DIR}/README.md`.

`$ARGUMENTS` passes to `audit.py` unchanged. This repo's own skills, `.claude/skills/`, count as one
more plugin: the scripts call it `repo-skills`, and `--plugins .claude` names it.

## Procedure

1. **Budget only.** When `$ARGUMENTS` is `budget`, run
   `python "${CLAUDE_SKILL_DIR}/scripts/context_budget.py"`, reply with its table and the three
   plugins that cost the most, and stop: no model call, no PR. The table shows what each
   plugin's descriptions and context-injecting hooks add to every session, prompt, and subagent.
2. **Detect.** Check the working tree is clean apart from untracked files, then run
   `uv run --script "${CLAUDE_SKILL_DIR}/scripts/detect.py" --write`. It prints JSON. If `stale` is empty
   and `--plugins` was not passed, report "nothing stale" and stop. Otherwise tell the user which
   plugins are stale and how many runs that makes: two per plugin with missing guides (`/doctor`
   plus the shared-files pass), plus one per pinned file with `"stale": true`.
3. **Audit.** Run `uv run --script "${CLAUDE_SKILL_DIR}/scripts/audit.py" $ARGUMENTS` in the
   background and wait for it to exit. Read only
   `.agents_workspace/product/audit/prompting-guide/<date>/SUMMARY.md`. A non-zero exit means a
   plugin errored or failed validation: the summary says which. Carry on to the PR anyway, so the failure
   is reviewed with everything else.
4. **Commit.** On `main`, first run `git switch -c audit/<date>`, because step 5 pushes the current
   branch and an audit reaches `main` only through its PR. Stage
   `${CLAUDE_SKILL_DIR}/assets/known-model-guides.yaml`, `plugins/`, and
   `.claude/prompting-guide-audit.yaml` when it exists. Never stage all of `.claude/`, which may hold
   the user's untracked files. The reports stay in the git-ignored workspace, and the summary rides in the PR body. Commit with
   `chore(prompting-guide-audit): audit reports for <date>` plus the attribution line. If the pre-commit hook reformats files and aborts, stage them again and commit again.
5. **Open the PR.** Chain with `&&`:
   `git push -u origin HEAD && gh pr create --draft --title "chore(prompting-guide-audit): audit <date>" --body-file <body>`.
   `<body>` is a scratch copy of `SUMMARY.md` with the PR attribution line appended.
6. **Reply** in the shape under Output.

## Rules

- Do not read the per-plugin reports into this session. They are large, and the user reviews them
  in the workspace, per Output step 1.
- Do not bump versions or write the changelog. Which edits survive is the user's decision, and the
  summary's reviewer checklist covers both.

## Output

Reply with the PR URL, the summary table, the Run cost total, any errors or validation failures,
and these next steps, trimmed to what the run needs: drop step 3 when no pinned file has proposed
edits, step 4 when the summary has no "Copies to update" table, steps 5 and 6 when no edit was kept.

1. **Review the reports.** Read each
   `.agents_workspace/product/audit/prompting-guide/<date>/<plugin>.md` and check that every kept
   change cites a guide that actually backs it. `<plugin>.doctor.md` is the raw `/doctor` output it
   started from. The summary links the newest report of a plugin audited twice that day.
2. **Keep or drop edits.** With `--apply`, revert the hunks under `plugins/` you reject. Without
   it, apply the ones you keep by hand before merging: `prompting-guide-audit.yaml` already records
   the guides as checked, so the next run will not propose them again. Edits to `repo-skills` are
   always made by hand, with `--apply` too.
3. **Accept or reject the edits to pinned files.** For each accepted file, set
   `edits-accepted-for` to its `runs-on` in the plugin's
   `.claude-plugin/prompting-guide-audit.yaml`, or in `.claude/prompting-guide-audit.yaml` for
   `repo-skills`, laid out as in
   `${CLAUDE_SKILL_DIR}/assets/prompting-guide-audit.template.yaml`. For a rejected one, revert the
   edit and leave the key alone: `edits-proposed-for` stops the same proposal from coming back.
   Then run `uv run --script "${CLAUDE_SKILL_DIR}/scripts/detect.py"`, which refuses a malformed
   file and names the key to fix.
4. **Mirror shared content.** In the same PR, make each change in the summary's "Copies to update"
   table whose edit was kept. No table means no report listed a copy under that heading. For a
   `WARNING` row, take the copies from the report it names.
5. **Bump versions.** Each plugin with a kept edit gets a PATCH bump in both its `plugin.json` and
   `.claude-plugin/marketplace.json`, and its `docs/PLUGIN_VERSIONS.md` row. A plugin whose only
   change is `prompting-guide-audit.yaml` gets none, and `repo-skills` has no version.
6. **Changelog.** Add the PR's entry under the date it was opened, per
   `.claude/rules/decision-changelog-sections.md`, with a `### Plugin versions` table if anything was bumped.
7. **Handle failures.** For an errored plugin or a failed validation, fix the cause, then re-run
   `/audit-plugin-against-prompting-guides --plugins <plugin-path>`. An error saying the reply "has
   no list" means the edits may be in the plugin with no reasons saved: check its diff, or revert it
   before the re-run. A report that looks weak can be re-run with `--shared-files-model opus`.
8. **Verify and merge.** Run `python tools/validate-plugins/validate.py`, optionally
   `claude plugin eval` from a plugin root, tick the PR checklist, mark it ready, and merge with a
   merge commit per the root `CLAUDE.md` "Landing a branch".

## Stop conditions

- Working tree has tracked changes → stop and say so. Do not stash or discard them.
- `gh` is not authenticated or the push fails → report the failure and leave the commit in place.
