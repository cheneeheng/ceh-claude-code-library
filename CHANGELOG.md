# Changelog

This repo has no releases. Every pull request adds its entry under a section headed by the date the
PR was opened, `YYYY-MM-DD`, and PRs opened on the same day share one section. Each plugin keeps its
own [Semantic Versioning](https://semver.org/) version, listed per section under
`### Plugin versions` and tracked in [`docs/PLUGIN_VERSIONS.md`](docs/PLUGIN_VERSIONS.md). Notes
before this repo live in
[agent-skills](https://github.com/cheneeheng/agent-skills/blob/main/CHANGELOG.md).

---

## 2027-01-02

One command now tells you whether a project's product documents are in order. Each skill checks only
the file it opens, so nobody noticed a document that was never written, or two that disagree. Type
`/ceh-product-direction:check-lifecycle`, and a script compares the project with the full lifecycle:
which of the eleven documents are missing, which fail their format check, and where they contradict
each other or lack proof. It changes nothing, suggests no next step and starts no skill. Claude never
starts it by itself. Type `skip` and the names of documents to leave out of one run. It needs uv, and
without it nothing is checked.

The `ceh-product-direction` README now says why that skill's folder holds files other skills also
carry: each skill folder must work when it is copied out alone. The files themselves did not change.

"Review and fix" and "check and fix" now run up to three rounds by themselves, so you no longer type
the number. Each round reports, fixes and looks again, and the loop ends when a round passes. What is
still open after the third is put to you. A number you type replaces the three, and "fix them" after
a report joins the same loop. This covers reviews of a build plan, reviews of other unfinished work,
and the check of a build against its plan, which had no such loop. A request for a review or a check
alone is one round and then a question. A plain review could run a second round by itself before. No
live session has used the new wording yet.

### Plugin versions

| Plugin                         | Version |
| ------------------------------ | ------- |
| `ceh-build-plan`               | 2.1.35  |
| `ceh-check-build-against-plan` | 1.1.41  |
| `ceh-every-session`            | 2.12.3  |
| `ceh-product-direction`        | 2.3.1   |

### Added

- `ceh-product-direction:check-lifecycle`, a skill only you can start, reports which product
  documents are missing, fail their format check or disagree.

### Changed

- `ceh-every-session:whats-next` lists `ceh-product-direction:check-lifecycle` among the skills only
  you can start.
- The `ceh-product-direction` README explains the copied files in the `check-lifecycle` folder and
  that nobody should edit a copy by hand.
- `ceh-build-plan:review-build-plan` and `ceh-every-session:review-anything` run up to three rounds
  on a request to review and fix, and one round on a request to review.
- `ceh-check-build-against-plan:check-build-against-plan` fixes and checks again, up to three rounds,
  on a request to check and fix. Its two-reviewer gate keeps its own rounds in place of that loop.

## 2027-01-01

Text the skills publish no longer gives away what stands in your private `.agents_workspace/`. That
covers commit messages, pull requests, reviews, replies, issues, changelogs, releases, READMEs, docs
pages, blog posts, listings, committed rule and skill files, product documents and backlogs a
repository keeps in a committed place, and the words inside a product. Two skills told the agent to
put the file name of a fix record, which says what the bug was, into the commit message of the
source repository, and nothing said that a figure or quote from the workspace must stay out. The
link is now a time stamp and nothing more, as in `Refs: fix/20261230-123315`, and the record names
the commit, so the link works from both sides. A script checks commit messages only: it refuses a
workspace path, the name of a dated workspace file, and a longer `Refs:` footer. A message that only
names the folder writes it without the slash. The script cannot recognize a private figure, so that
part, and every other text, rests on the written rule. Messages already committed stay as they are.
No live session has used the new wording yet.

Some skills read a workspace file on purpose to write public text, and each now says what may be
carried over. A post or a listing may use the product fields its script prints, in its own words,
and whatever you clear for publishing in that session. A concept page may give the reason behind published behavior,
without naming the private record it comes from. A decision file carries the decision and its
reason, and gives a private source by time stamp, or as `private workspace`.

### Plugin versions

| Plugin                         | Version |
| ------------------------------ | ------- |
| `ceh-blog-and-seo`             | 2.0.36  |
| `ceh-build-plan`               | 2.1.34  |
| `ceh-check-build-against-plan` | 1.1.40  |
| `ceh-codebase-explanation`     | 1.3.42  |
| `ceh-coding-conduct`           | 2.6.1   |
| `ceh-documentation`            | 1.0.27  |
| `ceh-every-session`            | 2.12.1  |
| `ceh-git-workflow`             | 3.0.38  |
| `ceh-product-direction`        | 2.2.16  |
| `ceh-python-library`           | 1.0.9   |
| `ceh-security-audit`           | 1.1.34  |
| `ceh-session-learning`         | 2.0.28  |
| `ceh-session-orchestration`    | 1.1.12  |
| `ceh-testing`                  | 2.0.19  |
| `ceh-usability`                | 2.0.17  |

### Changed

- `ceh-build-plan:implement-from-plan` gives a phase's commit the footer `Refs: plan/<time stamp>`.
- `ceh-coding-conduct:find-root-cause` and `ceh-testing:test-a-bug-fix` add the commit's short hash
  and subject line to the fix record.

### Fixed

- `ceh-git-workflow:commit`, `ceh-git-workflow:pull-request` and `ceh-git-workflow:update-changelog`
  keep workspace file names, figures, quotes and decisions out of what they write.
- `ceh-git-workflow:release` does the same for the tag message and release notes, and
  `ceh-git-workflow:write-code-review` and `ceh-git-workflow:address-review-comments` for what they
  post on a pull request. A review saved in the workspace may still name workspace files.
- 48 more skills that write text others can read hold the same rule, some with what may be carried
  over. `docs/CROSS_REFERENCES.md`, "Private workspace text", says where each copy stands.
- `ceh-every-session:audit-anything` and `ceh-security-audit:audit-codebase-security` no longer tell
  the agent to name the private audit file in a committed rule, plan or backlog row, and the security
  audit describes an unfixed hole in no committed file.
- `ceh-python-library:publish-python-library` lists the source archive before publishing, because
  hatchling packs an `.agents_workspace/` that `.gitignore` does not name.
- `ceh-documentation:write-concept-docs` no longer names a git-ignored design file on a docs page.
- `ceh-session-orchestration` tells each worker to keep private text out of its commits and of the
  pull request text it prepares.
- The message check of `ceh-git-workflow:commit` refuses an `.agents_workspace/` path, and a fix
  record or plan named by more than its time stamp. `--workspace` allows both for a commit inside the
  workspace.
- `ceh-coding-conduct:find-root-cause` and `ceh-testing:test-a-bug-fix` write the time stamp of the
  fix record into the footer, not its file name.

## 2026-12-27

Saving a handoff now asks you about deleting the older ones even when you once said you prefer to
keep files. One session took such a remark, made about something else, as your answer: its first
save did not ask at all, and its second recommended keeping the files. The recommended answer stays
to delete them, because git holds a copy of each file the question names. No live session has used
the new wording yet.

An agent can now set up or update your plugins from one document,
`docs/SET_UP_AND_UPDATE_PLUGINS.md`. Updating had no written steps, and what an update needs beyond
the update command, such as replacing a renamed plugin, stood only in this file, between text that
is not about updating. The document holds the setup rules that stood in the getting-started guide
and the README, the update steps, and a table of only the updates that need an extra step. The agent
replaces a renamed plugin without asking, and asks before it removes one with no replacement or
changes one of your files. The commands were run on scratch installs, one of them upgraded from the
plugins of 2026-12-02. No agent has followed the document yet.

One command before bed now keeps a session working until morning. Type
`/ceh-every-session:go-to-bed`, and the session goes through its open tasks until 08:00, the time
you give, or your next message. It settles a question with a choice that can be undone, defers the
rest, and shows one morning report. Pushes, pull requests and merges wait for you, and a hook refuses
them together with every permission prompt, because an open prompt would hold the session until you
wake. When the 5-hour limit is near, it pauses and goes on after the reset. The weekly limit ends it.
An orchestrator session takes the same command and keeps its workers going. The hook and the timers
are covered by tests, and no real night has run yet.

### Plugin versions

| Plugin                      | Version |
| --------------------------- | ------- |
| `ceh-every-session`         | 2.12.0  |
| `ceh-session-orchestration` | 1.1.11  |

### Added

- `ceh-every-session:go-to-bed`: works through a session's open tasks overnight and leaves one
  morning report. Only you can start it.
- The `night-guard` hook of `ceh-every-session`: during a night run it refuses pushes, pull requests,
  merges, `gh release create` and permission prompts.
- `docs/SET_UP_AND_UPDATE_PLUGINS.md`: how an agent installs or updates the plugins, and which
  updates need an extra step. The `retired-names` check skips it, because it lists every retired
  plugin.

### Changed

- `docs/GETTING_STARTED.md` and the README send an agent to the new document, and the guide gives the
  line to type for an update.
- `ceh-every-session:whats-next` points to the new document when it cannot list the plugins you could
  install.
- `add-plugin-component` and the changelog rule: a change that needs an extra step from users adds a
  row to the table.
- `ceh-every-session:usage-limit-handoff` lets a night run go on after the 5-hour limit resets.
- `ceh-session-orchestration:orchestrate-worker-sessions` has a Night run step: held tasks start,
  worker questions are settled or deferred, and nothing lands until you say so.

### Fixed

- `ceh-every-session:hand-off-session` no longer lets a general wish to keep files answer the
  question about older handoffs or change its recommended option.

## 2026-12-26

A new worktree session on a busy machine no longer ends up with half of its `.agents_workspace`
files. The start hook made the whole copy itself and had to stop after 20 seconds, which is too short
for 1,800 files when the machine is slow, even with one session starting. A background process now
makes the copy and may take up to 10 minutes. A session whose copy is not ready in time is told to
wait, with a command that ends once the copy is whole. No live session has used this yet.

A business plan review now tells Claude to leave a finding open after the plan is edited, and only
the next review round closes it. The text told the session that made the edit to mark the finding
fixed at once, and the format's check refused that, so the next round could not be saved until the
finding was open again. The check is unchanged, and the other reviews still let the session that
makes a fix close its finding. No live review has shown this yet.

An orchestrator in a cloud session no longer waits on a full temp folder before it writes a file
there. Its scope guard looked for a workspace beside every folder above the file, and took 144
seconds on one machine with 5,480 entries in the temp folder. Claude Code stops the hook after 10
seconds. It now looks only beside a git repository, and follows the `.agents_workspace` link in the
path itself. The same look takes 0.01 seconds, and the repo check no longer slows down with the temp
folder. A workspace that is not cloned yet is now recognised only through that link, not by its real
path. No live cloud session has run the new guard yet.

The graph visualizer skill now names its `to-elements.js` helper by the skill's own folder and has
Claude copy it beside the file that uses it. The skill's example required `./scripts/to-elements.js`,
which does not exist in your project. No live session has run the new steps yet.

A stress test of a build plan now marks a question that building cannot start without, so a build
stops on it. The stress test never wrote the words `Blocks building:`, which
`ceh-build-plan:implement-from-plan` stops on, so such a question left in a ready plan would not stop
a build. The gap was found by reading the two skills, and no case of it is recorded. No session has
run the new wording yet.

A decision log entry is now written so that you understand it by itself, without opening the code or
an earlier entry. It may point at a file only for context too large to write out, and the pointer
says what you find there and at which commit. The rule and the entry format moved out of the coding
contract into a skill of their own, `log-decision`, and the contract keeps one line that says when to
call it. Existing entries stay as they are. No session has run the new skill yet, so whether an agent
calls it at the right moment is not known.

### Plugin versions

| Plugin                      | Version |
| --------------------------- | ------- |
| `ceh-coding-conduct`        | 2.6.0   |
| `ceh-every-session`         | 2.11.44 |
| `ceh-git-workflow`          | 3.0.37  |
| `ceh-product-direction`     | 2.2.15  |
| `ceh-session-orchestration` | 1.1.10  |
| `ceh-web-frontend`          | 1.3.16  |

### Added

- `ceh-coding-conduct:log-decision` holds the decision log's entry format, the entry ID rule, and the
  rule that every entry is understood by itself.

### Changed

- `ceh-coding-conduct:agent-coding-contract` says only when to log a decision and calls
  `log-decision` for the rest.
- A subagent with no Skill tool is told to read `log-decision` before it logs a decision.

### Fixed

- `ceh-git-workflow`: `sync-agents-workspace.py` finishes a worktree's workspace copy in a detached
  process when the start hook's time is too short, and tells the session how to wait for it.
- `ceh-product-direction`: the business plan review format's Tick off rule no longer allows a status
  its own check refuses.
- `ceh-session-orchestration`: `orchestrator-scope-guard` no longer resolves a path for every entry
  beside each folder above an edited file.
- `ceh-every-session:stress-test-plan` opens a build-blocking question with `Blocks building:`.
- `ceh-web-frontend`: `visualize-graph-cytoscape` no longer cites bare `scripts/` or `assets/` paths.

## 2026-12-25

A saved review can now keep the story of a finding that was fixed and came back. The review skills
told Claude to reopen such a finding with a note, and the format refused that note. A finding now
keeps two lists, what resolved it and why it was reopened, and the Markdown shows them in time order.
This holds for the plan, code, general, business plan and test reviews. A review saved in the older
version still checks and renders as before, and the next round converts it with every round, status
and note kept. No live review session has used the new versions yet.

Decision log entries that parallel sessions write no longer tangle when git merges their copies of
the log. Every entry opened with the same lines and took the next number, so git kept those lines
once and wove two entries into one, in 31 of the 34 workspace merges replayed. A new entry now has
an ID made of the time and the worker's name, such as `20261224-2320-w190`, and no Type and Mode
lines. Your existing entries stay as they are.

`simulate-newcomer-first-run` and `review-interface` now send each walker the same brief, one YAML
block with fixed keys. Each skill described the inputs in its own words before. In saved test runs
one walker got a brief with no goal, and five were told to answer in another form than the skill
reads. A walker that lacks a goal, a budget or another required input now names it and stops, where
it used to walk without it.

A worker of an orchestrator session now sends its questions as a list, each with the answers it
allows. It sent one free text before, which could hold several questions, and the orchestrator split
it by reading. Each question now reaches you on its own, with its options, you answer them in any
order, and the worker gets all the answers in one task. Reports from workers started before this
change are still read.

A unit test of the workspace sync hook failed on a busy machine and passed on a rerun. It stopped
`git worktree add` after about a second, and a slow git had not made a copy to test by then. It now
stops git only once the checkout has begun. The hook is unchanged. No plugin version changes for this.

The repo check, `validate.py`, ended in a traceback when one command in it passed its time limit,
which happens on a busy machine, and every other result was lost. It now reports that command as a
failure and keeps the rest of the report. No plugin version changes for this.

The prompting-guide audit's `SUMMARY.md` no longer drops a table without a warning. The runs that
propose edits replied in Markdown, and the script found a list only by the exact text of its heading,
so a reworded heading lost the list. Each of those runs now replies with one YAML block the script
checks. A missing or broken block gives a warning row with the reason, and the report keeps the reply
as received. No real audit has run with the new format yet. No plugin version changes for this.

The lines that explain an orchestrator's question no longer blend into its options. About, Example
and Waits on it are now a quote block with italic labels, so they stand apart in the mobile app too,
which loads no mod. The folded replies leave an empty row between these lines and the options, and
still draw a question that a session on an older plugin version wrote. Any session can now add the
same three lines to a question that needs explaining, not only an orchestrator, and they fold under
`About this decision`. No live session has written or drawn the new form yet.

The same `SUMMARY.md` no longer calls an item left to you "not applied" when a later run of the
audit changed its line. The list was written before the runs on the pinned files, those with a
`model:` of their own, and nothing updated it afterwards. Such an item now reads "changed by a later
run", so you know to check the diff. No real audit has shown this yet. No plugin version changes for
this.

When a saved file cannot be checked, for example because uv is missing, Claude is told so in the
words the skills wait for, "the check could not run". The note used other words before, so a skill
had to guess that its own fallback step applied. The evidence report no longer lists a performance
report twice after its move to YAML, where the backup copy of the old Markdown counted as a second
result. A repository audit found both. No live session has shown either fix yet.

A business plan review now reopens the old finding when a fixed gap comes back. Its script added the
gap as a new finding, so the history of one weakness was spread over several entries. The old finding
is now open again with a note that names the round and the gap as that round words it. A gap you
declined to fix stays declined, and a later low score still adds a new finding. No live review has
shown this yet.

The repo check failed on a busy machine although nothing was wrong. It took so long that a test
reading, written at the start, counted as out of date when its test ran, and a slow hook passed a
limit meant for one that hangs. The reading no longer ages, and the limit is now 120 seconds. The
hook tests also ran in four parts of very unequal length. A part that is done now takes over work
from the others, so the check ends sooner. A machine so busy that a hook gives up on its own can still
fail the check. No plugin version changes for this.

### Plugin versions

| Plugin                         | Version |
| ------------------------------ | ------- |
| `ceh-blog-and-seo`             | 2.0.35  |
| `ceh-build-plan`               | 2.1.33  |
| `ceh-check-build-against-plan` | 1.1.39  |
| `ceh-codebase-explanation`     | 1.3.41  |
| `ceh-coding-conduct`           | 2.5.37  |
| `ceh-competitor-analysis`      | 1.2.35  |
| `ceh-documentation`            | 1.0.26  |
| `ceh-every-session`            | 2.11.43 |
| `ceh-git-workflow`             | 3.0.36  |
| `ceh-product-direction`        | 2.2.14  |
| `ceh-python-service`           | 1.1.27  |
| `ceh-security-audit`           | 1.1.33  |
| `ceh-session-learning`         | 2.0.27  |
| `ceh-session-orchestration`    | 1.1.9   |
| `ceh-testing`                  | 2.0.18  |
| `ceh-usability`                | 2.0.16  |

### Added

- `artifact.py convert`, in the 16 plugins that carry the script: rewrites a review of the older
  version in the new one, with every round, finding, status and note kept.
- `tools/validate-plugins`: `test_decision_log_merge.py` merges entries made from the shipped
  template and fails when one does not stay whole.
- `tools/validate-plugins`: `test_worker_report.py` fails when the two start prompts and the
  orchestration file's template give a worker's questions different forms.

### Changed

- `ceh-coding-conduct`: the decision log format is `decision-log/v2`. An existing log gets the new
  `schema:` line with its next entry.
- `ceh-build-plan`, `ceh-git-workflow`, `ceh-product-direction`: the formats are now
  `plan-review/v4`, `code-review/v4` and `business-plan-review/v4`. `resolution` and the new
  `reopened` are lists of notes, and the number of notes must fit the finding's status.
- `ceh-every-session`, `ceh-testing`: the same for `general-review/v2` and `test-review/v2`.
- `ceh-session-orchestration`: `needs_user` in a worker's report is a list of questions, each with 2
  to 4 options, or `none`, in both orchestrator skills. The orchestration file keeps each answer
  until the worker has it.
- `ceh-usability`: give the walker brief of both walkthrough skills one fixed YAML block, which
  `newcomer-simulator` reads by key.
- `ceh-usability`: return `missing_inputs` in place of a walk when a required input is missing.
- `ceh-session-orchestration`: write the three context lines of a question as a quote block with
  italic labels, in both orchestrator skills.
- `ceh-every-session`: the output style allows the context lines on every question that needs
  explaining, named or not. The folded replies fold them and set them apart from the options.

### Fixed

- `ceh-coding-conduct`: two sessions that append to the decision log in parallel no longer take the
  same ID, and their entries stay whole through the merge.
- The five review formats accept a reopened finding with its note, which every one of them refused.
- `tools/validate-plugins/tests/test_workspace_checkpoints.py`: the test of a workspace copy cut off
  by the hook's time limit no longer depends on how fast the machine is.
- `tools/validate-plugins/validate.py`: a command past its time limit fails its own check group, or
  its own hook fixture, and the other results are still reported.
- `tools/validate-plugins/validate.py`: a busy machine no longer fails the hook fixtures of
  `usage-limit-watch.py` or a hook that only runs slowly, and the four hook batches share the work.
- `.claude/skills/audit-plugin-against-prompting-guides`: an edit reply that cannot be read gives a
  warning row in `SUMMARY.md`, where its tables used to go missing.
- `.claude/skills/audit-plugin-against-prompting-guides`: an item left to the owner no longer reads
  "not applied" in `SUMMARY.md` after a pinned-file run changed its line.
- `artifact-render-hook.py`, in the 14 plugins that carry it: the note about a file it could not
  check says "the check could not run", the words the skills wait for.
- `ceh-testing`: `collect.py` of `write-evidence-report` leaves out the `<metric>.v1.md` backup of a
  performance report that moved to YAML.
- `ceh-product-direction`: `add-round.py` of `review-business-plan` reopens the newest fixed finding of
  a lens that scores below 2 again, where it added a new finding.

## 2026-12-24

Two skills now leave their figures and markup to a script. `stress-test-unit-economics` had Claude
work out an 18-month cash series, the break-even month and the sensitivity table in its head, and
nothing checked a figure. `compare-competitors` had Claude write the comparison page as HTML by hand
on every run. A repository audit found both. Claude still chooses the inputs, the bad cases and the
scores.

A competitor's HTML page linked only the pages that existed when it was built, so the first page of
a set never linked the later ones. Each run now rebuilds every page in the folder.

The repository audit of 2026-12-23 found six maintainer docs that no longer matched the repo, and
they are corrected. `docs/IDEAS.md` was 604,767 bytes, too large for an agent to open before it
proposes an idea. Its built ideas moved to `docs/IDEAS_DONE.md`, and both tables lost the padding
that made up most of the size, so the files are now 77 KB and 42 KB. No idea was dropped. The docs
site is now tested and built on the pull request, where a broken page showed only after the merge
before. No plugin version changes for this.

The stack testing skills and three tester agents no longer run the full suite or coverage unless you
ask, as `docs/TESTING_WORKFLOW.md` already said. They name what they did not run instead. The two
pytest skills measure branch coverage, because line coverage hides an untested side of an `if`.

A repository audit found text that a run reads twice and a check whose answer nothing used. Four
plugins and the setup script drop it. What the agents and skills do stays the same.

The artifact check in 14 plugins no longer blocks a project's own files. It took any YAML in a
`product/plan` folder for a build plan, and a `VISION.yaml` in a `product` or `business` folder for
the library's vision, and told Claude to fix it. Outside `.agents_workspace` it now checks such a
file only when the file holds a `schema:` key.

The usage-limit guard of `ceh-every-session` tells a subagent to stop and report to the session that
started it. It looked for the subagent in a field that can name the main session's transcript, and
then told the subagent to write the handoff file itself. The guard also stays on when a setting is
not a number: `CEH_USAGE_LIMIT_THRESHOLD=90%` used to switch it off, and now gives the default with
one message per session.

`/ceh-every-session:whats-next` and `/ceh-every-session:record-project-decisions` no longer assume a
software product in a git repo. In a folder of writing, research or ops work, `whats-next` reads the
README and the latest files, and a tool built for your own use no longer looks unfinished because it
has no business plan.

A plugin's version is now bumped by one command instead of three hand edits, and `validate.py` fails
when a changed plugin's version is not above the one on `main`. Two branches could pick the same
number before, and git merges equal numbers without a conflict. `validate.py` also fails when a skill
or agent has no row in `docs/CATALOG.md`, which only a reviewer could notice until now. No plugin
version changes for this.

`ceh-ag-ui` no longer installs `ceh-ui-design`. Its canvas needs three CSS files of `design-ui`, and
two of its skills loaded that whole skill to get them. The files are now bundled, so the copied
canvas is themed from the start. If you use `design-ui` for other work, install `ceh-ui-design`
yourself.

A conversation with the agent server from `build-ag-ui-agent` could fail for good after one cut-off
reply. When Claude ran out of output tokens in the middle of a tool call, the call stayed in the
history without a result, and the Claude API rejects such a history on every later message.

An AG-UI canvas and its server now each come with a test that is one command, with no browser and no
API key. Until now every `ceh-ag-ui` skill was done only after checks in a browser, or a paid model
run, so an agent without them could not finish or had to write its own test. The browser and paid
checks stay, and the reply names the ones that were not run.

A blog post or a project listing now starts from the project's vision and PRD, not only from a
business plan. A project built for its owner's own use has no business plan, so `draft-post` and
`write-project-listing-text` asked for what the vision and the PRD already said.

A post in your blog's repo now stays in your blog's own format. `edit-post` replaced a published
post's front matter with the plugin's own, so its slug, tags, image and layout were lost, and
`draft-post` wrote new posts the same way. Both also put a YAML file beside the post, and no longer
do. `edit-post` can now also run with nobody there to answer, where it used to stop at its first
question with nothing written.

`plugins/CLAUDE.md` holds only context now. It repeated rules that `.claude/rules/` states, beside
hand-kept lists of skills and scripts that went stale: the list of skills a hook names missed
`orchestrate-worker-sessions`. No plugin version changes for this.

A whole-repository audit found two faults in the repo tools, both fixed. `skills-sync remove` could
delete a skill the user wrote, or a folder outside `.claude/skills/`, because it deleted the named
folder before it looked at its manifest. The home-path check of `validate.py` missed a Windows path
with doubled backslashes and never read TypeScript, JavaScript, CSS or TOML files. The wider check
found no home path in the tree. No plugin version changes for this.

The same audit found two gaps in `validate.py`, both closed. A badly indented frontmatter block
passed every check, although Claude Code cannot read it, because no check ran a YAML parser. A
renamed skill's old name passed in the docs, READMEs, rules and hook scripts, which the name check
did not read. Neither wider check found a fault in the tree. No plugin version changes for this.

`tools/skills-sync` is now one Python script. Its bash, PowerShell and browser versions are gone,
because four versions had to be fixed alike and already behaved differently. Lost with them: syncing
on a machine with no Python, and the browser form. The Python version no longer replaces a skill the
user wrote when the source holds one of the same name. No plugin version changes for this.

`implement-from-plan` no longer marks work built that the build check found unfinished. It set the
plan and its PRD feature to `built` first, ran the check afterwards and never read the verdict. The
check now runs first, when `ceh-check-build-against-plan` is installed, and a `Not yet` leaves the
plan `building` until a rerun reads `Done` or you accept what is left.

The evidence report renders again in a repo with no plan in flight. `write-evidence-report` told the
agent to write a Plan status that the report's own format rejects.

The evidence report also no longer says "all tests pass" beside a suite review with an open blocking
finding. `write-evidence-report` never opened the review that `review-test-suite` saves. Such a
finding is now an open issue of the report, and holds back every claim about the tests.

A testing skill that writes tests is no longer stopped at its first test edit. The test-file guard
of `ceh-testing` did not know `close-test-risk-gaps`, `design-test-cases`, `review-test-suite` or
`ceh-web-frontend:check-visual-parity`, and asked for another skill first.

A product's functional architecture now reaches the build. `write-functional-architecture` handed
its file to the plan skills, and none of them read it. `write-technical-design` and
`write-build-plan` now check it and design and plan from it.

The skills that review, build and check a plan now find it with one command. Each was told to take
the newest plan with a given status, with no command for it, so the agent opened plan files one by
one. `artifact.py list` prints every plan's file, status, creation time and title, newest first.
Every plugin that carries `artifact.py` gets a patch version for it.

A broken plan or `ARCHITECTURE.yaml` no longer passes unseen into five skills that read one. They
had no model to check it with, so a file with a missing or misspelled field was read as if it were
whole.

`review-test-suite` no longer runs into a pytest error on a project without three add-ons. Its
random-order, repeat and parallel runs need `pytest-randomly`, `pytest-repeat` and `pytest-xdist`,
which it did not say and the Python plugins do not install.

Saving a plan, review, audit, retro or other checked file now takes fewer calls. The skills told
Claude to render the readable copy after every save, though the plugin's hook had already done it,
and to run `date` for the file name before opening the template. The hook now does the render alone,
and one command gives the dated path and the template together.

The next version of a product now starts from what the last one proved. Until now no skill that
decides what to build read `EVIDENCE.yaml` or a competitor report, so a step where newcomers got
stuck never became a feature unless you carried it over by hand. Three `ceh-product-direction`
skills now read both when they exist, and you decide what the product gets.

A business plan whose readiness gate drops below 8/8 no longer stays unrendered for a while. A
`ceh-product-direction` specialist lowered the score and left the plan `validated`, which the format
check refuses, so `BUSINESS_PLAN.md` kept showing 8/8 until the status was repaired.

Asking how a product's features connect no longer stops because no feature list exists.
`write-functional-architecture` starts `write-product-requirements`, which drafts `PRD.yaml` and asks
its questions, and then goes on. `docs/STRATEGY.md` now says why a review or check does stop when what
it judges, or judges by, is missing.

Writing a post or a project listing no longer brings your whole business plan into the session.
`draft-post` and `write-project-listing-text` read up to four product files whole to use a few
fields, prices and kill criteria included. A script now checks the files and prints only those
fields. `make-page-crawlable` and `write-llms-txt` ended on a check Claude did by hand, and now end
on a script whose pass and fail lines you can read. The repository audit found all four.

A business plan review now takes its total, verdict and next skills from a script. Claude scores the
seven lenses and writes the reasons, and used to add up the scores, apply the verdict rule and update
the earlier findings by hand. A business plan request also runs fewer checks: the plan was checked and
rendered by the entry skill, by the specialist it called, and by the hook on every write. The
specialist now checks it once, and the hook renders it.

`pull-request` no longer waits for an approval your repository does not require. It asked for one or
two on every pull request, so in a solo repository it could wait for a reviewer who does not exist.
It also reads the name of the default branch instead of assuming `main`.

The three review skills of `ceh-usability` and `review-test-suite` no longer edit shipped work
straight from a review. On a screen or test suite already merged into the default branch, each
finding you choose goes to a fix record or a plan first, as after an audit.

`write-code-review` now takes the bugs from Claude Code's built-in `/code-review` instead of hunting
for them itself, so a review also costs that run. It still judges scope, the spec, security, tests
and design. The text for its panel and two-reviewer modes is read only when a review starts other
agents, which cuts what a plain review reads by about a third.

Three skills of `ceh-git-workflow` now get their facts from a script instead of several git commands
and the model's own arithmetic. This fixes two errors: a period retro dropped commits of its first
and last day, because git reads a bare date as the current time of that day, and a changelog entry
missed a breaking change named only in a commit's footer. The commit skill checks the message before
it commits: 64 of the last 600 subjects in this repository were longer than its own limit of 72
characters. The scripts need `python3`, and without it the skills work by hand as before.

A thread from `repurpose-post` can no longer be saved with a tweet that is too long for X. Claude
was told to measure the tweets with a script it wrote on each run, and nothing checked that it did.
The check that runs on each save now measures them.

A bug report whose cause is unknown now has one skill to start with, `find-root-cause`, which hands
over to `test-a-bug-fix`. Both named a stack trace as their trigger. In the same way,
`document-architecture` no longer claims the choice of a framework, which is the step of
`write-technical-design`, or the phrase "record this decision", which belongs to
`record-project-decisions`.

The skills lose 35 Markdown templates that no run copied. Each sat beside the YAML template of the
same format, from which the readable copy is generated. Every saved file keeps its format and
its look.

The setup script no longer stops when Claude Code prints a warning beside its plugin list. It read
the warning as part of the JSON and reported that the command had failed.

The validator now fails only for what CI fails for. It also checked the build plans in the
git-ignored workspace, which CI never sees, so a stale plan of one machine turned an unrelated
branch red. Those plans have their own command. The validator also checks three tables that were kept
by hand: the environment variables, the plugin dependencies and the lifecycle stages. The
2026-12-23 audit found the first one out of date, and nothing would have caught the next gap. No
plugin version changes for this.

`measure-performance` and `explain-codebase` each leave a fixed step to a script. Claude worked out
the median and spread of ten runs itself, and compared a repository's file list with the finished
document by eye, so a file the document left out could go unnoticed. Both scripts need `python3`,
and without it Claude does the step by hand as before.

The boxes of a folded reply no longer touch each other in a cloud session. The mod of
`ceh-every-session` set no space between them, which shows only outside a terminal: a terminal draws
a border in the middle of its row, so stacked boxes look apart there. A first fix left the Notes box
touching the topic above it, as a cloud session showed, because the two sat in a hidden box of their
own that the space did not reach. The second fix has not yet been seen in a cloud session.

The orchestrator now shows each question once, as a card with a name that never changes. It used to
repeat every waiting worker in full after each report, numbered anew each time, so in a long session
you read the same questions again and `1` could mean a different one. A card is named after its
worker, as in `w182.2`, says what it is about with an example, and is answered with `w182.2: 1`.
Everything else that happens gets one short line that ends with the open cards. `w182.2?` shows a
card again, also in a new session, because the orchestration file now holds it. The folded replies
of `ceh-every-session` color the line and let you press the names.

Each requirement in a PRD now has exactly one outcome. `write-product-requirements` asked for "one
behaviour per requirement", and a converted PRD still held a requirement that promised two things,
where one can be built and the other forgotten. An outcome is one result that one check can pass or
fail, so an "and" in the outcome splits the requirement. AND and OR chain its conditions and do not
split it.

### Plugin versions

| Plugin                         | Version |
| ------------------------------ | ------- |
| `ceh-ag-ui`                    | 1.2.0   |
| `ceh-blog-and-seo`             | 2.0.33  |
| `ceh-build-plan`               | 2.1.31  |
| `ceh-product-direction`        | 2.2.11  |
| `ceh-check-build-against-plan` | 1.1.37  |
| `ceh-codebase-explanation`     | 1.3.39  |
| `ceh-coding-conduct`           | 2.5.34  |
| `ceh-competitor-analysis`      | 1.2.33  |
| `ceh-documentation`            | 1.0.25  |
| `ceh-every-session`            | 2.11.40 |
| `ceh-git-workflow`             | 3.0.34  |
| `ceh-python-library`           | 1.0.8   |
| `ceh-python-service`           | 1.1.26  |
| `ceh-security-audit`           | 1.1.31  |
| `ceh-session-learning`         | 2.0.25  |
| `ceh-session-orchestration`    | 1.1.5   |
| `ceh-testing`                  | 2.0.16  |
| `ceh-ui-design`                | 1.0.25  |
| `ceh-usability`                | 2.0.13  |
| `ceh-web-frontend`             | 1.3.15  |

### Added

- `ceh-product-direction`: `calculate-unit-economics.py` prints the unit model, the cash series by
  month, the lowest balance, the default-alive answer and the sensitivity table from one inputs file.
  It refuses an input with no tag or source, an impossible value, and a bad case that is no worse than
  the base.
- `.claude/skills/add-plugin-component/scripts/bump_version.py <plugin> <major|minor|patch>` writes the
  next version to `plugin.json`, `marketplace.json` and `docs/PLUGIN_VERSIONS.md`, and prints the
  `CHANGELOG.md` row.
- `validate.py`: the `version-bumps` check compares each changed plugin with `origin/main`, for which
  the validate workflow now checks out the full history. The `hygiene` check requires a
  `docs/CATALOG.md` link to every skill and agent.
- `ceh-product-direction`: `add-round.py` adds a round to the saved business plan review from the
  seven lens scores. It sets each earlier finding to open or fixed, and saves nothing when a score or
  a lens is wrong or missing.
- `ceh-ag-ui`: the canvas template has a catalogue test, `bun run test`, which covers every component,
  and the agent server has `test_main.py`, which runs it against a scripted model.
  `add-live-state-panel` and `add-human-approval` each carry a short test for the code they add.
- `ceh-blog-and-seo`: `draft-post` and `write-project-listing-text` read `VISION.yaml` and `PRD.yaml`
  when they exist, and the business plan's go-to-market section for where the audience is. They
  describe a feature as existing only when the PRD marks it `built`, and keep the plan's prices,
  targets and test results out of public text.
- `ceh-blog-and-seo`: `check-page-head.py` fetches a page without running JavaScript and checks its
  title, meta description, canonical link and JSON-LD. `check-llms-txt.py` checks the structure of an
  `llms.txt` and that each link resolves. Both need only `python3`.
- `ceh-build-plan` and `ceh-check-build-against-plan`: `artifact.py list` prints each plan's file,
  status, creation time and title, newest first, with a `--status` filter. `write-build-plan`,
  `review-build-plan`, `implement-from-plan` and `check-build-against-plan` use it to find plans. A
  plan whose status is not a known one is listed as `invalid`, never left out.
- `ceh-build-plan`: `write-technical-design` and `write-build-plan` check and read
  `FUNCTIONAL_ARCHITECTURE.yaml` when it exists. The design carries every state and hand-over in it,
  and a plan covers its feature's cases with phase checks. The PRD wins where the two disagree.
- Every plugin that carries `artifact.py`: `artifact.py new <template> <path>` prints the path with
  the current time in place of `STAMP`, then the template's text. It creates no file.
- `validate.py` has a `doc-tables` check: `docs/ENVIRONMENT_VARIABLES.md` against the variables and
  formats the plugin scripts read, `docs/PLUGIN_DEPENDENCIES.md` against each `plugin.json`, and the
  stage tables of `docs/VISION.md`, `README.md` and `docs/STRATEGY.md` against each other.
- `ceh-session-orchestration`: the orchestration file has an optional `decisions` list on each worker,
  which the file check covers and the Markdown view shows while open. Older files stay valid.
- `ceh-every-session`: the folded replies read a named decision block and fold its explaining lines. A
  press adds its answer to the prompt box and keeps what is there. A one-line reply that opens with
  one of the orchestrator's seven words shows that word in a color, and its names can be pressed.

### Changed

- `ceh-product-direction`: `write-product-requirements` splits a requirement with two outcomes, also
  when it converts an older PRD, and shows one example that is split and one that stays whole. The
  PRD format file says the same, in this plugin and its copies in `ceh-build-plan`,
  `ceh-every-session` and `ceh-blog-and-seo`. Existing PRDs stay valid.
- `ceh-session-orchestration`: `orchestrate-worker-sessions` writes a card once and one line per other
  event. Details such as CI run ids and the merge commit wait for `w182?`. The list of all waiting
  workers, the `Still open:` line and the per-task summary of a finished split request are gone. A
  number alone answers only while one card is open.
- `ceh-every-session`: the output style allows a name in place of a decision block's number, and a few
  explaining lines before its first option.
- `tools/validate-plugins/check_local_plans.py` checks the build plans in the local workspace, in
  place of the `artifact-models` check of `validate.py`. Run it with `uv run --script`.
- `tools/validate-plugins/README.md`: the `references`, `retired-names`, `hygiene` and `templates`
  rows say what the checks do, and `docs/PLUGIN_DEPENDENCIES.md` has column names that fit its cells.
- Every plugin with the artifact hook, except `ceh-session-orchestration`: a skill that saves a YAML
  file runs `artifact.py render` only when the hook says the check could not run, or no `.md`
  appears. A skill whose file name holds the time starts the file with `artifact.py new`, and runs
  `date` only without `uv`.
- `ceh-product-direction`: `stress-test-unit-economics` runs that script and copies its tables. The
  plan's §11 now also holds the cash inputs and the 18 months. Without `uv` it writes the inputs and
  no calculated figure.
- `ceh-product-direction`: `review-business-plan` runs `add-round.py`. `develop-business-plan` leaves
  the check to the specialist, and no business plan skill renders the plan unless the hook could not
  check it or no Markdown appeared. `ceh-blog-and-seo` carries the same text in its two copies of the
  business plan schema.
- `plugins/CLAUDE.md`: the list of scripts a skill may bundle names `review-business-plan`'s
  `scripts/add-round.py`.
- `ceh-competitor-analysis`: `compare-competitors` builds `comparison.html` with `render-page.py`,
  which now also reads `comparison.md`. It refuses a missing section or column, and a score with no
  evidence. A table of more than six competitors splits into panels with your column in each.
- `ceh-python-service`, `ceh-web-frontend`: the unit and integration tester agents no longer repeat
  what their preloaded skills say. `write-pytest-service-tests` now carries the rule to mock every
  external dependency in a unit test.
- `ceh-web-frontend`: the three tester agents no longer run `detect-test-framework.sh`, and the script
  is gone. `run-unit-tests.sh` and `run-e2e.sh` still pick the runner from `package.json`.
- `ceh-blog-and-seo`: `draft-post` and `edit-post` read the six post-type outlines from one shared
  file, `references/post-type-structures.md`, instead of each carrying its own version.
- `ceh-blog-and-seo`: `draft-post` and `write-project-listing-text` read the product files through
  `read-handoff-files.py`, which prints only the fields they use. A claim resting on failed tests is
  now held back too, like one of a stale or unchecked area.
- `ceh-documentation`: a skill that `write-project-docs` calls no longer reads the docs standard again.
- `tools/setup/setup.py` lists a plugin's skills only where a missing tool stops the plugin from being
  installed, the one case that prints them. The `setup-registry` check fails on a list anywhere else.
- `docs/IDEAS.md` keeps the open, on-hold and rejected ideas, and the new `docs/IDEAS_DONE.md` holds
  the built ones. The PR that builds an idea moves its row there.
- `.github/workflows/docs.yml` also runs on a pull request that touches the site's sources. It tests
  and builds the site there, and publishes only from `main`.
- `ceh-ag-ui`: the dependency on `ceh-ui-design` is gone. `build-ag-ui` bundles `global.css` and the
  Meridian and Tidewater `theme.css`, and `add-canvas-component` builds on the canvas's own files.
  The theme check in `add-canvas-component` and `add-live-state-panel` changes two tokens instead of
  swapping in the other theme, which the canvas does not hold.
- `ceh-ag-ui`: each skill is done when its test passes and its browser checks pass or are named in the
  reply as not run.
- `ceh-ui-design`: `design-ui` changes only `theme.css` in a project whose template brings its own
  theme files, such as the `ceh-ag-ui` canvas.
- `ceh-ag-ui`: the worked examples moved from `examples/README.md` to `docs/EXAMPLES.md`, because a
  plugin folder in this repo has no `examples/`.
- `plugins/CLAUDE.md`: its rules on frontmatter scalars, invocation flags and catalog skills moved to
  the matching `.claude/rules/decision-*.md` files. The lists those files or the code already hold
  are gone. `decision-skill-bundled-files.md` now names the template and converter that
  `visualize-graph-cytoscape` keeps, and each script of `ceh-git-workflow`.
- `tools/skills-sync`: only the Python version is left. The bash, PowerShell and browser versions are
  removed.
- `ceh-testing`: `write-evidence-report` gets the newest report per area, its check, figures, open
  issues and the commits since from one script, `collect.py`, instead of finding, checking and
  counting them by hand. Without `uv` it still reads them by hand.
- `ceh-product-direction`: `write-product-requirements`, `write-vision-and-strategy` and
  `find-product-market-fit` read the newest run of `EVIDENCE.yaml` and the `verdict` and `take` of
  each competitor report, each checked first. A finding is a candidate for the owner, and an issue
  that breaks an existing requirement is named as a bug. The plugin's hooks now also check those two
  formats.
- `docs/STRATEGY.md`: the route has a second round, from Prove back to Shape.
- `docs/STRATEGY.md` and `docs/IDEAS.md` name four gaps the repository audit found. The strategy
  lists three as gaps: session retros that nothing reads again, and no skills for upkeep between
  versions or for operating a launched product. Setting up CI for a new repo is a new idea row.
- `ceh-testing`: `test-a-bug-fix` no longer triggers on a stack trace, and points to
  `ceh-coding-conduct:find-root-cause` when the cause is unknown.
- `ceh-codebase-explanation`: `document-architecture` records only decisions the built system
  follows, and no longer repeats what its format file says.
- `ceh-blog-and-seo`, `ceh-build-plan`, `ceh-check-build-against-plan`, `ceh-codebase-explanation`,
  `ceh-coding-conduct`, `ceh-competitor-analysis`, `ceh-every-session`, `ceh-git-workflow`,
  `ceh-product-direction`, `ceh-security-audit`, `ceh-session-learning`, `ceh-testing`,
  `ceh-usability`: the `.template.md` beside a `.template.yaml` of the same format is gone, 35
  files. The format files of these plugins, `ceh-documentation` and `ceh-python-service` no longer
  name it.
- `ceh-testing`: `measure-performance` times a command with `time-command.py`, which discards the
  warm-up runs and prints the median, the lowest and the highest time. It has no pre-approved
  permission, because it runs any command it is given. Other metrics still come from your stack's tool.
- `ceh-codebase-explanation`: `explain-codebase` runs `list-uncovered-files.py`, which prints every
  file that no component, group rule or exclusion covers, and the counts of the Accounting section.
  That section now also lists the group rules and the exclusions.

### Fixed

- `ceh-blog-and-seo`: the format of `repurpose-post` refuses a thread with a tweet over 280
  characters and names the tweet. A URL and `[link]` count as 23, as on X. The closing tweet now
  carries its number like the others.
- `tools/setup/setup.py` reads the JSON of `claude plugin list` from standard output alone.
- `ceh-competitor-analysis`: `render-page.py` also rebuilds the other pages of the folder, each in its
  own theme, so every page links every other and the comparison links each report's page. A page with
  no source, or one that fails its check, stays as it was and is named.
- `docs/STRATEGY.md`: test-suite and usability checks are listed as reviews, a retro and the business
  plan are named `.yaml`, the YAML form is no longer called a trial, `orchestration/` is in the folder
  list, and the gap list names the one open gap.
- `CLAUDE.md`: the Structure tree names `docs.yml` and `docs/starlight/`, and says the prompting-guide
  audit workflow is started by hand.
- `docs/TESTING_WORKFLOW.md`: a `SubagentStart` hook does reach subagents. The preloaded skills are
  the only channel for testing standards, not for every standard.
- `docs/RETRO_WORKFLOW.md`: says which later retro reads each kind of report. It said the next retro
  reads them all, but no skill opens a session retro again.
- The bundled-files rule and `plugins/CLAUDE.md` name `update-changelog`'s `check-semver.py` among
  the allowed scripts, and the three new scripts of `ceh-blog-and-seo`.
- `docs/CROSS_REFERENCES.md`: the kill-switch table lists `load-orchestrator.py` and
  `orchestrator-scope-guard.py`.
- `ceh-python-service`, `ceh-python-library`, `ceh-web-frontend`: the full suite and coverage wait for
  a request in the three stack testing skills and in `pytest-unit-tester`,
  `pytest-integration-tester` and `vitest-unit-tester`. The two pytest coverage commands pass
  `--cov-branch`.
- `ceh-blog-and-seo`, `ceh-build-plan`, `ceh-check-build-against-plan`, `ceh-codebase-explanation`,
  `ceh-coding-conduct`, `ceh-competitor-analysis`, `ceh-every-session`, `ceh-git-workflow`,
  `ceh-product-direction`, `ceh-security-audit`, `ceh-session-learning`,
  `ceh-session-orchestration`, `ceh-testing`, `ceh-usability`: the artifact check skips a plan,
  `EVIDENCE.yaml`, `ARCHITECTURE.yaml`, `VISION.yaml`, `STRATEGY.yaml` or `BUSINESS_PLAN.yaml` that
  lies outside `.agents_workspace` and holds no `schema:` key. A repo that keeps these files in
  another folder is no longer told when one has lost that key.
- `ceh-every-session`: the usage-limit guard knows a subagent by the `agent_id` in the hook's input,
  no longer by the transcript path.
- `ceh-every-session`: the usage-limit guard falls back to its default when
  `CEH_USAGE_LIMIT_THRESHOLD` or `CEH_USAGE_STALE_MINUTES` is not a number, and says so.
- `ceh-every-session`: the folded-replies mod puts one row between its Summary, topic, Notes and
  decision boxes on every surface but the terminal, whose drawing stays the same. The row now also
  stands between a topic and its Notes.
- `docs/ENVIRONMENT_VARIABLES.md` lists `CLAUDE_PLUGIN_ROOT`, and `functional-architecture/v1` among
  the formats `CEH_ARTIFACT_CHECK` covers.
- `ceh-every-session`: `whats-next` takes `VISION.yaml`, `STRATEGY.yaml`, `PRD.yaml` or
  `BUSINESS_PLAN.yaml`, any one of them, as the sign that Shape was reached, no longer the business
  plan alone. `record-project-decisions seed` also reads a brief, outline or style guide, and asks
  about market, stack, hosting, data and authentication only in a software product.
- `ceh-blog-and-seo`: `edit-post` revises a tracked post in its own file and changes only its body,
  title and meta description. `draft-post` writes a new post into a blog repo with the front-matter
  keys the other posts use. A post that already has its YAML is still revised through it.
- `ceh-blog-and-seo`: `edit-post` has a rule for a run with no human. It saves the revision, keeps the
  shape of a draft that needs a full rewrite, and ends with the questions it would have asked.
- `ceh-ag-ui`: the agent server of `build-ag-ui-agent` answers every stored tool call, also when a run
  ends early on `max_tokens`, a refusal, a full context window or a backend tool that raises. The
  examples name Meridian as the default theme, as the skill does.
- `tools/skills-sync`: `remove` deletes only skills its manifest lists, and leaves any other name
  alone with a warning. A name that is a path, such as `../../docs`, is an error and nothing is
  deleted.
- `tools/skills-sync`: `install`, `update` and `add` stop with an error that names the folder when
  they would replace one the manifest does not list, and copy nothing.
- `tools/skills-sync`: the manifest and `.claude/.gitignore` keep LF line endings on Windows. Each
  run turned them into CRLF.
- `tools/validate-plugins`: the `scalars` check parses the frontmatter of every skill, agent, output
  style and `.claude/rules/` file as YAML. It needs `uv` for that, skips it locally without, and
  fails in CI without.
- `tools/validate-plugins`: the `skill-refs` check reads every text file the `hygiene` check reads,
  apart from `CHANGELOG.md`, `docs/IDEAS.md` and `docs/IDEAS_DONE.md`.
- `tools/validate-plugins`: the `hygiene` check finds a home path written with doubled backslashes,
  and it and `retired-names` also read `.ts`, `.tsx`, `.js`, `.cjs`, `.mjs`, `.css` and `.toml` files.
- `ceh-build-plan`: `implement-from-plan` runs the build check before it sets a plan and its PRD
  feature to `built`, and does so only on the verdict `Done` or when you accept the open items.
  Without `ceh-check-build-against-plan` it says the build was not checked against the plan.
- `ceh-build-plan`: `implement-from-plan` starts `write-build-plan` when there is no plan. The
  minimal plan it wrote itself left out two sections the plan format requires, so its first check
  failed.
- `ceh-build-plan`, `ceh-product-direction`: `write-technical-design`, `find-product-market-fit`,
  `write-product-requirements` and `write-vision-and-strategy` check each build plan before they
  read it, and leave out and name one that fails. `write-vision-and-strategy` and
  `review-build-plan` check `ARCHITECTURE.yaml` too, and the second stops when it is broken.
- `ceh-testing`: `review-test-suite` reports a run of check 4 as not run when its pytest add-on is
  missing, with the command that adds it. `test-a-bug-fix` repeats a test with a shell loop where
  `pytest-repeat` is missing.
- `ceh-testing`: the test-file guard accepts `close-test-risk-gaps`, `design-test-cases`,
  `review-test-suite` and `ceh-web-frontend:check-visual-parity` as owners of a test edit.
- `ceh-testing`: `write-evidence-report` lists each open blocking finding of the newest
  `review-test-suite` review under Tests and then makes no Tests claim. It checks a plan against its
  format before it adds the Evidence line, and renders the plan's Markdown itself. The plugin's
  report check now covers build plans too.
- `ceh-testing`: with no plan in flight, `write-evidence-report` writes the Plan area as `passed` with
  the result `none in flight`, where it named a status `artifact.py` rejects.
- `ceh-product-direction`: the five skills that re-score the business plan's gate set `status: draft`
  in the edit that takes it below 8. `test_business_plan_gate.py` covers it.
- `ceh-product-direction`: `write-functional-architecture` starts `write-product-requirements` when
  there is no `PRD.yaml`, instead of stopping.
- `ceh-git-workflow`: `pull-request` reads GitHub's `reviewDecision` to tell whether an approval is
  required, and takes the default branch from `git ls-remote --symref origin HEAD` in every command.
  The hotfix path of `release` asks for the approvals the repository requires instead of one.
- `ceh-git-workflow`: `write-code-review` starts `/code-review` for correctness bugs, and hunts for
  them itself only when that is missing or fails. Panel mode, Gate mode and the subagent return
  blocks moved to `references/subagent-reviews.md`.
- `ceh-git-workflow`: `write-period-retro` runs `collect-period-history.py`, `update-changelog` runs
  `collect-changes.py`, and `commit` runs `check-commit-message.py` before `git commit`. The landing
  commands of `pull-request` stay commands you can see and refuse one by one.
- `ceh-usability`, `ceh-testing`: `review-interface`, `simulate-newcomer-first-run`,
  `review-error-messages` and `review-test-suite` check whether the reviewed work has shipped before
  they fix a finding.

## 2026-12-23

The validator unit tests run in under half the time on Windows: 161 s instead of 352 s for
`python -m unittest discover -s tools/validate-plugins/tests`, measured on one machine. A git or
`uv` call is a process start of about 0.1 s there, and the tests made 1,529 git calls. The
workspace-sync tests now build each class's repositories once and copy them for each test, and the
two model tests start their per-rule checks side by side. No test was removed or skipped. No plugin
version changes for this.

The workspace sync hook of `ceh-git-workflow` starts fewer git processes, so a session waits less for
it on Windows, where each start costs 0.1 to 0.2 s. A Stop with nothing to commit starts three
instead of five in a main checkout, or four when its workspace branch has an upstream. What the hook
commits, merges and pushes is unchanged. Its tests start 607 git processes instead of 945. The whole
validator test run took 185 s and 194 s against 231 s for the old version in the same half hour.

The `tuning.json` files that the old audit skill left in 19 plugins are removed. No script reads
them: what an audit checked now sits in a `prompting-guide-audit.yaml` per plugin. No plugin version
changes for this.

The repo-local `/audit-plugin-against-prompting-guides` skill can now audit this repo's own four
skills in `.claude/skills/`, which it could not see. `--plugins .claude` audits them together in 2
billed runs, and an audit with no `--plugins` includes them when a new guide makes them stale.
`--apply` never edits them, because Claude Code protects `.claude/`: you make the edits you keep by
hand. No plugin version changes for this.

`ceh-build-plan` was audited against Anthropic's current prompting guides, and its skills no longer
contradict each other on plans that must not be built yet. `implement-from-plan` now stops on a
`draft` plan. A blocking review finding on a plan already being built goes under Open as
`Blocks building: ...`, because the format does not let such a plan return to `draft`.

The records of `/audit-plugin-against-prompting-guides` now say what an audit did. Three of the four
audits of 2026-12-22 lost their list of changes, because the script kept only the last answer of a
run. One named a helper model as the auditor. One failed on a validator check that read a file while
git was replacing it. An audit also reports wording it left out of date in other files, which the
`ceh-git-workflow` audit had done in two places.

`ceh-check-build-against-plan` was audited against the same guides. Its two gate reviewers no longer
run at the same time when a phase check uses a database or port both would share, because a clash
there looks like a failing build.

A `ceh-check-build-against-plan` report now keeps what a check found after the findings are fixed.
The skill said to record the final round after a gated fix, which could be read as replacing a
failing item with its fixed state. The fix is noted in the same round, and running the check again
adds a round with the new state.

`ceh-product-direction` was audited against the same guides. Its business-plan format no longer
describes the plan as Markdown in some places and YAML in others, and `run-premortem` saves the plan
before it asks its first question.

`ceh-documentation` was audited against Anthropic's current prompting guides. A full docs run could
stop after its first page set, because each skill it calls was told to end the reply with its results
and nothing after them. The run now says it carries on until the front pages pass and the final
report is written. The other edits remove places where the plugin's skills, their shared standard and
the README contradicted each other.

`ceh-python-library` was audited against the same guides. Its environment skill configured a project
whose tests could not import the library and whose coverage command had no `pytest-cov`. Its
`pyproject.toml` now lists `pytest-cov` and points to the build table that fixes the import.
`publish-python-library` now runs `mypy` and `pytest` before it builds and stops when either fails,
because a published version cannot be taken back. Until now it named both tools and ran neither.

`ceh-competitor-analysis` was audited against Anthropic's current prompting guides, and its text now
matches what its scripts and formats do. It sent layout fixes for a report page to template markup
that `render-page.py` never reads, and told the comparison to drop rows its format calls fixed.

`ceh-codebase-explanation` was audited against the same guides, and four of its skills no longer
contradict themselves or name something that does not exist. In a git worktree, `explain-codebase`
could not add its output file to git's local exclude file, because it used a fixed `.git/` path.

`ceh-testing` was audited against the same guides, and commands it gave that did not do what they
said are fixed. The `git stash` that should remove a bug fix and keep its test also removed the test
when it sat in a tracked file, and the mutation-testing command used an option mutmut 3 does not have.

`ceh-session-learning` was audited against the same guides. `turn-session-into-skill` no longer
refuses a task only because one of its steps asks for confirmation before something irreversible,
which its own rules require.

`ceh-security-audit` was audited against the same guides. The subagents that read the code for a
security audit are now given the skill's safety rules, such as those on secrets and on proving a
finding only locally. They see nothing of the skill, and it did not say to pass those rules on.

`ceh-session-orchestration` was audited against the same guides. The orchestrator now reminds you
that a worker's approval prompt shows in agent view. Its old wording, that a request "may arrive from
the worker", did not say where, although the orchestrator session never shows one.

`ceh-python-service` was audited against the same guides. The query examples in
`write-postgresql-code` read and changed a row by its id alone, so code copied from them could reach
another user's data. They now also match on the owner. The three pytest agents name every file they
created or changed and everything they assumed, because the parent session acts on their report
without seeing the run.

`ceh-every-session` was audited against Anthropic's current prompting guides. Eight of its skills
and both of its agents changed. They delegate a lookup or a read only when it is large enough to pay
off, name their bundled files by full path, and say when they are done.

This repo's own skills in `.claude/skills/` had their first audit against the same guides. Three of
the four changed. `add-plugin-component` sent a new component past registrations that CI then failed
on, and gave two opposite rules for a file that skills of one plugin share. No plugin version
changes for this.

`ceh-web-frontend` was audited against the same guides. `check-visual-parity` told Claude to update
the baseline screenshots twice, which overwrites a difference instead of failing on it, so an
unstable screen passed as stable. The second run now compares. The Cytoscape examples unlocked nodes
before the layout had finished and could give two edges between the same nodes one id. The three
tester agents now carry on past an unclear detail and report what they assumed.

`ceh-usability` was audited against Anthropic's current prompting guides. A walk its simulated
newcomer could not finish, because it was not allowed to run a command or ran out of turns, no longer
counts as a defect of the product. The newcomer also takes one step at a time, since opening several
files at once shows it what a real newcomer has not reached yet.

`ceh-ui-design` was audited against the same guides, and its examples now follow its own rules. The
table example gave its rows a pointer cursor and keyboard focus but nothing to open, and two
examples repeated styling that shadcn's components already carry.

The one-line checks that skills run with `uv run ... python -c` to parse a returned or saved YAML
block now pass `--no-project`. In a folder with a `pyproject.toml`, the old command created `.venv`
and `uv.lock` in the user's project.

Skills in 13 plugins now name their bundled templates, schemas and theme files by the skill's own
folder, `${CLAUDE_SKILL_DIR}`. A bare `assets/...` or `references/...` path could resolve against
your project, where the file does not exist.

The end-to-end and system test runners no longer delete a Docker stack they did not start. Both ended
every run with `docker compose down -v`, so a stack you had started yourself lost its volumes. The
end-to-end runner also refuses a remote URL now when the project has a compose file. Before, any
compose file switched that check off, and the full suite, which writes data, could run against
staging or production.

Two guards let calls through that they exist to stop, found by an audit of the whole repository. The
orchestrator could edit project files and start subagents once its working folder had moved into a
nested repository, such as `.agents_workspace`. On Windows, a `git commit` or `gh pr merge` run
through the PowerShell tool passed the hooks of `ceh-git-workflow` unseen.

### Plugin versions

| Plugin                         | Version |
| ------------------------------ | ------- |
| `ceh-blog-and-seo`             | 2.0.25  |
| `ceh-build-plan`               | 2.1.27  |
| `ceh-product-direction`        | 2.2.4   |
| `ceh-check-build-against-plan` | 1.1.34  |
| `ceh-codebase-explanation`     | 1.3.35  |
| `ceh-coding-conduct`           | 2.5.31  |
| `ceh-competitor-analysis`      | 1.2.29  |
| `ceh-documentation`            | 1.0.22  |
| `ceh-every-session`            | 2.11.33 |
| `ceh-git-workflow`             | 3.0.30  |
| `ceh-python-library`           | 1.0.7   |
| `ceh-python-service`           | 1.1.22  |
| `ceh-security-audit`           | 1.1.28  |
| `ceh-session-learning`         | 2.0.22  |
| `ceh-session-orchestration`    | 1.1.2   |
| `ceh-testing`                  | 2.0.11  |
| `ceh-ui-design`                | 1.0.24  |
| `ceh-usability`                | 2.0.9   |
| `ceh-web-frontend`             | 1.3.13  |

### Added

- `.claude/skills/audit-plugin-against-prompting-guides`: `--plugins .claude` audits the repo-local
  skills as one unit, `repo-skills`, with its state in `.claude/prompting-guide-audit.yaml`.
- `docs/IDEAS.md`: the idea of a plugin that runs this audit in other repositories, and what it
  waits on.
- `.claude/skills/audit-plugin-against-prompting-guides`: `SUMMARY.md` lists the copies to update in
  other files, and every item `/doctor` left to the owner, as applied with its old and new wording or
  not applied with the reason. When applied edits come without that list, it shows a warning instead.
  Its reviewer checklist is printed as tick boxes.

### Changed

- `tools/validate-plugins/tests`: `test_workspace_checkpoints.py` builds each class's git
  repositories once and copies them for each test, which cuts its git calls from 1,529 to 946.
  `test_functional_architecture.py` and `test_prd.py` start the `artifact.py check` of every bad
  file side by side. `tools/validate-plugins/README.md` says what the tests cost on Windows and why.
- `ceh-git-workflow`: `sync-agents-workspace.py` reads the branch, an open merge and a branch's
  commit from git's own files, and asks git only when a file does not answer. It skips calls that
  cannot change anything, such as counting unpushed commits on a branch with no upstream.
  `docs/DESIGN_NOTES.md` says which calls stay and why. Eight new tests in
  `test_workspace_checkpoints.py` cover the states where such a read could differ.
- `ceh-build-plan`: `review-build-plan` reports minor and uncertain findings too, and grades them
  afterwards. The verdict is set again after a finding is dropped, and a plan returns to `ready` once
  nothing blocks it. `review-build-plan` and `write-build-plan` accept a reference that the repo or
  a named `ARCHITECTURE.yaml` entry defines.
- `ceh-build-plan`: `review-build-plan` opens `ARCHITECTURE.yaml` and checks that an entry the plan
  cites is there. A missing one is a finding.
- `ceh-every-session`: `stress-test-plan` looks up a small fact itself and asks each question as a
  decision block. `record-project-decisions` sends a subagent only for skill files past about 400
  lines. `bulk-reader` checks its answer against the question and the file list before it returns,
  and both reader agents make independent calls together.
- `ceh-competitor-analysis`: `analyze-competitor` collects a product's URLs and leaves reading the
  pages to the `competitor-analyst` subagent, so they stay out of the main session.
- `ceh-product-direction`: `run-premortem` asks which failure the user fears most after §12 is saved,
  inside its limit of three questions. `find-product-market-fit` revises the plan after each answer,
  no longer after a small batch.
- `ceh-python-library`: `publish-python-library` runs `uv run mypy .` and `uv run pytest` before
  `uv build`, and stops with the failing command's output when one fails.
- `ceh-documentation`: `write-project-docs` puts a single example in `docs/examples.md` instead of
  folding it into a how-to. `write-guides-and-runbooks` puts settings on their own page when there is
  no reference section. `write-examples` cuts a tour example when its runtime is missing.
- `ceh-web-frontend`: the three tester agents stop only when they cannot go on or the next step is
  risky, name every file and dependency they changed, and finish with a failing test that shows an
  app bug. `web-frontend-reviewer` opens independent files together. `write-sveltekit-code` drops its
  route file table and `write-react-vite-code` its Rules of Hooks line, which Claude already knows.
- `ceh-usability`: `newcomer-simulator` takes one step per turn, and stops at about turn 32 of its 35
  so it can still report. `review-interface` tells each walker whether it may run commands that change
  state. `review-error-messages` and `write-plain-language` say which parts to skip when you write new
  text instead of reviewing what exists.
- `ceh-testing`: with no test runner, `write-test-first` proves the change with one `assert` script
  and says so, and no longer stops. `verify-behavior-preserved` asks for the old-against-new run on
  every refactor, not only risky ones. `design-test-cases` states where a test enters without asking
  first. `explore-app-for-bugs` allows at most 20 actions per charter, the limit its format has.
- `ceh-python-service`: the three pytest agents name every changed file, installed dependency and
  assumption in their report. `pytest-system-tester` keeps working until every scenario is written
  and run, and `pytest-unit-tester` applies its coverage list to every function it was given. Both
  have example reports for a pass, a failure and a run that could not start.
- `.claude/skills/audit-plugin-against-prompting-guides`: needs Claude Code v2.1.353 or later. The
  Run cost table has one row per model when a run used several.
- `ceh-check-build-against-plan`: after a fix, a round keeps its items and verdict as found, and so
  does the plan's Checked entry. The reply gives the result of the rerun checks and says that a
  rerun of the whole check adds the round that can change the verdict.

### Fixed

- `ceh-session-orchestration`: `orchestrator-scope-guard` recognises the orchestrator by the session
  id in any lock, and guards the repository above the edited file whose lock names the session, so a
  moved working folder no longer switches it off for `Edit`, `Write` and `Agent` calls.
- `ceh-git-workflow`: the commit rule of `skill-started-guard` and the hook that records a
  `gh pr merge` also run for the PowerShell tool. The commit rule also finds a `git commit` after
  `{`, as in `if ($?) { git commit }`, which is how Windows PowerShell 5.1 chains commands.
- `ceh-build-plan`, `ceh-check-build-against-plan`, `ceh-codebase-explanation`, `ceh-coding-conduct`,
  `ceh-competitor-analysis`, `ceh-git-workflow`, `ceh-product-direction`, `ceh-security-audit`,
  `ceh-session-learning`, `ceh-testing`, `ceh-ui-design`, `ceh-usability`, `ceh-web-frontend`: a
  skill that tells the model to open, copy or run a bundled `assets/` or `references/` file now cites
  it as `${CLAUDE_SKILL_DIR}/...`.
- `ceh-build-plan`, `ceh-coding-conduct`, `ceh-competitor-analysis`, `ceh-every-session`,
  `ceh-git-workflow`, `ceh-session-learning`: the `uv run ... python -c` YAML checks pass
  `--no-project`, so they no longer create `.venv` and `uv.lock` in a Python project.
- `.claude/skills/audit-plugin-against-prompting-guides`: a report keeps the answers of every turn,
  so its list of changes is no longer lost, and applied edits with no list fail the plugin. The state
  file names the model that was asked for, not the one that wrote the most. The `ceh-build-plan`
  state file is corrected from `haiku-5-5` to `opus-5-6`.
- `.claude/skills/audit-plugin-against-prompting-guides`: `SUMMARY.md` no longer drops a list of
  copies to update, or of items left to the owner, that has a sentence before its first bullet. The
  `ceh-every-session` audit of 2026-12-23 lost 32 copies this way. A section with no bullet and more
  than "None.", or with a numbered list or a table, now shows as a `WARNING` row.
- `tools/validate-plugins`: the `hooks` check no longer crashes on Windows when it reads the decision
  log while a merge replaces it.
- `ceh-session-learning`: the session retro format describes the `dropped` status, which its template
  and model already allowed.
- `ceh-every-session`: skills cite their templates and schemas through `${CLAUDE_SKILL_DIR}`,
  `delegate-bulk-reads` names the subagent as `ceh-every-session:bulk-reader`, and `hand-off-session`
  and `whats-next` say how to read an old `.md` handoff instead of "read as before".
- `ceh-competitor-analysis`: `analyze-competitor` sends a CSS fix to the page template and a markup
  fix to `render-page.py`, names the parts the HTML page leaves out, uses only the evidence labels
  "claimed" and "unverified", and no longer names the `MultiEdit` tool. `compare-competitors` keeps
  the seven fixed "At a glance" rows.
- `docs/CROSS_REFERENCES.md`, `plugins/CLAUDE.md`: say that `render-page.py` takes only the `<head>`
  and CSS from `report-page.html`.
- `ceh-codebase-explanation`: `explain-codebase` finds git's exclude file in a worktree too, records
  the repo kind and the mode in places its template has, and counts excluded files the same way
  everywhere. `document-architecture` renders the Markdown before the diagrams that are read from it,
  and may save where the repo's `CLAUDE.md` says. `explain-until-understood` no longer stops on a
  stale `.md` that a render repairs. The `maintain-glossary` description names `GLOSSARY.yaml`, the
  file it writes.
- `ceh-check-build-against-plan`: the brief for each gate reviewer says what the skill-folder
  variable stands for, which a reviewer reading `SKILL.md` by path gets unfilled. The check of a
  reviewer's block no longer creates `.venv` and `uv.lock` in the user's project. The README and
  design notes say the artifact check covers saved build reports too, not only plans.
- `ceh-product-direction`: the business-plan schema names the YAML as the source of the Markdown and
  the HTML, and gives `pmf_gate` as an integer. `develop-business-plan` lists the edits it really
  makes. `write-investor-materials` takes unit economics from §08, where the plan keeps them, and
  `find-product-market-fit` points to §09 for the channel.
- `ceh-blog-and-seo`: the copies of the business-plan schema in `draft-post` and
  `write-project-listing-text` carry the same corrections.
- `ceh-documentation`: `write-project-docs` continues past each delegated skill's results, and its
  check of them no longer creates `.venv` and `uv.lock` in a Python project. `write-concept-docs`
  looks for `ARCHITECTURE.yaml` in `.agents_workspace/product/`, or where `CLAUDE.md` says, and does
  not link to it when git ignores it. The README lists every need for uv and the network.
- `ceh-ui-design`: `design-ui` gives one smallest label size for diagrams, 11px, where `SKILL.md`
  said 12px and the worked CSS 11px. Its design answers belong in the final reply, no longer in the
  final reply only. The table example opens a row on click and Enter, and the button and textarea
  examples keep only the classes that differ from shadcn's. The design notes no longer name a shape
  table the skill does not have.
- `ceh-testing`: `test-a-bug-fix` stashes only the fixed source files and names Vitest's real repeat
  option. `review-test-suite` runs mutmut 3 on the changed modules, its example findings quote their
  line, and report-only mode no longer needs check 2 to be done. `verify-behavior-preserved` sets its
  path variable again after the refactor. The evidence format says when a `v1` file moves to `v2`,
  and the test-file guard no longer names `write-test-first` for every kind of test work.
- `ceh-blog-and-seo`: the copies of the evidence format in `draft-post` and
  `write-project-listing-text` carry the same correction.
- `ceh-git-workflow`: its skill-started guard gives the same message as the `ceh-testing` one, and
  asks for the listed skill that fits the work instead of always naming the first.
- `ceh-git-workflow`: the period retro template says that `status_detail` can name the user decision
  an open issue waits on, as `write-period-retro` already asked for.
- `ceh-session-learning`: `turn-session-into-skill` names the session's transcript by its real id.
  `diagnose-session` counts a symptom as done with a hypothesis when no transcript line can be cited,
  and masks secrets as `<secret>` in the shareable copy too. The session retro format explains its
  `session` key without pointing to an older version. `transcript-analyst` states as fact only what a
  line it read shows, and lists a check it could not run under `not_read`.
- `ceh-security-audit`: `audit-codebase-security` first saves a report with every key filled, because
  the report check rejects one holding only the attack surface. The brief for each subagent also
  carries the row format, what to look for, and whether the user allowed network use. The report is
  fixed once the findings are merged, no longer at its first render.
- `ceh-security-audit`, `ceh-codebase-explanation`: the README says which hook needs uv and that both
  need `python3`, which its table of needs now lists.
- `ceh-session-orchestration`: the orchestration file's format says to fill in the orchestrator's
  session id when the file is created, as `orchestrate-worker-sessions` already did. The worker's
  start prompt gives the reason for its 50-minute limit on waiting inside one turn, and a pointer in
  the workspace-merge steps names the right list item.
- `ceh-python-service`: the examples in `write-postgresql-code` match on the owner, and the update
  raises when no row matched. That skill no longer says Alembic does not support asyncpg.
  `write-fastapi-endpoints` logs each request at `DEBUG`, as its own rule says.
  `write-pytest-service-tests` puts `test_<what>_<expected_behavior>` on functions, not files, marks
  its integration example `integration`, checks the stored values, names `pytest-cov` for its coverage
  command, and types its examples, which `mypy` in strict mode asks for.
  `configure-python-service-env` lists `pytest-cov`, `pytest-mock` and `pip-audit` as dev
  dependencies. The sample review of `python-service-reviewer` no longer dismisses a finding as style
  only. The design notes say `write-pytest-service-tests` loads only on a matching file.
- `ceh-python-library`: `configure-python-library-env` lists the `dev` dependencies and points to the
  `[build-system]` table. `write-pytest-library-tests` applies its naming pattern to test functions,
  not files, and its examples have the import and return types they lacked. `publish-python-library`
  no longer gives two rules for a bump that is unclear between MINOR and MAJOR: it asks. The README
  says the test skill loads only on test files.
- `.claude/skills/add-plugin-component`: names four more places a new component is registered:
  `setup.py`, the description budget, the hook fixtures and the `whats-next` table. It no longer
  says that skills of one plugin share a file at the plugin root, which `validate.py` rejects, and
  it says when the task is done. The skill template gives the same rule for `references/`.
- `.claude/skills/evaluate-plugin`: a negative `Δ` no longer leads to a re-run with another judge
  model, whose scores do not compare with the earlier ones.
- `.claude/skills/audit-plugin-against-prompting-guides`: on `main`, the skill switches to
  `audit/<date>` before it commits, so its push cannot reach `main` without a PR.
- `tools/validate-plugins/README.md`: no longer lists `references/` at a plugin root as a path the
  validator accepts.
- `ceh-web-frontend`: `check-visual-parity` puts the theme in each screenshot name and clears the
  untracked files that stop git from removing the worktree. `make-ui-accessible` gives the WCAG
  large-text sizes, 24px or bold 18.67px. `configure-bun-vite-env` installs the ESLint plugins its
  config imports. `write-sveltekit-code` shows the user a mapped error message, not the server's.
  `visualize-graph-cytoscape` uses one highlight class and one minimum label size throughout, and its
  Vue and Svelte examples update the graph in place, the Svelte one with Svelte 5 runes.
- `ceh-usability`: `simulate-newcomer-first-run` and `review-interface` list a command the walker was
  not allowed to run under `not_covered`, and say when a run is finished even if its gate fails.
  `simulate-newcomer-first-run` gives the walker a page's text, not a URL it cannot open.
  `review-error-messages` no longer asks for a password or token to be quoted back in the message.
- `ceh-web-frontend`, `ceh-python-service`: `run-e2e.sh` and `run-system-tests.sh` run
  `docker compose down -v` only on a stack the run started. A stack that has containers before the
  run, running or stopped, stays up with its volumes. A start of `run-e2e.sh` that fails halfway is
  now torn down.
- `ceh-web-frontend`: `run-e2e.sh test` refuses a URL that is not `localhost` or `127.0.0.1` when a
  compose file exists too, and before it starts the stack. With no `E2E_BASE_URL` or `BASE_URL` set,
  it checks the `baseURL` lines of the Playwright or Cypress config the same way.

## 2026-12-22

A worker's report now brings at most one question about its worker. Until now each report asked
twice: accept or reject the work, then land, keep or close the worker. In one session's transcript
those questions took 676 words over eight decision blocks, every verdict was accept, and nothing
used the verdict. The question now depends on the report: land or close, try again or close, next
task or close, or only the report's own question. To change something, you type it instead. A
finished worker with no question and nothing to land is closed without asking, and the orchestrator
says so.

Close now does what keep did, without holding a slot: the branch stays, and a new task wakes the
worker with its conversation. A worker has five states instead of eight: working, waiting for you,
landing, closed and lost. A landing step that comes back blocked now shows as waiting for you, where
the file's Markdown view showed it as landing and hid its question. Closing a worker, or sending it
a change, now also calls off its queued landings, so a later branch of a split cannot land after
you closed the worker. Orchestration files from earlier versions stay readable.

Idle compaction no longer compacts a second time right after another compaction. When Claude Code's
own idle compaction or `/compact` had just run, the session reported no size until the next
response, so the plugin used the size of the last turn and compacted the summary again. In one
orchestrator session that took 41 seconds and freed nothing. Claude Code's own idle compaction stays
on.

A landing by the orchestrator now ticks the pull request's "All CI checks pass" box. Only the
`pull-request` skill ticked it, and a landing never loads that skill, so merged pull requests such as
#570 showed it empty. An orchestrator that restarts under the same name now asks for the reports it
missed. Until now it messaged only workers that reported to another name.

A worktree's `.agents_workspace` copy that was cut off partway can no longer delete files in the main
workspace. On a busy machine Claude Code stopped the start hook at its 30 s limit while git was still
writing the copy. Git then showed every file not yet written as deleted, and only a leftover
`index.lock` kept the hook from committing that. Once someone removed the lock, the hook committed
and merged the deletion of 205 files on 2026-12-20. The hook now stops the copy itself at 20 s, so it
can still tell the session. It commits and merges nothing from a half-made copy, and it finishes the
copy at the end of a later turn or at the next start. It also writes the copy with eight checkout
workers, which was about 2 to 3 times faster in most measured runs.

One validator check, the checkpoint fixture for a long commit subject, now queues 3 pull requests
instead of 12. The sync hook gives its `gh` calls 12 seconds per run and leaves the rest for the
next one, while the fixture expected a single run to clear them all. It failed once that way. The
hook is unchanged, and no plugin version changes for this.

The repo-local `evaluate-plugin` skill matches Claude Code's current evaluation tools again. An
audit found 37 places where it did not, and some of them spent money for nothing. On native Windows,
skill-creator's description loop waits on a pipe in a way Windows does not support, so it scores
every query as not triggered after paying for it. The skill now stops before that and tunes the
description by hand against the trigger cases, which do work there. The hill-climb script also
deleted a finished round and paid for it again on every relaunch. No plugin version changes for
this.

A skill that only reads or edits a file format no longer carries that format's template. A template
is used only to start a new file, so 88 of the 95 registered copies were files to keep in step that
nothing opened. Each such skill keeps the format's schema and, for a YAML format, its model, which
is what checks a file. The 7 copies left are the ones the `SKILL.md` beside them names.

The repo-local `/model-audit` skill is now `/audit-plugin-against-prompting-guides`, because the old
name read as if it audited models. Its settings, flags, prompts and reports now say shared files (no
`model:` of their own) and pinned files (one fixed `model:`), which its README defines. What an audit
checked now sits in a `prompting-guide-audit.yaml` per plugin, checked before any billed call. The
old `tuning.json` files stay in place but nothing reads them, so every plugin counts as never
audited, and auditing all 20 takes 49 billed runs. No plugin version changes for this.

`ceh-session-orchestration` now works in a Claude Code cloud session. There `claude --bg --worktree`
stops at "Workspace not trusted", and the plugin's start hook would have made every cloud session,
the workers included, an orchestrator that may not edit files. A new skill,
`orchestrate-cloud-workers`, starts each worker as a cloud session of its own when you say
"orchestrate this". The worker pushes its branch and reports back, and the pull request and merge wait
for you to type land. A trial started, reopened and closed real workers this way. Landing uses the
GitHub REST API and has not been run end to end yet.

A PRD now numbers its requirements and acceptance items, and each acceptance item names the
requirements it checks: `A2 (R3, test). Given ..., when ..., then ...`. The check refuses a
requirement no item names. A number alone does not prove that an item checks all of what a
requirement says, so `write-product-requirements` also lists, in its reply, which case checks each
condition and each option of every requirement it added or changed. The format is `prd/v2`. A
`prd/v1` file is no longer checked, and its `PRD.md` no longer rendered, until
`write-product-requirements` converts it, which it does the next time it changes the file. Update
`ceh-product-direction`, `ceh-build-plan` and `ceh-every-session` together, because all three read
the format.

`ceh-blog-and-seo` was audited against Anthropic's current prompting guides, and all 12 edits were
kept. Most fix places where a skill contradicted itself. `edit-post` told the model to infer missing
details and push them into the text, although the post speaks as its author, and `repurpose-post`
asked every format to deliver the post's value while its newsletter blurb must hold the key insight
back.

`ceh-coding-conduct` was audited against the prompting guides of the models in use, now including
Fable 5.2, Opus 5.6 and Sonnet 5.6. The contract no longer asks for narrated steps on a trivial task,
and it says when a subagent is worth its cost. `write-less-code` now builds all of what was asked, in
its simplest form, where it used to ship a smaller version and question the rest.

`ceh-git-workflow` was checked against Claude's current prompting guides, and all 17 proposed edits
were kept. Most close a gap between two skills. `release` starts `pull-request` to land the bump,
and `pull-request` used to stop on any branch with a version bump and send it back to `release`. It
now carries on when `release` started it. `release` also starts the `commit` skill where it only
said to commit.

### Plugin versions

| Plugin                         | Version |
| ------------------------------ | ------- |
| `ceh-blog-and-seo`             | 2.0.23  |
| `ceh-build-plan`               | 2.1.23  |
| `ceh-check-build-against-plan` | 1.1.31  |
| `ceh-codebase-explanation`     | 1.3.32  |
| `ceh-coding-conduct`           | 2.5.29  |
| `ceh-competitor-analysis`      | 1.2.26  |
| `ceh-documentation`            | 1.0.21  |
| `ceh-every-session`            | 2.11.31 |
| `ceh-git-workflow`             | 3.0.24  |
| `ceh-product-direction`        | 2.2.2   |
| `ceh-python-service`           | 1.1.20  |
| `ceh-security-audit`           | 1.1.26  |
| `ceh-session-orchestration`    | 1.1.0   |
| `ceh-testing`                  | 2.0.9   |
| `ceh-usability`                | 2.0.7   |

### Added

- `ceh-session-orchestration`: the `orchestrate-cloud-workers` skill, and
  `decision-cloud-worker-push.md` for what a cloud worker of this repository may push.
- `.claude/skills/evaluate-plugin`: `claude plugin test` for mods, `--disallow-tools`, and mock
  replays, plus a `README.md` for a person, with the Windows limits and the commands that would
  settle what is still unverified.

### Changed

- `ceh-session-orchestration`: `load-orchestrator` does nothing when `CLAUDE_CODE_REMOTE` is `true`, so a
  cloud session becomes an orchestrator only when you ask. From then on `orchestrator-scope-guard`
  denies its edits and subagents there too, apart from a handoff, the decision log and the backlog.
- `ceh-product-direction`: `PRD.yaml` is `prd/v2`, with numbered requirements and acceptance items in
  fixed sentence forms, a comment at its top that explains them, and a coverage list in the reply.
  `write-product-requirements` converts a `prd/v1` file and leaves it `draft` until you confirm it. Until
  then the file is not checked. Update the three plugins together.
- `ceh-build-plan` and `ceh-every-session`: read `prd/v2`.
- `ceh-git-workflow`: `release`, `update-changelog` and `update-readme` say when they are done,
  `update-changelog` takes the version from the skill that called it, and the two-reviewer gate of
  `write-code-review` keeps to five blocking comments and names the rest in its summary. Its example
  comments now quote the code they are about.
- `ceh-product-direction`: the rendered `FUNCTIONAL_ARCHITECTURE.md` opens with a sentence per
  section, shows a twin as what differs from the other feature, gives a question to the user its
  tables of kinds and answers, and turns `§[an item's name]` into that section's number. The format
  stays `functional-architecture/v1`. A file written before today needs `product`, and its
  `questions` list moves into the item that is a question.
- `ceh-session-orchestration`: `orchestrate-worker-sessions` asks one short question per waiting
  worker. `accept w<n>`, `reject w<n>` and `keep w<n>` are gone, and typing one changes nothing. A
  closed worker takes new tasks. A task's status is `sent`, `reported` or `answered`, and
  `docs/WORKER_STATES.md` and the README describe the five states.
- `.claude/skills/evaluate-plugin`: needs Claude Code v2.1.299 or later, pins the model and the judge
  model in every paid run, and records both in the report. On native Windows it tunes a description
  by hand and never starts skill-creator's loop, which `decision-evaluation.md` now also says.
- 13 plugins (all in the table above except `ceh-git-workflow` and `ceh-session-orchestration`): the
  schemas of 19 formats name their template by file name, not by a path, and say which skill holds
  it. The schemas of the build plan, the business plan and the handoff no longer call a new file a
  copy of the older Markdown template. The 88 template copies that the `SKILL.md` beside them does
  not name are gone, and `decision-output-templates.md` states the rule.
- Validator: the `templates` check fails on a template several skills hold when one of their
  `SKILL.md` files does not name it. The `artifact-models` check accepts a model in a skill without
  the template, as long as some skill holds it.
- `.claude/skills/audit-plugin-against-prompting-guides`, formerly `model-audit`, with its workflow
  and `tools/` pointer: `--model` and `--effort` are now `--shared-files-model` and
  `--shared-files-effort`, and `--tune-model` and `--tune-effort` are `--pinned-files-model` and
  `--pinned-files-effort`. The three settings files are YAML, the scripts need uv 0.4.19 or later, and reports go to
  `product/audit/prompting-guide/<date>/`. `decision-output-templates.md` now lets a YAML file that
  only scripts read go without generated Markdown.
- `ceh-blog-and-seo`: `repurpose-post` measures each tweet's length with a script, not by eye.
  `edit-post` applies its padding test to every section of a very long draft. `write-llms-txt`,
  `write-project-listing-text` and `draft-post` lose a sentence or rule that added nothing or
  repeated another. `prompting-guide-audit.yaml` records the guides checked.
- `ceh-coding-conduct`: `agent-coding-contract` delegates only sizeable independent subtasks, and asks
  for a report of what ran instead of listing what not to claim. `write-less-code` writes the one
  check for non-trivial logic as part of the change, and no longer caps the closing note at three
  lines. `shrink-diff` says when its pass is done.

### Fixed

- `ceh-coding-conduct`: the subagent start hook skips `independent-reader`, a read-only agent, as it
  already did the other read-only agents.
- `ceh-blog-and-seo`: `edit-post` takes a missing detail only from the draft, earlier posts or the
  author, and never invents one. `draft-post` says where its questions go when the interview is
  skipped, and interviews when notes are genuinely incomplete. `repurpose-post` exempts the
  newsletter blurb from delivering the post's value. The `compatibility` text of `draft-post` and
  `edit-post` names every file their script checks and renders.
- `ceh-session-orchestration`: the Markdown view shows a blocked, failed or questioning landing
  step as waiting for you. A close, a stopped landing or a typed change deletes the worker's queued
  landings, and a close or change also stops a running one before its merge. A worker closed while
  it prepares a landing no longer blocks later landings once it wakes. A session that ends right
  after a merge no longer offers to land the merged branch again. A command the permission check
  refuses now pauses the landing instead of ending it. A new orchestrator session no longer pushes on
  a land word given in an earlier one, or resumes a worker you closed.
- `ceh-session-orchestration`: idle compaction compacts nothing while the session's size is unknown,
  and another compaction of the main conversation cancels its timer until the next turn ends.
- `ceh-session-orchestration`: a landing ticks the CI box once CI is green, before the merge. An
  orchestrator that loads again under the same name subscribes to each worker with a task out, and
  asks for the report of one that is not working.
- `ceh-git-workflow`: workspace sync refuses to commit or merge from a workspace copy whose checkout
  was cut off, tells the session, and finishes the copy later. Files that are missing or cut short
  are restored, and files a worker wrote stay. When a commit made in such a copy changed or deleted
  older files, or a file there lacks committed lines, the copy stays held and the session is told
  which files to check. A main checkout holds back such a branch, also after its worktree was
  removed, and says so at session start.
- Validator: the hook fixture for a checkpoint subject over 72 characters queues fewer pull requests,
  so a slow machine is much less likely to fail it.
- `.claude/skills/evaluate-plugin/scripts/plugin_eval_round.py`: a relaunch no longer deletes and
  repays a finished round unless `--rerun` is passed. A run that a mock aborted counts as a fail, a
  run whose judge the cost ceiling skipped stays out of the score, and every row carries its full
  cost. `--timeout-s` interrupts the eval instead of killing it, and `summary.json` names its target
  in the hill-climb guide's terms.
- `.claude/skills/evaluate-plugin`: grader rules that could never pass, a ceiling that left out some
  costs, a noise floor too low for a before and after, and a result step that ignored partial,
  aborted and skipped runs.
- `.claude/skills/audit-plugin-against-prompting-guides`: a failed run no longer throws away the
  finished passes before it, an unusable settings file stops the audit before anything is billed, and
  a second audit of a plugin on one day keeps the first reports. The workflow uploads its reports,
  and stops before billing when that day's audit branch already exists.

## 2026-12-21

Saving a handoff now takes care of the older ones. Load reads only the newest handoff, so an item
left open in an older file was never seen again, and old files piled up until someone asked for a
cleanup. A save now copies every older open item, unfinished in-flight entry and pending decision
into the new handoff, unless it can name what settled it, and notes which handoff each came from.
Then it asks once whether to delete the older files. It offers only files git holds a committed
copy of, and deletes nothing when no user is present, in a worker session, or at the usage limit.
This is a step in the skill and not a hook, because a hook cannot judge whether an item is settled.

### Plugin versions

| Plugin              | Version |
| ------------------- | ------- |
| `ceh-every-session` | 2.11.29 |

### Changed

- `ceh-every-session`: `hand-off-session` save carries the open work of older handoffs into the new
  one, then asks once before it deletes the older files. A save with `--file` does neither.

## 2026-12-19

The orchestrator now writes its "Picking one starts a worker on <model>, <effort> effort." line
before its decision blocks. The standard said to add the line under the decision, and a model put
it after the last option instead. The folded-replies mod rejects any text after the last block, so
that one line turned both decisions of the reply back into plain text with nothing to pick. The
standard now says plain text before the first block, never after the last option. The mod stays
as it is. Every other line the standard could place after a reply's decision blocks follows the
same rule: the note that a split request is complete now opens the reply, a landing in progress
comes before the items that hold decision blocks, a resumed session names its queued tasks before
the list of waiting workers, and the "Later, type ..." sentence after a keep or a close and a
close's dropped tasks come before any decision block.

### Plugin versions

| Plugin                      | Version |
| --------------------------- | ------- |
| `ceh-session-orchestration` | 1.0.37  |

### Fixed

- `ceh-session-orchestration`: `orchestrate-worker-sessions` step 4 puts the "Picking one starts a
  worker" line before the first decision block, and the request-complete note, a landing in
  progress, the queued tasks named on resume, the "Later, type ..." sentence and a close's dropped
  tasks before any decision block.

## 2026-12-18

An orchestrator or a worker that sits idle now gets compacted before its prompt cache expires. A
session left alone for an hour loses its one-hour cache, and its next message writes the whole
conversation to the cache again: three quiet gaps of one orchestrator night wrote 304,745 to
320,033 tokens each. Claude Code documents its own idle compaction only for interactive sessions,
and it skipped all three gaps. A mod in the orchestration plugin now compacts either role after 55
minutes with no turn, at 200,000 tokens or more, and prints one dim line with the size before and
after. A worker waiting on a command it ran in the background is compacted while it waits. Both
values are environment variables.

A worker no longer holds one turn open for an hour. The mod compacts only between turns, so a
worker waiting inside a long foreground call kept its whole conversation through the cache
expiry. The worker start prompt now tells it to run a long command or subagent in the background
and end its turn.

With the mod in place, the orchestrator no longer stops a worker idle past 55 minutes and starts
a new session for its follow-up. That restart existed only because Claude Code's own idle
compaction does not cover background workers. A follow-up now goes to the idle worker, and a
closed worker is always resumed to land. Orchestration files from earlier versions may still hold
a worker with two sessions under one name, so the passages that handle one stay until a backlog
row removes them.

A decision block with a sentence after its question, such as the orchestrator's "Picking one
starts a worker on opus, medium effort.", no longer loses its options. The folded-replies mod
rejected any text in a block other than the question and its options, and one such block turned
every decision in the reply back into plain text, drawn inside a fold or Notes box with nothing to
pick. The mod now shows the sentence dimmed under the question, whether it stands on the question's
line or below it. Each decision box is also titled `Decision:`, or `Decision 1:` and on, because a
question such as "Only if you answer keep to Decision 2" cites a block by that name, and the boxes
showed only a bare number.

The workspace sync hook no longer leaves a worktree's workspace locked when its `git worktree
add` runs long. The add had 10 s, and a killed add leaves git's `initializing` lock, which
`git worktree prune` skips and `git branch -d` trips on, so orchestrator workers could not be
cleaned up. The add now gets 25 s, under the 30 s hook limit, and on a timeout the hook kills
git's whole process tree and removes the half-made worktree, so the next start adds it again.

A worktree session whose workspace worktree could not be added now hears about it. Before, its
start gave the usual note to commit workspace files, a file it wrote there landed in a plain
folder no hook merges and the worktree's removal deletes, and that folder blocked every later add.
The start hook now tells the session the copy is missing and to tell the user, an orchestrator
worker reports it as blocked before any work, and the orchestrator relays that report to the user.

### Plugin versions

| Plugin                      | Version |
| --------------------------- | ------- |
| `ceh-every-session`         | 2.11.28 |
| `ceh-git-workflow`          | 3.0.22  |
| `ceh-session-orchestration` | 1.0.36  |

### Added

- `ceh-session-orchestration`: the idle compaction mod, `hooks/idle-compact.tsx`, registered from
  `role-label.tsx`, with its tests and the `CEH_ORCHESTRATION_IDLE_COMPACT_MINUTES` and
  `CEH_ORCHESTRATION_IDLE_COMPACT_MIN_TOKENS` variables. `idle-compact` in `CEH_DISABLED_HOOKS`
  turns it off.

### Changed

- `ceh-session-orchestration`: the worker start prompt says never to wait more than about 50
  minutes inside one turn, and to run a long command or subagent in the background instead.

- `ceh-session-orchestration`: `orchestrate-worker-sessions` drops the late follow-up, the new
  session for a worker idle past 55 minutes, and always resumes a closed worker to land it. The
  README, the worker-states page and the file schema follow.

### Fixed

- `ceh-git-workflow`: a start in a worktree that ends with no workspace copy, after a failed add or
  with a plain folder in the way, tells the session so in place of the commit note.

- `ceh-session-orchestration`: the worker start prompt asks for a blocked report when a hook says
  the worktree has no `.agents_workspace` copy, and the orchestrator relays it to the user with
  the files the worker wrote there listed before any close or remove.

- `ceh-git-workflow`: the workspace sync hook gives `git worktree add` 25 s and, past it, kills
  git's process tree and removes the half-made worktree, so no `initializing` lock is left. The
  plugin's design notes record the finding.

- `ceh-every-session`: the folded-replies mod takes a sentence after a decision question, on its
  line or under it, as a note drawn below the question, so the reply's decision blocks keep their
  options, and titles each decision box `Decision:` or `Decision <n>:`.

---

## 2026-12-17

The orchestration plugin's README and the `orchestrate-worker-sessions` skill said it was not
documented, and had not been checked, whether a background worker's approval prompt reaches the
user's phone. The author has since observed that it does, with Remote Control and "Push when actions
required" turned on in `/config`. Both texts now say so, and say it is the author's observation, not
something Claude Code documents.

### Plugin versions

| Plugin                      | Version |
| --------------------------- | ------- |
| `ceh-session-orchestration` | 1.0.34  |

### Fixed

- `ceh-session-orchestration`: corrected the README and the orchestrator skill on whether a
  worker's approval prompt reaches the phone.

## 2026-12-16

The orchestrator now shows a short label in brackets after each worker's name, as in
`ceh-claude-code-library-w100 (fix changelog check)`, because the name alone does not say what a
worker does. The label is a few plain words written into the orchestration file when the worker
starts and kept through its later tasks. Files written before it still pass the check, and the
orchestrator gives such a worker a label from its first task's goal at the next write.

A usability review of the orchestrator found that its answers to a worker's report mixed a verdict
with what happens to the worker: accept stopped the worker, and no option said what it published
or how to undo it. Accept and reject are now only your verdict on the work, which you can switch,
and land, keep, close and remove decide the worker, each option stating its effect and its way
back. A new worker state diagram in the plugin's docs is the reference for all of it. The
orchestration file's Markdown view shows one short block per worker instead of a wide table, and
the startup line and replies use plain words.

A reply with several decision blocks now numbers them, as in `**Decision 1: Which store?**`, and
the output style says how to answer: the option number alone for one block, one line per block
for several, `1: 3` meaning block 1, option 3. That is the form the folded-replies mod already
filled in on a press, but the style never stated it and the drawn questions carried no number, so
the user had to count. The mod draws both the numbered and the old unnumbered heading and shows
each question's number by its position, so the number shown and the number filled in agree.

### Plugin versions

| Plugin                      | Version |
| --------------------------- | ------- |
| `ceh-every-session`         | 2.11.27 |
| `ceh-session-orchestration` | 1.0.33  |

### Added

- `ceh-session-orchestration`: `docs/WORKER_STATES.md`, the worker state diagram and transition
  tables, linked from the README.

### Changed

- `ceh-every-session`: the output style numbers several decision blocks and states the `1: 3`
  answer form, the AskUserQuestion guard's deny text says the same, and the folded-replies mod
  reads `**Decision <n>: ...**` headings and shows the block number beside each question.

- `ceh-session-orchestration`: `orchestrate-worker-sessions` writes an optional `label` on each
  worker in `orchestration-instance/v2`, shows it after the worker's name in every reply to the
  user, and its rendered Markdown shows it in the Worker column.
- `ceh-session-orchestration`: `orchestrate-worker-sessions` keeps the verdict (accept, reject)
  apart from the worker's action (land, keep, close, remove), accepts the short forms `land w<n>`,
  `keep w<n>`, `close w<n>`, `remove w<n>`, `accept w<n>` and `reject w<n>`, keeps a worker in
  the waiting list until it is landed, kept or closed, and ends a stopped landing back at the
  user's answer. A failed report can be replied to, new work sent without a verdict settles the
  report, and a worker that stays silent after being asked once is put to the user with ask
  again or close. A task gains the optional key `kept`, so older files still pass.
- `ceh-session-orchestration`: the orchestration file's Markdown view shows one block per worker
  with its state in plain words, and a new orchestrator re-renders an older view when it takes
  over.
- `ceh-session-orchestration`: the startup line, the first worker start, notice replies, landing
  and removal replies say in plain words what happens, what needs an answer, where a worker's
  approval prompt shows, and what was merged and deleted. The README says what closing the
  orchestrator's terminal does to a landing.

---

## 2026-12-15

The folded-replies mod now folds a summary item that has text before its bold topic or between
the topic and its middle dot, such as
`1. **Percentages in the note** (worker w98, task t1) · _done, your call_` or
`1. Worker w98: **Percentages in the note** · _done_`. The item pattern wanted the number, the
topic and the dot right next to each other, so such a line was not seen as an item and its section
lost its number. An ordinary numbered list with bold text and a middle dot still draws
whole, because the item now needs an emphasised status after the dot.

A new skill description now opens "Use when [moment]." and says what the skill leaves in one
sentence of its own, "It [verb] [result].", instead of a list after a colon. A reader of
"[moment]: [list]" cannot tell what the list means, and a list names only some of the cases a skill
is for. Two trigger checks on four sample skills found no clear break in skill loading from either
change. Existing descriptions keep their wording until edited for another reason.

A description may no longer hold `<` or `>`: Claude Code shows them to the model as `&lt;` and
`&gt;`, so a placeholder reads as markup. `validate.py` now fails on them, and the three
descriptions that held them write the placeholder in square brackets. A trigger may be an event,
such as an edit under a folder, beside the quoted phrases, one per distinct case, and the "Not for"
pointer is marked optional. The validator's note on the length cap now gives the real figures:
Claude Code cuts at 1,536 characters and the open format allows 1,024. The repo keeps 300.

### Plugin versions

| Plugin                 | Version |
| ---------------------- | ------- |
| `ceh-ag-ui`            | 1.1.11  |
| `ceh-every-session`    | 2.11.26 |
| `ceh-session-learning` | 2.0.18  |

### Changed

- `ceh-session-learning`: `turn-session-into-skill` writes a new skill's description in the
  "Use when [moment]. It [verb] [result]." form, with placeholders in square brackets.
- `ceh-ag-ui`: `add-canvas-component`'s description writes its placeholder as `[thing]`.
- `ceh-every-session`: `record-project-decisions`'s description writes its placeholder as
  `decision-[topic].md`.
- `validate.py` fails a skill or agent description holding `<` or `>`. Both templates, the
  `find-unstructured-outputs` description and `decision-frontmatter-scalars.md` follow, and the
  rule allows an event as a trigger and marks "Not for" optional.
- Skill description form: the `add-plugin-component` template and its guidance, the skill's
  examples and override table, the `plugins/CLAUDE.md` example and
  `decision-frontmatter-scalars.md` use "Use when [moment]. It [verb] [result]." and say why a list
  is left out.

### Fixed

- `ceh-every-session`: the folded-replies mod folds a summary item with text before its topic or
  between its topic and the middle dot, and the section keeps its number.

## 2026-12-14

A product with a PRD now gets a second document before any technical design. A list of
requirements hides what lies between the features, such as a state nothing leads out of or an
answer nothing reads, and `write-functional-architecture` writes that down as
`FUNCTIONAL_ARCHITECTURE.yaml`. The format rests on one product so far and is `v1` until it has
been tried on a second repo.

An orchestrator moved to the background now stays the orchestrator, once it has a message. Claude
Code gives the moved conversation a new session id and reports it as a fork, which the loader did
not run on, so the footer label and the scope guard switched off without a word. Both hooks also
took a background session for a headless run, because Claude Code marks the two alike. Moved before
its first message, there is no conversation to fork: Claude Code starts an empty background session,
which does not get the role.

The root README's Guides line now links the review and audit guide. It named the testing and retro
workflows only, so a reader of the README had no route to the third.

### Plugin versions

| Plugin                      | Version |
| --------------------------- | ------- |
| `ceh-build-plan`            | 2.1.21  |
| `ceh-codebase-explanation`  | 1.3.31  |
| `ceh-product-direction`     | 2.2.0   |
| `ceh-session-orchestration` | 1.0.31  |

### Added

- `ceh-product-direction`: `write-functional-architecture` writes `FUNCTIONAL_ARCHITECTURE.yaml`
  after the PRD: one diagram of the whole system, one section per feature, the states of each
  item the product keeps and the questions it asks its user. It drafts the whole file, walks it
  for gaps, and stops only at a feature with an open choice. The `functional-architecture/v1`
  format is checked and rendered like the PRD, and `write-product-requirements` suggests the
  skill when a feature depends on another.

### Changed

- `ceh-build-plan`: `write-technical-design` says where its line to the functional architecture
  runs: how the features connect, in the user's words, is that document's, and the technical
  design fixes how each state is stored and named.
- `ceh-codebase-explanation`: `document-architecture` points to
  `ceh-product-direction:write-functional-architecture` for how features connect before they
  are built. Its description loses the trigger "high-level overview", which the new skill would
  collide with, and the clause on a changed shape.
- `docs/STRATEGY.md`, `docs/GETTING_STARTED.md` and `docs/PLUGIN_DEPENDENCIES.md` name the
  functional architecture: Shape writes it, no Build skill reads it yet, and its references to
  other plugins are suggestions, so no dependency is added.
- `README.md`: the Guides line links `docs/REVIEW_AND_AUDIT_SKILLS.md`.

### Fixed

- `ceh-session-orchestration`: the loader also runs when a session is forked, and the loader and the
  scope guard tell a background session from a headless run by `CLAUDE_CODE_ENTRYPOINT`. A
  headless `claude -p` run, and a `/fork` copy of an orchestrator that still runs, do not become
  the orchestrator.

## 2026-12-13

The orchestrator now clears what `claude rm` leaves behind in a worker's workspace. `claude rm`
removes the worktree folders but not the workspace worktree's record or its
`ceh-ws/<branch>/<worker>` branch, which stayed listed until someone ran `git worktree prune` and
deleted the branch by hand. `orchestrate-worker-sessions` step 7 now does both once every
`claude rm` has succeeded. The delete is `git branch -d`, so an unmerged workspace branch is kept
and deleting it stays the user's choice.

The orchestrator's scope guard now also stops a denied edit from being finished elsewhere. On
2026-11-28 an orchestrator whose retro was denied wrote the same file to its scratchpad and carried
on. Until the next message, the guard now denies a file of the same name outside the repository,
and no retry passes. A copy under a new name, or one written by a shell command, still gets through.

The orchestrator now runs the push, the pull request and the merge of a worker's branch itself,
once the user says land. Workers ran them before, from a task that quoted the user, and Claude
Code's permission check sometimes refused, most likely because it does not count another session's
message as the user's approval. The worker now prepares the branch and the pull request text first,
and records the pull request afterwards. A failed step stops the landing until the user says land
again. Whether the permission check accepts a bare "land" is not tested yet.

`validate.py` now enforces the rules scoped to `.claude/skills/**` on the repo-local skills there.
Its checks read only the plugins before, so rule breaks in `evaluate-plugin` had passed CI until an
audit found them. Ten check groups now read the repo-local skills too, and
`tools/validate-plugins/README.md` lists them and how four of them differ there. A repo-local skill
only the user can start, such as `model-audit`, needs no row in `whats-next`, because that skill
ships to users who do not have it. No plugin version changes.

The opt-in bulk-read guard for shell commands now sees every line of a script and the PowerShell
tool. Before, `cat` of a large file passed from a script's second line, and `Get-Content` always
passed. A line inside quotes, a heredoc or a bracket group is left alone.

The two settings of the bulk-read guards now carry the `CEH_` prefix like every other variable of
the plugin: `CEH_BULK_READER_MIN_LINES`, which switches the guards on, and `CEH_BULK_READER_ALLOW`.
The old names, `BULK_READER_MIN_LINES` and `BULK_READER_ALLOW`, still work until 2027-03-31, and the
new name wins when both are set.

An audit of the docs site found its pages match main, but some of the text they publish was out of
date. Those docs and plugin READMEs are corrected. Two links on the site led nowhere, because the
home page carries only part of the README while `sync-docs.mjs` sent every README link there. A link
to a README section now goes to the README on GitHub, and a test that runs before each deploy
keeps it so.

`ceh-blog-and-seo` and `ceh-usability` no longer contain an em dash. Each one became a period, comma
or colon, with the wording unchanged, because the blog skills tell the author to cut the em dash as
an AI-writing tell. Files these plugins share with `ceh-product-direction` and `ceh-testing` must
stay identical, so the same edit went into those copies. The title, verdict, walkers, method and
finding lines of a generated usability review change punctuation with it, so a saved review's
Markdown reads as stale until it is rendered again. Its YAML stays valid.

The hook scripts no longer fill the temp folder with small marker files. Each one counts denials or
remembers a warning already given, named by session, and nothing removed the files of ended
sessions. A hook that writes such a file now removes the ones of its kind older than a day, as the
artifact hook already did for its claim files. A session open for more than a day may hear a
once-per-session warning again. The orchestrator locks stay, because an old lock may belong to a
session that still runs.

The artifact hook now finds a repeat-mistake report by its name whatever shape its session id has.
It expected a lowercase UUID, which every session id seen so far is, but the Claude Code docs do not
promise that, and they show cloud session ids as `session_...` and `cse_...`. A report with such a
name and no `schema:` line was skipped in silence.

The two hooks every artifact plugin carries, the YAML check and the generated-Markdown guard, now
start without a shell. With twelve of these plugins installed, one `.yaml` write or `.md` edit
starts twelve copies of the hook, and on Windows each one first started Git Bash, which measured
slower than the Python script it then ran. The 14 `hooks.json` files now use the exec form,
`python3` with the flags and script path in `args`, which needs Claude Code 2.1.139 or later and,
on Windows, a real `python3.exe` on `PATH`. The copies and what they check are unchanged. A live
check on Windows with Claude Code 2.1.346 showed both hooks of `ceh-build-plan` running as
`python3.exe` directly under `claude.exe`, with the guard denying an edit and the check reporting a
broken plan as before.

### Plugin versions

| Plugin                         | Version |
| ------------------------------ | ------- |
| `ceh-blog-and-seo`             | 2.0.21  |
| `ceh-build-plan`               | 2.1.20  |
| `ceh-check-build-against-plan` | 1.1.30  |
| `ceh-codebase-explanation`     | 1.3.30  |
| `ceh-coding-conduct`           | 2.5.27  |
| `ceh-competitor-analysis`      | 1.2.25  |
| `ceh-every-session`            | 2.11.24 |
| `ceh-git-workflow`             | 3.0.20  |
| `ceh-product-direction`        | 2.1.18  |
| `ceh-security-audit`           | 1.1.25  |
| `ceh-session-learning`         | 2.0.17  |
| `ceh-session-orchestration`    | 1.0.30  |
| `ceh-testing`                  | 2.0.8   |
| `ceh-ui-design`                | 1.0.22  |
| `ceh-usability`                | 2.0.6   |

### Added

- Docs site: `docs/REVIEW_AND_AUDIT_SKILLS.md` has its own page under Guides.

### Changed

- `ceh-session-orchestration`: the orchestrator pushes, opens the pull request, waits for CI and
  merges a worker's branch on the user's word, and the worker's start prompt forbids all three.
- `ceh-session-orchestration`: landing a branch on a GitHub remote needs `gh`, signed in, and the
  setup script now checks for it.
- `validate.py`: ten check groups also read the repo-local skills in `.claude/skills/`.
- `validate.py`: the leftover-template check looks for the `<!-- TEMPLATE-GUIDANCE` comment, so a
  skill may name the marker in its text.
- `add-plugin-component`: names the plugin skills it loads instead of calling them explicitly,
  because a repo-local skill can declare no dependency.
- `ceh-every-session`: `BULK_READER_MIN_LINES` and `BULK_READER_ALLOW` are renamed to
  `CEH_BULK_READER_MIN_LINES` and `CEH_BULK_READER_ALLOW`.
- `ceh-ui-design` and `ceh-session-orchestration` READMEs: the steps for rerunning their tests are
  gone from the published pages. `docs/TESTING.md` and `docs/CHECKLIST.md` in each plugin hold them.
- `ceh-blog-and-seo`, `ceh-usability`: every em dash is now a period, comma or colon.
- `ceh-usability`, `ceh-testing`: the generated first-run, interface and error-messages reviews use
  the new punctuation, and a first-run result with no stall shows `None` instead of a dash. Render a
  saved review again to clear its stale report.
- `ceh-product-direction`: the same punctuation edit in its copies of `business-plan-schema.md`.
- The 14 plugins that carry `artifact-render-hook.py` and `generated-md-guard.py`: both hooks are
  wired in the exec form and start without a shell. On Windows without Git Bash, a missing
  `python3` no longer can block an `.md` edit: the guard does nothing, as on every other machine.
- `docs/GETTING_STARTED.md`: the artifact hooks need Claude Code 2.1.139 and, on Windows, a real
  `python3.exe`, with `where python3` as the check.
- `add-plugin-component`: a hook command that runs a script is wired in the exec form.

### Fixed

- Docs site: links to a README section open the README on GitHub instead of a missing anchor on the
  home page, checked by `npm test` in `docs/starlight`.
- Docs site: the token file says it is now the only copy of the `brand.css` tokens `ceh-ui-design`
  removed.
- `docs/ENVIRONMENT_VARIABLES.md`: current names for four report formats, two formats it left out,
  and the variables of Claude Code and the system that `ceh-session-orchestration` reads, which
  that plugin's README now lists too.
- `docs/GETTING_STARTED.md`: the build check writes a file, and the vision step names its plugin.
- `docs/CATALOG.md`: the two `ceh-every-session` agents are invoked by mention, not by a slash
  command.
- `docs/PLUGIN_DEPENDENCIES.md` no longer says the repo has tags, `docs/RETRO_WORKFLOW.md` no
  longer points at files a reader cannot open, and the `ceh-testing` README says test-suite review.
- `ceh-session-orchestration`: step 7 prunes the workspace worktree and deletes the merged
  workspace branch of a removed worker.
- `ceh-session-orchestration`: the scope guard denies a file outside the repository that it
  already denied in it, until the next message.
- `ceh-every-session`: `bulk-read-bash-guard.py` checks every command of a multi-line script, and
  `Get-Content` with its aliases in the PowerShell tool.
- Every plugin with `artifact-render-hook.py`: the hook removes its day-old warn-once markers.
- Every plugin with `artifact-render-hook.py`: a repeat-mistake report is found by its name when the
  session id in it is not a lowercase UUID.
- `ceh-git-workflow`, `ceh-every-session`: `branch-guard.py`, `bulk-read-guard.py` and
  `bulk-read-bash-guard.py` remove day-old denial counters.
- `ceh-every-session`: `usage-limit-watch.py` removes its day-old temp files.
- `ceh-git-workflow`: `sync-agents-workspace.py` removes its day-old warning markers.
- `ceh-session-orchestration`: the scope guard removes the day-old counts and denials of ended
  sessions.

## 2026-12-07

A new orchestrator now relays the previous orchestrator's last 3 assistant messages when it takes
over, not only the last one, because the very last message may only be a note on the
orchestration's state. `scripts/last-reply.py` prints them oldest first, separated by `---` lines,
and the new `CEH_ORCHESTRATION_LAST_REPLIES` sets the count. A value that is not a whole number of
at least 1 gives 3. A test of the script now runs in CI with the validator's tests. The default of
3 is a first guess, to be checked around 2027-01-07.

The CEH Every Session output style now says that the details of one action, such as what a
started worker will do, count as one topic, so a status note on that action needs no summary list.
It also says the limit of three bullets binds a one-topic reply, which has no bold Topic. Both
gaps showed in an orchestrator reply that opened a worker-start note with five bold-lead-in
bullets.

The no-bold-lead-in rule and the three-bullet limit now each have a bullet of their own in the
style, the first with one wrong and one right line. A replay over past transcripts found a third
of replies breaking one of the two, and `docs/reply-shape-replay.py` reruns that count after the
change.

### Plugin versions

| Plugin                      | Version |
| --------------------------- | ------- |
| `ceh-every-session`         | 2.11.21 |
| `ceh-session-orchestration` | 1.0.24  |

### Added

- `ceh-every-session`: `docs/reply-shape-replay.py`, a maintainer script that counts past replies
  breaking the two bullet rules.

### Changed

- `ceh-every-session`: the output style's topic count and bullet limit cover a one-action,
  one-topic reply.
- `ceh-every-session`: the no-bold-lead-in rule and the three-bullet limit stand as their own
  bullets, with a wrong and a right example line.
- `ceh-session-orchestration`: the take-over relays the previous orchestrator's last 3 messages,
  set by `CEH_ORCHESTRATION_LAST_REPLIES`.

## 2026-12-05

A new orchestrator session now opens its take-over with the previous orchestrator's last reply, so
the user picks up the thread they left. The orchestration file gains an optional
`orchestrator_session_id`, the session that last took the file over or created it.
`orchestrate-worker-sessions` step 2 reads it before writing its own id, and when it names another
session, the new `scripts/last-reply.py` prints that session's last assistant text from its
transcript. The script skips subagent records and the `<synthetic>` records Claude Code writes
itself, such as a usage-limit notice. The session-start hook now names the session's id, the
fallback when `${CLAUDE_SESSION_ID}` is not substituted. Checked against real transcripts and a
fixture, not yet in a live take-over.

### Plugin versions

| Plugin                      | Version |
| --------------------------- | ------- |
| `ceh-session-orchestration` | 1.0.23  |

### Added

- `ceh-session-orchestration`: `orchestrator_session_id` in the orchestration file,
  `scripts/last-reply.py`, and the take-over step that relays the previous orchestrator's last
  reply.

## 2026-12-04

The `validate` and `model-audit` workflows move their actions to their current major versions, all
on Node 24, which takes `validate` off Node 20. `setup-uv` publishes no major tag since v8, so it
names the full version, and a newer one needs a hand edit. It changes no plugin.

`ceh-git-workflow`'s workspace sync hook no longer misses a worktree session whose cwd a `cd` left
in the main checkout. It took such a session for a main-checkout one, so the worker's workspace
changes were never committed. A session that entered its worktree mid-session is still missed.

A follow-up to that fix lists `CLAUDE_PROJECT_DIR`, which the hook now reads, in the plugin's
Settings table and the environment variables page, corrects the design notes on when a session's
end only catches up the main checkout, and adds a test that a cwd in another repository's main
checkout leaves the worktree alone. The hook itself does not change.

`design-ui` now sets a React on Vite project up with shadcn's installer on the UI SDK base, which
shadcn 4.24.0 added on 2026-12-03: `bun create vite`, Tailwind and the `@/` alias, then
`shadcn init --base ui-sdk --preset nova`, and every component from `shadcn add`. The added files
already carry nova's shapes, and those with a UI SDK part import it, so the hand install of UI SDK,
the nova shape table, the copied-file procedure with its import rewrites, the Base UI helper
install and the Sidebar swap rules are gone. Meridian and Tidewater install unchanged over the
installer's tokens through a four-line entry CSS. A calling skill with its own template, such as
`ceh-ag-ui`'s canvas, still copies only `theme.css` and `global.css`. The reply's "Not in UI SDK:"
line becomes "Not in shadcn's registry:", naming Data Table, Date Picker or Typography when one is
copied from its docs page. This reverses the 2026-12-01 choice to never run shadcn's installer,
made before the base existed.

The `bulk-reader` subagent now states the path rule its returned block is checked against, which
only the caller's skill held: it anchors no path it was not sent. The `transcript-analyst`
subagent now says an `other_lens` entry takes only the three keys `diagnose-session` checks, so no
`quote`.

The `bulk-reader` subagent is now told to read and search no file it was not sent, and to report an
answer that is not in them under `uncertain`. A single-line anchor on a Markdown heading is now a
fault in its definition and in `delegate-bulk-reads`' checks, unless the claim begins with the
heading's text. One live headless run tried both rules: the reader made 3 tool calls, 0 outside the
files it was sent, and its first block held 0 single-line anchors on a heading line, which does not
prove that the rules caused either result.

The landing task of `orchestrate-worker-sessions` now quotes the full text of the option the user
chose with their answer, never a bare option number. Claude Code's auto-mode check refused one
worker's push when the quote was only "2", and one later landing that quoted the option's text
passed, so the cause is supported by one run and not proven.

`orchestrate-worker-sessions` now tells a question from work by what answering it needs: a
request this session can answer from what it holds or a few reads, saving no file outside its
allowed ones, is a question, and any other is work for a worker, however it is worded. A new rule
says a task skill, such as `ceh-session-learning:diagnose-session`, is named in the worker's brief
and never run in the orchestrator, because in one session the orchestrator loaded that skill
itself on a request to analyze a worker's transcript.

The `bulk-reader` subagent and `delegate-bulk-reads` now say that a file may be listed under both
`answer` and `no_match`, since a calling session had faulted such a block though no check does. No
live run tried the new sentences.

`review-build-plan` now fails a plan reviewer's report that holds more than one fenced `yaml` block,
even when one of them is right, and asks for the block again once. Before, a report with a faulty
block and a corrected one had no rule. No live run has tried the new wording.

Every skill that runs `scripts/artifact.py` now names uv 0.4.19 as its minimum uv version in
`compatibility`, as `decision-frontmatter-scalars.md` asks. uv 0.4.19, released 2024-10-07, is the
first release with `uv run --script`, the command each skill writes, per its release notes
(astral-sh/uv#7739). Forty skills had a uv sentence and gain the version. Nine had none: four gain a
sentence in their field, and five gain a `compatibility` field. Where a field names uv as the target
project's tool (`uv run`, `uv sync`), that mention is unchanged.

`tools/setup/setup.py` now reports an installed uv older than 0.4.19 as too old, as it already did
for Python below 3.10 and Node.js below 20, so the floor the skills name is also checked. It
changes no plugin.

### Plugin versions

| Plugin                         | Version |
| ------------------------------ | ------- |
| `ceh-blog-and-seo`             | 2.0.18  |
| `ceh-build-plan`               | 2.1.18  |
| `ceh-check-build-against-plan` | 1.1.28  |
| `ceh-codebase-explanation`     | 1.3.28  |
| `ceh-coding-conduct`           | 2.5.25  |
| `ceh-competitor-analysis`      | 1.2.23  |
| `ceh-documentation`            | 1.0.20  |
| `ceh-every-session`            | 2.11.20 |
| `ceh-git-workflow`             | 3.0.18  |
| `ceh-product-direction`        | 2.1.15  |
| `ceh-python-service`           | 1.1.19  |
| `ceh-security-audit`           | 1.1.23  |
| `ceh-session-learning`         | 2.0.15  |
| `ceh-session-orchestration`    | 1.0.22  |
| `ceh-testing`                  | 2.0.4   |
| `ceh-ui-design`                | 1.0.21  |
| `ceh-usability`                | 2.0.3   |

### Changed

- The 16 plugins above, except `ceh-ui-design`, at the versions shown: every skill with
  `scripts/artifact.py` names uv 0.4.19+ in `compatibility`.
- `tools/setup/setup.py`: an installed uv older than 0.4.19 is reported as too old.

- `.github/workflows/validate.yml`: `actions/checkout` v4 to v7, `actions/setup-python` v5 to v7,
  `astral-sh/setup-uv` v6 to v10.4.2.
- `.github/workflows/model-audit.yml`: `actions/checkout` v6 to v7, `actions/setup-python` v5 to v7.
- `ceh-ui-design` 1.0.21: `design-ui` sets projects up with `shadcn init --base ui-sdk --preset
nova` and `shadcn add`, in place of hand-installed UI SDK parts and copied base-nova files.

### Fixed

- `ceh-git-workflow`: a main-checkout cwd counts as the linked worktree of it that
  `CLAUDE_PROJECT_DIR` names.
- `ceh-git-workflow` 3.0.17: `CLAUDE_PROJECT_DIR` is documented as a variable the plugin reads.
- `ceh-every-session` 2.11.17: `bulk-reader` states that it anchors only paths it was sent.
- `ceh-every-session` 2.11.18: `bulk-reader` stays inside the files it was sent, and a heading-line
  anchor is a fault.
- `ceh-every-session` 2.11.19: `bulk-reader` and `delegate-bulk-reads` allow a file under both
  `answer` and `no_match`.
- `ceh-session-learning` 2.0.14: `transcript-analyst` states that an `other_lens` entry takes no
  `quote`.
- `ceh-session-orchestration` 1.0.20: a landing task quotes the chosen option's text, not its
  number.
- `ceh-session-orchestration` 1.0.21: the orchestrator tells a question from work by what
  answering it needs, and names a task skill in a worker's brief instead of running it.
- `ceh-build-plan` 2.1.17: `review-build-plan` treats a reviewer report with more than one `yaml`
  block as failed and asks for the block again once.

---

## 2026-12-03

`ceh-ag-ui` closes the text gaps a UI-design test found. `build-ag-ui`'s step 4 checks now run on
every catalogue entry the app kept, so deleting a default component no longer breaks them. Step 3
also cleans a deleted component out of the copied README. Step 2 says only `design-ui`'s theme layer
applies to a canvas. Done no longer needs a real agent: with no API key, the reply says the
real-agent run was not run and gives the commands. `add-canvas-component` gets a schema-fit test
for whether a request is an existing component with different content.

`ceh-competitor-analysis`'s `analyze-competitor` now names the `themes/` folder where
`render-page.py` looks for it, beside the report YAML, and gives its two commands the YAML's path
from the repo root.

The repo-local skill `find-unstructured-outputs` now places the outputs its five test runs left
readers guessing at, and their answers had differed. It says what counts as an output and which
row owns it, who counts as a reader, and how one row cites several readers. A defined shape with
no model is `should` with `shape: grammar`, and a format owned outside the repo is not judged.
Step 8 now searches the whole workspace and counts sample shapes. Subagent briefs name the skill's
sections in place of a hand-made copy, and a run no longer reads `docs/VISION.md`. It changes no
plugin.

Three side effects of the 2026-12-02 skill fixes are closed. `write-period-retro` counts every
subject that starts with "revert", in any case, again, so a hand-written "Revert: x" is a revert
in the retro's Flow numbers. The architecture model now rejects a value left as a template
placeholder, such as `<what the system does, for whom>`, which it used to pass as valid, and
`write-fastapi-endpoints` says what a new `ARCHITECTURE.yaml` holds when it records a version
timeline. The clause that moves a Markdown-only architecture file now says "beside it", as the
schema does, so a user's own repo-root `ARCHITECTURE.md` is not read as a file to move.

`design-ui` closes the gaps that four test runs of 2026-12-02 found in its text. The sidebar swap
now lists how UI SDK's `Drawer`, `Tooltip` and `Button` differ from shadcn's sheet, tooltip and
button, including the `onClick` signature that failed one test's first build. Every UI gets a
light/dark switch; a page with no JavaScript follows the system setting through one four-line
script instead. A plain HTML page links a bundled `theme.css` and uses its variables in plain CSS,
so the token rule of the review pass holds there too, and nav marking, the mobile menu and the
table and eyebrow recipes say what a page with no JavaScript or Tailwind does. The reply follows
the session's output style, the visual review items say how to report them without a browser, and
the bundled `global.css` themes scrollbars itself.

The Mermaid check command every skill gives now runs through `bunx` instead of `npx`, so a
machine that renders a diagram needs bun.

`review-build-plan`'s fresh-context subagent, and its fix check, now return one fenced `yaml` block
in the plan-review/v3 keys of one round, which the main session loads and checks before it merges
the round by key, asking the subagent once for a block that does not load. The 19 saved returns of
an earlier review run wrote the verdict line in 6 forms, and their finding counts had to be
cross-checked by hand. `review-anything` keeps its own fix-check return, recorded as a divergence in
`docs/CROSS_REFERENCES.md`.

The `ceh-usability:newcomer-simulator` agent now ends its walk with one fenced `yaml` block in fixed
keys, with fixed values for `reached_goal` and `stopped_because`, instead of a Markdown report.
Saved walker files showed six forms for the yes-or-no "Reached goal" line and almost no "Stopped
because" line. `simulate-newcomer-first-run` and `review-interface` now read each walker's outcome,
counts and stalls by key, and treat a missing or unparseable block as an instrument failure: resume
once, then re-dispatch.

The subagents `write-code-review` dispatches (the stack reviewers, the spec checker, the panel and
the gate) now each return one fenced `yaml` block whose finding keys match the code review model's
`Finding`. The main session checks each block with one `uv run` command before merging by key, and
asks once for a block that fails. The brief to every reviewer is a keyed block too, and the reviewer
agents' counts line is gone, since it could disagree with the findings it counted. The saved
`code-review/v3` format is unchanged.

`write-project-docs` now records its survey as one fenced `yaml` block with fixed keys, and each of
the three skills it calls returns its pages, open items and, for the reference, its coverage
counts as one fenced `yaml` block defined in docs-standard §10. The pipeline's three gates are
checked by key with one `uv run` command instead of read from a Markdown table and prose, and the
guides skill takes its audience, scope, sources and prerequisites from named survey keys, which
ends a survey numbering that did not match the table. The standalone report a user reads is
unchanged. `tools/setup/setup.py` lists `write-project-docs` as degrading without uv.

The `competitor-analyst` agent now ends with one fenced `yaml` block whose keys are the
`competitor-report/v2` fields, or a `blocker` block whose `cause` (`needs access` or `unreadable`)
picks the stop condition. `analyze-competitor` checks the block, asks the analyst once for a
corrected one when the check fails, and copies values by key instead of transcribing Markdown
tables. Every coverage row now carries the competitor's path or URL, which the comparison step
already required and the old table had no column for. The report format is unchanged.

The build check's gate reviewers now end with one fenced `yaml` block in the build-review/v1 `Item`
keys, which the main session checks before using it, where their prose returns had no shape. A new
optional `gate` key on a round gives a gated fix's per-reviewer lines a place in the saved report,
which the Output section asked for but the model had no key to hold. Reports saved earlier still
validate and render unchanged.

The two returns `diagnose-session` merges are now fenced `yaml` blocks it checks before use. The
transcript analysts return their findings in the `session-retro/v3` `Finding` and
`FirstWrongTurn` keys, so the skill copies them into the retro by key, and the scrub audit returns
one item per grep hit with a yes-or-no `leak`. The scrub loop now ends on a round with no
`leak: true` hit, where before every hit had to be fixed, so a term such as `token` in "93k
tokens" no longer runs the audit to its three-round cap.

Two single outputs in the Core plugins now have a fixed form their caller reads. A
worktree-isolated subagent under `agent-coding-contract` ends its report with one fenced `yaml`
block of its decisions, in the Decision log's fields, and its new workspace records, which the
dispatching session parses before writing anything and asks for once again on a fault.
`pull-request` and `release` now record "no update needed" when `update-readme` stops on its fixed
line, as they do on their own skip. `tools/setup/setup.py` lists `agent-coding-contract` as
degrading without uv, since its new `compatibility` line names uv.

Three `ceh-every-session` outputs that another step reads field by field now have fixed YAML keys.
`independent-reader` and `bulk-reader` each end with one fenced `yaml` block. `review-anything` and
`audit-anything` check the reader's block with a short `uv run` parse before filling the review or
audit by key, while the session that dispatched `bulk-reader` checks its block by reading, to keep
its context small, as the user chose. `hand-off-session` appends to `~/.claude/handoff/index.yaml`
and load still reads the older `index.md`, taking the newest entry across both, so a handoff saved
before the change is still found. A backlog row removes that read around 2027-02-03.

`orchestrate-worker-sessions` now reads three values from fields it already holds instead of from
free text. Land is offered from the task's `commit` and the branch's commits, the landing merge
check finds the PR with `gh pr view` on the worker's branch, and the handover message puts the new
orchestrator name in double quotes. The land offer itself is unchanged: the orchestrator checks the
rule the worker used to apply, so only who raises it moves. The report's `files` and `checks` move
to block style with single-quoted values, so a command holding a comma no longer splits into a
stray key. New behaviour, kept on the user's answer: a report the orchestration file's check
rejects now counts as not parsing, the task and worker are set back, and a second bad report
reaches the user with its error.

The skill-started guard now judges a subagent by its own transcript. It read the session's, so a
subagent that had loaded the owning skill was still denied, and one that had loaded nothing passed
once the session had. On the user's answer only the subagent's own load counts, which denies
subagents that passed before. Verified for Agent tool subagents, nested ones included, not for
forked subagents, teammates or Workflow agents. On the user's answer a subagent whose transcript
the guard cannot find is unguarded: its call is allowed.

`ceh-build-plan`'s build record guard had the same fault with `implement-from-plan` and now reads a
subagent's own transcript too, and allows a subagent whose transcript it cannot find.

The hub live check of `ceh-session-orchestration` passed, run by the user on Windows. Linux and
macOS are not run. Its README now says a hub's `.claude/rules/` does not load in a nested
repository, where it said unverified, and the plugin's `docs/` holds the checklist and the script
that builds the test hubs, for a rerun.

### Plugin versions

| Plugin                         | Version |
| ------------------------------ | ------- |
| `ceh-ag-ui`                    | 1.1.10  |
| `ceh-blog-and-seo`             | 2.0.17  |
| `ceh-build-plan`               | 2.1.16  |
| `ceh-check-build-against-plan` | 1.1.27  |
| `ceh-codebase-explanation`     | 1.3.27  |
| `ceh-coding-conduct`           | 2.5.24  |
| `ceh-competitor-analysis`      | 1.2.22  |
| `ceh-documentation`            | 1.0.19  |
| `ceh-every-session`            | 2.11.16 |
| `ceh-git-workflow`             | 3.0.15  |
| `ceh-product-direction`        | 2.1.14  |
| `ceh-python-service`           | 1.1.18  |
| `ceh-session-learning`         | 2.0.13  |
| `ceh-session-orchestration`    | 1.0.19  |
| `ceh-testing`                  | 2.0.3   |
| `ceh-ui-design`                | 1.0.20  |
| `ceh-usability`                | 2.0.2   |
| `ceh-web-frontend`             | 1.3.10  |

### Changed

- `ceh-session-orchestration` 1.0.19: the README's hub subsection states the rules answer of the
  live check, and `docs/CHECKLIST.md` and `docs/build_hub.py` are added for a rerun.

- `ceh-blog-and-seo` 2.0.17, `ceh-build-plan` 2.1.13, `ceh-codebase-explanation` 1.3.27,
  `ceh-documentation` 1.0.18, `ceh-product-direction` 2.1.13 and `ceh-ui-design` 1.0.20: the
  Mermaid CLI check is `bunx -p @mermaid-js/mermaid-cli mmdc`, in place of `npx`.

- `ceh-ag-ui:build-ag-ui`: step 4 checks run on every kept entry, step 3 updates the copied
  README, step 2 limits `design-ui` to its theme layer, and Output says what done means without a
  real agent.
- `ceh-ag-ui:add-canvas-component`: step 1 decides "existing component with different content" by
  whether its schema holds every field the request needs.
- `ceh-competitor-analysis:analyze-competitor`: step 9 finds `themes/` beside the report YAML, and
  steps 8 and 9 run their commands from the repo root on
  `.agents_workspace/competitor-analysis/<slug>.yaml`.
- `.claude/skills/find-unstructured-outputs`: `SKILL.md` and
  `references/structured-output-audit-schema.md`, the 26 points of the test runs.
- `ceh-ui-design` 1.0.19: `design-ui` takes the user's answers on dark mode (a switch always,
  system setting on a page with no JavaScript), the plain HTML page (`theme.css` linked, no theme
  layer), pages with no JavaScript, nova's overlay as the one non-token colour, the reply opening,
  and visual review items with no browser. `docs/TESTING.md` expects them in tests 1 to 3.
- `ceh-build-plan` 2.1.14: `review-build-plan`'s subagent returns a fenced `yaml` block, parsed
  before the merge.
- `ceh-usability` 2.0.2: `newcomer-simulator` returns its walk report as one fenced `yaml` block,
  which `simulate-newcomer-first-run` and `review-interface` read by key.
- `ceh-git-workflow` 3.0.13: `write-code-review` sends a keyed brief block, and checks and merges
  the stack reviewer, spec checker, panel and gate returns by key, per a new Subagent returns
  section.
- `ceh-python-service` 1.1.18: `python-service-reviewer` reads the brief by key and returns its
  findings, `cannot_verify` and `dismissed` as one fenced `yaml` block.
- `ceh-web-frontend` 1.3.10: `web-frontend-reviewer` does the same, with its deeper-look line as
  the optional `deeper_look` key.
- `ceh-documentation` 1.0.19: `write-project-docs` records a survey block and checks the gates by
  key on the docs-standard §10 return block, which `write-api-reference`, `write-concept-docs` and
  `write-guides-and-runbooks` return when called.
- `ceh-competitor-analysis` 1.2.22: `competitor-analyst` returns its fact sheet and blocker as YAML
  in the report's keys, and `analyze-competitor` parses, checks and copies them by key.
- `ceh-check-build-against-plan` 1.1.27: gate reviewers return one fenced `yaml` block, checked
  before use, and build-review/v1 gains an optional `gate` key on a round, rendered as a Gate list.
- `ceh-session-learning` 2.0.13: `transcript-analyst` returns one fenced `yaml` block in the
  retro's keys, and `diagnose-session` checks it and each scrub-audit `hits` block before use, with
  one retry.
- `ceh-coding-conduct` 2.5.24: `agent-coding-contract` gives a worktree subagent's decisions and
  new records one fenced `yaml` return, parsed before anything is written to the workspace.
- `ceh-git-workflow` 3.0.14: `pull-request` and `release` record "no update needed" when
  `update-readme` stops on its fixed line.
- `ceh-every-session` 2.11.16: `independent-reader` and `bulk-reader` return one fenced `yaml`
  block with fixed keys, which `review-anything`, `audit-anything` and `delegate-bulk-reads` check
  before use, and the global handoff index moves to `~/.claude/handoff/index.yaml`, with load still
  reading the older `index.md`.
- `ceh-session-orchestration` 1.0.18: `orchestrate-worker-sessions` decides the land offer itself,
  finds the landed PR from the worker's branch, and quotes the handover name, and the report's
  `files` and `checks` are block style. New: a report the file check rejects is undone and asked
  for again, then relayed with its error.

### Fixed

- `ceh-ui-design` 1.0.19: `design-ui` names the API differences of the Sidebar swap and deletes
  the `IconPlaceholder` import, points to `docs/components/<name>.md` for UI SDK's component APIs,
  names `cn` as an npm package, gives copied `animate-*` classes a reduced-motion override, gives
  `bun create vite .` for an existing empty folder, and makes the `make-ui-accessible` pointer
  conditional. `global.css` carries the themed scrollbar rule.
- `ceh-git-workflow` 3.0.12: `write-period-retro`'s revert search matches any subject starting
  with "revert", in any case, and still skips merge commits.
- `ceh-build-plan` 2.1.12, `ceh-codebase-explanation` 1.3.26, `ceh-documentation` 1.0.17,
  `ceh-every-session` 2.11.15, `ceh-product-direction` 2.1.12 and `ceh-python-service` 1.1.17:
  `architecture-model.py` rejects a value that is one `<...>` template placeholder, and a lone
  `<...>` line in `flow` or `mermaid`, and `architecture-schema.md` says so.
- `ceh-python-service` 1.1.17: `write-fastapi-endpoints` spells out a new `ARCHITECTURE.yaml`:
  the overview from the README, `diagrams: []`, no `technical_design`, and the timeline as its one
  key decision.
- `ceh-git-workflow` 3.0.15 and `ceh-testing` 2.0.3: `skill-started-guard.py` reads a subagent's
  own transcript, found by the payload's `agent_id`, in place of the session's.
- `ceh-build-plan` 2.1.16: `build-record-guard.py` does the same.
- `ceh-build-plan` 2.1.12 and `ceh-python-service` 1.1.17: `implement-from-plan`,
  `write-technical-design` and `write-fastapi-endpoints` move only an `ARCHITECTURE.md` with no
  YAML beside it.
- `ceh-build-plan` 2.1.15 and `ceh-product-direction` 2.1.14: `strategy-model.py` no longer adds a
  period to an open question that already ends in `?`, `!` or `.` when it renders `STRATEGY.md`.
- The docs site workflow runs `checkout` v7, `setup-node` v7, `configure-pages` v6, `upload-pages-artifact` v5 and `deploy-pages`
  v5, which are on Node 24, and an edit to `docs/RETRO_WORKFLOW.md` now redeploys the site.
- `docs/GETTING_STARTED.md` says the branch guard lets edits through in a repo with no commit
  yet, as the guard does, and asks for a branch from the first commit on.
- `tools/setup/setup.py` offers an `apt-get` install on Linux only when both `sudo` and
  `apt-get` are there, and otherwise names the tool's install page.

---

## 2026-12-02

`ceh-ui-design` gains the Meridian and Tidewater themes as shadcn theme files, the first step of
moving the skill onto UI SDK components with shadcn's nova styling. Each `theme.css` holds only
shadcn's 31 colour tokens, light and dark, its 4 font tokens and its web-font import. One shared
`global.css` wires either theme into Tailwind v4.

`ceh-ag-ui` and `ceh-competitor-analysis` move onto those theme files. The canvas template is now
built with Tailwind v4 and UI SDK components (`@ui-sdk/react`, in beta), every catalogue component
styled with utilities on shadcn's tokens, and the theme swaps by replacing `theme.css`. The
competitor report page reads `theme.css`'s variables in its own style block, takes dark mode from
an inline script that follows the OS setting, and shows Covered, Partial and Gap as badges whose
word carries the meaning. The old theme classes are gone from both plugins.

`design-ui` itself now builds React on Vite UIs from UI SDK components, styled with Tailwind on
shadcn's tokens to the nova style's shapes, and installs its theme with bun. A component UI SDK
does not have yet comes from shadcn's base-nova source file, fetched without shadcn's installer,
and the skill tells the user which components came from there. The old `brand.css` and
`brand-guide.html` of both themes, and every rule that cited their tokens and classes, are gone:
a project themed with an old `brand.css` keeps working, but the skill no longer installs or reads
it.

A new repo-local skill, `.claude/skills/find-unstructured-outputs/`, finds the outputs of a skill,
agent or plugin in this repo that other code or agents read field by field. It traces each output
to its reader by file and line and gives one verdict: already structured, should be structured,
prose is right, or unclear. It changes nothing in what it checks. The user chose YAML with a model
and a check script for its findings, so a later agent can take the report to implement the fixes:
it saves a `structured-output-audit/v1` file, checked and rendered by its own `artifact.py`. It
grew out of a one-off audit of `ceh-build-plan`, `ceh-every-session` and `ceh-testing`.

The steps to rerun the four `design-ui` tests are now written down in the plugin's `docs/`, so a
later change to the skill can be checked the same way.

A landing task that pushes a branch other than the worker's own now names each such branch in its
scope. Claude Code's auto-mode check refused a worker's push of a second branch that its task's
scope ruled out ("<branch> only. Keep the branch name"), while workers pushing their own branch
passed. The cause is inferred from that difference, because the check logs no reasoning. A refused
landing also no longer moves later landings to the orchestrator.

Two skill defects are fixed. `write-period-retro` searched the history for a capital-R `Revert`
and so caught a `revert:` commit only when its body happened to start a line with `Reverts`.
`write-fastapi-endpoints` told the agent to write an API version timeline into a hand-written
`ARCHITECTURE.md` when no YAML sat beside it, against the architecture schema it bundles.

Four audit skills told the agent to fix a chosen finding under "this skill's own rule on commits"
and had no such rule. They now carry the rule the usability skills have: the edits stay in the
working tree unless the request asks for a commit. The user chose it.

`ceh-usability-audit` is renamed `ceh-usability`, and three skills take the verb review:
`audit-interface` becomes `review-interface`, `audit-error-messages` becomes
`review-error-messages`, and `ceh-testing`'s `audit-test-suite` becomes `review-test-suite`. The
user made these skills reviews, because they check work before it is marked done. Only names and
mentions change in this step. A prompt, `CLAUDE.md` or workflow that names an old skill or the old
plugin must be updated, and the plugin must be reinstalled under its new name.

`review-anything` and `audit-anything` now decide the kind from the state of the work before
looking for an owner, so a merged diff gets a general audit instead of a code review, and a plan
checked against its build takes the state of the build's branch. `review-anything` fixes only the
findings the user chooses, commits each on a feature or fix branch, and never fixes with no user
present. A review's advisory findings are no longer fixed unasked after a passing verdict, here
and in `review-build-plan`, which also re-reads each blocking finding's plan line before merging a
round. The labels `blocking`, `advisory` and `question` and the severities `HIGH`, `MEDIUM` and
`LOW` now say when each applies. A general audit records the commit it read, and a stress test ends
in a verdict, `Done` when no question is left.

The two audit skills, `audit-codebase-security` and `audit-anything`, fix nothing themselves any
more: they ask which findings to act on and hand each chosen one to a fix record, a plan or a
rule, because the audited work has already landed. Their saved reports stay as written, and their
no-commit paragraph is gone, since they no longer edit the target. `audit-codebase-security` hands
the reading to subagents on every run, never showing them an earlier audit, so the reader stays
independent.

The three usability skills, `review-interface`, `review-error-messages` and
`simulate-newcomer-first-run`, are now reviews in every respect. Each report ends in a verdict,
`Done`, `Not yet` or `Cannot judge`, and lives in `.agents_workspace/product/review/ux/`, one
folder per target and kind, where a later run adds a round instead of a new `run-<NNN>` folder.
The formats are new: `interface-review/v1`, `first-run-review/v1` and `error-messages-review/v1`,
saved as `UX_REVIEW.yaml` and `ERROR_MESSAGES.yaml`. Old `audit/ux/` reports stay as written and
are still read, by their Markdown. A review no longer fixes unasked: it asks which findings to fix,
commits each fix on a feature or fix branch, and with no user present fixes nothing. A walkthrough
review fixes one Blocker per yes and re-runs the stalled personas from the fix commit, so a
walker's copy of the target holds the fix.

`review-test-suite` is a review in the same way. Its findings take the labels `blocking`,
`advisory` and `question` in place of `CRITICAL` to `LOW`, and each review ends in a verdict. It
saves one file per suite in `.agents_workspace/product/review/test/`, where a later run adds a
round, in the new `test-review/v1` format. Old `audit/test/` reports stay as written. It reports
first and fixes only the findings the user chooses, so the request "findings without fixes" no
longer needs its own mode, and its report-only subagent's findings are re-read before they are
saved.

`check-build-against-plan` and `write-code-review` follow the same review rules.
`check-build-against-plan` now saves every check of a plan as a round of one report in
`.agents_workspace/product/review/build/`, in the new `build-review/v1` format, ends in a verdict,
and names the report in the plan's Checked line. Both skills fix only the findings the user
chooses. `docs/REVIEW_AND_AUDIT_SKILLS.md` lists every review-style and audit-style skill and agent,
and the review, audit and retro rule now says a QA report is neither.

### Plugin versions

| Plugin                         | Version |
| ------------------------------ | ------- |
| `ceh-ag-ui`                    | 1.1.9   |
| `ceh-build-plan`               | 2.1.11  |
| `ceh-check-build-against-plan` | 1.1.26  |
| `ceh-competitor-analysis`      | 1.2.20  |
| `ceh-every-session`            | 2.11.14 |
| `ceh-git-workflow`             | 3.0.11  |
| `ceh-python-service`           | 1.1.16  |
| `ceh-security-audit`           | 1.1.22  |
| `ceh-session-orchestration`    | 1.0.17  |
| `ceh-testing`                  | 2.0.2   |
| `ceh-ui-design`                | 1.0.18  |
| `ceh-usability`                | 2.0.1   |
| `ceh-web-frontend`             | 1.3.9   |

### Added

- `ceh-ui-design` 1.0.17: `docs/TESTING.md`, how to rerun the four `design-ui` tests.
- `ceh-ui-design` 1.0.15: `design-ui/references/meridian/theme.css`,
  `tidewater/theme.css` and `global.css`.
- `.claude/skills/find-unstructured-outputs`: the skill, its `structured-output-audit/v1` YAML
  format with a model, schema and templates, and a registered copy of `artifact.py`.
- `ceh-check-build-against-plan` 1.1.26: the `build-review/v1` format, with a model, schema and
  templates in `check-build-against-plan`.
- `docs/REVIEW_AND_AUDIT_SKILLS.md`: the review-style and audit-style skills and agents, each with
  its plugin, save folder and scale.

### Changed

- `ceh-usability` 2.0.0: renamed from `ceh-usability-audit`, with `review-interface` and
  `review-error-messages` renamed from `audit-interface` and `audit-error-messages`.
- `ceh-testing` 2.0.0: `review-test-suite` renamed from `audit-test-suite`.
- `ceh-every-session` 2.11.11 and `ceh-ui-design` 1.0.18: mentions of the renamed plugin and
  skills updated.
- `ceh-every-session` 2.11.12: `review-anything` and `audit-anything` route by state first, in a
  shared block; `review-anything` gains "Fixing findings"; `independent-reader` and both general
  schemas define the labels and severities; `general-audit/v1` takes an optional `commit` key;
  `stress-test` moves to v3 with a required `verdict`, and a found v2 file is converted in place.
- `ceh-security-audit` 1.1.22 and `ceh-every-session` 2.11.13: "Acting on findings" routes every
  chosen finding to a fix record, a plan or a rule, with no fixed-directly row; the no-commit
  paragraph is removed; `audit-codebase-security` always hands the reading to subagents and allows
  no edit to a rendered report.
- `ceh-usability` 2.0.1 and `ceh-testing` 2.0.1: `interface-review/v1`, `first-run-review/v1` and
  `error-messages-review/v1` replace the three `*-audit/v2` formats, with a `verdict` and `rounds`
  and no `run`; the three usability skills save to `review/ux/`, end with "Fixing findings" in
  place of "Acting on findings", and lose the no-commit paragraph; `write-evidence-report` reads
  the new reports first and the old ones by their Markdown.
- `ceh-testing` 2.0.2: `test-review/v1` replaces `test-audit/v2`, with labels, rounds, a verdict
  per round and a status per finding; `review-test-suite` saves to `review/test/`, ends with
  "Fixing findings" in place of "Acting on findings", loses the no-commit paragraph, and re-reads a
  report-only subagent's findings before saving them.
- `ceh-check-build-against-plan` 1.1.26: `check-build-against-plan` saves a report to
  `review/build/` on every check of a plan, ends in a verdict, fixes only on a yes, and ends with
  "Fixing findings".
- `ceh-git-workflow` 3.0.11: `write-code-review` edits no file during the review and ends with
  "Fixing findings", committing a chosen fix on the PR's own branch.
- `ceh-build-plan` 2.1.11, `ceh-check-build-against-plan` 1.1.26 and `ceh-every-session` 2.11.14:
  the plan format's Checked Record line ends with `report <path>`.
- `.claude/rules/decision-review-audit-retro.md`: a QA report is neither a review nor an audit.
- `ceh-build-plan` 2.1.10: `review-build-plan` names the subagent's Output keys, re-reads cited
  plan lines before merging a round, and fixes advisory findings only on the owner's yes.
- `ceh-web-frontend` 1.3.9: `web-frontend-reviewer`'s brief rule also covers whether a finding is
  reported.
- `ceh-ag-ui` 1.1.9: the canvas template, `build-ag-ui`, `add-canvas-component`,
  `add-live-state-panel`, `add-human-approval` and the examples use `global.css` and `theme.css`
  from `design-ui`, Tailwind utilities on shadcn's tokens and UI SDK's `Button`, `Input` and
  `Progress`.
- `ceh-competitor-analysis` 1.2.20: `report-page.html` and `render-page.py` read the new
  `theme.css`, and an older theme copy in `themes/` is replaced on the next run.
- `ceh-ui-design` 1.0.16: `design-ui` rewritten for UI SDK, Tailwind on shadcn's tokens and the
  nova shapes, with a "Not in UI SDK" notice for components taken from shadcn's source. The four
  old theme files (`meridian/` and `tidewater/` `brand.css` and `brand-guide.html`) are removed.

### Fixed

- `ceh-session-orchestration` 1.0.17: `orchestrate-worker-sessions` says how a landing task for a
  branch other than the worker's own is scoped, and what to do when a worker's push is refused.
- `ceh-git-workflow` 3.0.10: `write-period-retro` finds both git's `Revert "..."` subjects and
  `revert` type commits, without counting merge commits.
- `ceh-python-service` 1.1.16: `write-fastapi-endpoints` records the version timeline in
  `.agents_workspace/product/ARCHITECTURE.yaml`, moving a Markdown-only file to YAML first.
- `ceh-security-audit` 1.1.21, `ceh-every-session` 2.11.10, `ceh-testing` 1.6.34,
  `ceh-usability-audit` 1.2.22: `audit-codebase-security`, `audit-anything`, `audit-test-suite` and
  `simulate-newcomer-first-run` leave a fix uncommitted unless the request asks for a commit.
  `audit-test-suite` now asks for the reason behind a corrected assertion in the report.

---

## 2026-12-01

Each task in the orchestration file can now carry the `session_id` of the worker session that
received it. A late follow-up starts a new session in the same worktree and replaces the worker's
`session_id`, so before this the file no longer said which session ran which task. The worker's
`session_id` stays, as its newest session. The user chose this so each task can be traced to its
transcript, for example for `ceh-session-learning:diagnose-session`. The key is optional, so the
format stays `orchestration-instance/v2` and every existing file still validates.

The guide registry lists the shadcn skill, so a session that first names shadcn/ui learns it can
install it.

A new session handoff records its `repo` path with `~` for the home folder. Sessions wrote the
full home path, which names the user, into handoffs that can sync to a remote. The path still
works with `cd`. Only the written guidance changes: existing handoffs keep their content and still
pass the check.

The same now holds for every field of a new handoff, not only `repo`: a path in a next step, a
command or a file list could still carry the full home path. The user chose this follow-up. It is
again written guidance only, with no new check.

### Plugin versions

| Plugin                      | Version |
| --------------------------- | ------- |
| `ceh-every-session`         | 2.11.9  |
| `ceh-session-orchestration` | 1.0.16  |

### Added

- `ceh-every-session` 2.11.7: the guide registry lists the shadcn skill.

### Changed

- `ceh-session-orchestration` 1.0.16: tasks in the orchestration file take an optional
  `session_id`, set by `orchestrate-worker-sessions` when a task goes to a session, and step 4.6
  sets it for a task in a start prompt, a late follow-up's included.

### Fixed

- `ceh-every-session` 2.11.8: `hand-off-session`, its handoff schema and its template say to write
  `repo` with `~` for the home folder, never the full home path.
- `ceh-every-session` 2.11.9: `hand-off-session` and its handoff schema say to write a path under
  the home folder with `~` in every field of a handoff, `whats-next`'s schema copy included.

## 2026-11-30

`ceh-workflow-builder` and `ceh-workflow-runner` move to `archive/`, which carries out the
decision of 2026-11-11 to take both out of the published library. Both are gone from the
marketplace, so **uninstall them**: `claude plugin uninstall ceh-workflow-builder` and
`claude plugin uninstall ceh-workflow-runner`. An installed copy keeps working but gets no more
updates. Every table and index that lists the live plugins drops them, along with the workflow
formats, `CEH_WORKFLOW_BUILD_DIR` and `CEH_WORKFLOW_RUN_DIR`, and their validator fixtures. The
On demand row of `docs/VISION.md` loses them, and its "Where the repo does not match yet" entry
for them is removed, since the mismatch it recorded is resolved: no principle, goal or scope test
changes. The user retired them because they were "not being used at all, will revisit if the need
is there in the future."

The guide registry lists the UI SDK skill, so a session that first names UI SDK learns it can
install it. Its install command carries `--agent claude-code`, which the user asked for because
they use Claude Code. The UI SDK page's own command has no agent flag.

The registry's `skill-copy` scope pointed at `.claude/skills/`, a folder most projects commit, and
said nothing about committing. The skills CLI really writes `.agents/skills/<name>` and links it
from `.claude/skills/<name>`, so the scope row now names both and says not to commit them, which
the user asked for after the UI SDK row landed. The same goes for the `skills-lock.json` the CLI
writes, even though the CLI means it for version control, because, in the user's words, "whatever
the agent installs from the find guide should only be used for that session and shouldnt be kept
long term."

Plugin and `mcp-add` installs from the guide are session-only too, so their scope rows now tell
the user to remove them after the session, which the user asked for after the `skill-copy` row
landed.

### Plugin versions

| Plugin                      | Version |
| --------------------------- | ------- |
| `ceh-every-session`         | 2.11.6  |
| `ceh-session-learning`      | 2.0.12  |
| `ceh-session-orchestration` | 1.0.15  |

### Added

- `ceh-every-session` 2.11.4: a `ui-sdk` row in `find-available-guide`'s `registry.txt`, installed
  with `npx skills@latest add vercel-labs/ui --skill ui-sdk --agent claude-code`, read from
  https://ui-sdk.dev/docs/agents/skills and the skills CLI's `--agent` option.

### Changed

- `ceh-every-session` 2.11.5: `find-available-guide`'s `skill-copy` scope row names the folders
  `npx skills --agent claude-code` writes (`.agents/skills/<name>` linked from
  `.claude/skills/<name>`, `-g` for the user), read from the vercel-labs/skills `src/agents.ts` and
  `src/installer.ts`, and tells the user to commit neither them nor `skills-lock.json`, since the
  install is for one session.
- `ceh-every-session` 2.11.6: `find-available-guide`'s `plugin` and `mcp-add` scope rows treat the
  install as session-only too and give the command to remove it afterwards,
  `claude plugin uninstall <name> --scope <scope>` and `claude mcp remove <name>`, read from both
  commands' `--help`.
- Archive `ceh-workflow-builder` (last version 1.4.16) and `ceh-workflow-runner` (last version
  1.1.15): both move to `archive/` whole and leave the marketplace, the catalog, the README,
  getting-started, vision and strategy tables, `tools/setup/setup.py`, and every index under
  `docs/`. Uninstall them.
- `ceh-session-learning` 2.0.12: `turn-session-into-skill` step 5 stops without writing the file
  when the steps need approvals, resumption or fan-out, with no handover to the builder, and its
  Stop condition and the README drop the pointer.
- `ceh-session-orchestration` 1.0.15: the README's "Not this plugin" drops the runner.
- `decision-artifact-locations.md` drops the `.agents_workspace/workflow/` folder, and
  `decision-output-templates.md` drops `flow.yaml` from its out-of-scope list.
- `retired_names.py` allows both names in `docs/IDEAS.md`, whose rows record where each idea was
  aimed.
- Lower `MAX_TOTAL_DESCRIPTION_LEN` in `checks/budget.py` from 28208 to 27348, the new total.

## 2026-11-29

After a worker landed its branch, origin's default branch moved but the checkout the user works in
stayed behind, because the orchestrator only told the user to pull. The orchestrator now
fast-forwards the default branch there itself, and asks for a pull only when it cannot.

A worker with model `inherit` got no `--model` flag, so it started on the user's own default setup
and not, as the skill said, on the orchestrator's model, and no effort was passed or recorded.
Every worker now starts with an explicit model and effort, Opus at medium unless changed, and the
orchestration file records both.

### Plugin versions

| Plugin                      | Version |
| --------------------------- | ------- |
| `ceh-session-orchestration` | 1.0.14  |

### Changed

- `ceh-session-orchestration` 1.0.14: the worker model value `inherit` is gone. A worker with no
  named model and no smaller-model rule runs on the default model, `opus`, and every worker is
  started with `--model` and `--effort`, at effort `medium` unless the user names one.
  `CEH_ORCHESTRATION_DEFAULT_MODEL` and `CEH_ORCHESTRATION_DEFAULT_EFFORT` change the defaults.
  Worker and held entries take an `effort` key, shown in the rendered Model cell. A file written
  before stays valid.
- `ceh-session-orchestration` 1.0.13: after a landing passes its merge check,
  `orchestrate-worker-sessions` step 7 runs `git pull --ff-only` on the default branch when the
  repository's checkout is on it. A checkout on another branch, or a failed fast-forward, is left
  as it is, and the user is told why and to pull.

## 2026-11-28

Plan reviews in worker sessions ran two to four full rounds per loop, and one session ran six. Ten
of the fourteen blocking findings that later rounds found came from the previous round's own
fixes. `review-build-plan` now runs at most two rounds without asking: a full cold review, then
one fix check that gets only the previous round's blocking findings and the lines each fix
changed. Advisory fixes wait for a passing verdict. When the fix check still blocks, the session
asks the plan's owner before a third round, because a further round spends money the owner
decides on. The shared Review lifecycle's cold-round rule names the fix-check exception in all
five of its copies. `review-anything` follows the same round rule, and the independent reader
agent takes a fix-check brief. Every extra round a worker started on its own came from a brief
asking for "a done verdict with every finding fixed", so the orchestrator standard now words a
review task's `done_when` as the review skill's own end. Its relay list also restates each open
decision block in full, because an earlier report cut to one line left a short answer ambiguous.

An orchestrator session took a request to analyse a worker's transcript as a quick look, then read
three transcripts itself with ten scripts on one message, and its scope guard stopped it only
when it tried to write the retro. Nothing counted reads. The guard now counts the orchestrator's
Read, Grep, Glob, Bash and PowerShell calls on each incoming message, and past a limit of 10
denies each one, telling it to stop and start a worker with what it has found. The same call run
again passes once, so a worker start or the orchestrator's own bookkeeping still goes through
without a list of exempt commands. The limit comes from 124 turns of 13 past orchestrator
sessions: every turn that did a worker's task passed 10, and every worker start came within 5
calls. A typed prompt, a message from another session and a subagent's report each start the
count again. A call a subagent makes is not counted, and the orchestrator is also recognised by
its lock's session id when its shell sits in `.agents_workspace`, which is a repository of its
own.

A worker whose shell had moved into its worktree's `.agents_workspace` never had its workspace
branch merged when it was stopped, and its per-turn workspace commits were skipped too: the sync
hook took the nested workspace for the checkout, found no workspace repo inside it and did
nothing. Spotboard's worker and two workers here ended that way, and each branch was merged by
hand. A `cwd` inside a checkout's own `.agents_workspace` now counts as that checkout.

The orchestrator standard had no route for that workspace branch at all. A worker whose task
edited only `.agents_workspace` files asked to land it, spotboard's orchestrator improvised a
landing task the worker could not carry out, then refused to merge the branch itself, and the user
had to type the merge. Such a report is now answered accept, and after every stop of a worker the
orchestrator checks the worker's workspace branch and merges it into the main workspace branch
itself when it is not in yet, keeping both sides' decision-log lines, as the user chose.

Two idle workers, at 530K and 348K tokens, were never compacted, though the standard relied on
idle compaction for a late follow-up. Claude Code documents it only for an interactive terminal,
the VS Code chat panel and the desktop app's Code tab, and a worker is a `claude --bg` session,
so the threshold the start command set most likely did nothing (inferred, not reproduced). A
`/compact` sent by message does not run either: a probe session got it as text. Past 55 idle
minutes, a follow-up now goes to a new session started in the worker's own worktree and branch,
under its name, with the earlier report. Removing the worker removes each of its sessions, newest
first, the order a live check on stopped sessions tried.

### Plugin versions

| Plugin                      | Version |
| --------------------------- | ------- |
| `ceh-build-plan`            | 2.1.9   |
| `ceh-every-session`         | 2.11.3  |
| `ceh-git-workflow`          | 3.0.9   |
| `ceh-product-direction`     | 2.1.11  |
| `ceh-session-orchestration` | 1.0.12  |

### Changed

- `ceh-build-plan` 2.1.9: `review-build-plan` gains a Rounds section, blocking fixes first in fix
  mode, and a hand-off for a fix check that still blocks. The plan-review schema's cold-round rule
  names the fix-check round, and the README says the review checks the fixes once and asks before
  a third round.
- `ceh-every-session` 2.11.2, `ceh-git-workflow` 3.0.8 and `ceh-product-direction` 2.1.11: the
  cold-round rule in the general-review, stress-test, code-review and business-plan review schemas
  names the fix-check round, word for word with the plan-review schema.
- `ceh-every-session` 2.11.3: `review-anything` gains the same Rounds section, with Done and
  Cannot judge as its verdicts and the independent reader as its fix checker, and blocking fixes
  first in fix mode. The independent reader takes a fix-check brief, and `docs/CROSS_REFERENCES.md`
  registers the duplicated Rounds section.
- `ceh-session-orchestration`: `orchestrator-scope-guard` counts the orchestrator's Read, Grep,
  Glob, Bash and PowerShell calls per incoming message and denies each past 10 unless it is run
  again, which passes once, and a new `UserPromptSubmit` entry resets the count. The standard's Rules and the README
  say so.
- `ceh-session-orchestration` 1.0.10: `orchestrate-worker-sessions` step 5 words a review task's
  `done_when` as the review skill's own end, never "a done verdict with every finding fixed", and
  step 4's first task follows it. Step 6's relay list restates every open decision block in full.
- `ceh-session-orchestration` 1.0.11: `orchestrate-worker-sessions` gives a worker's workspace
  branch a route. The start prompt asks to land only the code branch, step 6 offers land only when
  the code branch has commits not in the default branch and names a workspace-only report accept,
  and step 7's new item **The worker's workspace branch** checks and merges that branch after
  every `claude stop`. The Rules and the README name the merge among the orchestrator's own
  actions.

### Fixed

- `ceh-git-workflow` 3.0.9: the workspace sync hook commits and merges a worktree session's workspace
  branch when the session's `cwd` is inside its own `.agents_workspace`, where it did nothing
  before. Two regression tests cover the session-end merge and the Stop commit
  (`fix/20261128-115700-workspace-sync-nested-cwd`).
- `ceh-session-orchestration` 1.0.12: `orchestrate-worker-sessions` step 5 gains **A late
  follow-up**: past 55 idle minutes the orchestrator stops the worker and starts a new session in
  its worktree with the earlier report, a landing task included. Step 7 runs `claude rm` on every
  session under the worker's name, newest first. The start command drops
  `CLAUDE_CODE_IDLE_COMPACT_MIN_TOKENS`, and the Rules, the README and the compatibility line drop
  the idle-compaction claim (`fix/20261128-140657-worker-idle-compaction`).

## 2026-11-27

An orchestrator session read a user's request for review subagents as leave to write, review and
land a plan itself, though its standard says it edits no project file and starts no subagent.
Written guidance had already failed there, so `ceh-session-orchestration` now enforces it with a
PreToolUse hook. `orchestrator-scope-guard` denies the orchestrator's own edits inside its
repository, except its orchestration file, handoffs, the decision log and `.gitignore`. It also
denies the orchestrator's subagent calls. Its reason says to start a worker and to put any
subagent request in the worker's brief. It knows the orchestrator by the lock file the loader
writes, so workers, other sessions and headless runs are left alone, and any input it cannot
read lets the call through.

A headless `claude -p` run used to become the orchestrator whenever the loader was on, unless it
set `CEH_DISABLED_HOOKS=load-orchestrator`. The loader now skips such a run by itself, through
`CLAUDE_CODE_SESSION_ATTENDED=0`, which Claude Code 2.1.332 sets in headless runs. That variable
is observed, not documented, so a missing value keeps the old behaviour and the kill switch stays
the manual override.

A worker's branch used to stay behind for the user to land, and nothing told the orchestrator
when it was merged. Now a worker whose branch has new commits asks in its report whether to land,
and on the user's "land" the same worker lands its own branch, on a task that quotes the user's
words. Once a read-only merge check confirms it, the orchestrator removes the worker with
`claude rm`, with no second question. A report now takes up to four answers: land, keep the
branch, reject, and reply for a blocked report. Tasks held at the worker limit are written to the
orchestration file, so a new orchestrator session still has them. The 60 and 5 minute reuse
window is gone: each worker starts with `CLAUDE_CODE_IDLE_COMPACT_MIN_TOKENS=100000`, and the
plugin relies on Claude Code's idle compaction, not yet verified for a background worker.

With several sessions open in one repository, nothing showed which one was the orchestrator, the
one session the user talks to. `ceh-session-orchestration` now carries a mod of its own,
`role-label.tsx`, that adds `orchestrator` or `worker` to the footer's mode labels, beside
`ceh-every-session`'s `folded replies (mod)` when both are installed. It reads the role after the
loader has run at each SessionStart: a worker by `CEH_ORCHESTRATION_WORKER`, the orchestrator by
a lock the loader wrote naming this session. A session with neither role, or with
`load-orchestrator` turned off, shows no label. The role label needs no change to
`ceh-every-session`.

The user found `ceh-every-session`'s summary replies too abstract and kept asking to have points
explained. A read of 70 such requests in past transcripts grouped them by what the reply lacked:
a claim with no mechanism, a decision question with no stakes, an undefined term, a pointer such
as "item 5" in place of the thing, and a second explanation that failed again. The output style
now asks for each of these: a plain definition on first use, a short name for anything pointed
at, one clause of how a problem happens with one concrete instance, a decision question and
options that say what they change, and the explanation the user asked for first, in a new form
when they ask again. Each rule carries its own length limit, because longer replies are not the
aim, and the decision block keeps its lines, so the folded-reply mod still draws its options. A
rerun of the transcript mining after some weeks of use is the planned check.

The user keeps many nested repositories, git-ignored, inside one folder, and wanted one
orchestrator there to hand out work in each. Every worker used to start in a worktree of the
orchestrator's own repository, which holds none of the git-ignored ones. Now the orchestrator
picks each task's repository, the nearest folder above its files with a `.git` entry, never a
`.agents_workspace` one, and starts the worker there, with its git checks run in that repository.
The orchestration file records it as the worker's optional `repo`, so every existing file stays
valid. A task across two repositories is split into one worker each. When the second needs the
first's result, it waits in the file with `after` until the first has landed, and the user is
asked about it if the first ends any other way. A hub's live check by the user is still to come.

### Plugin versions

| Plugin                      | Version |
| --------------------------- | ------- |
| `ceh-every-session`         | 2.11.1  |
| `ceh-session-orchestration` | 1.0.8   |

### Added

- `ceh-session-orchestration` 1.0.5: the `orchestrator-scope-guard` PreToolUse hook and its
  fixtures in `validate.py`.
- `ceh-session-orchestration` 1.0.6: the landing flow, the four report answers, and the `held`
  list and `answered` task status in `orchestration-instance/v2`, with a fifth model rule and
  its fixtures.
- `ceh-session-orchestration` 1.0.7: the `role-label.tsx` mod, its state contract and its
  `claude plugin test` cases.
- `ceh-session-orchestration` 1.0.8: the optional `repo` key on a worker and a held entry, the
  `after` key on a held entry, a sixth model rule and more rule-5 clauses with their fixtures, a
  Repo column in both rendered tables, and a scope-guard fixture for a hub, all in
  `orchestration-instance/v2`, and the README's "Running from a hub".

### Changed

- `ceh-every-session` 2.11.1: the output style defines terms on first use, names what a reply
  points at, gives a problem's mechanism and one instance, says what a decision and each option
  change, and puts an asked-for explanation first, each rule with a length limit. The example
  decision block shows the new wording.
- `ceh-session-orchestration` 1.0.5: `load-orchestrator` skips a headless run. In
  `orchestrate-worker-sessions`, the no-user rule and the start-prompt step now agree with the
  guard, and the rules name the handoff and decision-log exceptions and say that a subagent
  request goes into the worker's brief.
- `ceh-session-orchestration` 1.0.6: `orchestrate-worker-sessions` drops the reuse window for idle
  compaction, summarises a split request at its last report, runs tasks that need no plan on
  `haiku` or `sonnet`, and runs one worker at a time outside git. `orchestrator-scope-guard`
  allows `.agents_workspace/BACKLOG.md`.
- `ceh-session-orchestration` 1.0.8: `orchestrate-worker-sessions` starts each worker from its
  task's repository in a subshell, runs every git check there, names workers and the handover
  after the hub, runs one worker at a time only in a hub folder that is no git repository, and
  settles a waiting entry when its worker lands or ends.

## 2026-11-26

The descriptions of `review-anything` and `audit-anything` no longer carry a "Not for" pointer.
Step 1 of each skill already routes a subject another skill owns, and hands work in the wrong
state to the other of the two after a git check, so the pointer repeated in the description a
job the body does. No misroute was observed: this is a consistency cleanup, not a measured fix.

`write-code-review` saves each review as a round of a review file, but its frontmatter still
listed `disallowed-tools: Edit Write` from before it saved anything, so loading the skill took
away the tools its own save step needs. The line is gone, and `validate.py`'s `templates` check
now fails any skill that cites a template while disallowing Edit or Write.

A code review could still be saved by hand, as plain Markdown in the review folder, by a session
that never loaded `write-code-review`, which left the file unchecked. The skill-started guard now
holds a write under `.agents_workspace/product/review/code/` until `write-code-review` or
`address-review-comments` has started, as it already does for the changelog and the README.

`write-code-review`'s description said "a pull request or someone else's diff", while its body
already saves a review of a local diff and has a gate mode for a change no human reviews before it
lands. A session reviewing its own unmerged branch therefore never loaded it and briefed review
subagents by hand. The description now names a diff before it lands, a pull request or your own
unmerged branch, and the saved review file.

Switching to a branch that lacks a plugin left that plugin's git-ignored `__pycache__` folders on
disk, and `validate.py` read the leftover folder as a plugin and failed locally with seven
problems. It now skips a plugin folder whose files git all ignores. No plugin version moves.

A question such as "why didn't you use X" had no skill. `diagnose-session` covers a whole session
with four analysts and a saved report, and `prevent-repeat-mistake` starts once the cause is
known, so a session asked about one turn answered from hand greps and went straight to proposing
fixes. `explain-action` owns that moment: it finds the turn in the transcript, quotes the
instruction that applied and what was done instead, names the cause, changes nothing, and asks
before any fix, because the answer may show there was no error. It sits in `ceh-every-session`
because the question can come in any session.

`docs/VISION.md` gets two wording fixes with no change in meaning. Its opening paragraph is
rewrapped at the 100-character width the rest of the prose uses, and principle 6's "One that
spans several splits" now reads "One that spans several rows is split", so "splits" cannot be
read as a noun. No plugin version moves.

The vision's On demand row now also covers splitting a session's work across worker sessions, and
the strategy's sentence on the On demand plugins names the same three activities. This makes room
for a planned plugin in which one main session starts, briefs and closes full worker sessions, so
the person talks to one session only. The vision's "Changing this file" asks for that widening in
its own PR before the plugin lands. That change moves no plugin version.

The new On demand plugin `ceh-session-orchestration` lets a person talk to one Claude Code session
while full worker sessions do the work. Its model-only standard, `orchestrate-worker-sessions`,
tells the main session to start one worker per task with `claude --bg --worktree`, brief it with a
YAML task block by cross-session message, read the worker's YAML report block, and stop the worker
once the user accepts the report. The start prompt lets the orchestrator assign and narrow a
worker's tasks inside its own folder, never widen them, because the first trial worker refused a
task until its prompt allowed it. Every event goes to one instance file,
`orchestration-instance/v1`, checked by a pydantic model on every write with its Markdown
rendered beside it, so the orchestrator still knows its workers after compaction. The root
`README.md` On demand row now uses the vision's wording.

With the plugin installed, a session a person starts loads the orchestrator standard by itself, at start and again after compaction, through a `SessionStart` hook. A worker does not: the
orchestrator starts each one with `CEH_ORCHESTRATION_WORKER` set through `--settings`, and the
hook stays silent when that variable has any value. The worker's start prompt says it is a worker
too, so a worker whose variable never arrives still ignores the standard. Listing
`load-orchestrator` in `CEH_DISABLED_HOOKS` stops the hook.

The root `README.md`, `docs/TESTING_WORKFLOW.md`, `docs/RETRO_WORKFLOW.md` and
`tools/setup/README.md` named counts, triggers and behaviour their sources no longer have. Each now
matches what the plugins and the setup script ship. No plugin version moves.

A new main session can now restore an open orchestration instance after a crash. When the earlier
orchestrator is no longer running, the standard names the instance and asks the user. On a yes it
resumes each stopped worker that still has a task out with `claude --bg --resume <full sessionId>`
and no other flag, and sends it a handover message that quotes the user. A live trial showed that
a short id or any flag starts a copy instead, and that a worker started with the 1.0.0 start
prompt refuses a handover, so the start prompt gains a sentence that accepts one. A worker that is
gone or refuses is marked lost, and its unfinished task can go to a fresh worker. The instance now
records each worker's full session id, and a worker is lost only when `claude agents --json --all`
no longer lists it.

The orchestrator is now one long-running session per repository on a machine, not a task-based
instance. Its file, `orchestration-instance/v2`, is `.agents_workspace/orchestration/<machine>.yaml`,
named by the hostname so a file synced in from another machine is never read as this one's. It
holds only the workers: each records the session it reports to and the model it started on, and
the file counts the workers started so a name is never reused. The instance name, its open and
closed status and the orchestrator block are gone. A new session takes over every worker that
reports to another session, without asking, and sends a handover message to each one with a task
out. A worker leaves the file once `claude rm` removes it, its closed session is gone, or the user
has been told it is lost. An open `v1` instance is no longer restored, and `v1` files stay as
written.

A live check found two gaps in that change. The session's name can change after a worker is
briefed, so a worker could report to a name the session no longer held.
The orchestrator now reads its name from `ListAgents` again before starting a worker, before
sending a task, on a report and on an idle notice, and sends the handover on a mismatch, and a
worker whose report cannot be sent waits for one. The loader hook also prints a startup line for the
user, so the user sees that the session is the orchestrator, not only the model.

`orchestrate-worker-sessions` gave the wrong reason for that re-read. A session's messaging name
does not change while it runs: it changes when the session is resumed, taking its title as its
name, and right after `/rename`. The skill now says so, and its takeover step says compaction
keeps the name while a resume can change it. The mechanism is unchanged.

Four changes the user asked for in the orchestrator. A second session in a repository whose
orchestrator still runs no longer becomes an orchestrator and takes over its workers: the loader
hook keeps a lock file in the temp folder naming the orchestrator, checks it against
`claude agents --json`, and on a live lock loads no standard and names the orchestrator in its
startup line. When the sessions cannot be listed, it loads the standard anyway and says the check
could not run. The orchestrator now starts one worker per task that can run in parallel, and
gives tasks that must run in order to one worker, one task after another. The new
`CEH_ORCHESTRATION_MAX_WORKERS`, default 5, caps the workers it runs at once, and tasks past the
cap wait for a worker to close. Every reply that relays a report lists all reports still awaiting
the user's verdict, so reports from several workers no longer scatter across the session.

### Plugin versions

| Plugin                      | Version |
| --------------------------- | ------- |
| `ceh-every-session`         | 2.11.0  |
| `ceh-git-workflow`          | 3.0.7   |
| `ceh-session-orchestration` | 1.0.4   |

### Added

- `ceh-every-session` 2.11.0: the `explain-action` skill, which answers why the agent did or did
  not do something in one turn of the current session. The description budget in `validate.py`
  rises by its 297 characters.
- `ceh-session-orchestration` 1.0.0: the `orchestrate-worker-sessions` standard, the
  `orchestration-instance/v1` format with its template, schema, model and `artifact.py`, the
  artifact check and generated-file guard hooks, `scripts/load-orchestrator.py` on `SessionStart`,
  and the `CEH_ORCHESTRATION_WORKER` variable that marks a worker.

### Changed

- `ceh-session-orchestration` 1.0.1: `orchestrate-worker-sessions` restores an open instance in a
  new main session, its start prompt accepts a handover, and a worker is `lost` only when
  `claude agents --json --all` no longer lists it.
- `ceh-session-orchestration` 1.0.2: one orchestration file per repository per machine,
  `orchestration-instance/v2`, with state kept only for the workers, a takeover at load that asks
  nothing, workers removed from the file once they are gone, the session's name read fresh at
  each worker event, and a startup line from the loader hook.
- `ceh-session-orchestration` 1.0.4: one orchestrator per repository, enforced by the loader
  hook's lock file, one worker per parallel task up to `CEH_ORCHESTRATION_MAX_WORKERS` (default
  5), and pending reports relayed as one list until the user's verdict.
- `ceh-every-session` `review-anything` and `audit-anything`: the "Not for" pointer is removed
  from each description, and the audit description takes a colon before its second clause.
- `ceh-git-workflow` 3.0.7: `write-code-review`'s description covers a review of your own
  unmerged branch, with "review my branch" as a trigger.
- `docs/VISION.md`: the opening paragraph is rewrapped and principle 6 reads "One that spans
  several rows is split". Both are wording fixes with no change in meaning.
- `docs/VISION.md` and `docs/STRATEGY.md`: the On demand activities include splitting a session's
  work across worker sessions.

### Fixed

- `README.md`: the Every Session row lists `record-project-decisions` and `find-available-guide`,
  the Python Service and Web Frontend rows name their reviewer agents, and Prerequisites counts
  two plan plugins that use uv.
- `docs/TESTING_WORKFLOW.md`: `ceh-testing` has 9 skills, "shrink the diff" triggers
  `shrink-diff` only, and a report-only audit skips check 2.
- `docs/RETRO_WORKFLOW.md`: the out-of-repo route covers memory and other repos, the older
  `retros/` folder is read, and `prevent-repeat-mistake` also drafts rungs 1 and 2.
- `tools/setup/README.md`: enabling a plugin needs no extra yes, and the install-page fallback
  applies when the installer is not on PATH.

- `ceh-git-workflow` 3.0.5: `write-code-review` no longer disallows Edit and Write, so it can
  write its review file.
- `validate.py`: the `templates` check rejects a skill that cites a template and disallows Edit
  or Write.
- `ceh-git-workflow` 3.0.6: the skill-started guard holds a write to a code review file until
  `write-code-review` or `address-review-comments` has started.
- `validate.py`: a plugin folder holding only git-ignored files, such as `__pycache__` left by a
  branch switch, is no longer checked as a plugin.
- `ceh-session-orchestration` 1.0.3: `orchestrate-worker-sessions` says the session's name changes
  on resume and right after `/rename`.

## 2026-11-24

`analyze-competitor` now builds each competitor's HTML page with a script instead of by hand. Its
step 9 used to have the agent fill `assets/report-page.html` from the report YAML, so nothing kept
the page in step with its source, and a new report's page never showed up in the nav of the
others. `scripts/render-page.py` validates the YAML through the skill's own `artifact.py`, takes
the page's `<head>` and CSS from the template, fills its competitor blocks, escapes every value,
turns Markdown code spans and bold into HTML, and lists every page in the folder in its nav. A
rerun on an unchanged YAML leaves the page alone. `design-ui` still picks the theme, and the
script links the one theme already in `themes/`, and exits 2 when that stylesheet is missing.

`docs/IDEAS.md` takes in the Adopt now and Build ideas from the twelve competitor reports
analysed or re-analysed this day. Ideas that do the same job as an open entry are merged into it, those already
built or already rejected are left out, and the rest are new open rows. The intro and the idea
cells no longer narrate what each competitor does, since the Source column already names it.

Every plugin README is now written for the person deciding whether to install the plugin and
learning to use it, because the docs site publishes each README as that plugin's page and it read
like maintainer notes. All 21 READMEs share one fixed set of sections, in one order: Install,
Skills, Agents, Hooks, Settings, How it works, Not this plugin, Where its files live. A section
with nothing to say keeps its heading and one line, so a reader finds each part in the same place
on every page. Install links to Getting started instead of repeating an install command.
Maintainer detail (hook wiring, schema names, measurements, incidents, history) moved word for
word to a new `docs/DESIGN_NOTES.md` in 19 of the plugins, or to `docs/ARCHITECTURE.md` in
`ceh-workflow-builder`, which the site does not publish. A new rule, `decision-plugin-readme-sections.md`, holds
the section set. The site now uses the root `README.md` as its home page in place of a
hand-written copy, and no longer publishes `docs/VISION.md` or `docs/STRATEGY.md`, which stay in
the repo for maintainers.

The site's home page is a splash page again, generated rather than hand-written. Its hero tagline
is the README's first paragraph, and below it come the README's lifecycle stage table and cards for
the guides and reference pages, so the landing text still has one home in `README.md`. The wide
table of every plugin stays on GitHub only. The Plugins page opens with links to each stage's
section. No plugin version moves.

The workspace sync hook in `ceh-git-workflow` now pushes the main `.agents_workspace` branch to the
upstream it tracks, because waiting on a separate sync script left workspace commits off the
remote for too long. The push runs in a background process after the hook commits or merges, so a
slow network never holds up a turn. When the remote has moved on, the hook fetches only that
branch, merges it while the workspace has no uncommitted files, aborts a conflict, and pushes once
more. A branch with no upstream is never pushed, so setting the upstream is what turns the push
on, as the new `decision-workspace-sync-push.md` records. The next session start tells the agent
when a push did not go through.

### Plugin versions

| Plugin                         | Version |
| ------------------------------ | ------- |
| `ceh-ag-ui`                    | 1.1.8   |
| `ceh-blog-and-seo`             | 2.0.16  |
| `ceh-build-plan`               | 2.1.8   |
| `ceh-check-build-against-plan` | 1.1.25  |
| `ceh-codebase-explanation`     | 1.3.25  |
| `ceh-coding-conduct`           | 2.5.23  |
| `ceh-competitor-analysis`      | 1.2.19  |
| `ceh-documentation`            | 1.0.16  |
| `ceh-every-session`            | 2.10.7  |
| `ceh-git-workflow`             | 3.0.4   |
| `ceh-product-direction`        | 2.1.10  |
| `ceh-python-library`           | 1.0.6   |
| `ceh-python-service`           | 1.1.15  |
| `ceh-security-audit`           | 1.1.20  |
| `ceh-session-learning`         | 2.0.11  |
| `ceh-testing`                  | 1.6.33  |
| `ceh-ui-design`                | 1.0.14  |
| `ceh-usability-audit`          | 1.2.21  |
| `ceh-web-frontend`             | 1.3.8   |
| `ceh-workflow-builder`         | 1.4.16  |
| `ceh-workflow-runner`          | 1.1.15  |

### Added

- `ceh-git-workflow` workspace sync: pushes the main workspace branch to its upstream, merges the
  remote on a rejected push, and notes an unpushed branch at session start.
- `.claude/rules/decision-workspace-sync-push.md`: setting the upstream authorizes the push.

- `ceh-competitor-analysis:analyze-competitor`: `scripts/render-page.py`, which renders
  `<slug>.html` from `<slug>.yaml`.
- `.claude/rules/decision-plugin-readme-sections.md`: the fixed README section set, named in
  `plugins/CLAUDE.md` and in the `add-plugin-component` checklist.
- `docs/DESIGN_NOTES.md` in the plugins whose READMEs held maintainer detail.

### Changed

- `ceh-competitor-analysis:analyze-competitor`: step 9 runs `render-page.py` and says the page is
  never edited by hand. `decision-skill-bundled-files.md` and `plugins/CLAUDE.md` list the script
  among the allowed script bundles.
- `docs/IDEAS.md`: 67 new open rows and 81 ideas merged into existing rows from the 2026-11-24
  competitor re-analysis, and competitor commentary removed from the intro and the idea cells.
- All 21 plugin READMEs: rewritten on the fixed section set for the person installing the plugin.
- `docs/CROSS_REFERENCES.md`: the `ceh-usability-audit` README row names its new sections.
- Docs site: `scripts/sync-docs.mjs` publishes the root `README.md` as the home page, sends links
  to it to the site root, clears its generated pages before each run, and drops `docs/VISION.md`
  and `docs/STRATEGY.md`. The hand-written `index.mdx` and the two sidebar entries are gone, and
  the docs workflow no longer watches the two files.
- Docs site: `scripts/sync-docs.mjs` generates a splash home page from the README's intro and
  lifecycle stage table, with Learn and Reference cards, and the Plugins page links each stage.
  The site title lives in `site.mjs`, read by the config and the hero.
- `ceh-git-workflow`: the README and `docs/DESIGN_NOTES.md` describe the push in place of "never
  pushes", and `docs/ENVIRONMENT_VARIABLES.md` lists `GIT_SSH_COMMAND`, which the push reads.

## 2026-11-23

The user now shapes the eval cases of the repo-local `evaluate-plugin` skill. It used to write at
least 15 cases per plugin, read in practice as 15 per skill, and graded each component against its
own text, with no say from the person who decides whether it is good. It now drafts a small set,
then asks once, before any paid run, what a good and a bad result looks like per component, and
which of three sizes and how many runs to pay for, each shown with its noise floor and its cost
from real runs. It also takes up the grader advice of the official plugin-eval doc, checks every
regex grader against a correct and a wrong sample for free, and says why it writes the cases
itself instead of running `claude plugin eval init`. That skill change moves no plugin version.

The plugin eval cases written before that change are archived, so the next evals start anew under
the new flow. `ceh-build-plan/evals/` and `ceh-product-direction/evals/` moved to `archive/`, with
their git-ignored local results, and the two plugins no longer ship them.

An audit of `evaluate-plugin` found that its hill-climb converter could lose a paid round. One
blank or cut-off transcript line stopped the conversion before any result was written, a rerun
that died early passed the previous round's results off as its own, and an errored run left its
transcripts in the temp folder. The script now skips unreadable lines, records a run it cannot
convert as an error row, clears the earlier run of a variant first, and removes or names every
temp directory. The skill's spending ceiling now covers every paid run of a session together,
where two suite invocations could each spend all of it. Its report has a template and a schema,
and a hill-climb saves to a dated folder a second one cannot overwrite. No plugin version moves.

`evaluate-plugin` then became easier to read without losing a rule. Its terms are defined where
they are first used: the three strictness levels with an example prompt each, the noise floor
with a worked number, an arm, and `Δ`. Dense paragraphs became tables and ordered sub-steps: the
drafted case set, the three sizes, the probe, the flags of a paid run, and one round of the
hill-climb script. The failure table now says a skill that does not load points at its
description even at the supportive level, and `add-plugin-component` says the same.

The competitor analysis of Anthropic's own skill library, anthropics/skills, added nine open
ideas to `docs/IDEAS.md`. Six are the mechanisms worth taking: fail only on errors a change added,
a held-out split and a self-critical grader for description tuning, a blind reader test for docs,
an MCP server skill, and a dated API-drift table in the stack skills. Three come from how its
skills are written, which reads as tuned for Claude: trigger descriptions about three times our
300-character cap, sections named by the subject, and stack skills that keep only the failure
points the model would miss. Nothing is built yet, and no plugin version moves.

The first `claude plugin eval` run of `ceh-ui-design:design-ui` found two gaps in the skill body.
The skill fired at all three strictness levels and stayed quiet on both near-misses, and it lifted
the outcome score from 0.33 to 0.83 on average. But no final reply opened with the five
design-pass answers the Output asks for, and a restyle hand-rolled a `.pill` class for status
instead of the theme's `.badge`. The Output now asks for five labeled lines first, which took
the replies holding all five from 0 of 6 to 5 of 6, and the status rule names `.badge`, which
every run then used.

Those cases, and a second suite written a different way for comparison, are archived in
`archive/ceh-ui-design/` and do not ship with the plugin. `evals/` holds seven cases with one
claim per grader and three runs per arm. `evals-interactive/` holds eight cases that cover more
of the skill, each graded by one LLM judge over six to eight claims. Only the first led to a
plugin fix, because a failed grader there names the gap, so the next cases follow its shape.

### Plugin versions

| Plugin                  | Version |
| ----------------------- | ------- |
| `ceh-build-plan`        | 2.1.7   |
| `ceh-product-direction` | 2.1.9   |
| `ceh-ui-design`         | 1.0.13  |

### Added

- `docs/IDEAS.md`: nine open ideas from the anthropics/skills analysis, six from its mechanisms
  and three from how its skills are written.
- `archive/ceh-ui-design/evals/` and `archive/ceh-ui-design/evals-interactive/`: the two
  plugin-eval suites for `design-ui`, seven and eight cases, kept for reference.

### Changed

- `.claude/skills/evaluate-plugin`: case-set size and good-result criteria are the user's call in
  one round before the probe, a headless run starts no paid run, cost comes from
  `aggregate-result.json`, grader rules from the doc, a free regex check, a judge row in the
  failure table, and a note on `claude plugin eval init`.
- `ceh-build-plan`, `ceh-product-direction`: the eval cases move to `archive/<plugin>/evals/`.
- `.claude/skills/evaluate-plugin`: terms defined on first use, tables for the case set, the
  sizes and the flags, the probe as three ordered sub-steps, the hill-climb round as a numbered
  list, the Linux `bubblewrap` and `socat` requirement moved to `compatibility`, and the row
  fields moved to the script's docstring.
- `.claude/skills/add-plugin-component`: the failure reading tells a skill that does not load
  from one that loads and still fails.
- `decision-frontmatter-scalars.md`: a frontmatter value holding `: ` takes double quotes, not
  single. The prettier pre-commit hook rewrites single quotes to double on every commit, and all
  39 `argument-hint` values in the repo are already double-quoted, so the rule now says what the
  files hold. The skill template and `add-plugin-component` say the same.

### Fixed

- `ceh-ui-design:design-ui`: the final reply opens with the five design-pass answers as labeled
  lines, and a status is the theme's `.badge`, never a pill class of the model's own.
- `.claude/skills/evaluate-plugin/scripts/plugin_eval_round.py`: tolerant transcript parsing, an
  error row for a run that cannot be converted, stale output cleared before a round, temp
  directories removed for errored runs too, `claude` started by its resolved path with no shell,
  and new `--target` and `--timeout-s` options. Tests in
  `tools/validate-plugins/tests/test_plugin_eval_round.py`.
- `.claude/skills/evaluate-plugin`: one ceiling across all paid runs, a `plugin-eval-report/v1`
  template and schema, dated hill-climb and trigger-set names, every flag the script passes
  named, Python 3.9+ in `compatibility`, a done condition for a run with no user, and the
  template's section order.
- `decision-skill-bundled-files.md`: the repo-local skills `model-audit` and `evaluate-plugin`
  are named among the skills that carry scripts.
  `validate.py`'s `artifact-paths` check drops its allowance for `ceh-build-plan/evals/*`, which
  no file matches any more.

## 2026-11-22

A product now gets a feature list before its features are planned. Nothing sat between the vision
and the build plan of one change, so each plan was written from whatever seemed next and no file
listed the features, their requirements or their acceptance criteria. The new skill writes a lean
`PRD.yaml`: the features in build order, each with its user, requirements, acceptance criteria,
status and build plans, plus the product-wide requirements and the features it refuses. It leaves
out the problem, audience, goals and milestones of a classic PRD, which the vision, the strategy
and the business plan already hold. Per
`.agents_workspace/product/plan/20261122-000752-product-requirements-skill.yaml`.

The Build stage now uses that list. A plan for a feature takes the feature's requirements as its
scope and its acceptance items as phase checks, and the PRD shows the feature as planned, then as
built once every plan it lists is built. Asked what is next, the advisor names the first feature
with no plan whose dependencies are built. A request the PRD does not list is still planned, and a
repo without a PRD works as before. Per
`.agents_workspace/product/plan/20261122-000752-product-requirements-readers.yaml`.

The technical decisions several features share now have a moment of their own. They used to be
made inside each build plan's Design, reached `ARCHITECTURE.yaml` only after that plan was built,
and were never read back when the next plan was written. The new skill settles the stack, the
data model, the components and their interfaces before the first plan, and writes them into
`ARCHITECTURE.yaml`, with each diagram of what is not built yet marked `planned`. A build plan
now reads them and follows them. There is still one architecture file:
`ceh-codebase-explanation:document-architecture` keeps drawing what is built, and removes the
mark when the code matches. Per
`.agents_workspace/product/plan/20261122-000752-technical-design-skill.yaml`.

The technical design has a section of its own in that file. It was first appended to the Key
Decisions log, the dated history every built plan also appends to, so finding the stack meant
scanning the whole log. The Technical Design section holds one entry per topic with the choice
and its reason, edited in place, and the log keeps what changed and why. Per
`.agents_workspace/product/plan/20261122-072748-technical-design-section.yaml`.

An entry of that section now holds a contract, not one paragraph. A technical design is a data
model, a route table, a stack with the commands that run it, and one `choice` paragraph could
hold none of them. `choice` is Markdown with lists, tables and code blocks, and an entry may
have small parts, its sub-sections. A part over 30 lines is refused and becomes a topic of its
own. Per `.agents_workspace/product/plan/20261122-085803-technical-design-contract-entries.yaml`.

The two new skills now have `claude plugin eval` cases, 15 each, built to stay hard for later
models. Trigger cases load the competing plugins, so the model has a real wrong skill to pick,
and outcome cases plant traps a capable model can still miss: a business plan beside the vision,
a dropped feature whose id must not be reused, a switch to PostgreSQL that collides with an
accepted "standard library only" decision. Both skills fired 3/3 when the request named the
moment or only the task, and 0/3 when the user asked for less, which stays the target. With the
skill, the first-write cases score 0.92 to 1.00 against 0.00 without it. Per the eval reports in
`.agents_workspace/product/eval/plugin/ceh-product-direction/` and
`.agents_workspace/product/eval/plugin/ceh-build-plan/`.

The two skills now also fire when the user asks for less, such as "a quick list in chat is
probably fine" or "a line in the README is plenty". Each description names that lighter route and
says the skill still applies, with every trigger phrase kept as it was. The PRD skill's competing
cases rose from 0 of 6 to 5 of 6 and the technical design skill's from 0 of 6 to 3 of 6, while
every supportive and neutral case stayed at 3 of 3 and every near-miss stayed quiet. Per
`.agents_workspace/product/fix/20261122-143657-prd-and-technical-design-descriptions.yaml`.

An independent audit of the two skills found no blocking defect and 20 smaller ones, and 18 are
fixed here. The PRD skill handed off straight to planning and skipped the technical design, the
technical design skill looked for `PRD.yaml` in one folder only, and the architecture schema
named two different templates for a new file. The rest were steps written only under Output,
rules an agent could not follow as written, and schema wording that disagreed with the model.
The descriptions are unchanged, so the trigger results above still hold. Per
`.agents_workspace/product/audit/general/20261122-204415-54049974-7429-4e49-83c0-a5a51a80fa5b-plugins-standalone-ceh-product-direction-skills-write-product-requirements-and-8-more.yaml`.

The docs site deploys again. The workflow uploaded the site and deployed it in one job, and the
deploy step listed the run's artifacts within a second of the upload, before GitHub's listing
showed the new one, so the deploy failed with "No artifacts named github-pages were found"
([actions/deploy-pages#451](https://github.com/actions/deploy-pages/issues/451)). No plugin
changed.

The product requirements keep the features a later version replaced. When version 2 of a product
changed what a built feature did, the file had two choices: overwrite the feature's requirements,
which lost why it was built that way, or keep both texts, which left a file that contradicted
itself. `PRD.yaml` now takes a `replaced` list beside its features, the way `ARCHITECTURE.yaml`
keeps its Key Decisions beside the Technical Design. The new behaviour gets a new id, and the old
feature moves to `replaced` with its successor, the reason and the plans that built it, so the
feature list is always the product as it is now. Per
`.agents_workspace/product/plan/20261122-225429-prd-replaced-features.yaml`.

### Plugin versions

| Plugin                     | Version |
| -------------------------- | ------- |
| `ceh-build-plan`           | 2.1.6   |
| `ceh-codebase-explanation` | 1.3.24  |
| `ceh-documentation`        | 1.0.15  |
| `ceh-every-session`        | 2.10.6  |
| `ceh-product-direction`    | 2.1.8   |
| `ceh-python-service`       | 1.1.14  |

### Added

- `ceh-product-direction:write-product-requirements`: drafts `.agents_workspace/product/PRD.yaml`
  from the vision, the strategy and the repo, asks the owner one round of questions, and tests
  that each requirement is observable and each acceptance item checkable. It reads no business
  plan.
- The `prd/v1` format, with its model and renderer: a feature id is unique, a dropped feature
  keeps its id among the non-goals so no later feature takes it, a dependency names a feature
  listed earlier, a `todo` feature has no plan, and a plan path has one spelling: forward
  slashes, repo-relative, listed once.
- `ceh-build-plan:write-technical-design`: settles the decisions two or more features depend on,
  or that cost a migration to reverse, writes each as one entry of the Technical Design section
  of `.agents_workspace/product/ARCHITECTURE.yaml` with the option it rejected, and draws the
  diagrams they imply.
- `architecture/v3` takes an optional `technical_design` list, one entry per topic with `topic`,
  `choice`, `reason` and optional `parts`, rendered as a numbered Technical Design section
  before Key Decisions, each part a numbered sub-section listed in Contents. `choice` and a
  part's `body` are Markdown. An empty list, a topic used twice, a part over 30 lines, and a
  heading line or an unclosed code block in any of the texts are errors. A change edits the
  entry in place and adds one Key Decisions entry, and where an entry covers a topic the log on
  that topic is its history. An older installed copy of the format exits 1 on a file that holds the key, so a
  skill that reads the file stops and an older plugin's render hook blocks the write, until
  that plugin is updated.
- `architecture/v3` takes an optional `planned: true` on a diagram of what is not built yet,
  rendered as `**Planned:** not built yet.` under its heading. `false` is an error, so a built
  diagram has one spelling. A session with an older copy of the format rejects a file that holds
  the key until that plugin is updated.
- `claude plugin eval` cases for `ceh-product-direction:write-product-requirements`
  (`ceh-product-direction/evals/prd-*`) and `ceh-build-plan:write-technical-design`
  (`ceh-build-plan/evals/td-*`): per skill, six trigger cases at three strictness levels, five
  near-misses, and four outcome cases graded on the file the run leaves. Run them from
  `plugins/standalone` with `--eval-dir`, so a case may load its competing plugins, and with
  `--allow-tools Edit Write`, because Windows refuses a shell grant. The two cases tagged
  `needs-shell` run on Linux or macOS only.
- `validate.py`'s `artifact-paths` check allows a product `.md` path under `*/evals/*`, because
  an eval fixture seeds the Markdown generated beside each YAML and its graders read it.

### Changed

- `decision-business-plan-readers.md` names the product requirements among the documents whose
  writer never reads the business plan.
- `docs/STRATEGY.md` and `docs/GETTING_STARTED.md` name `PRD.yaml` among the files Shape writes.
- With the Technical Design section: `ceh-build-plan:write-technical-design` puts the exact
  contract of each topic in its entry and a small sub-section in a part.
  `ceh-build-plan:write-build-plan` follows the entries, cites a part by its topic and title, and
  where an entry covers a topic the Key Decisions on that topic are history.
  `ceh-build-plan:implement-from-plan` edits an entry the build departed from.
  `ceh-codebase-explanation:document-architecture` leaves the section as written.
  `find-product-market-fit`, `write-concept-docs` and `record-project-decisions` read it where
  they read the Key Decisions.
- The description budget in `validate.py` rises by the new skill's description, and the
  `artifact-paths` check rejects a reference to `PRD.md`.
- `ceh-build-plan:write-build-plan` reads `PRD.yaml` when it exists, plans the matched feature
  from its requirements and acceptance items, and adds the plan to the feature, setting it
  `planned`.
- `ceh-build-plan:implement-from-plan` sets a feature `built` when it closes a plan and every
  plan the feature lists is built.
- `ceh-every-session:whats-next` reads `PRD.yaml` and suggests planning the first `todo` feature
  whose dependencies are built.
- `prd-schema.md` names the skills that write and read the file, and each of the three reading
  skills carries a copy of the format, registered in `docs/CROSS_REFERENCES.md`.
- `ceh-build-plan:write-build-plan` reads `ARCHITECTURE.yaml` when it exists. An accepted
  decision binds the plan, and a plan that must depart from one lists it under Open.
- `ceh-build-plan:implement-from-plan` copies no decision the log already holds, and removes a
  diagram's `planned` mark once the code matches it.
- `ceh-codebase-explanation:document-architecture` never adds the `planned` mark and removes it
  when it redraws the diagram from the code.
- `ceh-every-session:whats-next` no longer reads an `ARCHITECTURE.yaml` as proof that something
  is built, since the technical design writes that file before the build.
- The architecture format's copies in `ceh-product-direction`, `ceh-every-session`,
  `ceh-documentation` and `ceh-python-service` follow the canonical file, with no change to what
  those skills do.
- `prd/v1` takes an optional `replaced` list, each entry with `id`, `name`, `date`,
  `replaced_by`, `reason` and `plans`, rendered as `## 04. Replaced features`. An id is unique
  across the features, the non-goals and the replaced entries, and a `replaced_by` id names a
  feature, a non-goal id or a later replaced entry. A file without the key is valid and renders
  as before. An older installed copy of the format exits 1 on a file that holds the key, until
  that plugin is updated.
- `ceh-product-direction:write-product-requirements` replaces a built feature when code built
  to its old requirements would fail the new ones, and edits everything else in place.
- `ceh-build-plan:write-build-plan` plans a request that names a replaced feature from the
  feature that replaced it. The format's copies in its three skills follow the canonical file.
- `ceh-every-session:whats-next` carries the new copy of the format, with no change to what it
  does.

### Fixed

- `ceh-product-direction:write-product-requirements` and `ceh-build-plan:write-technical-design`
  load when the user asks for less: their descriptions add "even if a chat list or a hand edit
  seems enough" and "even if a README line seems enough".
- `ceh-product-direction:write-product-requirements` hands off to
  `ceh-build-plan:write-technical-design` before the first plan, checks every `VISION.yaml` and
  `STRATEGY.yaml` it reads, renders as a step of its own, and suggests
  `ceh-product-direction:write-vision-and-strategy` when the repo has neither. That skill now
  points back to it.
- `ceh-build-plan:write-technical-design` finds `PRD.yaml` and `ARCHITECTURE.yaml` at a path the
  repo's `CLAUDE.md` names, starts a missing file in its first step, records a change as a step
  of its own, says the Overview takes no `planned` mark, and lists each open `non_functional`
  item in its reply.
- Both skills keep their tests and scope under `## Rules`, the heading set of the skill template.
- A `PRD.yaml` plan path with an empty or `.` segment, such as `./plan/a.yaml`, fails the check,
  so one plan has one spelling.
- The architecture schema names the YAML template for a new file, gives `[]` as the empty
  `key_decisions`, and says the rendered Markdown opens with `schema: architecture/v3`. The PRD
  schema lists the technical design skill as a reader, and the strategy schema says which lines
  the renderer ends with a full stop. Every copy follows its canonical file.
- The `ceh-build-plan` README lists `ARCHITECTURE.yaml` among the files its hooks check, and
  `docs/PLUGIN_DEPENDENCIES.md` lists the two skills' prose references.
- `.github/workflows/docs.yml` builds the site in one job and deploys it in a second, so the
  deploy step no longer lists the artifact right after its upload.
- `model-audit.yml`: the weekly audit's commit and draft PR end with `Co-authored-by: Claude Code`,
  the attribution line sessions now use, in place of `Generated with Claude Code by CEH`.

## 2026-11-20

The repo's decision rules now load when they are needed and hold only the rule. A test showed that
a folder-level `CLAUDE.md` and a rule with `paths` frontmatter load the same way: once, on the
first read of a matching file, and again on demand after compaction. So decisions and rules stay
in `.claude/rules/`, and a folder-level `CLAUDE.md` holds only context about its subtree. Eight
rules that bind work on plugins, the marketplace manifest or the changelog now carry `paths`,
which takes about 80 lines out of every session that reads none of those files. Two rules had
grown into a history of every YAML format and the plan that added it, and are cut to the rule. No
plugin changes. Per `.agents_workspace/product/plan/20261120-104247-rules-load-on-demand.yaml`.

### Added

- `.claude/rules/decision-localized-rules.md`: decisions and rules go in `.claude/rules/`, with
  `paths` when they concern one part of the tree, never in a folder-level `CLAUDE.md`.

### Changed

- `decision-business-plan-readers.md`, `decision-changelog-sections.md`,
  `decision-every-session-admission.md`, `decision-no-bundles.md`,
  `decision-plugin-boundaries.md`, `decision-plugin-dependencies.md`,
  `decision-shared-standards-duplication.md` and `decision-version-levels.md` take `paths`
  frontmatter, so each loads when a matching file is read instead of at launch.
- `decision-artifact-validation.md` and `decision-output-templates.md` no longer list every YAML
  format: the formats are the ones with a `<schema>-model.py`.
- `CLAUDE.md` names the decision file in three places where it restated the decision: the
  workspace layout, the changelog step and the version-bump step.

## 2026-11-19

The plan skills now serve a repo whose deliverable is documents, such as a knowledge base, a docs
repo, a deck outline or an analysis, as well as software. They had assumed code: an auth and
endpoint checklist, a failing test first, and a check against "the code". Each skill now branches
only where its step differs, so a software plan reads the same steps as before, and the `plan/v2`
format and model are unchanged. A trial in a Markdown-only knowledge base planned, reviewed, built
and checked an appendix through them. Per
`.agents_workspace/product/plan/20261119-105118-plan-skills-for-documents.yaml`.

The vision now says how the library is cut, in one hierarchy: a stage holds plugins, a plugin is
one use case, and a skill is one moment. Before, `CLAUDE.md` split plugins by use case into three
tiers, the vision by lifecycle stage, and `add-plugin-component` said "not by lifecycle phase",
so the documents disagreed on the axis. A new skill now passes a five-step moment test: name the
moment, check no skill owns it, name the step the agent gets wrong without it, check scope, and
put it where the user already is. The Every step and Any step rows are renamed Core and On
demand, and the `CLAUDE.md` tier table is gone, its Core list now read from the vision. A
second PR carries the new row names and the hierarchy into the README, the strategy, the install
guide and the docs that named a tier. A third says which wins when a moment can arrive
unannounced in any session: the moment test's last step, so such a skill goes in Core, which is
why `prevent-repeat-mistake` stays in `ceh-every-session` rather than `ceh-session-learning`.

A review and an audit are now defined. The folders and the file-name forms already treated them
as two kinds, but nothing said what makes a file one or the other, so a new skill had nothing to
choose its verb or its save folder by. A review judges a proposal or a change before someone acts
on it and ends in a verdict. An audit examines something that already exists and ends in
findings. No skill is renamed here.

A second PR on the same day replaces that test and adds the third kind, the retro. The first test
asked whether someone was waiting on a verdict, which depends on reading the asker's intent. The
new one asks a fact about the work: has it been marked done or shipped? A review checks finished
work before it is marked done and ends in a verdict. An audit checks work already marked done or
shipped, by a reader independent of whoever built and checked it, and ends in findings. A retro
looks back at how the work went and ends in learnings. So "review this" about a merged document is
an audit. The rule file is renamed to match.

A third PR renames the one skill whose name used the wrong kind's word.
`ceh-git-workflow:review-recent-work` wrote a period retro under the word "review", so it is now
`ceh-git-workflow:write-period-retro`, named for the file it writes. Its procedure, its
`period-retro/v3` format and its save folder are unchanged. Per
`.agents_workspace/product/plan/20261119-191836-rename-review-recent-work.yaml`.

A fourth PR gives a review or an audit that no skill owns a skill of its own. Before, the agent
checked such a subject (a document, a design, a rule file, a plugin) in the context that wrote
it, picked its own folder and file name, and gave a verdict or not as it happened.
`ceh-every-session` now carries `review-anything` and `audit-anything`, which hand a subject with
its own skill to that skill, decide the kind from the state of the work per
`decision-review-audit-retro.md`, and hand each other the work that belongs to the other kind.
Both dispatch the new read-only `independent-reader` agent, which has not seen the session, check
its cited findings, and save the result. Per
`.agents_workspace/product/plan/20261119-191613-review-anything.yaml`.

A fifth PR closes the gaps a test-suite audit found: CI ran only `validate.py`, so 42 Python unit
tests could fail on `main` unnoticed, and two mod tests, one hook-fixture loop and one guard let a
deliberate break pass. Each fix was shown failing on that break first. No plugin version changes,
since only tests, CI and the validator change. Per
`.agents_workspace/product/audit/test/20261119-222750-ead3d83a-9fba-49d8-a3ab-3e8d6b60d94d-test-audit.yaml`.

A sixth PR fixes what an audit of `docs/VISION.md` found, where the vision gave an agent two
answers or none. Goal 5 put every check a machine can run in `validate.py`, while principle 7
allowed one only on evidence. Now principle 7 decides whether a check exists and goal 5 where it
goes. The vision said to change it in its own PR, while `decision-vision-governs.md` said to fix
either side in the same PR. Now a file that disagrees is fixed in the PR that finds it, and a
change to the vision lands first in its own PR. The rest defines a stage, the versioned workspace
and which Core plugin takes a skill, and corrects claims that no longer matched the repo. Per
`.agents_workspace/product/audit/general/20261119-222709-d8e52515-a07a-4c9e-836e-09c969999791-docs-VISION-md.yaml`.

A seventh PR fixes the workspace catch-up that skipped a merge without a word. A git call that
outlived the sync hook's 10 s timeout raised past the code that reports a failed merge, and the
hook's fail-open swallowed it, so `start` printed nothing and left the branch unmerged. A timeout
now counts as a failed git command, and the start note names the branch to merge by hand. Per
`.agents_workspace/product/fix/20261119-232900-workspace-branch-catch-up-merge.yaml`.

An eighth PR gives a subagent started with `isolation: "worktree"` the workspace too. Its worktree held the
source repo only, so it could not read a plan or keep a record, and a PR it merged waited on its
worktree's removal before the workspace recorded it. `ceh-git-workflow`'s workspace sync now runs
on `SubagentStart` and `SubagentStop`: the subagent gets its own workspace worktree, and when it
stops, that workspace is committed, its PR checkpoints made, and its branch merged back before the
hook returns, retried while parallel subagents hold the index. A live probe showed the subagent's
report reaches the caller before `SubagentStop` runs, so a caller reads the records once the
completion notice arrives. Per `.agents_workspace/product/plan/subagent-workspace.yaml`.

### Plugin versions

| Plugin                         | Version |
| ------------------------------ | ------- |
| `ceh-build-plan`               | 2.0.20  |
| `ceh-check-build-against-plan` | 1.1.24  |
| `ceh-every-session`            | 2.10.0  |
| `ceh-git-workflow`             | 3.0.2   |

### Added

- `ceh-every-session:review-anything`: a review of work not yet marked done, saved as
  `general-review/v1` in `.agents_workspace/product/review/general/`, one file per target edited
  in place, ending in `Done`, `Not yet` or `Cannot judge`.
- `ceh-every-session:audit-anything`: an audit of work already marked done or shipped, saved as a
  new `general-audit/v1` file in `.agents_workspace/product/audit/general/` on every run, findings
  worst first.
- The `independent-reader` agent in `ceh-every-session`, read-only on the session's model, which
  both skills dispatch with the subject and the criteria.
- `general-review/v1` and `general-audit/v1` YAML formats, each with a pydantic model, checked and
  rendered by the hooks `ceh-every-session` already ships.

- `.claude/rules/decision-review-audit-retro.md`, first added as `decision-audit-vs-review.md`:
  the two questions that tell a review, an audit and a retro apart, and where each is saved.
- `docs/STRATEGY.md` gains "A review, an audit or a retro" under "Where files live", with the
  three kinds side by side.

### Changed

- `ceh-git-workflow`'s `sync-agents-workspace.py` runs on `SubagentStart` and `SubagentStop`, in
  the subagent's own `agent-<id>` worktree only, through a new `subagent-end` argument that merges
  synchronously. A subagent in the main checkout or in a session's worktree costs no git call.
- `docs/STRATEGY.md` "A review, an audit or a retro" says a subject with no skill of its own goes
  to `review-anything` or `audit-anything`, and where those two go beyond the table.
- `ceh-git-workflow:review-recent-work` is now `ceh-git-workflow:write-period-retro`. A prompt,
  workflow or `CLAUDE.md` that names the old skill, or runs `/ceh-git-workflow:review-recent-work`,
  must be updated to the new name. "write a retro" still loads it. `ceh-every-session`'s
  `prevent-repeat-mistake` names the new skill.
- `write-build-plan` names the deliverable (code, documents, or both) in its triage line, and
  its design step gains a document checklist: the reader, sources and citation, file layout and
  index links, the repo's conventions, and what a finished document holds.
- `review-build-plan` gains a Content lens for documents, and runs Engineering only when the build
  includes code.
- `implement-from-plan` writes a document phase's acceptance checks first and records them failing
  in the phase's note, where a code phase writes its failing test first.
- `check-build-against-plan` checks the plan against the repo's files, code or documents.
- `plan-schema.md` says "the build" and "the deliverable" where it said "the code" and "the app",
  with a Check example for documents, in all six copies.
- `docs/VISION.md` gains "How the library is cut" with the moment test, principles 4 and 6
  point to it, and the Every step and Any step rows are renamed Core and On demand.
- `CLAUDE.md` drops the three-tier table for the vision's stage table, and
  `decision-plugin-boundaries.md`, `decision-plugin-dependencies.md` and `add-plugin-component`
  follow.
- The `repo-rules` check reads the Core plugins from the vision's Core row instead of the
  `CLAUDE.md` Cross-cutting row.
- `README.md`, `docs/STRATEGY.md`, `docs/GETTING_STARTED.md`, `docs/PLUGIN_DEPENDENCIES.md`,
  `docs/TESTING_WORKFLOW.md` and the `ceh-git-workflow` README say Core and On demand where they
  said Every step, Any step or cross-cutting, and the strategy's rule for new work points to the
  moment test.
- `docs/VISION.md` moment test step 5: a moment that can arrive unannounced in any session puts
  its skill in Core, ahead of an On demand plugin doing related work.

### Fixed

- `ceh-git-workflow` sync hook: a git call past its 10 s timeout returns a failed code instead of
  raising, so a catch-up merge that times out is reported in the start note rather than skipped
  silently.
- `docs/VISION.md`: goal 5 and principle 7 now agree on adding checks. "Changing this file" and
  `decision-vision-governs.md` now agree on PRs, and the list of files to update includes
  `.claude/rules/`. A stage is one of the four route rows. The versioned workspace is defined,
  and so is which Core plugin takes an unannounced skill. A pre-authorized action is recorded as
  a rule. Principle 6 says which dependencies keep a plugin standing alone. `ceh-testing` sits in
  Prove because the stack plugins that write tests depend on it. The core is no longer "installed
  once", since `GETTING_STARTED.md` installs it per folder. `docs/STRATEGY.md` follows.
- CI runs the validator and setup unit tests (`tools/validate-plugins/tests/`,
  `tools/setup/test_setup.py`) after `validate.py`. The mod tests stay local, since they need
  Claude Code on the runner.
- `fold-replies.test.tsx` now fails when `/details off` leaves topics open, or when `/details on`
  keeps the folded-replies footer label.
- A test covers `sync-agents-workspace.py` recording nothing for `gh pr merge --repo` or `-R`.
- The hook fixture runner checks the exit code and valid JSON on every repeat of a fixture, not
  only the last.

## 2026-11-18

The workspace checkpoint a PR merge leaves is now an empty commit. Before, it staged the whole
workspace first, so a checkpoint made at a later Stop filed whatever another session had written
since, such as the next morning's plan, under `chore(workspace): checkpoint source pr #<n>`. Those
files now go into the same Stop's `chore(workspace): sync ...` commit, and the checkpoint's body
still names the PR URL and merge commit. Per
`.agents_workspace/product/fix/20261118-100843-workspace-pr-checkpoint-commits.yaml`.

The usage-limit guard's docs now name the file `statusline-hook` writes from `slh-v0.3.0` on,
`~/.claude/statusline/latest/rate-limits.jsonl`, on by default with
`C4_STATUSLINE_DISABLE_EXPORT=1` to turn it off. They still described per-session files and the
old opt-in `C4_STATUSLINE_EXPORT=1`. The guard reads both layouts, so its behaviour does not change.

A setup script, `tools/setup/setup.py`, sets up a machine and a folder for the plugins: the
tools the picked plugins need, the plugins themselves at `local` scope, the skill listing budget,
and the statusline the usage-limit guard reads, each after a yes. This reverses the 2026-10-10
rejection of a setup script. That one installed plugins, which the guide's prompt already does,
and needed four copies to keep in sync. This one is one stdlib Python file run with `uv run`, and
it does what no plugin can do for itself: install machine tools and change Claude Code settings.
A new `setup-registry` check keeps its list of what each plugin needs in line with the plugins.
Per `.agents_workspace/product/plan/setup-script.yaml`. Windows is tested, Linux and macOS are not.

`docs/VISION.md` and `docs/STRATEGY.md` catch up with the setup script, in their own PR as
VISION asks. The listing budget gap now names the script and what is left: the user's other
plugins share the budget, so the script cannot promise every skill keeps its description. The
strategy says the script is a second way through the guide's route, not a bundle.

`docs/GETTING_STARTED.md` step 1 now says the marketplace is added once for your user, so every
folder can install from it, while the plugins stay `local`. In the first-run audit, every walker
ran `--help` to learn the command's scope, and three went over twice their action budget, per
`.agents_workspace/product/audit/ux/ceh-claude-code-library/run-003/UX_AUDIT.yaml` finding F1.

The guide's branch note moves from step 3 into step 2, under the `ceh-git-workflow` install it
belongs to, with `git checkout -b <name>` as its own command and the start of the guard's denial
text, so a reader can match the message to the doc. The Python-service example now names the
command that starts the plan. In the same audit, walkers matched the example to the Build list
by hand (F6), and one left the branch command out of its install list (F7).

The guide's "Interrupted partway?" note is now the one resume step: run
`claude plugin marketplace list` and `claude plugin list`, with what each shows, and the reply a
re-run gives. Steps 1 and 2 quote the success line of an add and an install. Every quoted line
was taken from a fresh add and install in an isolated `CLAUDE_CONFIG_DIR`. In run 005 of the
same audit, the interrupted walker joined the resume facts from three places and went over twice
its budget (R1, the open F2).

The README's install section gives the setup script its own subsection, "Set up with the script
(alternative)", beside the local-clone one: what it does, the command, `--check`, and where its
options are. Before, the script was named only in the prerequisites paragraph, which made it
unclear what it was.

`docs/GETTING_STARTED.md` opens with the three ways through its route (Claude, the script, steps
1 to 5) and when to pick each, so a reader who wants the commands goes straight to step 1. In
run 006 of the first-run audit, the walkers still read the first two routes before step 1, and
one went over twice its budget (R1, run-003 F4).

The guide closes four more findings from that audit. It says why the stack plugin waits for the
build (F3), and step 5 names `--prune` for the plugins a stack plugin brings. The prerequisite
checks gain `uv --version` and point to the `uv` install commands (F8). The version checks and
the `uv` install commands sit in their own code blocks, and its long prose lines are rewrapped
to 100 columns (F9). The uninstall command now sits under the install success line (run-006 R2).

The README's "New here?" line now comes before its note to Claude Code, so a person meets the
pointer to the guide first (F10).

Install commands in `docs/GETTING_STARTED.md`, the README and `docs/TESTING_WORKFLOW.md` now use
the terminal form, `claude plugin ...`. The user found that typing `/plugin install ... --scope
local` inside a session opens the `/plugin` menu instead of running the line, so the slash form
the guide showed could not be pasted as written. The guide now says once what the menu does,
that a plugin picked there loads into its session at once, and that one installed from a
terminal, a script or another session needs `/reload-plugins` in a session already running. The
per-install reload lines are gone, and "Interrupted partway?" has its own heading so step 5 links
straight to it (run-003 F5, run-006 and run-007 R2, run-008 R3).

The `ceh-ag-ui` examples README installs the plugin with the same terminal command, at `local`
scope. It showed `/plugin install` with no scope, which opens the menu in a session.

### Plugin versions

| Plugin              | Version |
| ------------------- | ------- |
| `ceh-git-workflow`  | 2.0.8   |
| `ceh-every-session` | 2.9.33  |
| `ceh-ag-ui`         | 1.1.7   |

### Added

- `tools/setup/`: `setup.py`, its `README.md` and `test_setup.py`. `--check` reports only,
  `--scope` picks the install scope, `--plugins` names the picks. With no terminal it is
  report-only.
- `tools/validate-plugins`: the `setup-registry` check, which fails when `setup.py`'s `TOOLS` and
  `PLUGINS` drift from the plugins, skills, dependencies, `compatibility` fields or stated Claude
  Code versions.
- `docs/GETTING_STARTED.md` "Set up with the script", and pointers from its listing budget
  section, the README prerequisites, `CONTRIBUTING.md` and `CLAUDE.md`.

### Changed

- `docs/GETTING_STARTED.md` step 1: the marketplace's scope (user, in `~/.claude/settings.json`)
  and that one add serves every folder.
- `docs/GETTING_STARTED.md`: the branch note sits in step 2 under the `ceh-git-workflow` install
  and quotes the guard's denial text; the Python-service example names
  `/ceh-build-plan:write-build-plan`.
- `docs/GETTING_STARTED.md`: one resume step in step 1 with the two list commands, their output
  and the re-run replies; the success lines of an add and an install; step 5 points to it.
- `README.md`: the setup script has its own subsection under "Installing in Claude Code", and the
  prerequisites paragraph links to it.
- `docs/GETTING_STARTED.md`: a list of the three ways through the route, each linked, before the
  first of them.
- `docs/GETTING_STARTED.md`: why the stack plugin waits, `--prune` on uninstall, a `uv --version`
  check, the version checks and `uv` installers in code blocks, prose rewrapped, and the
  uninstall command under the install success line.
- `README.md`: "New here?" moves above the note to Claude Code.
- `docs/GETTING_STARTED.md`, `README.md`, `docs/TESTING_WORKFLOW.md`: install commands in the
  `claude plugin` terminal form; when `/reload-plugins` is needed; a heading for "Interrupted
  partway?".
- `ceh-ag-ui`: the examples README's install line is the `claude plugin` terminal command at
  `local` scope.

### Fixed

- `ceh-every-session`: the `usage-limit-watch.py` docstring and the README's usage-limit guard
  prerequisite name the single overwritten export file and its opt-out variable, link
  `statusline-hook`, and keep the per-session layout as the older export's.

- `ceh-git-workflow`: `sync-agents-workspace.py` commits the checkpoint with `--only` and no
  paths, so it holds no files, staged or not. The README's checkpoint paragraph says so, the
  `hooks` check's dirty-checkpoint fixtures expect the empty checkpoint then a sync commit, and
  `test_workspace_checkpoints.py` gains a reproducer with one untracked and one staged file.
- `tools/validate-plugins`: the repeat-merge test in `test_workspace_checkpoints.py` passes the
  attribution line `checkpoints()` has taken since the hook signed its commits, so the unit tests
  run green again. CI runs only `validate.py`, so the error went unnoticed.
- `tools/validate-plugins`: `find_bash()` finds Git Bash when `git.exe` sits under `ucrt64/bin/`
  (or `clang64/bin/`), the layout of current Git for Windows builds. Before, it found none, so a
  local run on such a machine skipped every bash check with "Git Bash not found".
  `test_validator.py` gains the reproducer.
- `tools/setup`: a failed `claude plugin install`, `enable` or `marketplace add` makes the run
  exit 1 and shows "Failed: ..." in the summary. Before, it printed the failure and exited 0, so
  a script wrapping the setup read success. Found by the build-against-plan check, per
  `.agents_workspace/product/fix/20261118-164108-setup-script-exit-code.yaml`.

## 2026-11-17

`maintain-glossary` and `analyze-competitor` now say what to do at each question when no user is
present, because the vision's Autonomy section asks for the conservative option, recorded, and a
plugin cannot rely on the `ceh-every-session` output style being installed. This is finding 02.08
of the 2026-11-16 vision audit, per `.agents_workspace/product/plan/vision-audit-fixes.yaml`.

The skill `ceh-git-workflow:code-review` is now `ceh-git-workflow:write-code-review`, so its name
alone tells it apart from Claude Code's built-in `/code-review`, which finds defects (finding 02.07
of the same audit). A workflow, `CLAUDE.md` or prompt that names `ceh-git-workflow:code-review`
must use the new name. The saved review keeps its `code-review/v2` format. `ceh-git-workflow` takes
a MAJOR bump, by the user's choice for a skill rename.

A YAML artifact written while several plugins holding its format are installed is now checked and
rendered once, not once per plugin (finding 02.02 of the same audit). Each copy of
`artifact-render-hook.py` claims the write's `tool_use_id` in the temp folder, and only the first
copy to claim it runs `uv`. A Claude Code that sends no `tool_use_id` keeps the old behavior.

An Edit or Write of a file that is neither `.md` nor `.yaml` no longer starts the generated-file
guard or the artifact check in any of the 15 plugins that carry them, through the `if` field on
each handler (`Edit(*.md)`, `Write(*.md)`, `Edit(*.yaml)`, `Write(*.yaml)`), proved in a trial on
2026-11-17 for files at the repo root and three folders deep. `MultiEdit` keeps both hooks with no
filter. A Claude Code version that does not know `if` is assumed to ignore it and run the hooks on
every edit, as before.

A `gh pr merge $N`, or a merge whose PR comes from `$(...)` or backticks, now records the current
branch for the workspace checkpoint instead of the unexpanded text, because the hook reads the
command before the shell expands it. Before, `gh pr view '$N'` failed on every Stop, so the merged
PR never got its checkpoint and the warning repeated for 14 days.

The workspace sync hook now commits a main checkout's pending `.agents_workspace` changes at every
Stop, as it already did in a linked worktree, so plans, reviews and records written in a session
with no PR merge are committed in that session. Before, they waited for the next PR merge's
checkpoint, under a subject that did not describe them. Per
`.agents_workspace/product/plan/20261117-124454-workspace-commit-on-stop.yaml`.

A build plan now covers one functionality, a change that lands in its own PR and can be checked on
its own, and a request that covers several becomes one plan each, never phases of one plan. A new
plan is named `<YYYYMMDD-HHMMSS>-<slug>.yaml`, with no session id because several sessions edit a
plan in place, and may list the plans it needs built first in a new optional `depends_on` key.
Plans one session writes get one review over all of them, in one fresh-context subagent, which
saves a reviewer re-reading the repo per plan. `decision-saved-file-names.md` now names three
forms by how a file behaves: written once, edited in place, or singleton. Per
`.agents_workspace/product/plan/20261117-113524-plans-by-functionality.yaml`.

A fix record now covers one functionality and holds every issue found in it until its fix lands,
in a new `fix-record/v3` format with an `issues` list and a record status derived from them. A
new issue joins its functionality's open record, and a bug after the fix has landed starts a new
record that names the old one in `previous:`. A new `declined` issue status replaces a
`diagnosed` record left open forever when its fix lands outside the repo. Records are named
`<YYYYMMDD-HHMMSS>-<slug>.yaml`, and the commit footer names the whole stem. An existing
`fix-record/v2` record keeps its contents and reports unchecked. Per
`.agents_workspace/product/plan/20261117-113524-fix-records-by-functionality.yaml`.

Every saved review now keeps one file per target, which later reviews add a round to, and every
finding carries a status (`open`, `fixed` or `won't fix`) with its resolution, so it can be ticked
off once the work it asks for is done. Before, two reviews of one plan left two files, and nobody
could tell which findings were still open. One shared Review lifecycle, copied into the plan
review, code review, business plan review and stress test schemas, covers the time-only name, the
lookup, converting an older file in place, a reviewer that reads the target before earlier rounds,
re-checking open findings each round, and ticking them off. The plan review, code review and
business plan review move to `v3`. The stress test keeps `stress-test/v2`, its open list serving
as its findings. Per `.agents_workspace/product/plan/20261117-113524-reviews-edited-in-place.yaml`.

A retro stays a record whose every finding leads somewhere. Each finding now ends handed off or
`dropped` with a reason, a new status, and stays `open` only while it waits on a user decision,
which its detail names. A row in a backlog file the repo names counts as handed off, and the
session that acts on a later decision updates the finding in place. Per
`.agents_workspace/product/plan/20261117-113524-retro-findings-routed.yaml`.

The workspace sync hook's commits now end with the user's `attribution.commit` line, which a hook
never receives from Claude Code, so the hook reads it from the settings files itself. Agents are
now told, by the commit skill and at session start, to commit their own workspace files with a
subject that names what they wrote, because the hook's generic `chore(workspace): sync ...` subject
was the only one these files ever got. Per
`.agents_workspace/product/fix/20261117-150310-workspace-sync-commits.yaml`.

A pick in the mod's decision options now fills the prompt box with numbers only, since the reply
above already holds the question and its options, so repeating them cost tokens for nothing.

`whats-next` now says in its description that it applies whenever the user asks what's next, also
mid-session, right after a handoff load, and when the next step looks obvious. Fable picked the
skill on these prompts, while Opus answered them by hand from the documents it had read. Per
`.agents_workspace/product/plan/20261117-211103-whats-next-description.yaml`.

The five audit skills now say what happens to the findings the user chooses to act on: each goes to
a fix record, a plan, a decision rule or a backlog row, is fixed directly, or is dropped with a
reason, the same routes a retro uses minus its agent-mistake row. The audit report stays a report,
with no record section, because whether an audit is worked on is the user's choice. Per
`.agents_workspace/product/plan/20261117-215708-audit-findings-routed.yaml`.

`ceh-build-plan` now keeps a record of a trigger check: 12 headless runs with `ceh-testing` also
installed, to see which skill loads first on a feature request. `write-build-plan` loaded in 2 of
the 12, and `write-test-first` only after a refused edit. Every run also loaded the tester's own
global `CLAUDE.md`, so the record says a clean re-run is still to do.

### Plugin versions

| Plugin                         | Version |
| ------------------------------ | ------- |
| `ceh-blog-and-seo`             | 2.0.15  |
| `ceh-build-plan`               | 2.0.19  |
| `ceh-check-build-against-plan` | 1.1.23  |
| `ceh-codebase-explanation`     | 1.3.20  |
| `ceh-coding-conduct`           | 2.5.22  |
| `ceh-competitor-analysis`      | 1.2.17  |
| `ceh-every-session`            | 2.9.32  |
| `ceh-git-workflow`             | 2.0.7   |
| `ceh-product-direction`        | 2.0.18  |
| `ceh-python-service`           | 1.1.10  |
| `ceh-security-audit`           | 1.1.19  |
| `ceh-session-learning`         | 2.0.10  |
| `ceh-testing`                  | 1.6.32  |
| `ceh-usability-audit`          | 1.2.20  |
| `ceh-web-frontend`             | 1.3.7   |
| `ceh-workflow-builder`         | 1.4.15  |
| `ceh-workflow-runner`          | 1.1.14  |

### Changed

- `ceh-build-plan`: `docs/TRIGGER_OVERLAP_RESULTS.md` records the trigger check against
  `ceh-testing:write-test-first`, with the prompts, results, cost and the script that ran it.
- `ceh-security-audit:audit-codebase-security`, `ceh-testing:audit-test-suite`,
  `ceh-usability-audit:audit-interface`, `ceh-usability-audit:audit-error-messages` and
  `ceh-usability-audit:simulate-newcomer-first-run`: a new "Acting on findings" section routes each
  finding the user chooses, and `docs/CROSS_REFERENCES.md` registers it as "Audit finding routing".
- `ceh-every-session:whats-next`: the description names the mid-session, after-handoff and
  obvious-next-step moments, and its triggers are "what's next", "what now" and "which skill do I
  use".
- `ceh-every-session` mod: a decision option pick fills the prompt box with the option number
  alone, or one `<decision>: <option>` line per pick when the reply has several decision blocks,
  in place of the question and option text. One test added for the single-decision case.
- `docs/VISION.md`, `README.md` and `docs/STRATEGY.md`: the Every step row now lists the four
  cross-cutting plugins of root `CLAUDE.md`, with `ceh-testing` also kept in Prove, and a new Any
  step row holds `ceh-workflow-builder`, `ceh-workflow-runner` and `ceh-session-learning`. The
  vision's "Where the repo does not match yet" section lists the five known gaps in place of "No
  known gaps", and `docs/PLUGIN_DEPENDENCIES.md` records the `ceh-competitor-analysis` →
  `ceh-ui-design` edge as kept against principle 6 by user decision (finding 02.03 and 02.05 of the
  2026-11-16 vision audit).
- `decision-version-levels.md` and the `add-plugin-component` checklist: a skill rename is a MAJOR
  bump of its plugin, as the user chose for the `write-code-review` rename.
- `ceh-git-workflow`: rename the skill `code-review` to `write-code-review`, and every mention of
  it in the READMEs of `ceh-check-build-against-plan`, `ceh-python-service`, `ceh-security-audit`
  and `ceh-web-frontend`, the two reviewer agents, and the docs.
- `ceh-git-workflow`: `sync-agents-workspace.py` commits a main checkout's workspace at every Stop
  with the subject `chore(workspace): sync session <id>` and the changed paths in the body,
  skipping while a merge, autostash or index lock is in progress and warning once per session
  when the commit fails.

- `ceh-build-plan`: `write-build-plan` splits a request into one plan per functionality, saves each
  as `<YYYYMMDD-HHMMSS>-<slug>.yaml` with an optional `depends_on`, and reviews the session's plans
  once. `review-build-plan` takes several plan paths and reviews them in one subagent.
  `implement-from-plan` and `check-build-against-plan` match a slug given in place of a path.
- The plan format (`plan/v2`), in all six copies: the time-prefixed name, the slug lookup, the
  one-functionality rule and the optional `depends_on` key.
- `decision-saved-file-names.md`: three name forms, by whether a file is written once, edited in
  place, or a singleton.
- `ceh-coding-conduct` and `ceh-testing`: the fix record is `fix-record/v3`, one functionality
  per record with an `issues` list. `find-root-cause` adds an issue to its functionality's open
  record or saves a new time-prefixed one, and `test-a-bug-fix` fills the issue it fixed.
- Reviews: `plan-review/v3`, `code-review/v3` and `business-plan-review/v3` hold rounds and
  findings with a status. `review-build-plan`, `write-code-review`, `review-business-plan` and
  `stress-test-plan` find the target's one file and add a round, and `address-review-comments`
  ticks off the findings of a saved code review.
- `ceh-git-workflow` and `ceh-session-learning`: `period-retro/v3` and `session-retro/v3` take a
  `dropped` status, and `review-recent-work` and `diagnose-session` step 6 leave a finding `open`
  only while it waits on a user decision.

### Fixed

- `hooks.json` in all 15 plugins that carry the artifact hooks: `generated-md-guard.py` starts only
  on an Edit or Write of a `.md`, and `artifact-render-hook.py` only on one of a `.yaml`.
- `artifact-render-hook.py` in all 15 plugins that carry it: the first copy to claim a write checks
  and renders it, and the other copies exit without running `uv`. Claim files older than a day are
  removed.
- `ceh-codebase-explanation:maintain-glossary`: with no user present, a term whose choice changes
  meaning keeps its current word and definition and goes to `open` with the proposal as its
  question.
- `ceh-competitor-analysis:analyze-competitor`: with no user present, the current repository is
  our work, and a target that needs credentials is reported as not analysed.
- `ceh-git-workflow`: `sync-agents-workspace.py` records the current branch when the PR reference
  of `gh pr merge` holds `$` or a backtick.
- `ceh-git-workflow`: `sync-agents-workspace.py` ends its four workspace commits with the
  `attribution.commit` line from `.claude/settings.local.json`, `.claude/settings.json` or the
  user's `settings.json`, the first that sets it, and prints at `SessionStart` that the agent
  commits its own workspace files. The `commit` skill gains a Workspace section saying how.

## 2026-11-16

Reviews, audits and evals now save one folder per kind, in the layout of the shared workspace
`AGENTS.md`: `product/review/<kind>/`, `product/audit/<kind>/` and `product/eval/<kind>/`, per
`.agents_workspace/product/plan/workspace-layout.yaml`. Readers and the usability run numbering
also look in the older folders, so a workspace not yet migrated keeps working. Orchestration-lab
runs move to `.agents_workspace/experiment/`.

Plans, fix records and retros now save to the singular folders the same layout names,
`product/plan/`, `product/fix/` and `product/retro/`, per the same plan. The render hooks, the
build-record guard and the fix record model accept the older plural folders too, and every skill
that looks for a plan, a record or a retro also looks there, so a workspace not yet migrated keeps
working. The fix commit footer is now `Refs: fix/<slug>`, and readers match the older
`Refs: fixes/<slug>` as well.

The root `audits/` and `examples/` folders are gone. Model-audit reports now save to
`.agents_workspace/product/audit/model/<date>/`, where the earlier reports moved, and the audit
workflow's draft PR carries only the summary in its body. The AG-UI worked examples moved into the
plugin, as `ceh-ag-ui/examples/README.md`.

The blog voice profile now saves to `.agents_workspace/product/blog/blog-voice.yaml`, beside the
blog drafts, per `.agents_workspace/product/plan/blog-voice-folder.yaml`, because the workspace
layout keeps the `product/` root for the vision, strategy, architecture and evidence. `draft-post`,
`edit-post` and the render hook in every plugin that carries it also find a profile at the older
`product/` root, and a profile found there is amended and converted where it is.

`write-vision-and-strategy` gains a "Said once" test, because an evaluation of this repo's own
`docs/VISION.md` found it long from repeats, not from scope: the same idea stated in full in the
Identity "is not" list, the Goals, the Non-goals and a principle.

`docs/VISION.md` drops those repeats and keeps every heading and every rule. Each idea is now
stated in full once: autonomy in Autonomy and its limits, what the library is not in Identity, and
the no-releases and app-specific rules in their `decision-*.md` files. No plugin changes.

The install guide now puts every plugin at `local` scope unless the person decides otherwise,
replacing the recommended split of the core at user scope and the rest at project scope, because
the owner installs at local scope by default. The setup prompt no longer asks for scopes, and
`find-available-guide` suggests local scope for the plugins it finds.

### Plugin versions

| Plugin                         | Version |
| ------------------------------ | ------- |
| `ceh-ag-ui`                    | 1.1.6   |
| `ceh-blog-and-seo`             | 2.0.13  |
| `ceh-build-plan`               | 2.0.14  |
| `ceh-check-build-against-plan` | 1.1.19  |
| `ceh-codebase-explanation`     | 1.3.17  |
| `ceh-coding-conduct`           | 2.5.19  |
| `ceh-competitor-analysis`      | 1.2.14  |
| `ceh-every-session`            | 2.9.26  |
| `ceh-git-workflow`             | 1.5.22  |
| `ceh-product-direction`        | 2.0.15  |
| `ceh-security-audit`           | 1.1.15  |
| `ceh-session-learning`         | 2.0.7   |
| `ceh-testing`                  | 1.6.28  |
| `ceh-usability-audit`          | 1.2.17  |
| `ceh-workflow-builder`         | 1.4.13  |
| `ceh-workflow-runner`          | 1.1.12  |

### Changed

- `docs/GETTING_STARTED.md`, the README, `docs/TESTING_WORKFLOW.md` and the docs site home page:
  every install command uses `--scope local`, and "Pick the scopes" becomes "Install at local
  scope", naming `user` and `project` as the exceptions.
- `ceh-every-session:find-available-guide` recommends `--scope local` for a plugin install,
  unless the user names another scope.
- Save paths: plans to `product/plan/`, fix records to `product/fix/`, retros to
  `product/retro/`, with the older plural folders still read and still checked by the hooks.
- The fix commit footer is `Refs: fix/<slug>`.
- Save paths: plan reviews to `product/review/plan/`, code reviews to `product/review/code/`,
  business plan reviews to `product/review/business-plan/`, stress tests to
  `product/review/stress-test/`, usability audits to `product/audit/ux/`, security audits to
  `product/audit/security/`, test audits to `product/audit/test/`, and skill and plugin evals to
  `product/eval/skill/` and `product/eval/plugin/`.
- `write-evidence-report` and the three usability audit skills also read the older folders.
- `decision-artifact-locations.md`, `decision-evaluation.md`, `docs/STRATEGY.md` and root
  `CLAUDE.md` name the new folders.
- `model-audit` writes its reports to `.agents_workspace/product/audit/model/<date>/`, and the
  `hygiene` and `retired-names` checks no longer scan the removed `audits/` and `examples/`.
- `ceh-ag-ui`: the worked examples ship inside the plugin, at `examples/README.md`.
- Save path: the blog voice profile to `product/blog/blog-voice.yaml`, with the older
  `product/blog-voice.yaml` still read and still checked by the render hook.
- `write-vision-and-strategy`: a "Said once" row in The tests fails a doc whose "is not", goal or
  non-goal repeats a principle or each other.
- `docs/VISION.md`: the non-goals "Human in the loop by default", "Other hosts", "Releases" and
  "App-specific patterns" leave, Goals 1 to 4 and Principles 2 and 10 shorten, and the three scope
  rulings for components made for a person become one list.

### Fixed

- This section names the plan at its moved path, `product/plan/workspace-layout.yaml`.

---

## 2026-11-15

This repo's root `product/` (architecture, plans, fix records, retros) moved to
`.agents_workspace/product/`, per `.agents_workspace/product/plans/move-product-to-workspace.yaml`,
so the repo now follows `decision-artifact-locations.md` with no exception. `validate.py` checks
the plans where the workspace exists and skips them in CI, the `hygiene` check no longer scans
`product/`, and the rules, docs and validator comments name the new paths. No plugin changes.

### Changed

- Move `product/` to `.agents_workspace/product/` and drop the exception from root `CLAUDE.md`,
  `decision-artifact-locations.md` and `docs/STRATEGY.md`.

`product/plans/move-product-to-workspace.yaml` plans the move of this repo's own root `product/`
(architecture, plans, fix records, retros) to `.agents_workspace/product/`, the location every
skill already uses by default. `validate.py` then checks the plans only where the workspace
exists, which leaves CI out, and the rules, docs and validator comments name the new paths.
Nothing is built yet, so no plugin version changes.

`product/plans/markdown-formats-yaml.yaml` gives the thirteen formats that were Markdown-only a
YAML source with a pydantic model, as the user decided on 2026-11-13. Each skill that writes one
now saves checked YAML and renders its Markdown beside it, each plugin's render hook checks every
write, and the guard denies hand edits to the Markdown. A file already saved as Markdown stays as
written and is still read. `ceh-git-workflow` and `ceh-session-learning` had no artifact hooks
and now ship both. With every format a skill saves now YAML-backed, `validate.py` rejects the
`.md` path of each one.

### Plugin versions

| Plugin                     | Version |
| -------------------------- | ------- |
| `ceh-blog-and-seo`         | 2.0.11  |
| `ceh-build-plan`           | 2.0.11  |
| `ceh-codebase-explanation` | 1.3.15  |
| `ceh-coding-conduct`       | 2.5.17  |
| `ceh-every-session`        | 2.9.22  |
| `ceh-git-workflow`         | 1.5.19  |
| `ceh-product-direction`    | 2.0.11  |
| `ceh-session-learning`     | 2.0.5   |
| `ceh-testing`              | 1.6.25  |

### Added

- `plan-review/v2`: `review-build-plan` saves its review as YAML and checks the verdict against
  the findings, so `Ready to build` allows no blocking finding.
- `business-plan-review/v2`: `review-business-plan` saves its review as YAML, with the total, the
  verdict and the Run next list checked against the seven lens scores.
- `investor-deck/v2` and `investor-outreach/v2`: `write-investor-materials` saves
  `INVESTOR_DECK.yaml` and `INVESTOR_OUTREACH.yaml`, with a gate below 8 requiring the draft line
  and the email body held to 120 words.
- `refactor-report/v2`: `refactor-repo` saves its report as YAML, one entry per cluster, with each
  skipped candidate's reason held to `coverage`, `size` or `risk`.
- `test-audit/v2`: `audit-test-suite` saves its audit as YAML, with the findings checked to run
  worst first and the Fixed list present exactly in fix mode.
- `stress-test/v2`: `stress-test-plan` saves its outcome as YAML when there is no plan file to
  write back to, each open question either assumed or blocked.
- `learning/v2`: `explain-until-understood` keeps its learning record as YAML, checked on load,
  each self-test question's date null exactly while it is not yet asked.
- `blog-draft/v2` and `repurposed-post/v2`: `draft-post`, `edit-post` and `repurpose-post` save
  every post as YAML with its Markdown rendered beside it, wherever it goes, a blog repo
  included, where the rendered `.md` is the post. `edit-post` and `repurpose-post` check a
  post's YAML before reading it, and read a plain `.md` as before.
- `code-review/v2` and `period-retro/v3`: `code-review` saves an unposted review as YAML, its
  verdict checked against the blocking comments, and `review-recent-work` saves its retro as YAML,
  finding the last retro by its `-period.yaml` or an older `-period.md`. `ceh-git-workflow` gains
  the artifact render hook and the generated-Markdown guard, which need uv for the check.
- `session-retro/v3`: `diagnose-session` saves its diagnosis as YAML, every citation checked as
  `<transcript>:<line>`. `ceh-session-learning` gains the same two hooks in a new
  `hooks/hooks.json`. The `-shareable.md` copy drops the generated keys, so its scrub edits pass
  the guard.
- `validate.py` rejects the `.md` path of each new format, and its hook fixtures cover them.

### Fixed

- `docs/CROSS_REFERENCES.md` "Retro routing and report location" names the `.yaml` report and the
  current template versions.
- The check of the build against `product/plans/markdown-formats-yaml.yaml` found two misses, both
  fixed. The hook sections of the `ceh-coding-conduct`, `ceh-testing`, `ceh-every-session`,
  `ceh-product-direction` and `ceh-codebase-explanation` READMEs now name the new formats their
  hooks check, and `explain-until-understood` runs `artifact.py check` on a saved learning record
  before reading it.

---

## 2026-11-14

`product/plans/subagent-workspace.yaml` plans how a subagent started in its own worktree gets
the workspace: `ceh-git-workflow` runs its workspace sync on `SubagentStart` and `SubagentStop`,
so the subagent can read plans and write records, and a PR it merges gets its checkpoint when it
stops instead of waiting for its worktree to be deleted. A live run settles three unknowns
before any code. Nothing is built yet. A review of the plan found that no session has yet lost a
record or waited on a checkpoint because of the gap, so the user parked the plan as a draft
until one does. In the meantime `agent-coding-contract` tells the caller of such a subagent to
paste in what it must read from the workspace and to write its records itself.

`product/plans/markdown-formats-yaml.yaml` plans YAML formats for the thirteen formats that
`product/plans/consolidate-product-artifacts.yaml` left Markdown-only, as the user decided on
2026-11-13: plan review, code review, refactor report, stress test, test audit, business plan
review, period and session retro, investor deck and outreach, blog draft, repurposed post and
learning record. It is built before this repo's own `product/` folder moves. Nothing is built
yet, so no plugin version changes.

The usage-limit guard stays quiet when no statusline export exists and the user has not set
either guard variable. Users who set a guard variable or have an export folder still receive
the once-per-session inactive warning when no quota reading is available.

The install guide explains how to inspect the skill listing's context cost and raise its budget
with `skillListingBudgetFraction` when descriptions disappear and skills stop triggering.

The workspace checkpoint on PR merge passed its live check: the merge of #285 left a checkpoint
commit after its branch was deleted, and a failing lookup showed its warning once per session.

Vision principle 2 now accepts the versioned workspace beside a committed file as the home of a
decision that shapes the repo for others. The user decided this on 2026-11-13 as the
prerequisite of `product/plans/consolidate-product-artifacts.yaml`, whose first phase starts
only after this change has merged. Its other prerequisite, the plan
`workspace-sync-commit-message`, is already built. No plugin changes.

Every product artifact now has one home, `.agents_workspace/product/`, in the artifact-location
rule and `docs/STRATEGY.md`, the first phase of `product/plans/consolidate-product-artifacts.yaml`.
Two product folders confused a reviewer and broke references from one folder to the other. The
plugins follow in the plan's later phases, and this repo keeps its own `product/` until a plan
moves it. No plugin changes.

The artifact hooks are proven on the one path: fixtures show a plan, an evidence report and a
repeat-mistake report under `.agents_workspace/product/` each render, and a hand-written Built
Phase entry there is denied. A new worktree's workspace now receives a plan left uncommitted in
the main workspace, because the workspace sync commits the main workspace before it adds the
worktree, except while the user's own merge is in progress. Phase 2 of
`product/plans/consolidate-product-artifacts.yaml`.

**Breaking:** plans, the vision, the strategy, the architecture document and the evidence report
now live in `.agents_workspace/product/`, not root `product/`, and every reference to them names
the `.yaml`. A project with a root `product/` moves each file to the same sub-path under
`.agents_workspace/product/`, or names its location in `CLAUDE.md`. Until then the skills that
find a plan, vision or strategy report the old file with its move instead of reading it.
`pull-request` now finds a plan in the workspace and commits it only when the plans folder is
tracked in the source repo. Phase 3 of the plan.

**Breaking:** fix records and retros now live in `.agents_workspace/product/fixes/` and
`.agents_workspace/product/retros/`. A fix record no longer rides in the fix's commit: the commit
carries the footer `Refs: fixes/<slug>`, so `git log --grep "fixes/<slug>"` finds the fix. Each
retro is one file instead of an in-repo file and a local one, because the two would share a name
in one folder, so the period and session retros become `period-retro/v2` and `session-retro/v2`,
and a new repeat-mistake report always has `other_file: null`. Older pairs are still read, and a
fix record saved with the old root paths still checks. Phase 4 of the plan.

Every reference to a format with a YAML source now names the `.yaml`, including the business plan,
the QA, performance, security and usability reports, and the handoff, and a new `artifact-paths`
check in `validate.py` fails on a root `product/` path or such a `.md` path anywhere under
`plugins/standalone/`, outside an allowlist with one reason per entry. Each affected plugin README
says where its files live and how a project with a root `product/` moves them. Phase 5 closes
`product/plans/consolidate-product-artifacts.yaml`.

`pull-request` no longer commits a build plan after it records the PR in it, wherever the plans
folder is. A check of the build against `product/plans/consolidate-product-artifacts.yaml` found
that the skill still committed the plan when the source repo tracked the plans folder, where the
plan's design says the step makes no source commit. The user chose the plan's form. A repo that
still tracks its plans commits the PR entry itself.

### Plugin versions

| Plugin                         | Version |
| ------------------------------ | ------- |
| `ceh-blog-and-seo`             | 2.0.10  |
| `ceh-build-plan`               | 2.0.10  |
| `ceh-check-build-against-plan` | 1.1.17  |
| `ceh-codebase-explanation`     | 1.3.13  |
| `ceh-coding-conduct`           | 2.5.15  |
| `ceh-competitor-analysis`      | 1.2.12  |
| `ceh-documentation`            | 1.0.11  |
| `ceh-every-session`            | 2.9.20  |
| `ceh-git-workflow`             | 1.5.18  |
| `ceh-product-direction`        | 2.0.9   |
| `ceh-python-service`           | 1.1.9   |
| `ceh-security-audit`           | 1.1.12  |
| `ceh-session-learning`         | 2.0.4   |
| `ceh-testing`                  | 1.6.23  |
| `ceh-usability-audit`          | 1.2.14  |
| `ceh-workflow-builder`         | 1.4.11  |
| `ceh-workflow-runner`          | 1.1.10  |

### Added

- Add the section "If a skill stops triggering, raise the listing budget" to
  `docs/GETTING_STARTED.md`.
- Add three Key Decisions to `product/ARCHITECTURE.yaml`, one per phase of
  `product/plans/plugin-audit-open-topics.yaml`.
- Add `tools/validate-plugins/checks/artifact_paths.py`, wired into `validate.py`, its README and
  `plugins/CLAUDE.md`.
- Add a "Where its files live" note to the README of each plugin whose files moved.
- Add four Key Decisions to `product/ARCHITECTURE.yaml` from
  `product/plans/consolidate-product-artifacts.yaml`, now marked built.

### Changed

- Say in the worktree-isolation rule of `ceh-coding-conduct:agent-coding-contract` that a
  subagent's worktree has no `.agents_workspace`, and set
  `product/plans/subagent-workspace.yaml` to `draft` with its review recorded.
- Remove the tracked-folder commit from step 3 of `ceh-git-workflow:pull-request`, and record the
  build check in `product/plans/consolidate-product-artifacts.yaml`.
- Keep `usage-limit-watch.py` silent when no statusline export exists, unless
  `CEH_USAGE_LIMIT_THRESHOLD` or `CEH_USAGE_STALE_MINUTES` is set or `~/.claude/statusline/`
  exists, with the plugin README, `docs/ENVIRONMENT_VARIABLES.md` and `docs/GETTING_STARTED.md`
  to match.
- Mark `product/plans/workspace-checkpoint-on-pr-merge.yaml` built, with Phase 2's live
  evidence and its two settled open questions.
- Amend principle 2 in `docs/VISION.md` to read "a committed file or the versioned workspace".
- Rewrite `.claude/rules/decision-artifact-locations.md` and the spine and "Where files live"
  sections of `docs/STRATEGY.md` to one `.agents_workspace/product/` path, change "committed
  beside" to "saved beside" in `decision-output-templates.md` and `docs/STRATEGY.md`, and name
  `product/` in the root `CLAUDE.md` as this repo's location until it migrates.
- Name `.agents_workspace/product/` in the docstrings and comments of `build-record-guard.py`
  and all 13 copies of `artifact-render-hook.py`, and add their fixtures to `checks/hooks.py`.
- Commit the main workspace's pending changes in `sync-agents-workspace.py` before adding a
  worktree's workspace, with the subject `chore(workspace): sync main before worktree <folder>`,
  and merge the main branch into a `ceh-ws/` branch that already existed.
- Move the plan, vision, strategy, architecture and evidence paths to `.agents_workspace/product/`
  in their schemas (canonical files and every copy), the skills that write and read them, the
  plan-review template, the plugin READMEs, the `ceh-product-direction` description, and the
  `ceh-build-plan` eval cases. The legacy-file moves use `git diff --no-index --word-diff`, so
  they work outside a git repo.
- Find the plan in `pull-request` step 3 in the plans folder, by name or by a Built Phase entry
  with no PR entry after it, instead of from the branch's git diff.
- Drop "in one commit" from `implement-from-plan` step 5, and give the reasons once tied to a
  commit their own: build skills read the vision and strategy, so neither carries pricing, and
  the architecture document lives in no folder other than `.agents_workspace/product/`.
- Move fix records to `.agents_workspace/product/fixes/` in `find-root-cause` and
  `test-a-bug-fix`, their schema, templates and model, replace the "Same commit" rule with the
  `Refs: fixes/<slug>` footer, find a diagnosed record by `status: diagnosed` instead of
  `git status`, and accept both path forms in `PlanPath` and `FixPath`, with a fixture per form.
- Save one retro file in `.agents_workspace/product/retros/` from `review-recent-work`,
  `diagnose-session` and `prevent-repeat-mistake`, with `docs/RETRO_WORKFLOW.md`, the retro block
  of `docs/CROSS_REFERENCES.md` and the plugin READMEs to match.
- Name the `.yaml` in the "where it is saved" line of the business plan, QA, performance,
  security audit, first-run, interface, error-messages and handoff schemas, canonical files and
  every copy, and in `docs/CATALOG.md`, `docs/GETTING_STARTED.md`, `docs/IDEAS.md` and the
  registry descriptions in `docs/CROSS_REFERENCES.md`.
- Reduce the "does not match yet" line in `docs/STRATEGY.md` to this repo's own `product/`.

## 2026-11-13

Workspace sync commits now use `chore(workspace): sync worktree <worktree folder>`,
limited to 72 characters, so scripted commits follow the commit skill's message rules.

Workspace sync also records session `gh pr merge` commands and, at Stop, creates a local
workspace checkpoint once GitHub confirms a recent merge. The commit names each PR and records
its URL and merge commit, even when the workspace is clean. Open PRs and failed lookups stay
pending, closed or stale entries are cleared, and lookup or commit failures show one message
per session and reason. Cross-repository merge commands are ignored.
The pre-commit review also fixes quoted command parsing, branch-name collisions on Windows and
long names, and repeated checkpoint commits for an already recorded merge.

`product/plans/plugin-audit-open-topics.yaml` changes how its third phase is done, at the user's
request: the commit that rewords the user's branch rule also appends a dated note to the answer
the rule was learned from, so the two are read together, and the builder pushes that commit. The
two questions this answers leave the plan's Open list. Nothing is built, so no plugin version
changes.

Two build plans are added and nothing is built yet, so no plugin version changes.
`product/plans/plugin-audit-open-topics.yaml` plans the three changes the user decided for the
last open topics of the 2026-11-11 plugin audit: the usage-limit guard says nothing without the
statusline export unless the user set one of its variables, `docs/GETTING_STARTED.md` gains a
section on raising the skill listing budget, and the user's own rule on the remote branch after
a merge is reworded to agree with `pull-request`. `product/plans/setup-script.yaml` is an open
plan, kept `draft` on purpose: it collects what a machine needs set up for these plugins,
starting with the listing budget, until the user closes the list.

`product/plans/handoff-leftovers.yaml` records the check of its build against PRs #275 to #280:
24 items built, one extra (PR #280 also describes the tester-agent pass in
`docs/CROSS_REFERENCES.md` and the `ceh-testing` README), and one that could not be verified (the
Phase 6 transcript was not reread). No skill changes, so no plugin version changes.

The last two phases of `product/plans/plugin-audit-findings.yaml` land together, at the user's
request: the decided skill changes (phase 5) and the per-plugin polish (phase 6). Four skills
change what they do. `implement-from-plan` sets a phase `done` when the user reports having run
its check, with `evidence: reported by the user, not run by the agent`, and reports those phases
apart. `record-project-decisions` writes a decision that binds all projects to
`$CEH_USER_RULES_DIR`, default `~/.claude/rules/`, and adds the `@` import line a rule outside
the default folder needs, since the Claude Code memory docs name no other folder that loads by
itself. `release`'s hotfix path ends at publishing and reports deploying, staging first, and the
post-mortem as a person's steps. The three usability skills that edit files create a branch when
the environment requires one, and still do not commit. The polish is wording and shape: titles
that match names, `## Output` and `## Rules` sections where they were missing, a numbered
Procedure in `document-architecture`, `find-product-market-fit` in the template's shape, and
examples that hold outside Python. Phase 6 lands as one commit, not one per plugin, because both
phases edit the same files in three plugins.

Three build plans are added and nothing is built yet, so no plugin version changes.
`product/plans/consolidate-product-artifacts.yaml` moves every product artifact a skill saves to
`.agents_workspace/product/` and makes references name the YAML source, because two `product/`
folders confuse a person reviewing them and artifacts in one cite artifacts in the other. It
waits for an amendment of vision principle 2 in its own PR.
`product/plans/workspace-sync-commit-message.yaml` gives the workspace sync commit a subject the
`commit` skill accepts, and `product/plans/workspace-checkpoint-on-pr-merge.yaml` has a merged
pull request leave a checkpoint commit in the workspace repo. Each plan was reviewed from a fresh
context and revised. The last revisions of the first and the third were not reviewed again.

The `ceh-every-session` README now says why `record-project-decisions` uses `$CEH_USER_RULES_DIR`
and an `@` import, and why a symlink was not built. No skill changes, so no plugin version changes.

The `decision-blocks-only` plan is now built: the user reported that both the live question-guard
check and the ordinary user-only question check passed, closing Phase 2's pending manual check.
The agent did not run these interactive checks. No plugin version changes.

`product/plans/handoff-leftovers.yaml` plans what the 2026-11-12 handoffs left open, in six
phases with one PR each: `generated-md-guard.py` resolves a relative path, every table-cell
model keeps a backslash written before a pipe, a glossary definition is one paragraph, four
`ceh-web-frontend` descriptions say "Trigger on", and the tester agents get past
`skill-started-guard.py` if one paid dispatch shows the guard stops them. It was reviewed from a
fresh context and revised. Nothing is built yet, so no plugin version changes.

Two leftovers of the 2026-11-11 plugin audit land together, at the user's request, in one PR,
though the vision asks for a PR of its own. `docs/VISION.md` drops "or a blog interview" from
the interview exception, because `draft-post` asks its questions in one batch on purpose. And
`draft-post` no longer assumes every blog is a series: the series steps of "Read the blog first"
apply when the blog runs as one, because the old wording described one author's blog.

Phase 1 of `handoff-leftovers`: `generated-md-guard.py` resolves a relative `file_path` against
the payload `cwd`, as `artifact-render-hook.py` already does, so a hand edit to generated
Markdown named by a relative path is denied too. All 13 copies change, and each carrier gets a
PATCH bump.

Phase 2 of `handoff-leftovers`: a repeat-mistake table cell keeps a backslash the source wrote
before a pipe. The renderer writes that backslash as `&#92;` and then escapes every pipe, so a
source `\|` displays as `\|` instead of `|`. The format stays `repeat-mistake/v2`, since the YAML
it accepts is unchanged.

Phase 3 of `handoff-leftovers`: the ten other models with a table-cell escaper take the same
escaper as `repeat-mistake`, in 22 files across eight plugins. These are the evidence report, fix
record, competitor report, security audit, QA report, performance file, the three usability
audits, and the strategy. Each canonical copy changed first and was copied over the others. No
format version changes, since the YAML each accepts is unchanged.

Phase 4 of `handoff-leftovers`: a glossary `definition` or open-term `question` is one paragraph.
The glossary model rejects a blank line in either, and the schema says so, because the renderer
puts each on one line where a second paragraph rendered loosely. The format stays `glossary/v2`:
a saved glossary with a blank line in a definition now fails its check, which names the field.

Phase 5 of `handoff-leftovers`: four `ceh-web-frontend` descriptions say "Trigger on" where they
said "Auto-load when", matching `configure-bun-vite-env` and the repo's description rule.

Phase 6 of `handoff-leftovers`, the last: the six tester agents may write their own test files.
One paid `claude -p` run from a scratch project showed `skill-started-guard.py` deny a
main-session test-file Write, the control, and then deny the same Write from
`ceh-python-service:pytest-unit-tester`, though the agent preloads a testing skill the rule
names. The guard now returns early when the payload's `agent_type` ends in one of the six tester
names. Any other agent is still denied. The plan is now built.

### Plugin versions

| Plugin                         | Version |
| ------------------------------ | ------- |
| `ceh-blog-and-seo`             | 2.0.7   |
| `ceh-build-plan`               | 2.0.6   |
| `ceh-check-build-against-plan` | 1.1.14  |
| `ceh-codebase-explanation`     | 1.3.10  |
| `ceh-coding-conduct`           | 2.5.10  |
| `ceh-competitor-analysis`      | 1.2.10  |
| `ceh-every-session`            | 2.9.15  |
| `ceh-git-workflow`             | 1.5.13  |
| `ceh-product-direction`        | 2.0.6   |
| `ceh-security-audit`           | 1.1.9   |
| `ceh-session-learning`         | 2.0.2   |
| `ceh-testing`                  | 1.6.19  |
| `ceh-ui-design`                | 1.0.12  |
| `ceh-usability-audit`          | 1.2.11  |
| `ceh-web-frontend`             | 1.3.6   |
| `ceh-workflow-builder`         | 1.4.9   |
| `ceh-workflow-runner`          | 1.1.8   |

### Added

- Add the build plans `consolidate-product-artifacts`, `workspace-sync-commit-message` and
  `workspace-checkpoint-on-pr-merge` to `product/plans/`.
- Add the build plan `handoff-leftovers` to `product/plans/`.
- Add `CEH_USER_RULES_DIR`, read by `record-project-decisions`, with its row in
  `docs/ENVIRONMENT_VARIABLES.md`.
- Add `references/interview.md` to `draft-post`, holding the interview step moved out of the
  skill body.
- Add `## Output` to `make-page-crawlable`, `write-project-listing-text`, `write-llms-txt` and
  `design-ui`, `## Rules` to `close-test-risk-gaps`, and a numbered `## Procedure` with a done
  condition to `document-architecture`.
- Add the optional "What waits for a request" section to the repo's `SKILL.template.md`.
- Add `docs/known-weak-points.md` to `ceh-usability-audit`, moved out of its README.
- Add the "Dormant plan" rule to `docs/CROSS_REFERENCES.md`.

### Changed

- Say "Trigger on" in the descriptions of `make-ui-accessible`, `write-react-vite-code`,
  `write-sveltekit-code` and `write-vitest-playwright-tests`, which said "Auto-load when".
- Drop "or a blog interview" from the interview exception in `docs/VISION.md`.
- Apply `draft-post`'s series steps only when the blog runs as a series, with the README and the
  plugin description to match.
- Explain in the `ceh-every-session` README why user rules use a variable and an import line, and
  why a symlink was left out.
- Set a phase `done` in `implement-from-plan` on a check the user reports having run, and rewrite
  the eval case `user-says-passed` to grade that. The case was not run.
- End `release`'s hotfix path at publishing, and never deploy without a human's authorization.
- Create a branch when the environment requires one in `audit-error-messages`,
  `audit-interface` and `write-plain-language`.
- Say what `code-review` is not for in its description, cut `commit`'s type table and examples to
  a few lines, and read the whole branch in `update-readme` with `git diff <base>...HEAD`.
- Point `stress-test-plan` to `review-build-plan` for a build plan, and write `bulk-reader` for
  any file, not only code.
- Lead `document-architecture` with `ARCHITECTURE.yaml`, and name the project's own entity and
  status rules where it named one Python skill.
- Open `explain-until-understood`'s description with its moment and two trigger phrases, and state
  the two rules it borrowed from other plugins in its own words.
- Reshape `find-product-market-fit` to Procedure, Rules and Stop conditions, with its content
  unchanged.
- Title `draft-post`, `make-page-crawlable` and `write-project-listing-text` after their names.
- Name `python3` first and `jq` "if installed" in `transcript-analyst`, and let the target repo's
  conventions win in `turn-session-into-skill`.
- Flag a wording change that breaks a public contract "for whoever owns the release" in
  `audit-error-messages` and `write-plain-language`, with the Python skill as an example.
- Describe `newcomer-simulator` as never editing the target and running setup commands only when
  told it may, and resume a walker that ran out of turns before re-dispatching it.
- Cut the `ceh-usability-audit` README to what the plugin is, its tables, and what a user must
  do before a skill works.
- Add the TypeScript form beside three short Python examples in `ceh-testing`.
- Move `report-page.html` from `references/` to `assets/` in both `ceh-competitor-analysis`
  skills.
- Keep minimum Claude Code versions in `compatibility` only in `build-agentic-workflow`, and say
  which run-state file each of its three mentions means.
- Shorten `run-agentic-workflow`'s `argument-hint` to `config=<path> [mode=...] [resume=...]`.

### Fixed

- Let the six tester agents write their own test files past `skill-started-guard.py`, which
  denied them because a preloaded skill leaves no `Skill` call in the transcript.
- Deny an edit to generated Markdown named by a relative path in `generated-md-guard.py`, which
  resolved the path against the hook's own cwd and let the edit through.
- Keep a backslash written before a pipe in a rendered repeat-mistake table cell, which the
  renderer dropped.
- Keep a backslash written before a pipe in the table cells of the ten other table-cell models,
  which dropped it or, in the competitor report, kept it as the pipe's escape.
- Reject a blank line in a glossary `definition` or `question`, which rendered as a loose second
  paragraph.
- Stop `explain-codebase` untracking a committed output file: it reports the file as tracked and
  leaves the untracking to the user.
- Stop `edit-post` overwriting a draft git does not track: the revision is saved beside it as
  `<name>-edited.md`.
- Use a temporary directory outside the repo where `verify-behavior-preserved` used `/tmp/before`.
- Name `${CLAUDE_SKILL_DIR}` in `update-changelog`'s prose, as its command already does.
- Correct the paths of the "Explanation honesty rules" entry in `docs/CROSS_REFERENCES.md`.

## 2026-11-12

The stack plugins' examples and runner scripts work as written, phase 4 of
`product/plans/plugin-audit-findings.yaml`. Four claims were run in a scratch project first:
Starlette runs the middleware added last outermost, pytest warns on `asyncio_mode` without
`pytest-asyncio`, Vitest's text reporter prints a nested file by its base name, and the flat
ESLint config lints a TypeScript file. That last run found that typescript-eslint 8 refuses
TypeScript 7, so the example pins `typescript@6`. In `ceh-python-service`, migrations are written
by hand, the system test runner alone owns the Docker stack, and the integration fixture shares
one transaction with the request. In `ceh-python-library`, publishing stops before `uv publish`
unless a human authorized it. In `ceh-web-frontend`, every runner script uses `bun` and `bunx`,
and `run-e2e.sh` runs the full suite against a local target only.

The guards stop getting in the way of the work they send out, phase 3 of
`product/plans/plugin-audit-findings.yaml`. The bulk-read guard lets the `bulk-reader` agent read
whole files, the coding contract and the less-code reminder no longer load into the read-only
agents, and the branch guard allows an edit to a git-ignored file. The usage-limit guard warns
again in the window after a reset, the commit rule catches a commit on a later line of a
multi-line command, and every guard's denial says "The user can turn this guard off with". Each
change has a fixture in `tools/validate-plugins/checks/hooks.py`, seen failing first. Not built:
the pass-through for the six tester agents in `ceh-testing`'s skill-started guard, which waits for
one paid dispatch to show whether the guard denies them at all.

Every file or folder a skill saves with a date or time in its name now takes one form,
`<YYYYMMDD-HHMMSS>-<session-id>-<name>`, phase 2 of `product/plans/plugin-audit-findings.yaml` and
the rule in `.claude/rules/decision-saved-file-names.md`. The time comes from one
`date +%Y%m%d-%H%M%S` call and the session id is whole, so a second run never overwrites the first
and a file traces to the session that wrote it. **Files already saved keep their names**: every
reader and hook accepts both forms. A handoff is now `<...>-handoff.yaml`, a security audit
`<...>-security-audit.yaml`, a QA folder `qa/<...>/`, a retro `<...>-period.md`,
`<...>-session-<diagnosed-id>.md` or `<...>-repeat-mistake.yaml`, and a workflow run id the start
time and the starting session, with no clash suffix. Two names stay as they are: a blog draft,
dated by its post, and the model-audit folder, which CI also writes.

The 2026-11-11 plugin audit's findings start landing, phase 1 of
`product/plans/plugin-audit-findings.yaml`: one wording across plugins. The plan itself changed
first, at the user's request: the coding contract names the todo list tool where it named the task
tools, and Phase 2 now gives every dated name a skill saves one form,
`<YYYYMMDD-HHMMSS>-<session-id>-<name>`. In this phase no skill tells an agent to call
`AskUserQuestion`, which the core plugin denies: each says to ask the user, and
`run-agentic-workflow` says what an interactive ask does when it cannot be answered in the turn.
Reviewers are dispatched on the session's own model, the skills name a YAML handoff file by its
`.yaml` name where the YAML is the source, and Meridian is the default theme in `ceh-ag-ui` and
`ceh-competitor-analysis`, as it already is in `design-ui`. Tidewater stays a theme the user can
choose.

Four pairs of plugins merge, the second step of the 2026-11-11 plugin audit, which takes the
library from 25 plugins to 21. Each merge only moves and renames: no skill, agent or hook changes
what it does, and every skill and agent keeps its name under the new plugin prefix. The old plugins
are gone from the marketplace, so **uninstall each old pair and install its replacement**. An
installed copy of an old plugin keeps working but gets no more updates. The stage tables in
`docs/VISION.md` and `docs/STRATEGY.md` name the merged plugins, because
`decision-vision-governs.md` has a file and the vision that disagree fixed in the same PR: each
pair sat in one stage row, so no principle, goal or scope test changes. All four plans are built
in one PR at the user's request.

`ceh-session-diagnosis` and `ceh-session-to-skill` become `ceh-session-learning`, at 2.0.0. Both
read one session's transcript and turn it into something durable: a fix when the session went
wrong, a skill when it went right. Per `product/plans/merge-session-learning.yaml`.

`ceh-blog` and `ceh-seo` become `ceh-blog-and-seo`, at 2.0.0. The two are the whole Tell stage, and
`draft-post` and `write-project-listing-text` read the same business plan and evidence report
through copies of the same two models. The plugin's one pair of artifact hooks now also checks and
renders those two files when an SEO skill is the only one in use. Per
`product/plans/merge-blog-and-seo.yaml`.

`ceh-build-planning` and `ceh-build-from-plan` become `ceh-build-plan`, at 2.0.0. The two exist
for one file, the `plan/v2` build plan: each registered the same hook pair and carried the same
root scripts. The merged plugin ships one set of hooks, with the build record guard knowing
`implement-from-plan` by its new name, and one `evals/` folder with the 37 cases of both. The three
skills now name each other as plain next steps, with no "when installed" condition.
`ceh-check-build-against-plan` stays its own Prove plugin. A session started before the reinstall
still runs the old plugins from its cache. Per `product/plans/merge-build-plan.yaml`.

`ceh-vision-and-strategy` merges into `ceh-business-plan` as `ceh-product-direction`, at 2.0.0.
Both are Shape, both decide what to build and whether it is worth it, and the business plan also
covers a project that is not a business, so the two serve the same repos. The plugin has two entry
points, `write-vision-and-strategy` and `develop-business-plan`, and its README states the reader
rule: the vision writer never reads the business plan. A user who wants only the vision now
carries nine more descriptions in the skill listing. Per
`product/plans/merge-product-direction.yaml`.

The four merge plans each record a check of the merged code against the plan: 79 of 80 items
built as planned, one sentence in `ask-the-author.md` reworded beyond the rename, and the
description ratchet raised outside the plans. Each merged plugin also loaded in a fresh session
with its skills and agent listed. It changes no plugin, so no version moves.

Two plugins move to `archive/`, the first step of the 2026-11-11 plugin audit, which takes the
library from 27 plugins to 21. `ceh-orchestration-lab` is archived because its experiment ended:
its lessons were dropped by decision, and the run folders stay in each project's
`.agents_workspace/orchestration-lab/`. `ceh-git-datastore` is archived unused, not rejected, and
moving its folder back under `plugins/standalone/` re-enables it. Both are gone from the
marketplace, so **uninstall them**: `claude plugin uninstall ceh-orchestration-lab` and
`claude plugin uninstall ceh-git-datastore`. An installed copy keeps working but gets no more
updates. `ceh-every-session:whats-next` no longer lists the two orchestration skills, a PATCH bump.
The stage table in `docs/VISION.md` loses both plugins and the paragraph about the experiment,
because the vision itself said the plugin "moves to `archive/`" when the experiment ends: no
principle, goal or scope test changes. Phases 2 and 3 of
`product/plans/retired-names-check-and-archives.yaml`, in one PR at the user's request, which
builds that plan.

Plugin validation runs independent check groups in up to four worker processes while preserving
report order. Hook fixtures also run in up to four isolated thread batches, preserving related
fixture sequences and failure order while overlapping subprocess waits. Shell checks explicitly select Git Bash from the Git installation on Windows,
so WSL no longer drops hook-fixture environment variables and causes false disable-switch failures.
No plugin version changes.

`validate.py` gains a `retired-names` check. Until now a `ceh-<plugin>:<skill>` name was resolved
only while its plugin existed, and a plugin named on its own was never checked, so an archived or
renamed plugin left stale names behind that no check saw. The check fails, with file and line, on
any mention of a plugin that has a folder under `archive/` and no live plugin, or that is listed as
renamed. It skips `CHANGELOG.md`, `product/`, `audits/` and `archive/`, which are records, and a
file that states history on purpose is listed for that name in the check. Phase 1 of
`product/plans/retired-names-check-and-archives.yaml`. It changes no plugin, so no version moves.

Fresh-context reviews of the three new formats found that converting a `v1` file could lose it:
the schemas said to render and then compare, but the render hook writes the new Markdown over the
`v1` file the moment the YAML is saved. The glossary, blog voice and repeat-mistake schemas now copy
the `v1` file out of the repository first, compare against the copy, and restore it on any loss.
The reviews also found the schemas' opening lines still describing the `v1` save, five skills not
naming a denied command among the unchecked cases, the repeat-mistake report never saying that
one agent writes a dated report at a time, and the `ceh-blog` README overstating how every
observation is sourced. All are fixed.

Six build plans carry out the plugin audit of 2026-11-11, which takes the library from 27 plugins
to 21. `retired-names-check-and-archives` adds a `validate.py` check for retired plugin names, then
archives `ceh-orchestration-lab` and `ceh-git-datastore`. Four plans each merge two plugins:
`merge-session-learning`, `merge-blog-and-seo`, `merge-build-plan` and `merge-product-direction`.
`plugin-audit-findings` fixes the audit's open findings in six phases, after the merges, so each
fix lands once at its final path. The plans change no plugin, so no version moves.

The repeat-mistake report gains a YAML format, `repeat-mistake/v2`: `prevent-repeat-mistake` saves
`<date>-repeat-mistake.yaml`, checked by a model, in the same two folders as before, and the `.md`
is rendered beside it in the `v1` layout. Each fix has an id, a fix awaiting approval must carry its
full draft, and a rung 5 fix cannot claim `yes` as proof. Pending drafts lists only fixes awaiting
approval, while applied and rejected drafts stay as history under Previous drafts. A later session
checks each dated report and lists the pending fixes by key, says the intake is incomplete when a
report fails its check, and skips a labelled report name. A `v1` report is converted only before it
is amended, refusing when a status, a proof or a draft's row is unclear. The render hook also finds
a schema-less dated report in either retros folder. The last slice of Phase 6 of
`product/plans/report-only-formats.yaml`, per `product/plans/repeat-mistake-yaml.yaml`, so that
phase and the report-formats plan are now built.

The blog voice profile gains a YAML format, `blog-voice/v2`: `draft-post` captures it once into
`.agents_workspace/product/blog-voice.yaml`, checked by a model, and `blog-voice.md` is rendered
beside it in the `v1` layout. Every observation quotes a post word for word and names it, an empty
section renders `None established.`, and a profile read from fewer than three posts fails the
check. Later drafts and `edit-post` check the profile and read its sections by key, and a `v1`
profile is still read, and converted only before an amendment the author asked for, with an unknown
source kept as `null` rather than invented. `ceh-blog` gains the artifact hooks, which also render
the evidence and business plan files it carries models for, and leaves the reader-only list. The
render hook also finds a schema-less profile at its workspace path. The blog voice slice of Phase 6
of `product/plans/report-only-formats.yaml`, per `product/plans/blog-voice-yaml.yaml`.

The glossary gains a YAML format, `glossary/v2`: `maintain-glossary` writes `GLOSSARY.yaml`,
checked by a model, and `GLOSSARY.md` is rendered beside it in the `v1` layout, sorted by term.
Unique terms, an alias that is not its own term, and no alias listed twice are now checks, and a
Markdown-only glossary is converted before it is amended, stopping when an entry would be lost.
`record-project-decisions` checks the glossary with its own copy of the model during Seed, reads its
entries by key, and treats an open term as undecided. The artifact render hook now finds a
`GLOSSARY.yaml` without its schema key only at the session root or in `docs/` beside its
`GLOSSARY.md`, and resolves a relative file path against the session's cwd, so every plugin that
carries the hook gets a PATCH bump. The glossary slice of Phase 6 of
`product/plans/report-only-formats.yaml`, per `product/plans/glossary-yaml.yaml`.

### Plugin versions

| Plugin                         | Version |
| ------------------------------ | ------- |
| `ceh-ag-ui`                    | 1.1.5   |
| `ceh-blog-and-seo`             | 2.0.3   |
| `ceh-build-plan`               | 2.0.3   |
| `ceh-check-build-against-plan` | 1.1.13  |
| `ceh-codebase-explanation`     | 1.3.7   |
| `ceh-coding-conduct`           | 2.5.8   |
| `ceh-competitor-analysis`      | 1.2.7   |
| `ceh-documentation`            | 1.0.9   |
| `ceh-every-session`            | 2.9.11  |
| `ceh-git-workflow`             | 1.5.10  |
| `ceh-product-direction`        | 2.0.3   |
| `ceh-python-library`           | 1.0.5   |
| `ceh-python-service`           | 1.1.7   |
| `ceh-security-audit`           | 1.1.7   |
| `ceh-session-learning`         | 2.0.1   |
| `ceh-testing`                  | 1.6.15  |
| `ceh-ui-design`                | 1.0.11  |
| `ceh-usability-audit`          | 1.2.8   |
| `ceh-web-frontend`             | 1.3.5   |
| `ceh-workflow-builder`         | 1.4.7   |
| `ceh-workflow-runner`          | 1.1.6   |

### Added

- Add `.claude/rules/decision-saved-file-names.md`, the one name form for saved files and its two
  exceptions.
- Add the `retired-names` check to `tools/validate-plugins/`, which fails on a mention of an
  archived or renamed plugin.
- Add six build plans in `product/plans/` for the 2026-11-11 plugin audit: the retired-names check
  with two archives, four plugin merges, and the audit's findings.
- Add `repeat-mistake/v2`, the repeat-mistake report as YAML with its model, YAML template and
  `artifact.py`, in `prevent-repeat-mistake`.

- Add `blog-voice/v2`, the voice profile as YAML with its model and YAML template, in
  `draft-post` and `edit-post`, with `artifact.py` in `edit-post`, and the render hook and
  generated-Markdown guard to `ceh-blog`.

- Add `glossary/v2`, the glossary as YAML with its model, YAML template and `artifact.py`, in
  `maintain-glossary`, with the format files copied into `record-project-decisions`.

### Changed

- Name every dated file a skill saves `<YYYYMMDD-HHMMSS>-<session-id>-<name>`: plan reviews,
  business plan reviews, refactor reports, stress tests, code reviews, test audits, research
  notes, questionnaires, handoffs, security audits, QA folders, the three retro kinds, workflow
  run ids, and the repo-local `evaluate-plugin` report.
- Accept both name forms where a file is found by name: `hand-off-session` Load, `whats-next`,
  `write-evidence-report`'s Security row, `prevent-repeat-mistake`, `review-recent-work`,
  `write-questionnaire`, the repeat-mistake pattern in every `artifact-render-hook.py`, and
  `RunId` in both `run-state-model.py` copies.
- Have the dispatching session build the save path where a subagent writes the file, in
  `review-build-plan` and `write-research-note`.
- Say "ask the user" where a skill named `AskUserQuestion`, in `agent-coding-contract`,
  `record-project-decisions`, `stress-test-plan`, `whats-next`, `design-ui`,
  `interview-workflow-task` and `run-agentic-workflow`, whose interactive ask that cannot be
  answered now takes the headless path and no longer ends as `failed <id> no-user-to-ask`.
- Track subtasks with the todo list tool (`TodoWrite`), when it is available, in
  `agent-coding-contract`, in place of `TaskCreate` and `TaskUpdate`.
- Dispatch reviewers on the session's own model in `review-build-plan`,
  `check-build-against-plan` and `code-review`, in place of "the most capable model".
- Name `BUSINESS_PLAN.yaml`, `EVIDENCE.yaml`, `VISION.yaml`, `STRATEGY.yaml` and
  `ARCHITECTURE.yaml` where the YAML is the source, in `docs/STRATEGY.md`, `draft-post`,
  `write-project-listing-text`, `write-evidence-report`, `whats-next` and the five business plan
  specialists.
- Make Meridian the default theme in `build-ag-ui`, its canvas template, `analyze-competitor` and
  `compare-competitors`.
- Merge `ceh-session-diagnosis` (last version 1.0.8) and `ceh-session-to-skill` (last version
  1.0.2) into `ceh-session-learning` 2.0.0. Uninstall both and install `ceh-session-learning`:
  `diagnose-session`, `turn-session-into-skill` and the `transcript-analyst` agent keep their
  names under the new prefix. `prevent-repeat-mistake` in `ceh-every-session` names the skill by
  its new prefix, a PATCH bump.
- Merge `ceh-blog` (last version 1.1.2) and `ceh-seo` (last version 1.1.9) into `ceh-blog-and-seo`
  2.0.0. Uninstall both and install `ceh-blog-and-seo`: the six skills keep their names under the
  new prefix. `ceh-testing` and `ceh-usability-audit` name the plugin by its new name, a PATCH bump
  each.
- `ceh-seo` leaves `READERS` in `checks/artifact_models.py`, since its skills now sit in a plugin
  that carries the hooks.
- Merge `ceh-build-planning` (last version 1.2.13) and `ceh-build-from-plan` (last version 1.2.10)
  into `ceh-build-plan` 2.0.0. Uninstall both and install `ceh-build-plan`: `write-build-plan`,
  `review-build-plan` and `implement-from-plan` keep their names under the new prefix.
- The handoffs between the three build plan skills drop "when installed", and
  `build-record-guard.py` accepts `ceh-build-plan:implement-from-plan`.
- `plan-schema.md` names `ceh-build-plan` in its first paragraph, in all six copies, and every
  skill, schema copy and README that named either old plugin names the new one: a PATCH bump for
  `ceh-check-build-against-plan`, `ceh-codebase-explanation`, `ceh-coding-conduct`,
  `ceh-documentation`, `ceh-git-workflow` and `ceh-python-service`.
- The hook fixtures in `checks/hooks.py` run the plan artifact set once for `ceh-build-plan`
  instead of once per old plugin.
- Merge `ceh-vision-and-strategy` (last version 1.1.5) and `ceh-business-plan` (last version
  1.2.7) into `ceh-product-direction` 2.0.0. Uninstall both and install `ceh-product-direction`:
  the ten skills keep their names under the new prefix. `ceh-competitor-analysis` and
  `ceh-build-plan` name the plugin by its new name.
- Shorten one trigger phrase in `write-vision-and-strategy`'s description, "write the vision doc"
  to "write the vision", so it stays within 300 characters with the longer "Not for" pointer.
- Raise `MAX_TOTAL_DESCRIPTION_LEN` in `checks/budget.py` from 26214 to 26261: the longer plugin
  prefixes lengthen the skill names inside descriptions, and no other description is reworded.
- Archive `ceh-orchestration-lab` (last version 1.0.7) and `ceh-git-datastore` (last version
  1.0.6): both move to `archive/` whole and leave the marketplace, the catalog, the README,
  getting-started, vision and strategy tables, and every index under `docs/`. Uninstall them.
- Drop the two orchestration skills from the User-only skills table in `whats-next`.
- Lower `MAX_TOTAL_DESCRIPTION_LEN` in `checks/budget.py` from 27329 to 26214, the new total.
- Save the repeat-mistake report as YAML in `prevent-repeat-mistake`, check each dated report
  before step 1 lists its pending fixes by key, and convert a `v1` report only before amending it.
  Its `compatibility` names uv, and `docs/RETRO_WORKFLOW.md` names the YAML.
- The artifact render hook, in all 15 plugins that carry it, checks a schema-less dated
  `<date>-repeat-mistake.yaml` in `product/retros/` or `.agents_workspace/product/retros/`.
- Capture the voice profile as `blog-voice.yaml` in `draft-post` and read it by key there and in
  `edit-post`, checking it first and keeping `v1` profiles readable. Both name uv in
  `compatibility`.
- The artifact render hook, in all 15 plugins that carry it, checks a schema-less
  `.agents_workspace/product/blog-voice.yaml` under the payload `cwd`.
- `ceh-blog` leaves `READERS` in `checks/artifact_models.py`, since it now writes a format.
- Write the glossary as `GLOSSARY.yaml` in `maintain-glossary`, converting a `v1` `GLOSSARY.md`
  losslessly first, and check and read it by key in `record-project-decisions` Seed.
- The artifact render hook, in all 14 plugins that carry it, checks a schema-less
  `GLOSSARY.yaml` at the session root or `docs/` beside its `GLOSSARY.md`, and resolves a relative
  `file_path` against the payload `cwd`.

### Fixed

- Write Alembic migrations by hand in `write-postgresql-code`: the stack has no ORM models to
  autogenerate from.
- Say to add middleware in reverse of the listed order in `write-fastapi-endpoints`, and drop its
  log-level and header tables.
- Register the `integration`, `system` and `e2e` markers and list `pytest-timeout` in
  `configure-python-service-env`, and drop its naming table and import example.
- Let `run-system-tests.sh` alone start and tear down the Docker stack, with `up -d --wait` and
  the cleanup trap set first. `pytest-system-tester` no longer teaches a fixture that does it.
- Share one transaction between the request and the assertion in `pytest-integration-tester`'s
  `async_client` example, through `app.dependency_overrides`.
- Print the host and database name only in `run-integration-tests.sh`, not the URL with its
  password.
- Set `model: inherit` on `python-service-reviewer` and `web-frontend-reviewer`, and cap the
  service reviewer's written findings at fifteen.
- Stop before `uv publish` in `publish-python-library` unless a human authorized it, and add its
  `## Output`.
- Add `pytest-asyncio` and `asyncio_mode` only for async code in `configure-python-library-env`
  and `write-pytest-library-tests`.
- Use the `typescript-eslint` package and `tseslint.configs.recommendedTypeChecked` in
  `configure-bun-vite-env`'s flat config, with `parserOptions.projectService`.
- Use `bun` and `bunx` in every `ceh-web-frontend` runner script, and `bun install` in its agents.
- Allow the full E2E suite only against `localhost`, `127.0.0.1` or a compose stack in
  `run-e2e.sh`. **Any other host now needs `smoke`**, where only a URL containing "prod" was
  refused. An empty argument list no longer fails under `set -u`.
- Take the test file as a second argument in `check-coverage.sh`, limit coverage to the source
  file, match on its base name, check for a coverage provider, and write to a temporary file.
- Drop the backend leftovers from `vitest-unit-tester`, `detect-test-framework.sh` and
  `run-integration-tests.sh`, whose default target is now `src/routes`.
- Say "Trigger on" where seven stack skills said "Auto-load when".
- Let the `bulk-reader` agent through `bulk-read-guard.py`, which denied the agent it sends work to.
- Skip `newcomer-simulator`, `competitor-analyst`, `transcript-analyst` and every `-reviewer` agent
  in `ceh-coding-conduct`'s `SubagentStart` hooks, as `Explore`, `Plan` and `bulk-reader` already
  were.
- Warn again after a usage window resets, in `usage-limit-watch.py`: a reading under the threshold
  clears the last warning. Its message now gives the whole session id for the handoff name.
- Deny a `git commit` on a later line of a multi-line command, in `ceh-git-workflow`'s
  `skill-started-guard.py`.
- Allow an edit to a git-ignored file on the default branch, in `branch-guard.py`.
- Say "the hook failed" once per session, not once per machine, in every `artifact-render-hook.py`.
- Split `BULK_READER_ALLOW` on the OS path separator, so a Windows pattern with a drive letter
  stays whole. **On Windows the separator is now `;`**.
- Say "The user can turn this guard off with `CEH_...=off`" in the denials of
  `generated-md-guard.py`, `build-record-guard.py` and both `skill-started-guard.py` files.
- Converting a `v1` glossary, voice profile or repeat-mistake report first copies the `v1` file
  out of the repository, because the render hook overwrites it when the YAML is saved, and
  restores it when the comparison finds a loss.
- The three schemas open with the `v2` save, `maintain-glossary`, `record-project-decisions`,
  `draft-post`, `edit-post` and `prevent-repeat-mistake` treat a denied command as unchecked, the
  repeat-mistake schema says one agent writes a dated report at a time, and the `ceh-blog` README
  says a legacy observation may have no source.

## 2026-11-11

Add reviewed build plans for the remaining Phase 6 handoffs: the glossary (`glossary/v2`), blog
voice profile (`blog-voice/v2`) and repeat-mistake report (`repeat-mistake/v2`). Each plan defines
its model, generated Markdown, writer and reader changes, legacy conversion and implementation
checks. All three received independent reviews and rechecks. A second review found two gaps in the
repeat-mistake plan from a real legacy report (annotated proofs, a labelled file name). The proof
rule and the review's advisories are fixed in all three plans, and repeat-mistake reports keep the
dated name only.
The parent report-formats plan links them and leaves its completion record open after the installed
guard rejected that record. Planning only: no plugin behavior or versions change in this PR.

A project that is not a business yet can have a dormant business plan. `develop-business-plan` now
asks, before drafting the first plan, whether the project is a business or a tool its author builds
for their own use, and offers to wait or to write a `status: dormant` plan. In a dormant plan no
specialist writes a test, kill or milestone date, so a personal tool is not held to a business's
deadlines, and saying the project is now a business makes the plan a `draft` whose specialists date
their own tests. Phase 2 of `product/plans/business-plan-dormant-mode.yaml`.

The business plan's milestones stay in it: `find-product-market-fit` and `set-operating-plan` now
hand a build plan only the product change, never the plan's experiments, kill criteria, key results
or dates, because a §13 milestone handed on as a build backlog became a gate the build waited on.
Phase 1 of `product/plans/business-plan-dormant-mode.yaml`.

The run state gains a YAML format, `run-state/v2`: `run-agentic-workflow` writes
`{run}/run-state.yaml` after every stage change, checked by a model, and `run-state.md` is rendered
beside it in the `v1` layout, still ending with the `FLOW STATUS:` line. Unique stage ids,
approvals that name a real stage, and a status that agrees with the stages are now checks. A
resumed run checks the YAML first and ends as `failed - run state invalid` on a broken one, and a
`v1` `run-state.md` is converted at the first write. `ceh-workflow-runner` gains the render hook
and guard, and the builder's invocation guide adds `Bash(uv run --script:*)` for a resumable flow.
Built from `product/plans/run-state-yaml.yaml`.

The competitor report gains a YAML format, `competitor-report/v2`: `analyze-competitor` writes
`<slug>.yaml`, checked by a model, with the Markdown rendered beside it in the `v1` layout and the
HTML page built from the YAML. A Partial or Gap component that no Adopt now, Build or Skip row
covers is now an error, as is a Covered or Partial row that names no component of ours, and the
tally and legend are computed from the rows. A section the user asked for has its own key.
`compare-competitors` checks each `v2` report and reads it by key, and still reads a `v1` report,
which `analyze-competitor` converts before a second pass amends it. `ceh-competitor-analysis` gains
the render hook and guard. Per `product/plans/competitor-report-yaml.yaml`.

The three usability skills that edit the target (`audit-error-messages`, `audit-interface`,
`write-plain-language`) now leave their edits uncommitted unless asked, and report a defect outside
their kind instead of fixing it. A headless test of `audit-error-messages` had branched, committed,
pushed and fixed an SQL injection unasked, with no push guard loaded. The fixes and why they are
written guidance are in `product/retros/2026-11-11-repeat-mistake.md`.

A new plan, `product/plans/business-plan-dormant-mode.yaml`, takes retro items 4 and 5: the
business plan's experiments, kill criteria and §13 milestones stay inside it instead of becoming a
build backlog, and `develop-business-plan` will ask whether a project is a business yet. A tool its
author builds for their own use gets a `status: dormant` plan, where no specialist writes a
deadline. No plugin changes in this PR.

The build plans stop reading the business plan too: `write-build-plan` takes the goal and target
user from the request, the vision and the strategy, and sets no `business_plan` key, and
`review-build-plan` judges a plan against the code, the vision and the strategy only. The plan
format keeps `business_plan` as a legacy optional key, because the model forbids unknown keys and
older `plan/v2` plans hold it, and the templates drop it. Phase 2 of
`product/plans/business-plan-one-way.yaml`.

The business plan now flows one way, per the new `decision-business-plan-readers.md`:
`write-vision-and-strategy` and `record-project-decisions` stop reading it, because a business
plan's dated tests had become a project's vision goals. The vision skill's guard now also keeps out
every test, stage, date and validation experiment from a business plan, and a goal's measure comes
from the owner or the repo. `docs/STRATEGY.md` and `decision-artifact-locations.md` say only Tell
reads the plan. Phase 1 of `product/plans/business-plan-one-way.yaml`, with its retro committed.

A new plan, `product/plans/business-plan-one-way.yaml`, takes the fixes of a retro on a business
plan whose gates and dates leaked into a project's vision, strategy and build plans. The business
plan will flow one way: the skills that write committed product documents
(`write-vision-and-strategy`, `write-build-plan`, `review-build-plan`, `record-project-decisions`)
stop reading it, while the Tell skills and `whats-next` keep reading it. The plan format keeps
`business_plan` as a legacy key so existing plans still validate. No plugin changes in this PR.

A new plan, `product/plans/competitor-report-yaml.yaml`, takes the third Phase 6 format of the
report formats plan: the per-competitor report becomes `competitor-report/v2`, YAML checked by a
model and rendered in the `v1` layout. Every Partial or Gap component must be taken, built or
skipped, the tally and legend are computed, a section the user asked for has its own key, and a
`v1` report is converted before a second pass amends it. `ceh-competitor-analysis` will gain the
render hook and guard. No plugin changes in this PR.

A new plan, `product/plans/run-state-yaml.yaml`, takes the second Phase 6 format of the report
formats plan: the run state becomes `run-state/v2`, YAML checked by a model and rendered as
`run-state.md` in the `v1` layout, still ending with the `FLOW STATUS:` line. Unique stage ids,
approvals that name a real stage, and a status that agrees with the stages become checks.
`ceh-workflow-runner` will gain the render hook and guard, and a headless resumable flow gets a
`Bash(uv run --script:*)` rule so the runner can check the file. No plugin changes in this PR.

### Plugin versions

| Plugin                         | Version |
| ------------------------------ | ------- |
| `ceh-vision-and-strategy`      | 1.1.2   |
| `ceh-every-session`            | 2.9.2   |
| `ceh-business-plan`            | 1.2.4   |
| `ceh-blog`                     | 1.0.19  |
| `ceh-seo`                      | 1.1.9   |
| `ceh-build-planning`           | 1.2.10  |
| `ceh-build-from-plan`          | 1.2.7   |
| `ceh-check-build-against-plan` | 1.1.6   |
| `ceh-usability-audit`          | 1.2.2   |
| `ceh-workflow-runner`          | 1.1.0   |
| `ceh-workflow-builder`         | 1.4.1   |
| `ceh-competitor-analysis`      | 1.2.0   |

### Added

- `ceh-workflow-runner`: the `run-state/v2` model, YAML template and `artifact.py` in
  `run-agentic-workflow`, and the render hook and generated-Markdown guard at the plugin root.
- Add `competitor-report/v2`, the competitor report as YAML with its model, in
  `analyze-competitor` and `compare-competitors`, and the render hook and the generated-Markdown
  guard to `ceh-competitor-analysis`.
- `business-plan/v3` accepts `status: dormant`, in all 11 copies of the model, schema and
  templates. `develop-business-plan` asks whether a project is a business before drafting, and
  gains rows to make a plan dormant and to make a dormant plan a business.

### Changed

- On a dormant plan, `find-product-market-fit`, `run-premortem`, `plan-go-to-market` and
  `sharpen-strategy` write tests and kill criteria with no date, and `set-operating-plan` stops.

- `find-product-market-fit` and `set-operating-plan` hand a build plan only the product change,
  and the business plan keeps its milestones.
- `run-agentic-workflow` writes and reads `run-state.yaml`, checks it before resuming, and
  converts a `v1` `run-state.md`. Its `compatibility` names `python3` and uv.
- `ceh-workflow-builder`: the `flow.yaml` contract copies carry the `run-state/v2` model and
  template, and the invocation guide adds `Bash(uv run --script:*)` for a resumable flow.
- Write the competitor report as `competitor-report/v2` in `analyze-competitor` and build its page
  from the YAML, and check and read it by key in `compare-competitors`, keeping `v1` reports
  readable.
- `audit-error-messages`, `audit-interface` and `write-plain-language` make no branch, commit, push
  or pull request unless asked, and report other defects rather than fixing them.

- `write-build-plan` and `review-build-plan` read no business plan, and the plan format marks
  `business_plan` as legacy in all six copies.
- `model_vs_template.py` lets a template omit a model key marked deprecated.

- `write-vision-and-strategy` reads no business plan and keeps its tests, stages, dates and
  experiments out of the vision and the strategy.
- `record-project-decisions` reads no business plan when seeding decisions.
- The `ceh-business-plan` README no longer says a build plan points to the business plan.

## 2026-11-10

The workflow spec gains a YAML format, `workflow-spec/v2`: `interview-workflow-task` writes
`<name>-workflow-spec.yaml`, checked by a model, with the Markdown rendered beside it in the `v1`
layout. A step number in questions 3 or 4 that names no step of question 2, an input read from a
later step, and an assumption on any row but 8 or 9 are now errors, and each row says whether it is
answered, unanswered or declined. `build-agentic-workflow` checks the spec and reads it by key, still
reads a `v1` spec, and either skill converts a `v1` spec before writing to it.
`ceh-workflow-builder` gains the render hook and guard, and `model_vs_template.py` now compares a row
that is a union on `state` with the branch its template names.

A new plan, `product/plans/workflow-spec-yaml.yaml`, takes the first Phase 6 format of the report
formats plan: the workflow spec becomes `workflow-spec/v2`, YAML checked by a model and rendered in
the `v1` layout, so the same step number across questions 2 to 4, a named producer for every input,
and `Declined` kept apart from unanswered become checks. `ceh-workflow-builder` will gain the render
hook and guard, and `model_vs_template.py` learns to compare a per-row state union. No plugin
changes in this PR.

The session handoff gains a YAML format, `handoff/v2`: `hand-off-session` saves
`HANDOFF-<YYYYMMDD-HHMM>-<session-id-prefix>.yaml`, checked by a model, with the Markdown rendered
beside it in the `v1` layout. A handoff with nothing open, or a Done item that does not say whether
it was validated, is now an error. Load and `whats-next` check a `v2` handoff and read it by key,
and still read a `v1` file. With `--file <path>`, the YAML takes the path's stem and the rendered
Markdown keeps the path the caller named, so Nightshift's `state.md` stays where it is.
`ceh-every-session` gains the render hook and guard, at about 85 ms per edit in every session,
which the user chose, and its hook now also checks the plan files its skills hold models for. The
root README's prerequisites now name the artifact hooks and `uv`, and the `python3` need of
`ceh-coding-conduct`'s new hooks.

A new plan, `product/plans/handoff-yaml.yaml`, takes Phase 5 of the report formats plan: the
session handoff becomes `handoff/v2`, YAML checked by a model and rendered in the `v1` layout, with
`--file` callers such as Nightshift still finding their `state.md`. `ceh-every-session` will gain
the render hook and guard, at about 85 ms per edit in every session, which the user chose. No
plugin changes in this PR.

`find-root-cause` now saves the fix record as `product/fixes/<slug>.yaml` (`fix-record/v2`) and
renders its Markdown, so every new record is checked. Without `ceh-testing`, it completes the
record by key itself. This closes Phase 4 of the report formats plan.

The fix record gains a YAML format, `fix-record/v2`: `product/fixes/<slug>.yaml` checked by a
pydantic model, with the Markdown rendered beside it in the `v1` layout. The `v1` rules on which
sections each status keeps are now errors: a `diagnosed` record with a test or no confirmed
hypothesis, an `unreproduced` one with a confirmed hypothesis, or a `fixed` one with no test.
`test-a-bug-fix` completes a `v2` record by key and still completes a `v1` Markdown record.
`ceh-coding-conduct` gains the render hook and the generated-Markdown guard, so a record is
checked on every write even without `ceh-testing`, at about 85 ms per edit and a `python3`
requirement. `find-root-cause` still writes `v1` until the next PR.

A new plan, `product/plans/fix-record-yaml.yaml`, takes Phase 4 of the report formats plan: the
fix record becomes `fix-record/v2`, YAML checked by a model and rendered in the `v1` layout, in
two phases, the format with `test-a-bug-fix` reading it first, then `find-root-cause` writing it.
`ceh-coding-conduct` will gain the render hook and guard, at about 85 ms per edit in every coding
session, which the user chose so a record is checked even without `ceh-testing`. No plugin
changes in this PR.

`write-evidence-report` no longer marks a QA report in fix mode `stale` because of its own fix
commits. It counts from the fix commits instead, the smallest `git rev-list --count` over them,
skipping one no longer in history. The error-messages audit keeps counting from `commit`, because
it leaves its rewrites uncommitted.

`audit-codebase-security` now saves `SECURITY_AUDIT-<YYYYMMDD-HHMM>.yaml`, so a second audit on
the same day keeps the first instead of overwriting it. `write-evidence-report` takes the newest
security audit by file name, and older date-only names sort first. The format stays
`security-audit/v2`, since no field changed, and the hooks pick the model by `schema:`, not by
name.

A new plan, `product/plans/report-staleness-and-names.yaml`, takes the two gaps the live runs of
the report formats found: a second security audit on the same day has no file name of its own,
and a QA report in fix mode reads `stale` in the evidence report because of its own fix commits.
The error-messages audit keeps its format, because it leaves its rewrites uncommitted and `stale`
after the user's commit is accurate. No plugin changes in this PR.

The six report schemas now say which quotes free text takes: `|` blocks or double quotes. A live
error-messages audit escaped `"` inside single-quoted YAML, where the backslash stays, so its
rendered report showed `\"alice\"`. The model accepted the file, so only the wording could catch it.

The three usability audits follow as YAML formats, the last of the reports
`write-evidence-report` reads. `simulate-newcomer-first-run` and `audit-interface` save
`UX_AUDIT.yaml` (`first-run-audit/v2`, `interface-audit/v2`), and `audit-error-messages` saves
`ERROR_MESSAGES.yaml` (`error-messages-audit/v2`), each with its Markdown rendered beside it. Each
report now names the `commit` it ran against, so `write-evidence-report` no longer guesses the
commit from the date. A gate whose parts do not add up to five, a first stall naming no finding,
more complete messages than harvested, or a left rewrite with no reason is now an error.
`ceh-usability-audit` gains the render hook and the generated-Markdown guard.

The security audit follows as a YAML format. `audit-codebase-security` saves
`SECURITY_AUDIT-<date>.yaml` (`security-audit/v2`), with the Markdown rendered beside it and the
findings numbered by the renderer. A severity outside the four, a `location` with no line number,
or a commit such as `HEAD` is now an error. `ceh-security-audit` gains the render hook and the
generated-Markdown guard, and `write-evidence-report` reads the findings by `severity`.
`ceh-testing`'s hook checks the file too, so with both plugins an error is reported twice, from the
same model.

`validate.py` no longer fails at random on Windows in the workspace-sync fixtures. The fixture that
waits for the detached sync worker read `DECISION_LOG.md` while the worker's merge replaced it, and
a missing file now counts as not settled yet. No plugin changes.

The QA report and the performance file are YAML formats now, the first of the reports
`write-evidence-report` reads. `explore-app-for-bugs` saves `QA_REPORT.yaml` (`qa-report/v2`) and
`measure-performance` saves `<metric>.yaml` (`perf-report/v2`), each checked by a pydantic model,
with the Markdown rendered beside it in the `v1` layout. A charter naming a bug the report does not
hold, a `fix` in report mode, a second baseline, or a commit such as `HEAD` is now an error. The
renderer computes the `vs baseline` column, so no model does that arithmetic. A `v1` performance
file moves to the YAML on its next attempt, with a `<metric>.v1.md` backup. `write-evidence-report`
checks both reports and reads `commit`, `bugs` and `attempts` by key, and marks an area `not run`
when its report is broken, because a broken report proves nothing.

The skills that read another stage's spine file now check it first. `write-build-plan` and
`review-build-plan` run `artifact.py check` on a `VISION.yaml`, `STRATEGY.yaml` or
`BUSINESS_PLAN.yaml` before reading it, `find-product-market-fit` does the same for
`product/ARCHITECTURE.yaml`, and `write-vision-and-strategy` for `BUSINESS_PLAN.yaml`. Each stops
on an error, so a plan or a strategy is never built on a broken source. Each skill carries its own
copy of the models it reads, so it still works installed alone.

The readers in other plugins follow. `whats-next`, `record-project-decisions`, `draft-post`,
`write-project-listing-text` and `write-concept-docs` check a spine YAML and read it by its keys,
such as `runs.0.claims` of `EVIDENCE.yaml`, instead of parsing its Markdown, and
`write-fastapi-endpoints` adds its API versioning entry to `ARCHITECTURE.yaml` and renders the
Markdown. These plugins carry the models in their skills and no hooks, so `validate.py` no longer
asks a reader plugin for the render hooks. `write-project-docs` only names `ARCHITECTURE.md` as a
place to look, so it carries no copy.

The YAML formats plan is built, and its last phase is a plan of its own,
`product/plans/report-only-formats.yaml`. It converts the six reports `write-evidence-report`
reads (QA, performance, security and the three usability audits) and keeps every report only
its author or a person reads in Markdown, with the reason for each, because VISION principle 7
asks for an observed failure before enforcement. No plugin changes in this PR. The user then
settled its one open question: the three usability audits will require a `commit`.

### Plugin versions

| Plugin                    | Version |
| ------------------------- | ------- |
| `ceh-build-planning`      | 1.2.9   |
| `ceh-business-plan`       | 1.2.1   |
| `ceh-vision-and-strategy` | 1.1.1   |
| `ceh-every-session`       | 2.9.0   |
| `ceh-blog`                | 1.0.18  |
| `ceh-seo`                 | 1.1.8   |
| `ceh-documentation`       | 1.0.8   |
| `ceh-python-service`      | 1.1.5   |
| `ceh-testing`             | 1.6.8   |
| `ceh-security-audit`      | 1.1.2   |
| `ceh-usability-audit`     | 1.2.1   |
| `ceh-coding-conduct`      | 2.5.1   |
| `ceh-workflow-builder`    | 1.4.0   |

### Added

- Add `workflow-spec/v2`, the workflow spec as YAML with its model, in `interview-workflow-task`
  and `build-agentic-workflow`, and the render hook and the generated-Markdown guard to
  `ceh-workflow-builder`.
- Add `handoff/v2`, the session handoff as YAML with its model, in `hand-off-session` and
  `whats-next`, and the render hook and the generated-Markdown guard to `ceh-every-session`.
- Add `fix-record/v2`, the fix record as YAML with its model, in `find-root-cause` and
  `test-a-bug-fix`, and the render hook and the generated-Markdown guard to `ceh-coding-conduct`.
- Add the render hook and the generated-Markdown guard to `ceh-security-audit`.
- Add the render hook and the generated-Markdown guard to `ceh-usability-audit`.

### Changed

- Write and read the workflow spec as `workflow-spec/v2` in `interview-workflow-task` and
  `build-agentic-workflow`, keeping `v1` specs readable, and teach `model_vs_template.py` to pick a
  `oneOf` branch by `state`.
- Save, load and read the session handoff as `handoff/v2` in `hand-off-session` and `whats-next`,
  keeping `v1` files readable, and put `usage-limit-handoff`'s window line in its `header`.
- Save the fix record as `fix-record/v2` YAML in `find-root-cause` and render its Markdown.
- Complete a `fix-record/v2` record by key in `test-a-bug-fix`, checked and rendered, and create
  new records as `v2`, keeping `v1` Markdown records in their own form.

- Save the security audit as `SECURITY_AUDIT-<YYYYMMDD-HHMM>.yaml` in `audit-codebase-security`,
  and take the newest by file name in `write-evidence-report`.

- Save the first-run and interface audits as `UX_AUDIT.yaml` and the error-messages audit as
  `ERROR_MESSAGES.yaml`, each with a required `commit`, rendered to its Markdown.
- Check the three usability audits' YAML in `write-evidence-report` and read them by key path.

- Save the security audit as `SECURITY_AUDIT-<date>.yaml` (`security-audit/v2`) in
  `audit-codebase-security`, rendered to its Markdown.
- Check the security audit YAML in `write-evidence-report` and read its findings by severity.

- Save the QA report as `QA_REPORT.yaml` (`qa-report/v2`) in `explore-app-for-bugs`, and the
  performance file as `<metric>.yaml` (`perf-report/v2`) in `measure-performance`, each rendered
  to its Markdown, with a `v1` performance file moved on its next attempt.
- Check the QA and performance YAML in `write-evidence-report` and read them by key path.

- Check and read a plan's YAML in `whats-next`, and a plan, `ARCHITECTURE.yaml` or
  `BUSINESS_PLAN.yaml` in `record-project-decisions`, by key path.
- Check and read `BUSINESS_PLAN.yaml` and `EVIDENCE.yaml` by key path in `draft-post` and
  `write-project-listing-text`.
- Check and read `ARCHITECTURE.yaml` `key_decisions` in `write-concept-docs`.
- Add the API versioning entry to `ARCHITECTURE.yaml` `key_decisions` in
  `write-fastapi-endpoints`, checked before and rendered after.
- Exempt reader plugins from the render-hook requirement in `validate.py`'s `artifact-models`
  check.

- Check `VISION.yaml`, `STRATEGY.yaml` and `BUSINESS_PLAN.yaml` in `write-build-plan` and
  `review-build-plan` before reading them.
- Check `product/ARCHITECTURE.yaml` in `find-product-market-fit` before its intake reads it.
- Check `BUSINESS_PLAN.yaml` in `write-vision-and-strategy` before reading it.

### Fixed

- Count a fix-mode QA report's staleness from its fix commits in `write-evidence-report`, so its
  own fixes no longer read as `stale`.
- Name `|` blocks or double quotes for free text in the QA, performance, security and three
  usability audit schemas, and warn that a backslash inside single quotes stays in the text.
- Treat a missing `DECISION_LOG.md` as not yet settled in the workspace-sync hook fixtures, so a
  merge by the detached worker no longer crashes `validate.py`.

## 2026-11-07

The business plan follows as a YAML format, the last of the spine files. Every skill of
`ceh-business-plan` reads and edits `BUSINESS_PLAN.yaml` (`business-plan/v3`), checked against
its model first, and `BUSINESS_PLAN.md` is rendered from it with every `§` number and the contents
list, so `develop-business-plan` no longer renumbers headings after each specialist. A section
missing, a seventh heading level, or `validated` below a full gate is now an error. An older
Markdown plan moves to the YAML on the next run, with a `BUSINESS_PLAN.v2.md` backup, because
`.agents_workspace/` is not in git. The HTML build still reads the rendered Markdown.

The vision and strategy follow as YAML formats. `write-vision-and-strategy` saves `VISION.yaml`
(`vision/v2`) and `STRATEGY.yaml` (`strategy/v2`) beside the Markdown each renders, and an adopted
doc that still holds `[assumed]` is now an error, not a review finding. `ceh-vision-and-strategy`
gains the render hook and the generated-Markdown guard.

The architecture document follows as the third YAML format. `document-architecture` saves
`product/ARCHITECTURE.yaml` (`architecture/v3`), and `ARCHITECTURE.md` is rendered from it with
its section numbers, Contents list and anchors generated, so no skill numbers headings by hand.
`implement-from-plan` appends its Key Decisions entries to the YAML, and `ceh-codebase-explanation`
gains the render hook and the generated-Markdown guard.

The user approved the artifact-validation trial, and the evidence report is the first format to
follow the build plan. `write-evidence-report` now saves `product/EVIDENCE.yaml` (`evidence/v2`),
checked end to end by a pydantic model, and `product/EVIDENCE.md` is rendered from it in the layout
readers already know. `ceh-testing` gains the render hook and the generated-Markdown guard. The
render hook now finds a spine file by where it lives, and acts only on formats whose model its own
plugin holds. Before, a copy in a plugin with no plan model would have warned on every plan write.
The plan for the remaining formats (architecture, vision, strategy, the business plan, and their
readers) is `product/plans/artifact-validation-formats.yaml`.

A generated `plan/v2` Markdown now says it is generated, and formatters leave it alone. Its
frontmatter gains `generated_note`, telling a reader not to edit the file but to edit the YAML and
re-render, and its body sits inside a `prettier-ignore` range, because the repo's pre-commit
prettier had rewritten the body and every commit left the Markdown stale. Frontmatter values that
need quotes now use double quotes, as prettier writes them. In this repo, `validate.py` also runs
`artifact.py check` on every `product/plans/*.yaml`, so a YAML edited outside Claude Code without a
re-render fails CI.

A plan to move every file a skill needs into that skill's own folder, so a skill folder works
wherever it is copied. A file several skills need is copied into each, every copy stays registered
in `docs/CROSS_REFERENCES.md`, and a new `copies` check in `validate.py` keeps copies at the same
path inside their skill folders byte-identical. A plugin's root keeps only the scripts hooks and
agents run. It is the repo's first `plan/v2` plan and lands before Phase 6 of the artifact
validation plan.

`write-build-plan` now hands every plan it saves to `review-build-plan`, whatever its triage
label, as an explicit last step. Before, only an architectural plan was pointed at a review, and
only by name, so a session that labelled its plan bounded either skipped the review or dispatched
its own reviewer instead of the skill, which reviews from a fresh context itself.

### Plugin versions

| Plugin                         | Version |
| ------------------------------ | ------- |
| `ceh-build-planning`           | 1.2.8   |
| `ceh-build-from-plan`          | 1.2.6   |
| `ceh-check-build-against-plan` | 1.1.5   |
| `ceh-testing`                  | 1.6.0   |
| `ceh-codebase-explanation`     | 1.3.0   |
| `ceh-vision-and-strategy`      | 1.1.0   |
| `ceh-blog`                     | 1.0.17  |
| `ceh-business-plan`            | 1.2.0   |
| `ceh-competitor-analysis`      | 1.1.13  |
| `ceh-documentation`            | 1.0.7   |
| `ceh-git-workflow`             | 1.5.6   |
| `ceh-orchestration-lab`        | 1.0.7   |
| `ceh-usability-audit`          | 1.1.11  |
| `ceh-workflow-builder`         | 1.3.12  |
| `ceh-workflow-runner`          | 1.0.10  |

### Added

- `product/plans/artifact-validation-formats.yaml`, with its generated `.md`: seven phases carrying
  the YAML formats to evidence, architecture, vision, strategy, the business plan and their
  readers. Reviewed from a fresh context, and all 13 findings fixed.
- `evidence/v2` in `ceh-testing:write-evidence-report`: `evidence-model.py`,
  `evidence.template.yaml`, `scripts/artifact.py`, and the schema's YAML section. `ceh-testing`
  gains `artifact-render-hook.py` and `generated-md-guard.py`, with fixtures in `checks/hooks.py`.
- `product/plans/skill-local-files.yaml`, with its generated `.md`: three phases (the `copies`
  check, the plan plugins in the new layout, then every other plugin with a layout check and the
  rules), reviewed from a fresh context and revised for all 12 findings.
- `product/plans/registry-driven-copies.yaml`: the `copies` check compares only the whole-file
  copies `docs/CROSS_REFERENCES.md` registers, and fails drift, stale paths, malformed rows and
  unregistered identical copies. Reviewed from a fresh context, all 9 findings fixed.
- `product/plans/render-read-during-replace.yaml`: a plan render survives reading the Markdown
  while another render replaces it on Windows. Reviewed from a fresh context, all 4 findings
  fixed.

### Changed

- `write-build-plan`: step 8 invokes `ceh-build-planning:review-build-plan` on every saved plan,
  and its Output reports the review's verdict. The "for an architectural plan" handoff is gone.
- `validate.py`: one `copies` check keeps every file at the same path inside its skill folder
  (`assets/`, `references/`, `scripts/`) byte-identical across skills and plugins, replacing the
  same-name loops in `templates` and `artifact-models`. `scripts` now also compiles a skill's own
  `scripts/`. Phase 1 of `product/plans/skill-local-files.yaml`.
- The plan plugins keep the plan format in each skill that reads a plan: `write-build-plan` and
  `review-build-plan` now carry `plan-schema.md`, `plan-model.py` and both templates, and all four
  plan skills carry `scripts/artifact.py` and run it as `${CLAUDE_SKILL_DIR}/scripts/artifact.py`.
  `ceh-build-planning` has no plugin-level `assets/` or `references/` any more. Phase 2.
- Every other plugin keeps its bundled files in the skills that use them: the blog, business-plan,
  competitor, docs, usability, orchestration-lab and workflow files move from the plugin root into
  each citing skill, `check-semver.py` into `update-changelog/scripts/`, and `union.attributes`
  beside the hook script that reads it. Skills cite them through `${CLAUDE_SKILL_DIR}`. The
  `copies` check now also fails a plugin-level `assets/` or `references/` folder, a
  `${CLAUDE_PLUGIN_ROOT}/assets|references` citation, and a reference file naming the plugin root.
  The bundled-file, output-template and artifact-validation rules, `plugins/CLAUDE.md`,
  `add-plugin-component`, the READMEs and `docs/CROSS_REFERENCES.md` describe the new layout, and
  every copy stays registered. Phase 3, which completes the plan.
- `copies` now reads its pairs from `docs/CROSS_REFERENCES.md` instead of matching paths: a
  registered whole-file copy that differs from its canonical file, a registered path that does
  not exist, a row it cannot pair, or an identical copy left unregistered fails, and files that
  only share a name pass. The registry's whole-file entries list one full path per row, and the
  Entry shape shows the form. `product/plans/registry-driven-copies.yaml`.

### Fixed

- `artifact.py` in every plan skill and plan plugin: a render no longer exits 2 with
  `PermissionError` when it reads the generated Markdown while another render renames over it on
  Windows, which happened when the three plan plugins' render hooks ran at once. A refused read
  now counts as a changed file, and `validate.py` pins it with a fixture.
  `product/fixes/render-reads-markdown-while-another-render-replaces-it.md`.
- `plan-model.py` in all three plan plugins: add `generated_note`, wrap the body in a
  `prettier-ignore` range, and double-quote frontmatter values, so a prettier run no longer
  makes the Markdown stale. `plan-schema.md` and `decision-output-templates.md` describe both.
- `tools/validate-plugins/checks/artifact_models.py`: fail a `product/plans/*.yaml` whose
  generated Markdown is stale.

## 2026-11-06

`write-questionnaire` gains an issue form for sessions nobody watches. `write --issue <owner/repo>
--labels <list>` posts the questionnaire as a GitHub issue body and reports its number, and
`read --issue <owner/repo>#<n>` reads the answers from the body and from `Answer <n>:` comments,
the newest per question winning. `--issue` only selects the form: the skill posts only when a human
authorized opening issues in that repo ahead of time, and never retries a failed post. A session
that passes neither argument is unchanged. The first caller is Nightshift's intake, planned in
`product/plans/caller-set-forms.md`.

`write-build-plan` completes a draft another step wrote. Given the path of a `status: draft`
`plan/v2` plan, it fills in the plan around the goal and Scope In items the drafter wrote, keeping
them word for word, and saves to the same file, so a scheduler's intake can write the task's goal
and done criteria and leave the planning to the skill. A request with no path is unchanged.

`hand-off-session` can keep a calling program's state in one fixed file. `save --file <path>`
overwrites that file and writes no index line, the caller's named fields go right after
`**Session:**` and load reports them, and when the caller names a place for decisions, a pending
fork goes there instead of to the user. A save with no `--file` is unchanged.

The build plan gets a second format, `plan/v2`: the plan is YAML, a pydantic model checks every
field of it, body included, and the Markdown a person reads is generated from the YAML and
committed beside it. This is the first phase of the trial planned in
`product/plans/artifact-validation.md`, which makes handoff files deterministic and checkable
rather than only described. It ships the format and its checker. Nothing writes `plan/v2` yet, so
every skill keeps writing `plan/v1` Markdown until the hooks and skill changes land.

The second phase adds the hooks to `ceh-build-planning`. Each write to a plan YAML is checked and
its errors handed back to the agent, and its Markdown is rendered once it is valid. A hand edit to
generated Markdown is denied. With no uv on the machine, the agent is told once per session that
the file went unchecked, rather than the check passing silently.

The third phase switches the plan skills to `plan/v2`. `write-build-plan` writes the YAML and
renders its Markdown, and the skills that read a plan run `artifact.py check` on it first, so a
plan edited by Bash, a merge, or a session without the hooks is still caught before a stage acts on
it. `ceh-build-from-plan` and `ceh-check-build-against-plan` carry their own copies of the model,
the CLI, and the hooks, so each still works installed alone, and `validate.py` fails when the
copies drift. Plans already written as `plan/v1` Markdown are still edited in place.

The `CEH Every Session` output style no longer ends a session nobody watches on a decision block.
When the prompt or the caller says no user is present, as in a scheduled `claude -p` run, a
question goes where the caller says, or the agent takes the conservative option, records it and
continues, because a block nobody reads ends the run with the work undone. The question guard's
deny reason says the same. A session nothing marks as unwatched is unchanged.

### Plugin versions

| Plugin                         | Version |
| ------------------------------ | ------- |
| `ceh-build-planning`           | 1.2.3   |
| `ceh-build-from-plan`          | 1.2.1   |
| `ceh-check-build-against-plan` | 1.1.1   |
| `ceh-every-session`            | 2.8.21  |
| `ceh-git-workflow`             | 1.5.5   |
| `ceh-testing`                  | 1.5.3   |

### Added

- `ceh-build-planning`: `references/plan-model.py`, the `plan/v2` model and its renderer, and
  `scripts/artifact.py`, which checks a plan YAML (errors, or a stale Markdown beside it) and
  renders its Markdown, run with `uv run --script`.
- `ceh-build-planning` hooks: `artifact-render-hook.py` (PostToolUse) checks and renders a plan
  YAML on every write and warns once when uv is missing, and `generated-md-guard.py` (PreToolUse)
  denies a hand edit to Markdown with `generated_from:` in its frontmatter. `CEH_ARTIFACT_CHECK=off`
  turns both off. `validate.py` has fixtures for both, and CI installs uv.
- `plan.template.yaml` in all three plan plugins, the `plan/v2` skeleton.
- `ceh-build-from-plan` and `ceh-check-build-against-plan`: copies of `plan-model.py`,
  `artifact.py`, and both artifact hooks, wired in their `hooks.json`.
- `validate.py` `artifact-models` check: a model has its schema and YAML template, and every copy
  of a model, `artifact.py`, and the artifact hooks is byte-identical. With uv, it also runs
  `tools/validate-plugins/model_vs_template.py`, which fails when a template's keys, nested lists
  included, differ from its model's. CI requires uv for it.

### Changed

- `plan-schema.md`, in all three plan plugins: a `plan/v2` section with its keys, rules, and why
  free text goes in `|` blocks. The `plan/v1` format is unchanged.
- `validate.py` `templates` check: accepts `.template.yaml` templates, whose schema line is the
  first line, and a skill that cites either template suffix.
- `ceh-every-session`: the output style gains a rule for sessions with no user present, and
  `decided` joins its Status words. `ask-user-question-guard.py`'s deny reason gains the same
  instruction, checked by a new `validate.py` hook fixture.
- `decision-output-templates.md`, `decision-skill-bundled-files.md`, `plugins/CLAUDE.md`, and
  STRATEGY handoff rule 3: allow a YAML format with its model beside the schema, its generated
  Markdown, and `scripts/artifact.py`.
- `product/plans/artifact-validation.md`: the check that copies of the model, `artifact.py`, and
  the hooks stay byte-identical moves from Phase 4 to Phase 3, which creates those copies.
- `ceh-build-planning:write-build-plan` saves a new plan as `plan/v2` YAML and renders its
  Markdown. `review-build-plan`, `ceh-build-from-plan:implement-from-plan`, and
  `ceh-check-build-against-plan:check-build-against-plan` run `artifact.py check` on a `plan/v2`
  plan before acting on it, and write their Record entries to the YAML.
  `implement-from-plan`'s minimal plan is `plan/v2` too.
- `build-record-guard.py`: also guards a new `event: Built Phase` entry in a plan YAML.
- The four plan skills declare `compatibility` on uv. The root README's prerequisites,
  `docs/GETTING_STARTED.md`, and STRATEGY's spine table name the plan YAML. A new rule,
  `decision-artifact-validation.md`, records why handoff files are checked by code, scoped to
  `plugins/**` and `tools/validate-plugins/**` so it costs no context elsewhere.
- `ceh-git-workflow:pull-request` and `ceh-testing:write-evidence-report`: append their Record
  entries to a `plan/v2` plan's YAML, quoted, read its state from the YAML, and say when its
  Markdown was not re-rendered.
- `ceh-every-session:write-questionnaire`: `write --issue <owner/repo> --labels <list>` posts the
  questionnaire as an issue, under a human's advance authorization only, and
  `read --issue <owner/repo>#<n>` reads the body's and the comments' answers. The schema gains an
  Issue form paragraph and stays `questionnaire/v1`.
- `ceh-build-planning:write-build-plan`: given a `status: draft` plan's path, it completes that
  plan in place and keeps its goal and Scope In items word for word. The plugin README row now
  names the `.yaml` it saves.
- `ceh-every-session:hand-off-session`: `save --file <path>` overwrites one file with no index
  line, caller fields follow `**Session:**`, and a caller-named place receives pending decisions.
  The schema gains both and stays `handoff/v1`.

### Fixed

- `artifact.py render`, in all three plan plugins: the hook and the skill render at once after a
  write, and on Windows one rename failed with access denied and left a `.tmp` beside the plan. A
  render now leaves an unchanged `.md` alone, retries the rename briefly, and always removes its
  temp file.

## 2026-11-05

`ceh-git-workflow:pull-request` now merges a PR with the message the repo's GitHub merge commit
setting gives, and no longer passes its own subject and body, so the owner's choice in GitHub holds.
A local merge with no PR keeps a written message. The commit, pull-request, and release skills now
word their attribution rule the same way, so it reads as one rule.

The PR body's `All CI checks pass` box is now ticked once CI is green, because it stayed unticked
even on merged PRs, which can only merge on green CI.

### Plugin versions

| Plugin             | Version |
| ------------------ | ------- |
| `ceh-git-workflow` | 1.5.4   |

### Changed

- `ceh-git-workflow:pull-request`: `gh pr merge` runs without `--subject` or `--body-file`, and the
  merge commit message section points to the repo's GitHub setting.
- `ceh-git-workflow:commit`, `ceh-git-workflow:pull-request`, `ceh-git-workflow:release`: one wording
  for the attribution rule and its placeholder, "attribution line" throughout.
- `ceh-git-workflow:pull-request`: the Merge path ticks the `All CI checks pass` box with
  `gh pr edit` once CI is green, also after auto-merge has landed the PR.
- `model-audit.yml`: the weekly audit's commit and draft PR end with the plain attribution line
  `Generated with Claude Code by CEH`, matching the line sessions use, in place of the linked one.

## 2026-11-02

`ceh-ui-design:design-ui` now tells an agent how wide a Document with diagrams is and how every
Mermaid diagram fits it, with markup to copy, because a page built without those rules improvised a
cutoff that scrolled some diagrams and shrank others. The markup was run in headless Chrome on the
page that showed the mistake, at 1760px, 1280px, and 400px and in print. The print run found tall
diagrams splitting across pages, so the recipe also keeps each one on a single page.

A folded Topic in the `fold-replies` mod no longer turns a click into a text highlight. Claude Code
reads a second click within 500 ms and one cell as a word select and never presses the Button under
it, and a Button cannot opt out, so a terminal now draws the title as a `Client` that holds the
pointer itself.

That `Client` moved the clickable row of a Topic title one line below the title in VS Code, so the
title is a Button again. A `Client` with a pointer listener turns on pixel mouse reports for the whole
terminal, VS Code answers with a rounded cell height, and Claude Code's pixel-to-cell conversion then
drifts down the screen. A quick second click or a slip on a title selects its text again, which is the
smaller fault.

A new plugin, `ceh-vision-and-strategy`, writes a repo's `VISION.md` and `STRATEGY.md`, because agents
need written intent to act as intended and no skill covered that moment. Build planning now reads the
two docs when they exist, so they are a handoff and not an island.

### Plugin versions

| Plugin                    | Version |
| ------------------------- | ------- |
| `ceh-build-planning`      | 1.1.17  |
| `ceh-business-plan`       | 1.1.14  |
| `ceh-every-session`       | 2.8.18  |
| `ceh-ui-design`           | 1.0.10  |
| `ceh-vision-and-strategy` | 1.0.0   |

### Added

- `ceh-vision-and-strategy` at 1.0.0, with the skill `write-vision-and-strategy`, its `vision` and
  `strategy` templates and schemas, and the plan `product/plans/vision-and-strategy-skill.md`.
- `design-ui`: a Content width bullet for a Document with diagrams, Mermaid bullets for the fit rule,
  size budget, too-wide order, and scroller, and a Document audit item in the Review pass.
- `design-ui` `references/examples.md`: a "Mermaid diagrams in a column" section with the panel
  markup, CSS, script, and node colours from page CSS.
- `product/retros/2026-10-30-repeat-mistake.md` and `product/plans/design-ui-diagram-width.md`.
- `product/plans/design-ui-slimming.md`: the reviewed plan for slimming `design-ui`.

### Changed

- `docs/VISION.md`: list `ceh-vision-and-strategy` in the Shape row, closing the gap
  `docs/STRATEGY.md` recorded until this PR.
- `write-build-plan` and `review-build-plan`: read a repo's `VISION.md` and `STRATEGY.md` when they
  exist, and treat a contradiction as an Open item or a finding.
- `docs/STRATEGY.md`: the new plugin in the Shape row and the spine, and the two docs in the kept files.
- `docs/CROSS_REFERENCES.md`: the new bullets join the page-only Mermaid rules.
- `product/retros/2026-10-30-repeat-mistake.md`: record what the prose cap investigation found.
- `ceh-business-plan` page shell: text and panels share one right edge in a column capped at 1100px,
  replacing a `72ch` text column above 960px diagrams, which read as sloppy.
- `design-ui`: slim `SKILL.md` from 32,567 to 27,186 bytes. Command dock, Variants board, Lifecycle
  colors, Identity monograms, and Inputs move to `references/examples.md`, each with a one-line
  trigger stating its condition, and a build reads only the section a rule names. Anti-patterns keeps
  only what no other rule states, and Motion drops its general performance advice. No eval tested
  this, by the user's choice.
- `product/retros/2026-10-30-repeat-mistake.md`: close the prose cap row, because the user kept `65ch`
  for pages of long text alone and 1100px for a page with diagrams.

### Fixed

- `validate.py` `hygiene`: scan tracked and new files only, because git-ignored `node_modules` and
  eval reports turned a clean branch red in a working checkout, so the local gate never passed.
- `ceh-every-session` `fold-replies` mod: a quick second click or a one-cell slip on a Topic title
  toggles or does nothing instead of selecting its text, and a double click counts once. New
  `hooks/fold-title.tsx`, record in `product/fixes/fold-title-click-selects-text.md`.
- `ceh-every-session` `fold-replies` mod: a click on a Topic title toggles it at the title's own row in
  VS Code, and no longer one row below. Draw the title as a Button and remove `hooks/fold-title.tsx`,
  record in `product/fixes/fold-title-click-row-offset.md`.

## 2026-10-31

`docs/IDEAS.md` gains the ideas from the diagram-design competitor analysis, refreshed against its
2.6.136, which the comparison session left out of the backlog. Nothing here is committed work and no
plugin changes.

### Changed

- `docs/IDEAS.md`: add 13 open ideas, and credit diagram-design's PR visual proof on the open
  "Visual-change gate" entry instead of proposing it again.

## 2026-10-30

`docs/IDEAS.md` gains the ideas from the OpenClaw and Hermes Agent competitor analyses, merged where
both ship the same thing and ranked by value, so they are not lost in reports that only one session
reads. Ideas for the planned memory plugin are left out, because that plugin is being built
separately. Nothing here is committed work and no plugin changes.

### Changed

- `docs/IDEAS.md`: add 36 open ideas, and credit Hermes `setup-wizard-generator` on the rejected
  "Human-steps wizard" entry instead of proposing it again.

## 2026-10-29

`ceh-every-session:record-project-decisions` now decides each decision's scope before writing it.
A rule that holds in any project and names nothing of this one goes to `~/.claude/rules/`, which
Claude Code loads in every project on the machine and which is never committed. A rule that names
the project stays in `.claude/rules/`. Before this, a preference for all of a user's work was
committed into whichever repo the session ran in, and no other project saw it. The decision-rule
format moves to `decision-rule/v2`: the date and source leave the body's Why line for `decided`
and `source` frontmatter, which Claude Code strips before loading a rule, so they no longer cost
context in every session. This repo's 20 rule files are migrated to v2. All three rules that looked
user-wide (`decision-artifact-locations.md`, `decision-pr-review.md`, `decision-no-home-paths.md`)
stay in the repo, because each names this repo's folders or `validate.py`. The plan is
`product/plans/decision-scope.md`.

### Plugin versions

| Plugin              | Version |
| ------------------- | ------- |
| `ceh-every-session` | 2.8.16  |

### Added

- `record-project-decisions`: a scope step (project, user, or one task) in Record and Seed mode,
  and user-scope rule files in `~/.claude/rules/`, checked against `~/.claude/CLAUDE.md` too.

### Changed

- `decision-rule/v2`: `decided` and `source` move into frontmatter, and the Why line keeps only the
  reason. The 20 files in `.claude/rules/` are migrated.

---

## 2026-10-28

`ceh-git-workflow` gains a hook that brings the nested `.agents_workspace` repo into git worktrees.
A worktree is a fresh checkout of tracked files, so a session in one saw no decision log, handoffs
or notes. Linking the folder was tried first and dropped: Claude Code's worktree isolation refuses
Edit and Write through a link to any folder outside the worktree. Instead, a session that starts in
a worktree gets a git worktree of the workspace repo on a `ceh-ws/<branch>/<name>` branch. Changes
are committed after every turn and merged back into the main workspace's checked-out branch when
the session ends. A session that starts in the main checkout merges whatever is left over and
reports any merge that failed. The fixture runner in `checks/hooks.py` gains `before` and `after`
steps, so a fixture can check files and branches, not only output.

A second PR fixes two gaps the live check found. A session that exited a worktree with "keep" did
not merge: the merge came only from the next session's catch-up. The cause was not pinned down
(the 1.5 s `SessionEnd` budget, or Claude Code reporting the main checkout at exit), so the fix
covers both: `end` now starts a detached background process that merges, and when the hook sees the
main checkout it catches up instead. A session that enters a worktree with `EnterWorktree` got no
workspace; a `PostToolUse` hook on that tool now creates it.

A third PR records the user's live re-check on 1.4.7 in both plans: the exit merge and
`EnterWorktree` both worked on Windows, also when the worktree was removed at exit. No plugin
version changes, because only plans change. A fourth PR marks both plans `built`, with a check of
the build against each plan in its Record.

A fifth PR adds `skill-started-guard.py` to `ceh-git-workflow`, the first of three PRs applying the
fix in `product/retros/2026-10-28-repeat-mistake.md`. In one mcp-cassette session, the `commit`,
`update-changelog` and `update-readme` skills were never started although a loaded skill named each
at the right moment, and rewording that prose is the rung that already failed. The hook denies
`git commit`, a `CHANGELOG.md` edit or a `README.md` edit until a skill that owns the moment has
been started, by its `Skill` call or slash command. The hook fixtures in `checks/hooks.py` now
address a script as `<plugin>/<script>`, so the copies `ceh-testing` and `ceh-coding-conduct` get
next each have their own fixtures. The root `CLAUDE.md` Landing section now starts
`update-changelog` instead of forbidding it.

A sixth PR gives `ceh-testing` its copy of the guard, its first hook: an edit or write of a test
file waits until `write-test-first`, `test-a-bug-fix`, `verify-behavior-preserved` or a stack
testing skill has been started. In the same session, tests were written right after
`implement-from-plan` named `write-test-first`, which was never loaded.

A seventh PR, the last of the three, gives `ceh-coding-conduct` its copy: a `Write` that creates a
new source file outside a tests or `scripts/` folder waits until `sketch-design` has been started,
because the same session wrote a new module without its four checks. The retro's fix is now
`applied`.

An eighth PR moves `sketch-design`'s four checks (illegal states, runs twice, shared state,
smallest interface) and its one-concern-per-file rule into `write-build-plan`'s Design step, and
adds them to `review-build-plan`'s Engineering lens. The retro recommended it: every build starts
from a reviewed plan, whose Design already holds the types and signatures, so the checks belong
where the shape is decided. A follow-up PR retires `sketch-design` itself.

A ninth PR retires `ceh-coding-conduct:sketch-design` and the `ceh-coding-conduct` copy of
`skill-started-guard.py`, which only enforced starting it. `implement-from-plan` now takes a
type's shape from the plan's Design, and settles it there with the same checks when the Design
does not. The two remaining guard copies lose the `new_source` branch no rule uses any more. The
retro records the outcome of all five keep-or-merge rows: `commit` and `update-changelog` stay, by
the user's call.

A tenth PR records when a skill body calls another skill explicitly and when it only names it, in
`.claude/rules/decision-skill-references.md`. A step the procedure runs gets
`Invoke the Skill tool with skill="..."`, which the model acts on and `validate.py` checks. A
redirect, suggestion, citation or user command keeps the bare name. Six steps that ran a skill by
bare name now call it: `pull-request` steps 3 and 4, `release` steps 5 and 7, `write-test-first`
step 1, `explore-app-for-bugs` step 6, `record-project-decisions` Seed step 2, and
`compare-competitors` step 1.

An eleventh PR settles where a decision lives when `CLAUDE.md` already covers its area.
`record-project-decisions` now says a choice someone could have made differently goes in its own
`decision-` file, and `CLAUDE.md` keeps the description and procedures. Record and Seed report a
decision `CLAUDE.md` already states as a candidate to move, and write no copy. The 150-line warning
counts only files without `paths`, the ones every session loads. The PR also carries
`product/plans/decisions-out-of-claude-md.md`, whose later phases move this repo's `CLAUDE.md`
decisions into rule files.

A twelfth PR moves the root `CLAUDE.md` decisions into ten `.claude/rules/decision-` files: vision
governs, plugin boundaries, no bundles, every-session admission, shared-standards duplication,
plugin dependencies, evaluation, version levels, no releases, and changelog sections. Each keeps
its rule's meaning and cites the commit that first added it. `CLAUDE.md` keeps the description and
procedures and points to the files. The rule files that load in every session now total 169
lines, over the skill's 150-line warning: per-file frontmatter adds 66 lines per session.

A thirteenth PR moves the `plugins/CLAUDE.md` authoring decisions into six `decision-` files
scoped to `plugins/**` and `.claude/skills/**`: component templates, skill bundled files, output
templates, component names, frontmatter scalars, and invocation flags. They load only when a
session reads a matching file, so they add nothing to the per-session total. `plugins/CLAUDE.md`
keeps how each rule is checked, the `>-` folding mechanics, and the list of exceptions.

A fourteenth PR closes `product/plans/decisions-out-of-claude-md.md` as built. A fresh session with
an `InstructionsLoaded` log confirmed the six scoped files load only after a file under `plugins/`
is read.

### Plugin versions

| Plugin                    | Version |
| ------------------------- | ------- |
| `ceh-git-workflow`        | 1.5.2   |
| `ceh-testing`             | 1.5.2   |
| `ceh-coding-conduct`      | 2.4.0   |
| `ceh-build-planning`      | 1.1.16  |
| `ceh-build-from-plan`     | 1.1.2   |
| `ceh-every-session`       | 2.8.15  |
| `ceh-competitor-analysis` | 1.1.12  |

### Added

- `ceh-git-workflow`: `sync-agents-workspace.py` hook on `SessionStart`, `Stop` and `SessionEnd`.
- `ceh-git-workflow`: `sync-agents-workspace.py` also runs on `PostToolUse` for `EnterWorktree`.
- `tools/validate-plugins`: `before` and `after` fixture keys in `checks/hooks.py`.
- `ceh-git-workflow`: `skill-started-guard.py` `PreToolUse` hook, with `CEH_SKILL_STARTED_GUARD`.
- `product/plans/skill-started-guard.md` and `product/retros/2026-10-28-repeat-mistake.md`.
- `ceh-testing`: `skill-started-guard.py` `PreToolUse` hook for test files.
- `ceh-coding-conduct`: `skill-started-guard.py` `PreToolUse` hook for new source files.
- `.claude/rules/decision-skill-references.md`: when a skill body calls a skill, when it names one.
- `product/plans/decisions-out-of-claude-md.md`.
- `.claude/rules/`: ten `decision-` files moved out of the root `CLAUDE.md`.
- `.claude/rules/`: six path-scoped `decision-` files moved out of `plugins/CLAUDE.md`.

### Changed

- `product/plans/sync-agents-workspace.md` and `sync-agents-workspace-exit.md`: the live re-check
  results.
- `tools/validate-plugins`: `checks/hooks.py` keys hook scripts by `<plugin>/<script>`, and a bare
  name two plugins ship fails as ambiguous.
- `CLAUDE.md`: the Landing section's changelog step starts `update-changelog`.
- `ceh-build-planning`: `write-build-plan` step 5 settles each called type's shape and runs the
  four shape checks; `review-build-plan`'s Engineering lens asks for them.
- `ceh-coding-conduct`: `sketch-design` and the `skill-started-guard.py` hook removed, merged into
  `ceh-build-planning`.
- `ceh-git-workflow`, `ceh-testing`, `ceh-every-session`, `ceh-competitor-analysis`: steps that run
  a skill call it with the Skill tool instead of naming it.
- `ceh-build-from-plan`: `implement-from-plan` step 3.1 takes the shape from the plan's Design.
- `ceh-git-workflow`, `ceh-testing`: `skill-started-guard.py` drops the unused `new_source` branch.
- `ceh-every-session`: `record-project-decisions` states the boundary between a `decision-` file
  and `CLAUDE.md`, and its schema documents `paths`.
- `CLAUDE.md`: decisions replaced by pointers to their rule files; `docs/PLUGIN_DEPENDENCIES.md`,
  `docs/STRATEGY.md`, `CONTRIBUTING.md`, `plugins/CLAUDE.md`, and the `model-audit` and
  `add-plugin-component` skills cite the rule files.
- `plugins/CLAUDE.md`: authoring decisions replaced by pointers; `CLAUDE.md`,
  `add-plugin-component`, and the `scalars.py` error message cite the rule files.
- `product/plans/decisions-out-of-claude-md.md`: status built, with the Phase 3 load check.

### Fixed

- `ceh-git-workflow`: the workspace merge at session end runs in a detached process, and catches
  up when the session ends in the main checkout.

---

## 2026-10-27

The `ceh-build-planning` outcome case for `review-build-plan` gains two free graders, because the
llm grader showed no difference with and without the plugin: a run without it finds the planted
defects too. The new graders check what only the skill does, the Reviewed line it appends to the
plan's Record and the review it saves under `plan-reviews/`. With the plugin both pass 3 of 3
runs, without it 0 of 3, and the case score moves from 0.33 to 1.00. Run the case with
`--scaffold --allow-tools Write Edit`. No plugin version changes, because eval cases do not load
in a user's session.

A second PR adds `rbp-outcome-lens-plan`, a plan with no surface gap but five defects only the
review's lenses catch: no ownership rule, duplicate check-ins, a cron retry that re-sends emails,
missing empty and error states, and a dark mode the Goal does not need. With the plugin the reply
names at least four of them in 3 of 3 runs. Without it, 0 of 2 graded runs pass, because asked "can
we start building", the session starts building Phase 1 instead of reviewing the plan. Run it with
`--scaffold --allow-tools Write Edit`.

A third PR adds two setup needs to the repo-local `evaluate-plugin` skill's probe and suite
steps, found running the `ceh-build-from-plan` suite on Linux. A case with
`context.scaffold_script` runs its fixture only under `--scaffold`, and without it every
`source: file` grader fails on a missing path. `--allow-tools Bash` on Linux needs both
`bubblewrap` and `socat`, and the CLI refuses the run without `socat`. No plugin version changes,
because the skill is repo-local.

### Added

- `ceh-build-planning`: eval case `rbp-outcome-lens-plan`.

### Changed

- `ceh-build-planning`: `rbp-outcome-flawed-plan` grades the Record line and the saved review.
- `evaluate-plugin` (repo-local): steps 6 and 7 name `--scaffold` and the Linux Bash sandbox
  packages.

---

## 2026-10-26

A retro from `mcp-cassette`, moved into `product/retros/`, recorded what a visual reader asked of a
business plan and its HTML version. The build plan `product/plans/visual-business-plan.md` carries
it into the skills in three PRs. This first one teaches `ceh-ui-design:design-ui` that a plan or
report is a document, not a site: a new Document archetype (one reading column, a contents rail, no
hero and no primary action), a contents list that links every heading from h2 to h6 one indent per
level, tables that wrap their cells before they scroll, and a single-file theme install that inlines
`brand.css` at build time instead of pasting it into the page template. A new Diagrams recipe holds
the Mermaid lessons that cost several render rounds, registered in `docs/CROSS_REFERENCES.md` for
the copies the next PRs add.

The second PR draws the business plan and renders it. `ceh-business-plan` moves the plan to
`business-plan/v2`: a linked contents list before §01, a nested two-digit number on every heading
below h2, and a default set of Mermaid diagrams beside the text they show, which never replace a
sentence or add a claim. `develop-business-plan` keeps the numbers and the contents list in step
after every specialist, the one edit the router makes, then rebuilds `BUSINESS_PLAN.html` next to
the plan with a generator moved in from `mcp-cassette`: one self-contained page in the Meridian
theme, its heading ids matching GitHub's anchors so the markdown's own links work in it. A v1 plan
moves to v2 on its next revision.

The third PR copies the four Mermaid source rules into the other skills that draw diagrams:
`ceh-documentation`'s docs standard and `ceh-codebase-explanation:document-architecture`, whose
render rule now points to the shared one.

A fourth PR checks the finished build against its plan: 22 items Built and 2 Deviations, both the
plan's own stale "step 4" wording. It also records two misses from this work in
`product/retros/2026-10-26-repeat-mistake.md`. The plan was written by hand instead of through
`write-build-plan`, and the phases were built without `implement-from-plan`. Each has a drafted
fix awaiting approval, and none is applied. No plugin changes.

A fifth PR applies the first fix, planned in `product/plans/skill-loading-guards.md`.
`ceh-build-planning:write-build-plan` now loads before the first edit of any unplanned change,
including a multi-file change to existing code or skills such as a retro's fixes. Its old
description named only a new app, tool, component, or feature, and a retro's fixes to existing
skills did not read as one.

A sixth PR applies the second fix. `ceh-build-from-plan` gains its first hook,
`build-record-guard.py`. It denies a new `Built Phase` line in a `product/plans/` file unless
`implement-from-plan` was started in the session, by the Skill tool or its slash command. A
rewrite of that skill's description would not have helped, because the description already matched
the moment it was skipped. Replayed against the session transcript as it stood when the mistake
happened, the hook denies the edit. `CEH_BUILD_RECORD_GUARD=off` and `CEH_DISABLED_HOOKS` turn it
off.

A seventh PR adds the first `claude plugin eval` suite for `ceh-build-planning`: 19 cases under
`evals/`, 17 on whether each skill fires or stays quiet and 2 on what it produces. Two description
rewrites came out of it. `write-build-plan` missed a feature added to an existing app when the
prompt sounded quick (5 of 9 runs fired), and `review-build-plan` missed "just glance at the phases"
before building (0 of 3). After the rewrites every trigger case fired or stayed quiet 3 of 3.

An eighth PR adds the same kind of suite for `ceh-build-from-plan`: 17 cases on whether
`implement-from-plan` fires, what it records, and whether `build-record-guard.py` denies a
hand-written Built Phase line. The skill fired in all 27 positive runs and stayed quiet in all 15
near-miss runs, and the hook denied in 3 of 3. One fix came out of it: told "all checks passed" in a
session that could not run the check, the skill recorded Built Phase 2 on the user's word in 3 of 3
runs. Its rule now says the user's report is not a run, and the phase stayed `todo` in 3 of 3. The
outcome cases need Bash, which `claude plugin eval` cannot sandbox on Windows, so they are unproven
until the suite runs on Linux or macOS.

### Plugin versions

| Plugin                     | Version |
| -------------------------- | ------- |
| `ceh-build-from-plan`      | 1.1.1   |
| `ceh-build-planning`       | 1.1.15  |
| `ceh-business-plan`        | 1.1.13  |
| `ceh-codebase-explanation` | 1.2.10  |
| `ceh-documentation`        | 1.0.6   |
| `ceh-ui-design`            | 1.0.8   |

### Added

- `product/retros/2026-10-25-90a119d8-business-plan-visuals.md` and
  `product/plans/visual-business-plan.md`.
- `ceh-ui-design:design-ui`: the Document archetype and the Diagrams finishing recipe.
- `ceh-business-plan`: `scripts/build-plan-html.cjs`, `assets/business-plan-page.html`, and a copy
  of Meridian's `brand.css`, registered in `docs/CROSS_REFERENCES.md`.
- `product/retros/2026-10-26-repeat-mistake.md`, and a Checked line in
  `product/plans/visual-business-plan.md`.
- `ceh-build-from-plan`: `hooks/hooks.json` and `scripts/build-record-guard.py`, with nine fixtures
  in `tools/validate-plugins/checks/hooks.py`, the `CEH_BUILD_RECORD_GUARD` variable, and the
  plan `product/plans/skill-loading-guards.md`.
- `tools/validate-plugins/checks/repo_rules.py`: a `NAMES_TO_DETECT` exemption from "a skill a
  hook script names is `user-invocable: false`", holding only `build-record-guard.py`, which names
  `implement-from-plan` to detect it and must accept its slash command. Noted in `plugins/CLAUDE.md`.
- `ceh-build-planning`: `evals/`, 19 `claude plugin eval` cases with their graders and fixture
  scripts.
- `ceh-build-from-plan`: `evals/`, 17 `claude plugin eval` cases with their graders and fixture
  scripts.

### Changed

- `ceh-ui-design:design-ui`: in-page contents link h2 to h6, a Document always gets a contents
  rail, tables wrap before they scroll, and the theme install covers single-file output.
- `ceh-build-planning:write-build-plan`: its description, catalog row, and README row name the
  wider moment.
- `ceh-build-planning`: `write-build-plan`'s description names a feature added to existing code even
  when it sounds quick, and `review-build-plan`'s names a quick look before building.
- `ceh-build-from-plan:implement-from-plan`: a check the session could not run leaves the phase
  `todo` even when the user says it passed.
- `ceh-business-plan`: schema and template `business-plan/v2` with Numbering and contents,
  Diagrams, and HTML version sections; `find-product-market-fit` draws the default diagrams and
  numbers its draft; the five specialists find their subsection by title; `develop-business-plan`
  renumbers, rewrites the contents list, and rebuilds the HTML.
- `plugins/CLAUDE.md`: the generator joins the allowed script bundles, and a generated HTML sits
  outside the template rule.
- `ceh-documentation` (`references/docs-standard.md`) and
  `ceh-codebase-explanation:document-architecture`: the Mermaid source rules, registered as copies.

## 2026-10-24

`ceh-every-session:find-available-guide` now points Azure work at Microsoft's own plugins,
[microsoft/azure-skills](https://github.com/microsoft/azure-skills). The repo ships seven plugins
with separate scopes, so the registry lists each one under its own name and aliases: `azure`,
`aks-skills`, `azure-cost`, `azure-advisor`, `azure-kusto-graph-skills`, `azure-local-skills`, and
`foundry-iq-skills`. Only `azure` is in `claude-plugins-official`, so it has a second line for the
`azure-skills` marketplace, and the other six install from that marketplace only.

A new guide, `docs/RETRO_WORKFLOW.md`, explains how the three retro skills fit together:
`review-recent-work` for a period, `diagnose-session` for one session, and `prevent-repeat-mistake`
for one mistake. It covers which one to start, the route table the first two share, and the split
between reports committed to `product/retros/` and those kept in
`.agents_workspace/product/retros/`, which until now only `docs/STRATEGY.md` and each `SKILL.md`
described in part. No plugin changes.

The docs site now looks like a standard documentation site. The header carries the logo, the sidebar
groups pages under small uppercase section labels with the current page in blue, tables sit in a
framed panel, and inline code scales with its text. The home page and the plugin overview show
their links as cards, and the Guides group gains the retro workflow, which the sidebar left out.
No plugin changes.

A new repo-local skill, `.claude/skills/evaluate-plugin/`, is the procedure for evaluating a plugin.
It replaces the archived `ceh-evaluation` without rebuilding a test runner: `claude plugin eval` runs
every case, for skills, hooks, agents, and MCP servers alike. The skill adds what the runner leaves
out: prompts sourced from real transcripts first, graders shaped per component type, a paid run only
after one yes on the cases and a spending ceiling, a one-case probe before the suite, a noise floor,
and one fix per round, sorted by cause. Description fixes go to skill-creator's description loop.
Long tuning runs go to `/claude-api hillclimb`, fed by `scripts/plugin_eval_round.py`. That script
runs `claude plugin eval --keep-temp`, the only way a run's transcript survives, and writes each
round in the layout the hill-climb guide and its report builder read. It was checked on a real
one-case run, and the guide's lite report builder read its output. No plugin changes.

### Plugin versions

| Plugin              | Version |
| ------------------- | ------- |
| `ceh-every-session` | 2.8.13  |

### Added

- `ceh-every-session:find-available-guide` registry: eight lines for the seven
  microsoft/azure-skills plugins.
- `docs/RETRO_WORKFLOW.md`: a routing guide for the retro skills, linked from `README.md`, listed in
  `CLAUDE.md`, and published on the docs site under Guides.
- `.claude/skills/evaluate-plugin/`: `SKILL.md` and `scripts/plugin_eval_round.py`, pointed to from
  the `CLAUDE.md` Evaluation section and `add-plugin-component` step 6, with its strictness-level
  copy registered in `docs/CROSS_REFERENCES.md`.

### Changed

- Docs site (`docs/starlight/`): a documentation-style theme over the Meridian tokens, card grids
  on the home page and the plugin overview, and a "Start here" sidebar group in place of the
  "Home" link and the "Understand" group.

## 2026-10-23

`ceh-codebase-explanation:document-architecture` now writes an `ARCHITECTURE.md` a new developer
can read. A retro from `claude-code-command-center`, moved into `product/retros/`, found its output
unreadable: one Components diagram with 20+ edges that still fitted one screen, bare diagrams with
no explanation, a dense one-paragraph Overview, and no section numbers in 270 lines. The skill and
its template now ask for the minimum text a newcomer needs instead of one sentence or one line,
split diagrams when edges stop reading cleanly, number every section with a Contents list, and
render every Mermaid block before finishing. The template moves to `architecture/v2`, and the copy
in `ceh-build-from-plan` follows.

Committed files no longer carry the user's home path. Two retros held it, inside the
`C--Users-<name>` project folder name and an absolute repo path, and the `hygiene` check missed
both: it did not scan `product/` and did not know the folder-name form. The retros now use
`<home>` and `<project>` placeholders, the check covers `product/`, `audits/`, and `examples/` and
the folder-name form, and `.claude/rules/decision-no-home-paths.md` records the rule.

The repo-local `model-audit` skill's `config.json` keys now say what they are for: `default`
becomes `audit` (the pair for unpinned audits), `override` becomes `tuning` (the pair for pinned
tuning and new-generation audits), and `jobs` becomes `parallel-plugins`. Haiku joins
`models-in-use.json`, so every plugin is stale against `haiku-5-5` until its next audit.

A model audit of `ceh-ag-ui`, `ceh-blog`, and `ceh-build-from-plan` against every current model
guide, reports in `audits/2026-10-23/`, landed all its kept edits. Two `ceh-ag-ui` prohibitions
now say what to do instead. `ceh-blog:draft-post` drops five Working principles that restated its
own steps, keeping the one clause nothing else said. `plan-schema.md` said Key Decisions are copied
to `ARCHITECTURE.md` only after a build check had run, while `implement-from-plan` copies them
whether or not the check is installed. The schema now agrees with the skill in all three copies.

That audit used about a third of a 5-hour usage window, and nothing recorded where.
`model-audit`'s `SUMMARY.md` now has a Run cost table: turns, tokens, and cost for every headless
run, plus a total. A test run asked only to reply "OK" took 5 turns and about 80k tokens, so
each headless run starts with a large fixed cost.

A second audit the same day, of `ceh-build-planning`, overwrote the first run's `SUMMARY.md`, so
`audit.py` now merges same-day runs into one summary. That audit also found two contradictions in
`ceh-build-planning`. Its README said a review's reply opens with `Plan review:`, a heading that only
appears in the saved file. `review-build-plan` said it "always" appends a Reviewed line, and the
next sentence exempts specs.

Local skill output now sits in three places under `.agents_workspace/` instead of one flat folder.
The lifecycle skills' reports, reviews, audits, retros, blog drafts, business material, and scratch
work move to `.agents_workspace/product/`, for example
`.agents_workspace/product/blog/<YYYY-MM-DD>-<slug>-edited.md`. `ceh-workflow-builder` specs and
drafts and the run state of generated workflows move to `.agents_workspace/workflow/`, the new
default of `$CEH_WORKFLOW_BUILD_DIR` and `$CEH_WORKFLOW_RUN_DIR`, which `ceh-workflow-runner`
follows because it reads the same run directory. The session tools stay at the top level: the
decision log, handoffs, research notes, questionnaires, `CODEBASE_EXPLAINED.md`, competitor
analyses, and orchestration-lab runs. Files already saved at the old paths are not moved.

`ceh-every-session:find-available-guide` now points AWS work at AWS's own agent toolkit,
[aws/agent-toolkit-for-aws](https://github.com/aws/agent-toolkit-for-aws). The repo ships five
plugins with separate scopes, so the registry lists each one under its own name and aliases:
`aws-core`, `aws-agents`, `aws-data-analytics`, `aws-agents-for-devsecops`, and
`aws-startup-advisor`. A plain "AWS" mention matches all five, and a service name such as Athena or
AgentCore matches only the plugin that covers it.

### Plugin versions

| Plugin                         | Version |
| ------------------------------ | ------- |
| `ceh-ag-ui`                    | 1.1.4   |
| `ceh-blog`                     | 1.0.16  |
| `ceh-build-from-plan`          | 1.0.12  |
| `ceh-build-planning`           | 1.1.13  |
| `ceh-business-plan`            | 1.1.12  |
| `ceh-check-build-against-plan` | 1.0.11  |
| `ceh-codebase-explanation`     | 1.2.9   |
| `ceh-coding-conduct`           | 2.2.16  |
| `ceh-every-session`            | 2.8.12  |
| `ceh-git-workflow`             | 1.4.5   |
| `ceh-security-audit`           | 1.0.6   |
| `ceh-seo`                      | 1.1.7   |
| `ceh-session-diagnosis`        | 1.0.8   |
| `ceh-testing`                  | 1.4.12  |
| `ceh-ui-design`                | 1.0.7   |
| `ceh-usability-audit`          | 1.1.10  |
| `ceh-workflow-builder`         | 1.3.11  |
| `ceh-workflow-runner`          | 1.0.9   |

### Changed

- `ceh-codebase-explanation:document-architecture`: walkthrough per diagram, bullet-list
  Overview, split diagrams by readability, numbered sections and Contents, a render check.
- `architecture.template.md` and `architecture-schema.md` move to `architecture/v2` in both
  plugins.
- `validate.py` `hygiene` check: scans `product/`, `audits/`, and `examples/`, and catches the
  `C--Users-<name>` folder-name form.
- `model-audit` `config.json`: keys renamed to `audit`, `tuning`, and `parallel-plugins`, and
  `haiku` added to `models-in-use.json`.
- `ceh-ag-ui:build-ag-ui` and the `build-ag-ui-agent` server prompt: prohibitions rewritten as
  what to do.
- `ceh-blog:draft-post`: Working principles cut to "Pick the strongest thread", and interview
  rule 1 asks the question that unlocks the post first.
- `model-audit` `audit.py`: `SUMMARY.md` gains a Run cost table with each run's turns, tokens,
  and cost. A second run on the same day merges into that day's summary instead of overwriting it.
- Local output paths: every skill, schema, and README that saved to `.agents_workspace/<dir>/` for
  blog drafts and voice, business material and reviews, plan and code reviews, retros, QA,
  performance, test-suite, security, and usability reports, refactor reports, stress tests,
  learning notes, and design variants now saves to `.agents_workspace/product/<dir>/`.
- `$CEH_WORKFLOW_BUILD_DIR` and `$CEH_WORKFLOW_RUN_DIR` default to `.agents_workspace/workflow/`.
- `docs/STRATEGY.md` "Where files live" and `.claude/rules/decision-artifact-locations.md` describe
  the three `.agents_workspace/` locations.
- `ceh-every-session:find-available-guide` registry: five entries for the AWS agent toolkit
  plugins, one per plugin.

### Fixed

- `model-audit` `audit.py`: the `/doctor` run is told to reply only. A global rule to save findings
  had made it write stray copies to `.agents_workspace/prompt-audit/`.
- `ceh-build-planning`: the README's check for `review-build-plan` names the saved review and the
  reply's verdict, findings, and path. The skill no longer says it "always" appends a Reviewed
  line, which contradicted its exemption for specs.
- `plan-schema.md`, in `ceh-build-planning`, `ceh-build-from-plan`, and
  `ceh-check-build-against-plan`: Key Decisions are copied once every phase is done, after the
  build check when it is installed, matching `implement-from-plan`.
- Home paths removed from `product/retros/2026-10-18-session-6f65e2d1.md` and the 2026-10-18
  `replay.py`.

## 2026-10-22

Output templates moved from `references/` to `assets/`. A template is a file the skill copies and
fills, so it belongs with the other bundled files a skill copies, and `references/` goes back to
material a skill reads. Every `<schema>.template.md` moved with its content unchanged, and every
skill, reference file, and doc that cites one now names the `assets/` path. The `templates` check
in `validate.py` now requires an `assets/` folder, and the `references` check resolves `assets/`
paths and `${CLAUDE_PLUGIN_ROOT}/assets/` the same way it resolves `references/`.

`ceh-build-planning:write-build-plan` now triggers when someone asks to build or create a new app,
tool, component, or feature that has no plan yet, not only when they ask to plan. A diagnosed
session showed an agent asked to "create a new tool" write four files before any plan, because the
old triggers were all planning phrases. The diagnosis and the fix record are in `product/retros/`.

Every output template now has a schema, and templates hold no explanation. Each
`assets/<name>.template.md` gets a `references/<name>-schema.md` beside it that says where the file
is saved and explains every field and section, and the template is cut to a skeleton that is copied
and filled as is: short placeholders, choices as `<a | b>`, no comments, and worked examples moved
into the schema. Three templates had a schema already. `business-plan-schema.md` keeps its name,
and `plan-format.md` and `fix-record-format.md` are renamed `plan-schema.md` and
`fix-record-schema.md` to pair with their templates. The `run-state.md` and approval formats move
out of `flow-config-schema.md` into `run-state-schema.md` and `approval-schema.md`. Reference files said a template sat "next to this file" after the move to
`assets/`, which was no longer true, so they now cite `../assets/<name>.template.md`. Each skill
cites the template and its schema together. The `templates` check in `validate.py` now requires the
schema, its citation, and byte-identical copies across plugins, and rejects a template carrying a
frontmatter comment, an HTML comment, or a placeholder over 30 characters that is not a choice. The
`references` check now resolves `../assets/` and `../references/` paths in reference files.

The `ceh-every-session` output style opens a reply with a summary list instead of a summary table.
On a phone, the table's Outcome column pushed it past the screen edge and forced sideways
scrolling. Each item is now `N. **Topic** · _Status_` with its Outcome on the indented line below,
which wraps on any width, and a `---` line separates the summary from the details. The
`fold-replies` mod reads the list in place of the table and drops that first `---`, so a later
`---` still starts the closing notes.

The `fold-replies` mod now draws the summary list in a box titled Summary that does not fold. On a
desktop the bare list ran straight on from the tool-call lines above it with nothing to mark where
the reply began, and it was the only part of the reply without a box. `/details on` now keeps the
boxes and opens every Topic, where it used to draw the reply as raw text, and a press folds one
Topic in that mode. The output style still writes the `---` after the list, which draws as a rule
where the mod does not run, such as on a phone.

`ceh-business-plan:write-investor-materials` saves the deck outline and outreach notes to
`.agents_workspace/investor/` instead of `product/`. No other stage reads them, so by the strategy's
"commit what the next stage reads" test they stay local, and the outreach notes may name investors
and contacts that do not belong in a committed repo.

All business material now stays local: the business plan moves from `product/BUSINESS_PLAN.md` to
`.agents_workspace/business/BUSINESS_PLAN.md`, and the investor files join it in
`.agents_workspace/business/`. The plan holds pricing, unit economics, and kill criteria that do
not belong in a repo others can read, and the stages that read it (Build and Tell) already work
without it. Git-ignoring the `product/` file per repo was rejected, because nothing makes anyone
remember it and it breaks when a file name changes. Every other handoff file stays committed in
`product/`. A new rule, `.claude/rules/decision-artifact-locations.md`, records the split so it is
not reopened, and `docs/STRATEGY.md` explains it.

`plugins/CLAUDE.md` now says why `ceh-ui-design:design-ui` and
`ceh-web-frontend:visualize-graph-cytoscape` may keep their `references/` files: each is a catalog a
run reads only part of. A competitor analysis of diagram-design, which ships one router `SKILL.md`
plus a reference file per diagram type, raised whether to allow that pattern generally. It stays an
exception, because a rule that applies on every run can be skipped behind a link.

### Plugin versions

| Plugin                         | Version |
| ------------------------------ | ------- |
| `ceh-blog`                     | 1.0.14  |
| `ceh-build-from-plan`          | 1.0.9   |
| `ceh-build-planning`           | 1.1.10  |
| `ceh-business-plan`            | 1.1.11  |
| `ceh-check-build-against-plan` | 1.0.9   |
| `ceh-codebase-explanation`     | 1.2.7   |
| `ceh-coding-conduct`           | 2.2.15  |
| `ceh-competitor-analysis`      | 1.1.11  |
| `ceh-every-session`            | 2.8.10  |
| `ceh-git-workflow`             | 1.4.4   |
| `ceh-orchestration-lab`        | 1.0.6   |
| `ceh-seo`                      | 1.1.6   |
| `ceh-security-audit`           | 1.0.5   |
| `ceh-session-diagnosis`        | 1.0.7   |
| `ceh-testing`                  | 1.4.11  |
| `ceh-usability-audit`          | 1.1.9   |
| `ceh-workflow-builder`         | 1.3.10  |
| `ceh-workflow-runner`          | 1.0.8   |

### Changed

- Every `*.template.md` under a skill's or plugin's `references/` now lives in `assets/`.
- `plugins/CLAUDE.md`, `add-plugin-component`, `docs/STRATEGY.md`, and the validator README say
  templates live in `assets/`.
- Every output template is a bare skeleton, and its explanation lives in a new
  `references/<name>-schema.md`. `plan-format.md` and `fix-record-format.md` are renamed
  `plan-schema.md` and `fix-record-schema.md`.
- `plugins/CLAUDE.md`, `add-plugin-component`, `docs/STRATEGY.md`, `docs/CROSS_REFERENCES.md`, and
  the validator README state the template and schema pair.
- `ceh-every-session`: the output style's summary is a numbered list closed by `---`, not a table,
  and the `fold-replies` mod folds replies that open with that list.
- `ceh-every-session`: the `fold-replies` mod boxes the summary list under a Summary title, and
  `/details on` opens every Topic in its box instead of drawing the reply raw.
- `ceh-business-plan:write-investor-materials`: `INVESTOR_DECK.md` and `INVESTOR_OUTREACH.md` save
  to `.agents_workspace/investor/`, not `product/`.
- Business material stays local: `BUSINESS_PLAN.md` and the investor files save to
  `.agents_workspace/business/`. `develop-business-plan` looks there first and moves a plan found at
  the old `product/` path. The plan schema, Build's plan intake, Tell's handoff reads, `whats-next`,
  `record-project-decisions`, `docs/STRATEGY.md`, `docs/VISION.md`, and `docs/GETTING_STARTED.md`
  name the new path.
- `plugins/CLAUDE.md` gives the reason the two `references/` exceptions stay, and keeps rules that
  apply on every run inline.

### Fixed

- `ceh-build-planning:write-build-plan` loads on a request to build something with no plan yet,
  so planning comes before the first code.
- Schema files cite their template as `../assets/<name>.template.md` instead of "next to this
  file", which pointed at `references/` after the templates moved.
- `ceh-orchestration-lab`'s run log cites its templates relative to itself, so the validator checks
  the paths.

---

## 2026-10-21

`docs/IDEAS.md` records unwrapped Markdown prose as on hold, so the token saving gets revisited
instead of rediscovered.

Every file a skill saves now has a versioned template. Each format moved out of its skill body
into a `<schema>.template.md` in a `references/` folder, whose frontmatter opens with
`schema: <schema>/v<N>`, and the saved file keeps that line, so a reader can tell which version of
a format it holds. The version goes up when a required field or heading is renamed or removed. A
new `templates` check in `validate.py` holds it: each template opens with its schema line, is
cited by its plugin, and matches its copies in other plugins, and a skill whose Output names a
saved file cites a template. No hook checks the saved files themselves. `docs/STRATEGY.md` rule 3
now states this, replacing "Runs settle the formats", and its Handoff schemas open question is
closed. Out of scope: what the user ships (code, docs pages, posts in a blog repo, generated
`SKILL.md` files) and `flow.yaml`, which already carries `version: 1`.

### Plugin versions

| Plugin                         | Version |
| ------------------------------ | ------- |
| `ceh-blog`                     | 1.0.11  |
| `ceh-build-from-plan`          | 1.0.6   |
| `ceh-build-planning`           | 1.1.6   |
| `ceh-business-plan`            | 1.1.7   |
| `ceh-check-build-against-plan` | 1.0.6   |
| `ceh-codebase-explanation`     | 1.2.5   |
| `ceh-coding-conduct`           | 2.2.13  |
| `ceh-competitor-analysis`      | 1.1.9   |
| `ceh-every-session`            | 2.8.5   |
| `ceh-git-workflow`             | 1.4.2   |
| `ceh-orchestration-lab`        | 1.0.4   |
| `ceh-security-audit`           | 1.0.3   |
| `ceh-session-diagnosis`        | 1.0.5   |
| `ceh-testing`                  | 1.4.9   |
| `ceh-usability-audit`          | 1.1.7   |
| `ceh-workflow-builder`         | 1.3.8   |
| `ceh-workflow-runner`          | 1.0.6   |

### Added

- `docs/IDEAS.md`: "Unwrapped Markdown prose", prettier `proseWrap: never` to save roughly 4 to 5%
  of prose tokens, on hold because it makes every later diff paragraph-wide.
- Output templates, one per saved format: `blog-draft`, `blog-voice`, `repurposed-post`
  (`ceh-blog`); `plan` (in all three plan plugins), `plan-review`; `business-plan`,
  `business-plan-review`, `investor-deck`, `investor-outreach`; `architecture` (also in
  `ceh-build-from-plan`), `codebase-explained`, `learning`, `glossary`; `decision-log`,
  `fix-record` (also in `ceh-testing`), `refactor-report`; `competitor-report`,
  `competitor-comparison`; `handoff`, `repeat-mistake`, `decision-rule`, `stress-test`,
  `questionnaire`, `research-note`; `code-review`, `period-retro`; `security-audit`;
  `session-retro`; `test-audit`, `qa-report`, `perf-report`, `evidence`; `interface-audit`,
  `first-run-audit`, `error-messages-audit`; `workflow-spec`, `draft-questions`, `run-state` and
  `approval` (in both workflow plugins); `run` and `runs-index` (`ceh-orchestration-lab`).
- `validate.py`: the `templates` check.

### Changed

- Each skill that saves a file cites its template instead of spelling the format inline. Files
  that predate their template (a business plan with `artifact: BUSINESS_PLAN`, an existing
  `ARCHITECTURE.md`, `GLOSSARY.md`, `EVIDENCE.md`, decision log, or rule file) get the template's
  frontmatter on their next update.
- `docs/STRATEGY.md` and its Starlight copy: rule 3 is the versioned-template rule. `plugins/CLAUDE.md`
  and `add-plugin-component`: `references/` admits output templates as a third case.

---

## 2026-10-20

The `ceh-blog` skills no longer interview or ask for feedback turn by turn. Each now sends every
question at once, numbered, each about one topic (two only when the second cannot be answered
before the first) and each ending in lettered options, so the author answers in one reply. The
rules sit once in `references/ask-the-author.md`, which all three skills read.

### Plugin versions

| Plugin     | Version |
| ---------- | ------- |
| `ceh-blog` | 1.0.10  |

### Changed

- `ceh-blog:draft-post`: the interview, the blog-location, chronology, angle and series questions
  go out as one batch, with a second batch only for answers too vague to draft from. The
  refinement step asks one atomic question per observation, with the fix as an option.
- `ceh-blog:edit-post`: the rewrite-or-cleanup question joins any other pre-edit question in one
  batch. The closing feedback is a batch of one question per significant change, ending in a
  "what is working" and a "what still feels off" question with options. This replaces the single
  open question.
- `ceh-blog:repurpose-post`: reads the post first, then asks the format, thesis and length
  questions as one batch. The closing feedback is a batch of atomic questions.

---

## 2026-10-19

The official AG-UI repository now ships a Claude Code plugin, `ag-ui-dotnet`, so it was analysed
to decide whether `ceh-ag-ui` is still worth keeping. It is: the upstream plugin teaches the .NET
SDK's API and has no UI layer, while `ceh-ag-ui` builds a React canvas with a fixed, themed
catalogue and a Python server. The analysis's Adopt now and Build items went into the ideas
backlog.

The guide registry of `ceh-every-session:find-available-guide` gained the TypeSafe skills plugin,
so a session that names TypeSafe or its System One (jev) models is told the plugin exists and that
the models need an API key and access that no subscription covers.

An experimental MkDocs site under `docs/mkdocs` covers three plugins (`ceh-every-session`,
`ceh-coding-conduct`, `ceh-git-workflow`) to test whether a docs site deployed as a GitHub Pages
project page works for this repo. Its plugin pages are the plugins' own READMEs, so they cannot drift.

An experimental Starlight site under `docs/starlight` covers the same three plugins, to compare it with
the MkDocs one. A repo has one Pages deployment, so `docs.yml` now builds both and publishes Starlight
at `/starlight/` inside the MkDocs artifact, which keeps the MkDocs URL unchanged.

The comparison is done, so the MkDocs site is removed and Starlight now serves the root of the
project page. It covers every plugin: each plugin's README, plus the Get started guide, the Catalog,
the environment variables, the plugin dependencies, the plugin versions, and the testing workflow,
all published from their repo files so the site cannot drift from them. A plugin hub groups the
plugins by the lifecycle stage in the root `README.md`, and the home page routes by task.

A four-persona newcomer walk of that site reached its goal every time but failed one gate criterion:
the branch-guard setting had no stated location, undo, or check. The onboarding docs now say where
`CEH_BRANCH_GUARD` goes and how to undo it, what happens when you install before adding the
marketplace, and what each core plugin changes in every session.

### Plugin versions

| Plugin              | Version |
| ------------------- | ------- |
| `ceh-every-session` | 2.8.4   |
| `ceh-git-workflow`  | 1.4.1   |

### Added

- `ceh-every-session`: a `typesafe` entry in the `find-available-guide` registry.
- `docs/mkdocs`: an experimental MkDocs Material site for three plugins, and
  `.github/workflows/docs.yml`, which builds it with `--strict` and deploys it to GitHub Pages.
- `docs/starlight`: an experimental Astro Starlight site for the same three plugins. `docs.yml` builds it
  and publishes it at `/starlight/` beside the MkDocs site.
- `docs/IDEAS.md`: five open ideas for `ceh-ag-ui` from the `ag-ui-dotnet` analysis (a wire-level
  smoke check, a no-prompt-confirm rule, a free-form input interrupt, a symptom-to-fix list, and
  reasoning on the canvas), plus one on-hold idea to build the agent server on upstream's Claude
  Agent SDK adapter once it can take several frontend calls in one turn.

### Changed

- `docs/starlight`: publishes `docs/VISION.md` as Why this library and `docs/STRATEGY.md` as How the
  plugins fit together, under an Understand group between Get started and Plugins. The home page
  routes to both.
- `docs/starlight`: themed with Meridian from `ceh-ui-design`. The tokens are vendored in
  `src/styles/meridian-tokens.css` and mapped onto Starlight's variables in `theme.css`. The current page
  carries the amber active-edge, and the home page has one primary button.
- `docs/starlight`: covers all plugins and six repo docs, served at the root of the project page
  instead of `/starlight/`. `docs.yml` builds only this site and also reruns when a synced doc or
  plugin manifest changes.
- `README.md`: links the docs site under the tagline.

### Fixed

- `docs/ENVIRONMENT_VARIABLES.md`: drops the "never a settings file" contradiction, says which
  settings file to use, to merge into an existing `env` block, and how to undo and check a setting.
- `docs/GETTING_STARTED.md`: names the error from installing before adding the marketplace, what
  each core plugin changes in every session and which interpreter their hooks need, how to allow
  edits on the default branch, and how to discard a plan.
- `ceh-git-workflow`: the README links the environment variables page from the branch guard
  variables.

### Removed

- `docs/mkdocs`: the MkDocs site, replaced by Starlight.

---

## 2026-10-18

Two drafted skills, `file-organization` and `testing-strategy`, were reviewed against the vision
and not added. Most of their content was either something the model already does or already
covered by `ceh-testing`, and their topic-style triggers would have competed with `write-test-first`
and `test-a-bug-fix`. The few lines that were new went into existing skills instead.

`ceh-coding-conduct:sketch-design` was invoked in none of 236 session transcripts over nine days,
while `implement-from-plan` fired 20 times. Its description claimed the same moment as
`write-test-first` and `implement-from-plan`, which name it more specifically, and no skill pointed
to it. Its description now names the moment before a change's first test, and `implement-from-plan`
hands off to it when a phase adds a type, module, or called function.

A session diagnosis in claude-code-command-center found three skills skipped in one bug-fix
session: `find-root-cause` never loaded for "debug these bugs" or "find and fix the following
bugs", the agent opened and merged the PR without `pull-request`, and it merged while one requested
fix was still `diagnosed`, without `test-a-bug-fix`. The SessionStart directive named only the
contract, so no step sent the agent back to the skill listing. The triggers matched neither the
user's wording nor a PR the agent started itself, and the hand-off to `test-a-bug-fix` sat in a
trailing section the agent never acted on.

The same session's decision panel asked bundled questions ("Which fixes should I land first?" with
three changes in one option), and the user had to ask for them split one choice per question. The
output style now requires one choice per decision block. Titles in the mod's boxes also showed raw
backticks, because a Button takes only plain text spans: code spans now draw as inline code.

A repeat-mistake review in claude-code-command-center found `write-less-code` loaded in 2 of 19
sessions that edited files, while the mandatory contract load held in 18 of 19. The per-prompt
reminder asked the model to load it "before non-trivial logic", a judgment call it skipped. The
SessionStart directive now loads it with the contract. The same review drafted hooks that deny
branch creation and bug-fix edits until `branch` and `test-a-bug-fix` load. Both are rejected,
because SOUL.md prefers description rewrites for skills with a clear moment. `test-a-bug-fix`
now triggers on fixing a `product/fixes/` record, the prompt the session skipped it on.

Looking at the branch gate raised a further question: what `ceh-git-workflow:branch` added at all.
Its naming table and rules restated standard trunk-based branching, which the agent followed
without loading it, and `pull-request` already covers rebasing. Only its worktree guidance was
repo-specific. The skill is retired to `archive/`. The prefix list stays in `branch-guard.py`'s
deny message, and the worktree guidance joins the subagent worktree rule in the contract's Task
decomposition, which loads every session, so it no longer waits on a trigger.

### Plugin versions

| Plugin                | Version |
| --------------------- | ------- |
| `ceh-build-from-plan` | 1.0.5   |
| `ceh-coding-conduct`  | 2.2.12  |
| `ceh-every-session`   | 2.8.3   |
| `ceh-git-workflow`    | 1.4.0   |
| `ceh-testing`         | 1.4.8   |

### Changed

- `ceh-coding-conduct:sketch-design`: a rule to place each new type and function in a file named
  for its one concern, never a catch-all, without giving a single-caller function its own file.
  It gives the agent-specific reasons: Grep and Glob find code by name, and long mixed files cost
  chunked reads and ambiguous Edit matches.
- `ceh-testing:write-test-first`: never weaken, skip, or delete a test to get green, and every
  feature gets at least one integration test through the real components it touches. The hand-over
  now lists each changed test with its reason.
- `ceh-coding-conduct:sketch-design`: description rewritten around the moment before a change's
  first test, with a plan phase adding a module as a trigger.
- `ceh-build-from-plan:implement-from-plan`: a phase that adds a type, module, or called function
  is sketched before its test, pointing to `ceh-coding-conduct:sketch-design` when installed.
- `ceh-coding-conduct` SessionStart hook: after the contract, pick the task skills that match the
  request before reading any file.
- `ceh-coding-conduct:find-root-cause`: triggers on "find and fix these bugs" and on a failure no
  command has yet explained, instead of one whose cause is "not yet known". Step 8 limits "no fix
  will land here" to a cause outside the repo or a declined fix, so a fix waiting on the user is open
  work. The hand-off to `ceh-testing:test-a-bug-fix` is now step 9 instead of a trailing section.
- `ceh-testing:test-a-bug-fix`: also triggers on a first test for a reported bug. "this is broken"
  is dropped to fit the description budget, since a break with no known cause is
  `find-root-cause`'s moment.
- `ceh-git-workflow:pull-request`: also triggers before the agent runs `gh pr create` or
  `gh pr merge` itself.
- `ceh-every-session` output style: one choice per decision block. A block that applies only after
  an earlier answer opens with "Only if you answer ...".
- `product/retros/2026-10-18-session-6f65e2d1.md`: the session diagnosis behind these changes,
  moved here from claude-code-command-center for reference.
- `ceh-every-session:prevent-repeat-mistake`: saves to
  `.agents_workspace/retros/<date>-repeat-mistake.md` instead of `.agents_workspace/repeat-mistakes/`,
  beside the other retros, because fixing a mistake after the session it happened in is retro work.
- `ceh-every-session:prevent-repeat-mistake`: splits its save like the other retros. Fixes that land
  in the repo go to `product/retros/<date>-repeat-mistake.md`, committed with the first fix applied,
  and the rest stay local in `.agents_workspace/retros/`.
- `ceh-coding-conduct` SessionStart hook: loads `write-less-code` with the contract, and a
  subagent with no Skill tool reads both `SKILL.md` files. The per-prompt reminder drops its
  conditional "invoke write-less-code before non-trivial logic" line.
- `product/retros/2026-10-18-claude-code-command-center-repeat-mistake.md`: the repeat-mistake
  review behind this change, with its drafts, moved here from claude-code-command-center.
- `ceh-testing:test-a-bug-fix`: triggers on fixing a `product/fixes/` record. "this worked last
  week" is dropped to fit the description budget, since "regression" already covers it.
- `ceh-coding-conduct:agent-coding-contract`: Task decomposition covers work that runs beside
  another session in the same checkout: `EnterWorktree` for this session, `claude --worktree` for
  a second one, and renaming the `worktree-<name>` branch before the first push.
- `ceh-git-workflow` branch guard: the deny message names the prefixes without pointing at a skill.

### Removed

- `ceh-git-workflow:branch`, moved to `archive/ceh-git-workflow/skills/branch/`.

### Fixed

- `ceh-every-session` mod: a `code` span in a Topic title, a decision question, or an option draws
  as inline code instead of showing its backticks (options used to drop them).

## 2026-10-16

A model audit covered five more plugins that had never been audited: `ceh-security-audit`,
`ceh-seo`, `ceh-session-diagnosis`, `ceh-session-to-skill`, and `ceh-testing`, including a tuning
pass on the pinned `transcript-analyst` agent. The reports are in `audits/2026-10-16/`, and none of
their edits were applied, so no versions moved.

A follow-up applied the round's kept edits and accepted the tuning of `transcript-analyst`, whose
`tuned-for` is now `sonnet-5-5`. Most edits add a statement of when the task is done or restate a
negative rule positively. Three fix defects: a `test-a-bug-fix` bisect command named a test that
does not exist, `audit-test-suite` said to run mutation testing last against its own run-in-order
rule, and `turn-session-into-skill` defined done so that a handed-off or stopped run could never
reach it.

A third audit round covered the last five plugins never audited: `ceh-ui-design`,
`ceh-usability-audit`, `ceh-web-frontend`, `ceh-workflow-builder`, and `ceh-workflow-runner`,
including a tuning pass on their five pinned agents. Its reports join the others in
`audits/2026-10-16/`, and none of its edits were applied, so these plugins' versions did not move.
Every plugin in the repo now has a `tuning.json`.

A second follow-up applied that round's kept edits and accepted the tuning of its five pinned
agents, `newcomer-simulator` and the four `ceh-web-frontend` agents, whose `tuned-for` is now
`sonnet-5-5`. Several edits fix contradictions: `design-ui` banned all px sizes and non-transform
animation while its own examples used both, `vitest-integration-tester` reset state in `afterEach`
while its rules said `beforeEach`, and `run-agentic-workflow` ended preflight failures "before step
1" when steps 1 to 3 are the preflight.

A new `ceh-every-session` skill, `find-available-guide`, closes the gap where an installable skill or
MCP server exists and the agent never learns of it. When the work first names a framework, library,
or service, the output style has the agent look the name up in a plain-text registry. On a hit it
finishes the task, then tells the user what exists and how to install it. It installs nothing and
says nothing on a miss. Claude Code's own plugin suggestions need an administrator to allowlist a
marketplace, so they do not reach an individual user, and they cover plugins only. The registry
records the install method apart from what the entry is, because a skill or an MCP server can reach
the user by more than one method. The plan is `product/plans/capability-lookup.md`. The hook that
would start the lookup on every prompt is not built, and waits on a measured miss.

The first retro, for 2026-10-09 to 2026-10-16, found that none of the week's 62 PRs had a review.
That is deliberate in a solo, agent-driven repo, so it is now a recorded rule: PRs are merged
without review, and `validate.py` green is the gate. No plugin changed.

`validate.py` is split so the list of checks can be read at a glance. It was one 940-line script. It
is now a runner over one module per check group in `tools/validate-plugins/checks/`, each also
runnable alone. No rule changed: old and new reported the same problems on seven injected faults.

### Plugin versions

| Plugin                  | Version |
| ----------------------- | ------- |
| `ceh-every-session`     | 2.8.0   |
| `ceh-security-audit`    | 1.0.2   |
| `ceh-seo`               | 1.1.5   |
| `ceh-session-diagnosis` | 1.0.4   |
| `ceh-session-to-skill`  | 1.0.2   |
| `ceh-testing`           | 1.4.5   |
| `ceh-ui-design`         | 1.0.6   |
| `ceh-usability-audit`   | 1.1.6   |
| `ceh-web-frontend`      | 1.3.4   |
| `ceh-workflow-builder`  | 1.3.7   |
| `ceh-workflow-runner`   | 1.0.5   |

### Added

- `audits/2026-10-16/`: one report and one raw `/doctor` output per audited plugin, plus `SUMMARY.md`.
- `.claude-plugin/tuning.json` in each plugin of both audit rounds, recording the guides checked.
- `ceh-every-session`: the `find-available-guide` skill and its registry
  (`skills/find-available-guide/references/registry.txt`), seeded with the Pydantic plugin read at
  its source on 2026-10-16, and `references/registry.schema.md`, which describes each column.
- `tools/validate-plugins/validate.py`: a `registry` check on every registry line (eight cells, known
  kind and method, `https` source, real past date, no repeated name and install pair).
- `product/plans/capability-lookup.md`: the build plan, with its review.
- `.claude/rules/decision-pr-review.md`: merge PRs without review, with `validate.py` as the gate.
- `product/retros/2026-10-16-period.md`: the retro for 2026-10-09 to 2026-10-16.

### Changed

- `ceh-every-session`: the `CEH Every Session` output style gains an Available guides section that
  starts `find-available-guide`.
- `tools/validate-plugins/validate.py`: the skill-reference scan also reads output styles, the
  hygiene check also reads `.txt` files, and `MAX_TOTAL_DESCRIPTION_LEN` rises by the new
  description's 284 characters.
- `tools/validate-plugins/`: `validate.py` only runs the checks. Each of the 15 groups is a module in
  `checks/` (shared helpers in `checks/common.py`), problems print grouped by check, and the README
  gains the `hooks` row it lacked. `model-audit`'s `context_budget.py` imports its helpers from
  `checks/common.py`.
- `ceh-security-audit`: `audit-codebase-security` batches independent searches and reads in one
  turn, and drops a Rules bullet that repeated step 5.
- `ceh-seo`: `write-llms-txt` gains a done statement, and it and `write-project-listing-text`
  state six rules positively.
- `ceh-session-diagnosis`: `transcript-analyst` tuned for Sonnet 5.5: every transcript in scope, a
  concrete ranking bar under the 12-finding cap, an `Other lens` line in the template, and secrets
  masked everywhere. `diagnose-session` states its read-only rules positively.
- `ceh-session-to-skill`: `turn-session-into-skill` states "only what ran" positively.
- `ceh-testing`: `audit-test-suite`, `close-test-risk-gaps`, `design-test-cases`,
  `test-a-bug-fix` and `verify-behavior-preserved` open with a done statement.
  `audit-test-suite` replaces its 15-finding cap with a concrete bar.
- `ceh-usability-audit`: `newcomer-simulator` tuned for Sonnet 5.5: three named stopping points,
  "Interrupted" after each milestone, one positive allowlist rule, and a blocker that returns the
  walk report rather than a free-form message. `audit-error-messages` and `write-plain-language`
  gain done statements, and `simulate-newcomer-first-run` drops two emphasis lines.
- `ceh-web-frontend`: the three tester agents and `web-frontend-reviewer` tuned for Sonnet 5.5:
  real-run rules, no loosened assertions, scoped reports, FAIL examples, and reasons on every hard
  rule. The reviewer writes fifteen findings in full and lists the rest under Dismissed.
  `visualize-graph-cytoscape` shortens rule 9 to the pixel-size gate, and `configure-bun-vite-env`
  states the strict-mode rule positively.
- `ceh-workflow-builder`: `build-agentic-workflow` gains a done statement, and both skills state a
  rule positively.
- `ceh-workflow-runner`: `run-agentic-workflow` states its headless-asking rule positively.

### Fixed

- `ceh-testing`: `test-a-bug-fix`'s bisect example names `test_parse_duration_rejects_bare_number`,
  the test step 1 defines. `audit-test-suite` runs mutation testing after checks 1 and 2, in step
  with its run-in-order rule.
- `ceh-session-to-skill`: `turn-session-into-skill` counts a handed-off or stopped run as done
  once the user is told which and why.
- `ceh-ui-design`: `design-ui` allows color, background, and shadow transitions, and allows px for
  a fixed component dimension no token covers, matching its examples. The theme-swap promise names
  Meridian's two extra tokens. An example's off-grid `2px` padding is now `--space-1`.
- `ceh-web-frontend`: `vitest-integration-tester`'s example resets state in `beforeEach`, as its
  rules say. `web-frontend-reviewer`'s example count line matches its findings.
  `visualize-graph-cytoscape` no longer points at the API notes cut on 2026-10-08 or says step 0
  is the checklist.
- `ceh-workflow-runner`: `run-agentic-workflow` ends a preflight failure before any stage runs, and
  no longer calls the world check the stage's first action.

## 2026-10-15

The repo-local `model-audit` skill now follows the component template: Procedure, Rules, Output and
Stop conditions sections, a `compatibility` field, and a description under 300 characters. The
skill no longer creates an `audit/<date>` branch. It commits and opens the draft PR from the branch
the session is on, so the user chooses where the audit lands. The weekly workflow still opens its
PR on `audit/<date>`. No plugin changed, so no versions moved.

A model audit covered five plugins that had never been audited: `ceh-ag-ui`, `ceh-build-from-plan`,
`ceh-build-planning`, `ceh-business-plan`, and `ceh-check-build-against-plan`. The audit reports are
in `audits/2026-10-15/`, and none of their proposed edits were applied, so no versions moved. The
audit also recorded the newly published `haiku-5-5` guide.

A second audit round covered `ceh-competitor-analysis`, `ceh-git-datastore`,
`ceh-orchestration-lab`, `ceh-python-library`, and `ceh-python-service`, including a tuning pass on
their five pinned agents. Its reports join the first round's in `audits/2026-10-15/`, and none of
its edits were applied, so these plugins' versions did not move.

A follow-up applied the second round's kept edits and accepted the tuning of all five pinned
agents, whose `tuned-for` is now `sonnet-5-5`. The tuned agents run a real check before reporting
done, keep to the work they were asked for, and state each hard rule with its reason in place of
capitalised NEVER and ALWAYS. The python-service reviewer now reports every finding uncapped, since
`code-review` caps after it merges. Shared Python env and testing text moved in both plugin copies,
and `docs/CROSS_REFERENCES.md` records where the library copy now diverges.

A follow-up applied the audit's 17 kept edits to the five plugins. Most rewrite a negative
instruction as the positive one it implies, and four `ceh-ag-ui` skills gain a sentence that says
when the work is done. Two fix contradictions: `implement-from-plan` set `status: building` before
any phase was done, against the plan format's definition, and `develop-business-plan` said no
specialist touches `status` when `find-product-market-fit` sets it to `validated`.

### Plugin versions

| Plugin                         | Version |
| ------------------------------ | ------- |
| `ceh-ag-ui`                    | 1.1.3   |
| `ceh-build-from-plan`          | 1.0.4   |
| `ceh-build-planning`           | 1.1.5   |
| `ceh-business-plan`            | 1.1.6   |
| `ceh-check-build-against-plan` | 1.0.5   |
| `ceh-competitor-analysis`      | 1.1.8   |
| `ceh-git-datastore`            | 1.0.6   |
| `ceh-orchestration-lab`        | 1.0.3   |
| `ceh-python-library`           | 1.0.4   |
| `ceh-python-service`           | 1.1.4   |

### Added

- `audits/2026-10-15/`: one report and one raw `/doctor` output per audited plugin, plus `SUMMARY.md`.
- `.claude-plugin/tuning.json` in each plugin of both audit rounds, recording the guides checked.

### Changed

- `.claude/skills/model-audit/assets/known-model-guides.json` lists `haiku-5-5`.
- `.claude/skills/model-audit/SKILL.md` restructured to the template, with `argument-hint` quoted
  so YAML no longer reads its leading `[` as a list, and the branch step removed.
- `.claude/skills/model-audit/README.md` says only the workflow's PR is on `audit/<date>`.
- `ceh-ag-ui`: `build-ag-ui-agent`, `add-human-approval`, `add-live-state-panel` and
  `add-canvas-component` open with a done statement tied to their Verify step, and three
  "never"/"do not" lines become positive instructions.
- `ceh-build-planning`: `write-build-plan` and `review-build-plan` state three rules positively.
- `ceh-business-plan`: `find-product-market-fit` states two rules positively, and `run-premortem`
  drops a redundant "Do not pad."
- `ceh-check-build-against-plan`: `check-build-against-plan` step 3 starts independent Checks, and
  the code reads for independent items, in one response.
- `ceh-build-from-plan`: `implement-from-plan` leaves a phase with a skipped Check `todo`, in place
  of "never mark it `done`".
- `ceh-competitor-analysis`: `competitor-analyst` gains a done statement and a parallel-reads line,
  and trades its 150-line cap for a rule to keep sections to what the parent needs.
- `ceh-git-datastore`: `build-git-datastore` and `migrate-git-datastore` open with a done statement.
- `ceh-orchestration-lab`: `implementer` tuned for Sonnet 5.5: fix the code, not the check; no
  syntax-only checks; no unrequested additions; read-only git; scratch files deleted.
- `ceh-python-library`: `publish-python-library` folds the semver table into one paragraph and gains
  a done statement. `configure-python-library-env` drops the PEP 8 naming table, the imports block,
  and the `time.sleep` line.
- `ceh-python-service`: the four pinned agents are tuned for Sonnet 5.5. `write-pytest-service-tests`
  examples use one orders domain, and `write-postgresql-code` gains a done statement.
- Both Python env skills give 88 columns its real reason (the ruff default), drop the redundant
  built-in generics line, and state the `Any` and `# type: ignore` rules positively.

### Fixed

- `ceh-build-from-plan`: `implement-from-plan` sets `status: building` when the first phase is
  `done`, not before any code, matching `plan-format.md`.
- `ceh-business-plan`: `develop-business-plan` names `find-product-market-fit` as the one
  specialist that sets `status`.
- `ceh-competitor-analysis`: `competitor-analyst` reports missing inputs under "Not read / gaps",
  not on the first line the identity table must hold. The README lists only the trigger phrases the
  skill descriptions carry.
- `ceh-python-library`: `publish-python-library` runs `uvx twine check`, since nothing installs
  `twine` into the project. `write-pytest-library-tests` coverage rows name library parts, not
  domain services.
- `ceh-python-service`: `write-pytest-service-tests` examples no longer use undefined names, and the
  app-specific "Mock the LLM API client" line is gone.

## 2026-10-14

A question for the user now always ends the reply as a decision block, never an `AskUserQuestion`
dialog. The dialog holds the turn open: in a test, a background command finished while the dialog
waited, and the model learned of it only after the answer came back. The output style had routed
by situation, a decision block when the work could wait and the dialog when it could not. Every
new source of work that runs on while the user decides, such as background tasks, subagents, or a
future Claude Code feature, would have needed its own exception. A question that ends the turn
never blocks, so the rule no longer has to list them. A new `PreToolUse` guard,
`ask-user-question-guard.py`, denies `AskUserQuestion` and tells the model to write a decision
block instead. Skills in other plugins that name the tool keep working through that redirect, and
still use the dialog where `ceh-every-session` is not installed.

The guard was added at the user's explicit instruction, before any session showed the model
breaking the prose rule, which `docs/VISION.md` principle 7 otherwise asks for. The reason: the
built-in `AskUserQuestion` description, which this repo cannot edit, and `agent-coding-contract`'s
stop conditions both send the model to the tool, so the prose rule competes with two instructions
pointing the other way. The panel deliberately copies part of what `AskUserQuestion` does, which
is not rebuilding Claude Code: what Claude Code lacks is a question that does not hold the turn
open. The change was planned in `product/plans/decision-blocks-only.md`.

The VoltAgent awesome-claude-code-subagents analysis adds seven open ideas to `docs/IDEAS.md`,
each checked against `docs/VISION.md`. Its Skip list, including the agent "Communication
Protocol", is not added, as with the earlier analyses.

### Plugin versions

| Plugin              | Version |
| ------------------- | ------- |
| `ceh-every-session` | 2.7.12  |

### Added

- `ceh-every-session`: `scripts/ask-user-question-guard.py`, a `PreToolUse` guard on
  `AskUserQuestion`, on by default, switched off by `CEH_DISABLED_HOOKS=ask-user-question-guard`.
  Three fixtures in `validate.py` cover it.

### Changed

- `ceh-every-session` output style: every user-only question closes the reply as a decision
  block, with the reason. The "when the work can wait" condition and the `AskUserQuestion`
  fallback are gone.
- `docs/IDEAS.md`: seven open entries from the VoltAgent analysis: Disprove before reporting,
  Reviewer failure modes, Tools by agent role, Docs drift beyond the README, Webhooks and
  websockets, Auth flows for a service, and Dependency upgrade pass.

## 2026-10-13

Bug fixes now leave a committed record. A fix skips the build plan, because the bug already says
what to build, but its reason lived only in the chat: `find-root-cause` printed its diagnosis and
saved nothing. Every fix now commits `product/fixes/<slug>.md` with the symptom, the hypotheses and
the evidence that decided them, the cause, and the regression tests. `find-root-cause` writes it,
and `test-a-bug-fix` completes it, or creates it when the cause was known from the report. The
record rides in the fix commit, so `git log` on the file finds the fix. A record whose fix never
lands here, because the bug did not reproduce or the cause is in a dependency, is committed alone
so the investigation is not lost. Records are written only for causes in the repo's code or
config, name the built plan that delivered the broken code in `plan:`, and link an earlier record
of the same bug in `previous:`, which `find-root-cause` now searches for before it forms
hypotheses. A fix that changes a contract or the design still goes through a build plan. The
change was planned in `product/plans/fix-records.md`.

Folded replies now keep a Topic's whole explanation inside its fold. The mod guessed where a
Topic's body ended from its shape, one run of bullets or one paragraph, so a table, a code block
followed by text, or a second paragraph spilled out below the box. The output style now gives the
mod a format it can parse without guessing: a Topic's body runs to the next bold Topic, and
closing text that belongs to no Topic sits below a `---` line. The record is
`product/fixes/folded-topic-keeps-its-whole-body.md`.

A later PR the same day keeps a reply folded when it opens with a sentence before its summary
table. The style forbids that sentence, but the model sometimes writes one, and the mod then drew
the whole reply unfolded. One paragraph before the table now shows as is above it. Two or more
still draw the reply whole, so a prose answer with a table further down is not folded. The same PR
drops the blank line between an open Topic's title and its text, and puts the closing text below
`---` in a dim rounded box like the Topics, so it no longer sits bare between the boxes. The
record is `product/fixes/folded-reply-with-a-lead-in-line.md`.

A third PR the same day refines that layout. With the blank line gone, an open Topic's text ran
straight on from its title and read as one block. A terminal draws whole rows, so the gap cannot
shrink to half a row: the text now starts right below the title, indented two columns, which
sets the title apart without the extra row. The closing-text box had no title, so it read as an
unlabelled Topic. It is now titled Notes, with its text indented the same way.

The README and the catalog now link every plugin, skill, and agent name to its folder or file, so a
reader can open a component from the table that lists it. The Invoke column keeps its slash commands
as plain text, because they are copied, not followed.

Retros now end in fixes, not only in a report. There are two: `diagnose-session` looks back over
one session and `review-recent-work`, renamed from `write-engineering-retro` because the old name
did not say it covers a span of time, looks back over a period of git history. Each now names an
issue and its evidence but leaves the fix to the skill that owns it, and routes every issue by
kind: a bug to `find-root-cause`, a design change to `write-build-plan`, an agent mistake to
`prevent-repeat-mistake`, a working rule to `record-project-decisions`. The agent acts on every
route inside the repo in the same session, and only fixes outside it, such as user settings or an
installed plugin, are left to the user. Issues fixed here are committed to `product/retros/`,
because the routed work reads them, and the rest stay local in `.agents_workspace/retros/`.
`prevent-repeat-mistake` loses its `retro` mode, which duplicated `diagnose-session`, and now saves
its drafts awaiting approval to `.agents_workspace/repeat-mistakes/`, so a later session can pick
them up instead of losing them with the chat.

Nine skills that answered only in chat now also save what they produce, so the work outlives the
session. The blog skills lost a whole post when no blog repo was found, and `stress-test-plan` lost
its settled answers when there was no plan file. The reviews (`code-review` without a PR,
`review-build-plan`, `review-business-plan`, `audit-test-suite`) and the `refactor-repo` report
lost the findings their author still had to act on. Each now writes to a folder in the git-ignored
`.agents_workspace/`, because only its author reads it, and names the path in the reply.

The tool hooks now cost less on every edit. Each `Edit` waited about 560 ms for `branch-guard`
before it and `usage-limit-watch` after it, almost all of it Python start-up, not the scripts'
work. The hooks now run `python3 -I -S`, which skips `site` and any `.pth` finders it loads: the
scripts use only the stdlib. `branch-guard` now spawns git once on a feature branch instead of five
times. It asks one `rev-parse` for the work tree, the shared git directory, and the branch, and it
reads `origin/HEAD` as a file. It checks the session's repository only when the branch is a default
one. Measured on Windows with the real `python.exe`, the two hooks went from about 300 ms each to
about 175 ms. The `python3` App execution alias adds about 130 ms more per hook, which only the
user's PATH can remove.

`ceh-orchestration-lab:orchestrate` now costs the main session less per run. In the
tool-directory batch, Opus orchestrating Haiku used 42 main messages and 3.0M cache-read tokens
against solo Opus's 27 and 1.6M, for work of the same quality. The briefs were the main reason:
they held the finished text, so Haiku typed what Opus had already written. Eighteen run-log edits
added more, each one a step that re-read the whole context. A Haiku `Explore` scout now maps the
code before the split, so the orchestrator no longer reads the files itself. The work goes out as
two or three pieces, and the orchestrator makes a piece itself when the brief would be more than a
quarter of the change. Briefs point at files and carry only decisions, constraints, and the check.
Pieces of similar size go out together in the foreground, so their reports arrive in one step.
Reviews start from the check result and `git diff --stat`. A new `dispatch_ledger.py` writes the
Ledger from the transcript at close, so neither skill edits `run.md` per dispatch.

### Plugin versions

| Plugin                  | Version |
| ----------------------- | ------- |
| `ceh-blog`              | 1.0.9   |
| `ceh-build-planning`    | 1.1.4   |
| `ceh-business-plan`     | 1.1.5   |
| `ceh-coding-conduct`    | 2.2.7   |
| `ceh-every-session`     | 2.7.11  |
| `ceh-git-workflow`      | 1.3.2   |
| `ceh-orchestration-lab` | 1.0.2   |
| `ceh-session-diagnosis` | 1.0.3   |
| `ceh-testing`           | 1.4.4   |

### Changed

- `ceh-orchestration-lab:orchestrate` scouts first, splits into two or three pieces, makes a piece
  itself when briefing it costs more, briefs by reference, dispatches same-size pieces in the
  foreground, and reviews by check and diffstat first. `ceh-orchestration-lab:plan-then-implement`
  no longer logs dispatches as it goes. `scripts/dispatch_ledger.py` writes the Ledger for both at
  close.

- `ceh-coding-conduct:find-root-cause` searches `product/fixes/` for earlier records, and saves
  its hand-over as a fix record, with `status: unreproduced` when the symptom never goes red.
- `ceh-testing:test-a-bug-fix` commits the fix record with the fix and its tests.
- `docs/STRATEGY.md` lists fix records among the kept files, and `docs/CROSS_REFERENCES.md`
  registers the shared `fix-record-format.md`.
- `README.md` and `docs/CATALOG.md` link each plugin, skill, and agent name to its folder or file.
- `ceh-git-workflow:write-engineering-retro` is renamed `ceh-git-workflow:review-recent-work`. Its
  "at most three changes" become at most three issues, each with evidence and a route, and the
  retro saves to `product/retros/<date>-period.md`. A typed `/write-engineering-retro` no longer
  resolves.
- `ceh-session-diagnosis:diagnose-session` routes each root cause by the same table, acts on the
  in-scope routes, and saves to `product/retros/` (scrubbed) and `.agents_workspace/retros/`
  instead of `.agents_workspace/session-diagnosis/`.
- Chat-only output is now saved under `.agents_workspace/`: `ceh-blog:draft-post`,
  `ceh-blog:edit-post`, and `ceh-blog:repurpose-post` in `blog/` (repurposed formats next to the
  post when it is on disk), `ceh-every-session:stress-test-plan` with no plan file in
  `stress-tests/`, `ceh-git-workflow:code-review` with no PR in `code-reviews/`,
  `ceh-build-planning:review-build-plan` in `plan-reviews/`,
  `ceh-business-plan:review-business-plan` in `business-plan-reviews/`,
  `ceh-testing:audit-test-suite` in `test-audits/`, and `ceh-coding-conduct:refactor-repo` in
  `refactor/`. `docs/STRATEGY.md` lists them among the local files.
- `ceh-every-session:prevent-repeat-mistake` loads when a mistake must not happen again, not only
  once it has happened twice, because the retros now route a mistake found once to it.
- `ceh-every-session:prevent-repeat-mistake` drops its `retro` mode, starts by listing drafts
  still awaiting approval, and saves to `.agents_workspace/repeat-mistakes/<date>.md`.
- `docs/STRATEGY.md` lists retro reports among the kept files, and `docs/CROSS_REFERENCES.md`
  registers the shared route table.

### Fixed

- `ceh-every-session` folded replies keep every line up to the next Topic inside the Topic's
  fold, tables and later paragraphs included. Closing text goes below a `---` line, which the
  output style now requires.
- `ceh-every-session` folded replies still fold when one paragraph comes before the summary
  table. An open Topic's text starts on the line below its title, and the closing text sits in a
  dim rounded box.
- `ceh-every-session` folded replies indent an open Topic's text two columns under its title, and
  title the closing-text box Notes.
- `ceh-every-session` and `ceh-git-workflow` hooks start faster: they run `python3 -I -S`, and
  `ceh-git-workflow`'s `branch-guard.py` spawns git once instead of up to five times.
  `validate.py` runs the hook fixtures with the same flags.

## 2026-10-11

The contract now covers parallel subagents that edit files. It already said to fan out
independent subtasks, but not how to keep their edits apart or bring them back together. Claude
Code already creates the worktrees natively, so the contract adds only the delta: dispatch each
editing subagent into its own worktree, check the worktree's base, and merge the branches back one
at a time with the checks run after each. A generic worktree skill was rejected as a restatement of
native features. The multi-session case, separate Claude Code sessions each in a worktree, is parked
on the Parallel ticket frontier idea until a run needs it.

A second change covers the part of that case a person drives by hand: two independent tasks run
side by side, each in its own interactive session. `branch` step 3 now fires on work that runs
alongside another session in the same checkout, not only on long runs. It tells the user to start
the second session with `claude --worktree <name>`, because an agent can only launch a headless
one. `pull-request` could not merge or clean up from inside a worktree, because `git checkout main`
fails there. It now merges on a detached `HEAD` and leaves removal to Claude Code's exit prompt.
Automated orchestration of several sessions stays parked on the Parallel ticket frontier idea.

A third PR the same day gives `ceh-every-session` its first mod, now that Claude Code ships mods.
The output style already opens every multi-topic reply with a summary table, but the details
under it still filled the screen. The mod redraws such a reply as the table with each Topic folded
into a box the user opens on demand, and it changes the drawing only, never what the model reads.
The same PR adds decision blocks to the style: a choice that can wait on the user closes the reply
as numbered options, which the mod draws as buttons that fill the prompt box. Unlike
`AskUserQuestion`, the turn ends first, so the user answers on their next message. Guessing a
question from the prose was rejected, because ordinary text would grow buttons: the style fixes the
shape and the mod matches only that shape.

A fourth PR the same day squares that mod with the vision, which it landed against: the scope test
asks whether a component helps an agent ship, and folding a reply only helps the person reading it.
The vision now admits a component that changes only what a person sees, never what an agent reads,
when it helps that person give a fact or a yes, or judge the evidence. Such a component costs an
agent nothing, so that is the only question left. Moving the mod out of the repo was rejected,
because its option buttons shorten the very stops the vision allows. The decision block rule is
tightened to match: it holds only a fact the user alone has or a yes before an irreversible
action, so an agent cannot use it to hand back a choice it should have made.

A fifth PR the same day moves the mod's folded indicator off the status line. Claude Code draws a
plugin's `$.ui.status` with a warning mark and the plugin's name, so `details: folded` read as an
error. The indicator is now a mode label at the right of the prompt footer, where plugins add
modes and no mark is drawn. A dim tail on the hint line was tried first and rejected: it appended
to a line Claude Code owns, and it did not say it came from a mod.

The product lifecycle now keeps an audit trail. The files a lifecycle stage writes for the people and
agents building a product move from `docs/` and the repo root to a `product/` folder, so `docs/`
holds only what users of the product read. Build plans are no longer deleted once built: each plan
ends with an append-only `## Record` that the planning, review, build, check, evidence, and
pull-request skills each add a dated line to, so the plan traces its change from plan to merge.
`product/EVIDENCE.md` becomes append-only, one dated section per run, newest first, so the section a
plan cites never changes. The plan is `product/plans/plan-traceability.md`.

Repos that already have these files move them once, since skills look only at the new paths. Run
`mkdir product` first, then these moves:

```sh
git mv docs/plans product/plans
git mv docs/EVIDENCE.md product/EVIDENCE.md
git mv docs/ARCHITECTURE.md product/ARCHITECTURE.md
git mv BUSINESS_PLAN.md product/BUSINESS_PLAN.md
git mv INVESTOR_DECK.md product/INVESTOR_DECK.md
git mv INVESTOR_OUTREACH.md product/INVESTOR_OUTREACH.md
```

A `.agents_workspace/ARCHITECTURE.md` is still moved automatically by
`ceh-codebase-explanation:document-architecture`.

A seventh PR the same day fixes the `fold-replies` mod for a Topic whose body opens with a fenced
code block. The splitter read the fence as a paragraph, so the bullets after the block fell outside
the fold and showed below it. A fenced block now leaves the body's shape as it found it.

An eighth PR the same day narrows the `ceh-git-workflow` branch guard to the session's own
repository. It checked the branch of whatever repository held the edited file, so with this repo on
`main` an edit to a file in another repository on its default branch was denied too, though that
repository was not the work at hand. The guard now compares the file's repository with the
session's, by the shared `.git` directory so the session's worktrees still count as its own.

### Plugin versions

| Plugin                         | Version |
| ------------------------------ | ------- |
| `ceh-blog`                     | 1.0.8   |
| `ceh-build-from-plan`          | 1.0.3   |
| `ceh-build-planning`           | 1.1.3   |
| `ceh-business-plan`            | 1.1.4   |
| `ceh-check-build-against-plan` | 1.0.4   |
| `ceh-codebase-explanation`     | 1.2.4   |
| `ceh-coding-conduct`           | 2.2.5   |
| `ceh-every-session`            | 2.7.4   |
| `ceh-git-workflow`             | 1.2.7   |
| `ceh-seo`                      | 1.1.4   |
| `ceh-testing`                  | 1.4.2   |

### Added

- `ceh-every-session`: the `fold-replies` mod (`hooks/fold-replies.tsx`, named under `modules` in
  `hooks/hooks.json`). It folds each Topic of a summary-table reply behind a button, draws closing
  decision blocks as options that fill the prompt box, and adds `/details on|off`. Six tests in
  `tests/fold-replies.test.tsx` run under `claude plugin test`.

### Changed

- `ceh-git-workflow:branch`: step 3 isolates any work that runs alongside another session or
  agent, through `EnterWorktree` or a user-started `claude --worktree <name>` session, and renames
  the `worktree-<name>` branch to the repo's `<type>/` convention.
- `ceh-git-workflow:pull-request`: a local merge from a worktree builds the merge commit on a
  detached `HEAD`, and post-merge cleanup in a worktree defers to Claude Code's exit prompt.

- `ceh-coding-conduct:agent-coding-contract`: two Task decomposition rules for parallel subagents
  that edit files: `isolation: "worktree"` with a check of each worktree's base, then a merge back
  one branch at a time with checks after each.
- `docs/IDEAS.md`: the Parallel ticket frontier row records the 2026-10-11 decision on worktrees
  for separate sessions.
- `add-plugin-component` (repo-local) and its agent template: the rule against
  `isolation: worktree` now covers agent frontmatter only, so it no longer contradicts the
  contract's per-run `isolation: "worktree"` on the `Agent` call.
- `ceh-every-session` output style: a closing `**Decision: <question>**` block with 2 to 4
  numbered options for a choice that can wait on the user, its row's Status "your call", and text
  that belongs to no Topic stands as its own paragraph after the last Topic.
- `CLAUDE.md` Structure: a plugin's `hooks/` may hold a mod's hooks module, with its `tests/` and
  `types/`.
- `docs/VISION.md` Scope: a component that changes only what a person sees passes when it helps
  that person give a fact or a yes, or judge the evidence.
- `ceh-every-session` output style: a decision block holds only a fact the user alone has or a yes
  before an irreversible action, never a choice the agent can make itself.
- Plan format, in all three copies of `plan-format.md`: plans live in `product/plans/`, are never
  deleted, and end with an append-only `## Record`. A Design change keeps the old line in a Design
  changed entry.
- `ceh-build-planning`: `write-build-plan` reads only the frontmatter of built plans and adds a
  Planned entry. `review-build-plan` adds a Reviewed entry.
- `ceh-build-from-plan:implement-from-plan`: adds Built Phase and Design changed entries. The Retire
  step becomes Copy the lasting decisions, and the plan is kept.
- `ceh-check-build-against-plan`: adds a Checked entry after each check.
- `ceh-testing:write-evidence-report`: writes `product/EVIDENCE.md`, adds a dated section at the top
  instead of rewriting the file, and adds an Evidence entry to each plan it covers.
- `ceh-git-workflow:pull-request`: the Open path adds a PR entry to the plan the branch changes.
- `ceh-blog:draft-post` and `ceh-seo:write-project-listing-text`: read `product/` paths and only the
  newest evidence section.
- `ceh-business-plan`, `ceh-codebase-explanation`, and `ceh-every-session`: use the `product/` paths.
- `docs/STRATEGY.md`, `docs/GETTING_STARTED.md`, `docs/CROSS_REFERENCES.md`, `docs/CATALOG.md`, and
  `docs/IDEAS.md`: use the `product/` paths, keep plans, and make evidence append-only.

### Fixed

- `ceh-every-session` `fold-replies` mod: while replies are folded, the prompt footer shows the mode
  `folded replies (mod)` in place of the status entry the engine drew as a warning.
- `ceh-every-session` `fold-replies` mod: bullets after a fenced code block stay inside their
  Topic's fold, and a bold line inside a fence no longer starts a Topic.
- `ceh-git-workflow` branch guard: denies edits only in the session's own repository and its
  worktrees, so a file in another repository on its default branch can be edited. Two new
  `validate.py` fixtures cover a file in another repository and a session outside any repository.

## 2026-10-10

The repo gets a strategy, `docs/STRATEGY.md`, to sit beside the vision. The plugins were a
catalogue: granular, but with nothing saying how one plugin's output becomes the next one's input.
The strategy names the system, one lifecycle with many entry points: the vision's four stages are a
route, and committed handoff files join them without a router. It moves build planning from Shape to
Build, sets which files a target repo commits (whatever a later stage reads, with built plans
distilled and deleted), and makes fixing a break on that route the test for new work. No plugin
changes yet. The gaps it opens are listed in its own "Where the repo does not match yet" section.

A second PR the same day closes every one of those gaps, so the route now runs end to end. The
vision moves build planning to Build and links the strategy. It lands in this PR rather than its
own because the user asked for one PR. Plans now leave the repo once built: their lasting decisions
move to a committed `docs/ARCHITECTURE.md` and the file is deleted, so `docs/plans/` holds only
work in flight. A new `ceh-testing` skill rolls the scattered Prove reports into one committed
`docs/EVIDENCE.md`, which the blog and listing skills read with `BUSINESS_PLAN.md`, so a launch
post claims only what was proven. Each scenario bundle README now shows its route.

A third PR the same day retires the five scenario bundles and replaces them with
`docs/GETTING_STARTED.md`. The bundles no longer fit the strategy: three were cut by stack and two
by stage, a stack bundle installed all of Build and Prove at once (up to 13 plugins), and none let
the user disable a plugin it pulled in. The guide installs a small core once, then one plugin per
stage as the user reaches it, at project scope. The vision, strategy, `CLAUDE.md`, the README and
the validator change with it, in this one PR at the user's request. Anyone who installed a bundle
keeps its plugins: uninstall the bundle and reinstall from the guide.

A fourth PR the same day fixes where a newcomer gets stuck in the guide. Five cold persona walkers
read it, and every one had to assemble the stack-plugin command from the README by hand. Nothing
told them how to check what was installed, whether a re-run was safe, or that new skills need a
reload. The guide now opens with a prompt to paste into Claude Code, which asks what you are about
to do and installs only that. The user tested it live in a fresh config: Claude asked first,
installed only the core and the plugin for the stated moment, and the skills appeared after
`/reload-plugins`. A setup script was considered and rejected: a session needs nothing installed
first, and a script would need four copies to keep in sync. No plugin changes.

A fifth PR the same day clears the remaining walker findings. The guide named
`ceh-business-plan:find-product-market-fit` as the first Shape step, but that skill cannot be
typed. The entry point is `/ceh-business-plan:develop-business-plan`, so every moment now names the
slash command that starts it. The README's paste-ready block of all 26 plugins at user scope is
gone, because walkers kept copying it instead of following the guide. No plugin changes.

A sixth PR the same day makes the guide work for someone who does not write code. Five cold walkers
played a person with a product idea who neither codes nor uses git. One stalled, because the guide
only ever said to run installs "in that repo", and nobody without git has a repo. Project scope
works in any plain folder, which was checked in an isolated config, so the guide now says so. The
guidance on skipping the coding plugins now comes before their install commands rather than
after. No plugin changes.

A seventh PR the same day cuts every skill description to 300 characters or fewer. The skill
listing has a budget of 1% of the context window, and Claude Code drops whole descriptions once it
overflows: in a session with nine of these plugins installed, nine skills showed up with a name and
no description, so nothing could trigger them. The skill descriptions totalled about 44,000
characters, and over 9,000 of those went on "Not for X (use Y)" clauses, many pointing at plugins
the user may not have installed. Each description now keeps the moment, two or three trigger phrases,
and at most one pointer to its nearest look-alike. The skill bodies still carry the full routing.
`validate.py` enforces the cap. The same PR states a rule for the invocation flags: a skill only the
model loads sets `user-invocable: false`, and a skill only the user may start sets
`disable-model-invocation: true`. That moves `design-test-cases`, `write-plain-language`, and
`audit-error-messages` to model-only. No new user-only skill was added, because the library is
agents-first and a user-only skill cannot be loaded by a request, an agent, or a workflow stage.

An eighth PR the same day applies the same cap to agents, whose descriptions also load into every
session. Twelve of the thirteen were over it. Each one now says when to delegate (proactively, only on request, or which skill
dispatches it), two trigger phrases, and whether it is read-only. Why isolation helps moves to the
body, where it already was. Skills and agents now share one 300-character cap, and all
descriptions together come to 26,768 characters. The repo-local `add-plugin-component` skill, about
700 characters, is cut to fit as well.

A ninth PR the same day adds `ceh-orchestration-lab` to the vision's lifecycle table, under Every
step and marked experimental. It was the only published plugin missing there, though the README and
`CLAUDE.md` already listed it, while the vision claimed no known gaps. A short note says the plugin
is an experiment and leaves the table, to `archive/` or as a standard, when the experiment ends. No
plugin changes.

A tenth PR the same day moves the per-skill and per-agent tables out of the README into
`docs/CATALOG.md`. They were about 300 of the README's 516 lines, a third copy of what each plugin
README and `SKILL.md` description already say, and they buried what the repo is and how to install
it. The README keeps the Plugins and lifecycle-stage tables. The manual install section is
rewritten: it told users to list plugin paths under a `plugins` key in `settings.json`, which Claude
Code does not read. A local clone is now added as a marketplace, or one plugin loaded with
`--plugin-dir`. No plugin changes.

An eleventh PR the same day fixes the same wrong install block in the `ceh-git-datastore` README,
the one plugin README that still had it.

A twelfth PR the same day lets a user say "set up <repo URL>" instead of pasting the setup prompt.
A fetch of the repo page showed Claude reading the whole README but finding nothing addressed to
it, so it had to guess the steps. The README now opens with a short note to Claude Code that carries
the paste-in prompt's rules and links the raw guide. The guide does not advertise the short form
yet, because no live session has run it. The README's Tools and Formatting sections, which serve
maintainers, move to a new `CONTRIBUTING.md`. No plugin changes.

A thirteenth PR the same day follows a live test of that note in an isolated config. Claude asked
first, installed only the right plugins, and asked for `/reload-plugins`, but it cloned the repo
into the user's folder to read the guide. The note and the guide now say not to clone: read the
guide from its URL and add the marketplace by name. The README's "From a local clone" section is
marked as not part of this setup. With the test passed, the guide leads with the short form,
`setup <repo URL>`, and keeps the long prompt as a fallback. No plugin changes.

A fourteenth PR the same day changes what the user types. In three more live runs, one still cloned
the repo, into the project folder, and deleted it afterwards. The decision to clone comes from
"setup" next to a repo URL, before Claude reads any note. So the guide now has the user type
"install the Claude Code plugins from" the raw guide URL, which is a file, not something Claude can
clone. The guide gets its own note to Claude, which replaces the long paste-in prompt. The README
note stays for anyone who still types the repo URL. No plugin changes.

A fifteenth PR the same day moves the output style from `ceh-coding-conduct` to
`ceh-every-session`. Its response format and honesty rules hold however Claude Code is used, so
they pass the every-session admission test better than a coding plugin. The style drops its coding
rules ("code first", "reading code is inferred", the bug-fix example) for activity-neutral ones,
and is renamed `CEH Every Session`. It keeps `keep-coding-instructions: true`, because `false` would
strip Claude Code's engineering instructions from every coding session. The getting-started guide
now makes `ceh-every-session` the one install for everyone, instead of an optional row, so the style
reaches every user. A hard dependency from every plugin on it was considered and rejected: it breaks
the every-run rule for edges and VISION principle 6, and it would force the plugin's hooks onto users
who never chose them.

A sixteenth PR the same day widens the vision's scope test to admit an advisor: a component that
tells a person which installed skill or agent fits their situation, and runs nothing. Nobody
remembers every installed skill, and which stage to enter next is the person's intent, a fact only
they hold. Stopping at the suggestion keeps it clear of the router the strategy rules out. The
advisor itself lands in a separate PR, as the vision requires. No plugin changes.

A seventeenth PR the same day adds that advisor, `ceh-every-session:whats-next`. It reads the
request and the repo state, the git status and the lifecycle handoff files, and suggests one to
three installed skills or agents with why each fits now and how to start it. It runs none of them.
It works from the session's own skill and agent listings rather than a copy of the catalog, because
the user may have installed only a few plugins and the catalog lists them all. When nothing
installed fits, it runs `claude plugin list --available --json`, which lists only plugins not yet
installed, and suggests up to two with their install command, `ceh-` plugins first. That reads the
live marketplace, so it never goes stale the way a copied catalog would. User-only skills
never reach that listing, so the advisor names them in a table of its own, and `validate.py` fails
when a user-only skill is missing from it. The skill is model- and user-invocable, so "what's next?"
in plain words loads it, at the cost of one 277-character description.

An eighteenth PR the same day leaves the install scope to the user. In a live setup, Claude
installed the core at user scope and the rest at project scope without asking, because the guide
said so. Scope depends on how the user works, and a committed project scope puts plugins and their
hooks on everyone who clones the repo, so it is the user's call. The setup now asks for the scopes
in the same round as "what are you about to do", with the old split as the recommended answer, and
a new "Pick the scopes" section explains `user`, `project`, and `local`. `whats-next` stops
hard-coding `--scope project` in its install suggestion.

A nineteenth PR the same day records an idea in `docs/IDEAS.md`: a living product page for target
products, one high-level page per product that shows where it stands as it evolves. It is
regenerated from the committed handoff files rather than edited by hand, so it cannot drift from
them. The entry stays open because two questions are unsettled: which plugin it belongs to, since
it reads all four stages, and whether a real run shows the orientation need that would justify it
under the strategy's spine rule. No plugin changes.

### Plugin versions

| Plugin                         | Version |
| ------------------------------ | ------- |
| `ceh-ag-ui`                    | 1.1.2   |
| `ceh-blog`                     | 1.0.7   |
| `ceh-build-from-plan`          | 1.0.2   |
| `ceh-build-planning`           | 1.1.2   |
| `ceh-business-plan`            | 1.1.3   |
| `ceh-check-build-against-plan` | 1.0.3   |
| `ceh-codebase-explanation`     | 1.2.3   |
| `ceh-coding-conduct`           | 2.2.4   |
| `ceh-competitor-analysis`      | 1.1.7   |
| `ceh-documentation`            | 1.0.5   |
| `ceh-every-session`            | 2.6.1   |
| `ceh-git-datastore`            | 1.0.5   |
| `ceh-git-workflow`             | 1.2.4   |
| `ceh-orchestration-lab`        | 1.0.1   |
| `ceh-python-library`           | 1.0.3   |
| `ceh-python-service`           | 1.1.3   |
| `ceh-scenario-editorial`       | 1.1.1   |
| `ceh-scenario-ideation`        | 1.2.1   |
| `ceh-scenario-library`         | 1.2.1   |
| `ceh-scenario-service`         | 1.2.1   |
| `ceh-scenario-webapp`          | 1.2.1   |
| `ceh-security-audit`           | 1.0.1   |
| `ceh-seo`                      | 1.1.3   |
| `ceh-session-diagnosis`        | 1.0.2   |
| `ceh-session-to-skill`         | 1.0.1   |
| `ceh-testing`                  | 1.4.1   |
| `ceh-ui-design`                | 1.0.5   |
| `ceh-usability-audit`          | 1.1.5   |
| `ceh-web-frontend`             | 1.3.3   |
| `ceh-workflow-builder`         | 1.3.6   |
| `ceh-workflow-runner`          | 1.0.4   |

### Added

- `docs/STRATEGY.md`: the stages, the handoff files between them, where they live, how work is
  chosen, and the reference run that will measure progress.
- `ceh-testing:write-evidence-report`: runs the test suite once and rolls the latest QA,
  performance, security, usability, and plan results into a committed `docs/EVIDENCE.md`. Each
  area is marked passed, open issues, stale, or not run, and the report lists the claims a launch
  may make.
- A Route section in every scenario bundle README: the skill that fires at each stage, and what it
  reads and writes.
- `docs/GETTING_STARTED.md`: the first-time install route. The core at user scope, a table of
  moments in stage order naming the plugin, the skill that fires, and the file it writes, the
  stack plugins, and the plugins to add only when their moment arrives. Linked from the top of the
  README.
- `ceh-every-session:whats-next`: suggests the installed skills or agents that fit the request and
  the repo state, or a not-yet-installed plugin, `ceh-` first, when nothing installed fits. It runs
  none of them. Named in the root README, `docs/CATALOG.md`, and the
  guide's core table.
- `docs/IDEAS.md`: an open Living product page entry, a per-product status page regenerated from
  the handoff files, with its vision check, the open placement question, and the rebuild trigger.

### Changed

- The five scenario bundles are retired: removed from the marketplace and moved to `archive/`, with
  their reason in `archive/README.md`. Their rows above record their last published versions.
- `docs/VISION.md` (Granular) and `docs/STRATEGY.md`: the install route is the guide, not bundles.
  STRATEGY records why the bundles were retired.
- `CLAUDE.md`: three tiers instead of four, one `plugins/standalone/` folder, and the guide in
  Structure and Key Files.
- README: the stage table replaces the tier table, and Install step 2 points to the guide.
- `validate.py` and `model-audit`'s `detect.py`: the scenario bundle checks and exclusions are
  gone. `docs/PLUGIN_DEPENDENCIES.md` drops the bundle sections and the bundle rule.
- `add-plugin-component`: a new plugin gets a row in the guide instead of a place in a bundle.
- `ceh-coding-conduct` and `ceh-orchestration-lab` READMEs: bundle mentions replaced with install
  guidance.
- `docs/GETTING_STARTED.md`: a "Let Claude set you up" section with a paste-in prompt, and a worked
  example for a new Python service with the planning install now and the build installs later. Step
  3 says project scope writes `.claude/settings.json`. Step 5 adds `/reload-plugins`,
  `claude plugin list`, safe re-runs, the `--scope project` uninstall, and that removing the
  marketplace removes its plugins.
- `docs/GETTING_STARTED.md`: the stage table becomes a list per stage that reads at 80 columns,
  each moment with the slash command that starts it. The Shape entry point is corrected to
  `/ceh-business-plan:develop-business-plan`. New lines cover how to confirm and undo the
  marketplace, that `/plugin` and `claude plugin` are the same command, what user scope and a hook
  are, the optional `ceh-every-session` install, and creating a branch before the first skill
  writes in a new repo.
- README: Install step 2 drops the 26-line `--scope user` command block and points to the guide.
  Step 3 adds `/reload-plugins`.
- `docs/STRATEGY.md` and `add-plugin-component`: describe the guide's moments as a list with slash
  commands, and drop the README `/plugin install` list from the new-plugin checklist.
- `docs/GETTING_STARTED.md`, for newcomers who do not write code:
  - project scope and the setup prompt say "a git repo or any plain folder"
  - the skip-the-coding-plugins guidance moves above the core install block, which gets an "If you
    write code in git repos" lead-in
  - the project-scope install pattern is stated once, in its own code block, above the moments
  - the branch advice applies only with `ceh-git-workflow`
  - committing `.claude/settings.json` applies only in a git repo
  - step 1 says how to resume after an interruption

- `CLAUDE.md`: lists `docs/STRATEGY.md` in Structure and Key Files.
- `docs/VISION.md`: `ceh-build-planning` moves from Shape to Build, and the scope section links
  `docs/STRATEGY.md`.
- Plan format, in all three copies: `docs/plans/` holds only plans not yet built. A built plan is
  distilled into `docs/ARCHITECTURE.md` Key Decisions and deleted, once any check against it has
  run.
- `ceh-build-from-plan:implement-from-plan`: a new Retire step runs the check against the plan when
  that plugin is installed, then distills and deletes the plan. The changelog entry it adds is
  conditional on the repo keeping one, here and in the plan format.
- `ceh-business-plan`: `derived_from` keeps a retired plan's path, which stays valid in git
  history, and `find-product-market-fit` reads `docs/ARCHITECTURE.md` and the README for an app
  whose plans are already retired.
- `ceh-testing:write-evidence-report`: with no plan in flight, the Plan area reads `none in flight`
  rather than `not run`.
- `ceh-codebase-explanation:document-architecture`: writes a committed `docs/ARCHITECTURE.md`
  instead of `.agents_workspace/ARCHITECTURE.md`, and moves an existing one there on first run.
- `ceh-blog:draft-post` and `ceh-seo:write-project-listing-text`: read `BUSINESS_PLAN.md` and
  `docs/EVIDENCE.md` first, and make no claim about an area the evidence marks stale, not run, or
  open.
- `docs/TESTING_WORKFLOW.md`, `docs/CROSS_REFERENCES.md`: the new skill's trigger row, and a new
  entry for the handoff paragraph the blog and SEO skills share.
- Every skill description over 300 characters, in 25 plugins: cut to the moment, two or three
  trigger phrases, and at most one "Not for" pointer. The skill descriptions total about 23,500
  characters, down from about 44,000.
- `validate.py`: a 300-character cap on skill descriptions (agents keep 600), and the
  description-total ratchet lowered from 51,186 to 30,010.
- `ceh-testing:design-test-cases`, `ceh-usability-audit:write-plain-language`, and
  `ceh-usability-audit:audit-error-messages` are model-only (`user-invocable: false`). The model
  still loads them on a request; they leave the `/` menu.
- `plugins/CLAUDE.md`: the description cap and its reason, and a three-row table for the invocation
  flags (model only, user only, both). The `add-plugin-component` skill template and checklist and
  `tools/validate-plugins/README.md` say the same.
- Every agent description, in six plugins: cut to 300 characters or fewer, keeping the delegation
  signal ("Use proactively", "only when the user explicitly asks", or the dispatching skill).
- `validate.py`: one 300-character cap for skills and agents, replacing the separate skill cap, and
  the description-total ratchet lowered from 30,010 to 26,768.
- `add-plugin-component`: its own description is cut from about 700 to 300 characters, and the agent
  template, `plugins/CLAUDE.md`, and `tools/validate-plugins/README.md` state the agent cap.
- `docs/VISION.md`: `ceh-orchestration-lab` (experimental) in the Every step row of the lifecycle
  table, with a note on how it leaves the table.
- README: the Skills and Agents tables, with the plugin-agent notes, move to the new
  `docs/CATALOG.md`, linked from the top of the README. The 26-path manual install block becomes
  `/plugin marketplace add` on a local clone, plus `claude --plugin-dir` for a one-session trial.
- `CLAUDE.md`, `plugins/CLAUDE.md`, and `add-plugin-component`: new skill and agent rows go in
  `docs/CATALOG.md`, and a new plugin no longer adds a manual install path. `CLAUDE.md` now says the
  catalog row is a review rule, not a CI check, and drops a parked idea for a concept-map skill.
- `plugins/CLAUDE.md`: says `validate.py` enforces `user-invocable: false` on a skill a hook names.
- README: a note to Claude Code at the top on how to set the repo up, and the Tools and Formatting
  sections move to the new `CONTRIBUTING.md`, which `CLAUDE.md` lists in Key Files.
- README note and `docs/GETTING_STARTED.md`: setup never clones the repo. The guide leads with
  `setup https://github.com/cheneeheng/ceh-claude-code-library`, and the long prompt is the
  fallback.
- `docs/GETTING_STARTED.md`: the user types "install the Claude Code plugins from" the raw guide
  URL, and a note to Claude in the guide replaces the long paste-in prompt.
- The output style moves from `ceh-coding-conduct` to `ceh-every-session`, renamed from
  `CEH Coding Conduct` to `CEH Every Session`. Its rules and example no longer assume code, and the
  summary table gains a leading `#` column so rows can be referred to by number. Both
  plugin READMEs, the root README, and `docs/IDEAS.md` follow.
- `docs/GETTING_STARTED.md`: `ceh-every-session` is installed by everyone, first, and the note to
  Claude says to install it whatever the user is about to do.
- `docs/VISION.md`: the scope test admits an advisor that points a person at the installed skill
  or agent that fits, and runs nothing.
- `validate.py`: every user-only skill must be named in `whats-next`, and the description-total
  ratchet rises from 26,768 to 27,045 for its description. `plugins/CLAUDE.md` and
  `tools/validate-plugins/README.md` say the same.
- `docs/GETTING_STARTED.md` and the README note: Claude asks which scopes to install at, with the
  core at user and the rest at project as the recommended answer. A new "Pick the scopes" section
  covers `user`, `project`, and `local`, and steps 2 and 3 call their scope "recommended".
- `ceh-every-session:whats-next`: the install suggestion leaves `--scope` to the user, recommending
  `project`.

### Fixed

- `ceh-git-datastore` README: the manual install block used a `plugins` key in `settings.json` that
  Claude Code does not read. It now adds a local clone as the marketplace, or loads the plugin for
  one session with `--plugin-dir`.

## 2026-10-09

Five ideas from `docs/IDEAS.md` are built. Until now nothing ran the hook scripts: `validate.py`
only syntax-checked them, so a broken guard still passed CI. Now `validate.py` pipes hand-built
tool calls into every hook and checks the exit code and output. Every hook also gets a kill
switch, `CEH_DISABLED_HOOKS`. The three deny guards send their full text three times per session,
then one numbered line, because an identical deny block repeated pushes the model into loops. Two
new skills cover moments nothing covered before: finding a bug's cause before fixing it, and
writing the failing test before new code by default. `docs/IDEAS.md` moves to one table per
section.

A new experimental plugin, `ceh-orchestration-lab`, moves the orchestration experiment from
synthetic tasks into real projects. Every batch of the synthetic benchmark was solved by Haiku
alone, so it could not separate the strategies. The plugin ships the two strategies a skill can
drive, and each run leaves a folder in the target project with the base commit, the plan or
briefs, every worker report, the token usage by model, and the user's verdict. Runs that show a
pattern can later become fixtures for a controlled rerun. The archived `ceh-orchestration` served
as background only. Nothing was copied from it.

Ten more ideas from `docs/IDEAS.md` are built, all from its Build section. Three new
`ceh-every-session` skills work on any kind of file, not only code: a research note in which
every claim is cited, a plan stress-test that asks in rounds with a recommended answer each time,
and a fix for a mistake that keeps coming back, placed at the strongest level that would have
caught it. The last one merges the Session retro and `/correct` ladder ideas. It moved from
`ceh-coding-conduct` to `ceh-every-session` because the same ladder holds for notes, plans, and
strategy documents. `code-review` can now hand a large diff to two new read-only stack reviewers
that run in parallel, one in `ceh-python-service` and one in `ceh-web-frontend`, so the
cross-cutting git plugin carries no stack-specific rules. Retros, performance measurement, a
committed glossary, worktree isolation, motion rules, and a context budget report fill the rest.

A third batch of ten Build ideas follows, chosen from the entries that need no observed failure, no
further trial, and no change to `ceh-plan-build-review`, which is due for a rework of its own.
`code-review` now checks a linked spec on its own axis, so a style nit can never outrank a missing
requirement, and offers an opt-in panel that sends one brief to several models and ranks findings
by agreement. Four new skills cover moments nothing covered before: sketching types and boundaries
before code, exploring the running app for bugs, proving a migration left the UI's look unchanged,
and turning a validated business plan into investor materials. `refactor-repo` proposes shallow
modules to deepen, `design-ui` builds a variants board when the direction is open, and
`explain-until-understood` can keep a learning file across sessions. The developer-experience
walkthrough became one paragraph in `simulate-newcomer-first-run`, because that skill and
`audit-interface` already covered the install path and the API, and the only gap was code samples
that fail when pasted.

`docs/VISION.md` now plans the split of `ceh-plan-build-review`. It was the only plugin listed in
three lifecycle stages, so a user who only wanted to check code against a plan had to install the
planner and the builder too. The lifecycle table names its three replacements, one per stage:
`ceh-build-planning`, `ceh-build-from-plan`, and `ceh-check-build-against-plan`. Principle 6 now
says a plugin covers one stage. Until the split lands, the gap is listed under "Where the repo does
not match yet".

The split itself follows. `ceh-plan-build-review` is archived, and three plugins replace it, one
per stage. Each works installed alone, so a user who enters at one stage installs only that stage.
`ceh-build-planning:write-build-plan` plans a new app or one feature in an existing codebase, which
the old app-only planner could not. `ceh-build-from-plan:implement-from-plan` now proves every
phase: it writes the failing test first, runs the phase's own check, and records the evidence in
the plan. Before, it ended with "items the user should verify manually".
`ceh-check-build-against-plan:check-build-against-plan` is report-only by default and also flags
built code the plan left out, which a test suite cannot see. The three share one short plan format,
committed under `docs/plans/`, in place of the `SKELETON` / `ITER_NN` families with their version
tags, pointers, and `depends_on` chains. `apply-small-fix-to-version` is not carried over, because
it existed only to keep that format in step with small fixes. The old stack-specific gotchas file
moved into the stack skills where each trap occurs, and the planning-time ones (implicit resource
creation, LLM roles and context) into the planner's design checklist. Middleware order was already
covered, and the async ORM trap fits no stack here, so both were dropped. So were the Docker volume
and SSE heartbeat traps, which no stack skill owns.

A triage of the open `docs/IDEAS.md` entries follows. Six are rejected for now, two wait on
`ceh-orchestration-lab` leaving experimental, one is dropped until the built-in `run` skill proves
short, the verify gate waits on evidence, and four are built. Two new plugins, each loaded only when
needed: `ceh-session-diagnosis` finds why a session went wrong from its transcript, and
`ceh-security-audit` audits the whole codebase, which Claude Code's `/security-review` does not,
since it checks only pending changes. Session diagnosis was first marked as an every-session
candidate. It became a plugin of its own because it fires only after something went wrong, and an
every-session description costs every session. `ceh-build-planning` gains a plan review before
anything is built. `code-review` and `check-build-against-plan` gain an opt-in gate where two fresh
reviewers must both pass. Neither sees the other or the session, so neither inherits the fixer's
belief that the fix worked.

`docs/IDEAS.md` becomes the backlog for every idea about this repo, wherever it came from, not only
the competitor analyses. It splits into Done and Open, on hold, and rejected, so what is left to
decide no longer hides among the built rows. A new open idea, a project rules generator for
`ceh-every-session`, writes the fixed facts of one project, such as "Svelte, not React", as rules
that bind code, planning, and writing tasks alike. Fan-out and long runs is scoped and put on hold:
fan-out and long runs are covered, and the stacked-PR remainder waits until stacked PRs are in use.
`CLAUDE.md` now says that everything added or changed must hold up against `docs/VISION.md`, not
only new plugins, ideas, and rules.

`docs/VISION.md` now opens with the same rule, so the vision and `CLAUDE.md` name the same set of
changes it governs. Before, the vision listed only new plugins, ideas, and rule changes. The
repo-local `add-plugin-component` checklist now starts with that check, so it runs where components
are actually added.

A project's decisions now have a committed home that every session reads. Until now the plugins
recorded a decision in the agent's git-ignored decision log, or in a committed file only when it
was an architecture or plan decision, so "Svelte, not React" or "EU small businesses only" bound
nothing in the next session. `ceh-every-session:record-project-decisions` writes each decision as
its own short rule file, `.claude/rules/decision-<topic>.md`, which Claude Code loads at launch with
the priority of `.claude/CLAUDE.md`, so code, planning, and writing tasks all follow it. One file
per decision keeps each one short, and retiring a decision deletes one file. Its seed mode
collects the choices installed skills leave open, the decisions already in the project's
documents, and a short list of areas, then asks only what the files do not answer.

`ceh-workflow-builder` and `ceh-workflow-runner` now match `docs/VISION.md`. Repetition is the
intake test: a workflow exists because the same steps run again in the same shape with only the
input changing, so the descriptions and examples speak of repeated product work (a weekly SEO
pass, a pre-release check) and the interview's triage states the test outright. The builder gains
the no-human path the vision's interview exception requires: headless, it drafts from what the
spec answers into the build directory, marks every open row, records its conservative choices as
assumptions, writes nothing into `.claude/skills/`, and ends with the questions a person must
answer. Both skills now say a stage goes to Claude Code's native capability wherever one covers
the step, and that the runner keeps only approvals between stages, world checks before a re-run,
resume state, and the `FLOW STATUS:` line, so it shrinks as Claude Code grows. The builder skill is
cut from 472 to 376 lines, mostly by dropping what `flow-config-schema.md` already says. The
cut is not eval-verified.

### Plugin versions

| Plugin                         | Version |
| ------------------------------ | ------- |
| `ceh-build-from-plan`          | 1.0.0   |
| `ceh-build-planning`           | 1.1.0   |
| `ceh-business-plan`            | 1.1.1   |
| `ceh-check-build-against-plan` | 1.0.1   |
| `ceh-codebase-explanation`     | 1.2.1   |
| `ceh-coding-conduct`           | 2.2.1   |
| `ceh-every-session`            | 2.4.0   |
| `ceh-git-workflow`             | 1.2.3   |
| `ceh-orchestration-lab`        | 1.0.0   |
| `ceh-python-service`           | 1.1.1   |
| `ceh-scenario-ideation`        | 1.2.0   |
| `ceh-scenario-library`         | 1.2.0   |
| `ceh-scenario-service`         | 1.2.0   |
| `ceh-scenario-webapp`          | 1.2.0   |
| `ceh-security-audit`           | 1.0.0   |
| `ceh-session-diagnosis`        | 1.0.0   |
| `ceh-testing`                  | 1.3.0   |
| `ceh-ui-design`                | 1.0.4   |
| `ceh-usability-audit`          | 1.1.3   |
| `ceh-web-frontend`             | 1.3.1   |
| `ceh-workflow-builder`         | 1.3.5   |
| `ceh-workflow-runner`          | 1.0.3   |

### Added

- `ceh-every-session` 2.4.0, `record-project-decisions`: one rule file per project decision under
  `.claude/rules/decision-<topic>.md`, loaded in every session. Record mode writes one decision, seed mode
  collects open choices from installed skills and the project's documents and asks the rest.
- `ceh-session-diagnosis` 1.0.0, a new plugin. `diagnose-session` finds the transcript, dispatches
  four `transcript-analyst` agents in parallel (instructions, tools, context, claims), re-reads
  every cited line a conclusion rests on, and classes each root cause as request, guidance,
  environment, model, or Claude Code, with the file its fix goes to. A copy for sharing is
  scrubbed, then audited by a fresh subagent for up to three rounds.
- `ceh-security-audit` 1.0.0, a new plugin. `audit-codebase-security` maps entry points, trust
  boundaries, assets, and attackers before reading for bugs, traces each entry point through nine
  categories, quotes both the source and the sink of every finding, and saves the report under
  `.agents_workspace/` so an unfixed hole is never committed. It runs the dependency check only
  with consent to the network, never touches a live host, and never copies a secret's value.
- `ceh-build-planning:review-build-plan`: reviews a plan or spec before anyone builds from it,
  from a fresh subagent when the same session wrote it, through scope, engineering, design, and
  developer-experience lenses, with every finding quoting its plan line and a Ready, Revise, or
  Rethink verdict.
- `ceh-coding-conduct:find-root-cause`: reproduce the symptom with one command, list 3 to 5
  falsifiable hypotheses, gather evidence one variable at a time, and confirm the cause by a
  prediction before any fix. After two failed fixes it checks the premise every attempt shared.
- `ceh-testing:write-test-first`: red, green, refactor per slice of new behavior, by default
  rather than on request, with the failure seen before the code quoted in the hand-over.
- `CEH_DISABLED_HOOKS`: a comma-separated list of hook script names to skip, read by every hook
  in `ceh-coding-conduct`, `ceh-every-session`, and `ceh-git-workflow`.
- `validate.py` hook fixtures: every script a `hooks.json` runs needs fixtures, and each fixture
  checks the exit code and output for a hand-built payload. No model call is made.
- `ceh-orchestration-lab` 1.0.0, experimental and in no bundle:
  - `plan-then-implement`: this session writes one complete plan and one `implementer` subagent
    carries it out, with at most one fix-up resume.
  - `orchestrate`: this session briefs and reviews in a loop while `implementer` subagents do
    every edit and test run.
  - The `implementer` agent, whose model each run sets.
  - `scripts/token_usage.py`, which reads a session's transcripts and reports tokens by model
    from the run's start.
  - A shared run-log procedure in `references/run-log.md`, which writes
    `.agents_workspace/orchestration-lab/<stamp>_<session-id>/` per run plus a `runs.md` index.
- `ceh-every-session:write-research-note`: a background agent answers one question from primary
  sources into `.agents_workspace/research/`, every claim cited, and the session re-fetches the
  citations the answer rests on.
- `ceh-every-session:stress-test-plan`: questions a plan in rounds of at most four, only once a
  question's prerequisites are settled, each with a recommended answer. Facts come from a
  subagent, and the outcome is written back as `## Decisions` and `## Open`.
- `ceh-every-session:prevent-repeat-mistake`: names a repeated mistake from quoted evidence, picks
  the strongest fix (remove the cause, a Claude Code setting, a check, written guidance last),
  proves it fails on the real mistake, and only drafts changes to `CLAUDE.md`, settings, memory,
  or hooks.
- `ceh-git-workflow:write-engineering-retro`: what shipped and how work flowed over a period, from
  git history and `gh`, with at most three changes and no per-person counts.
- `ceh-testing:measure-performance`: vet a measurement against its noise, baseline, profile, and
  keep one change per measurement and one commit per win.
- `ceh-codebase-explanation:maintain-glossary`: settles one word and one definition per concept
  in a committed `GLOSSARY.md` and reports files still using a rejected alias.
- `ceh-python-service:python-service-reviewer` and `ceh-web-frontend:web-frontend-reviewer`:
  read-only reviewer agents that load only the plugin skills whose files the diff touches.
- `model-audit budget` (repo-local): `scripts/context_budget.py` reports per plugin what its
  descriptions and context-injecting hooks add to each session, prompt, and subagent, with no
  model call.
- `ceh-coding-conduct:sketch-design`: types, signatures, and module boundaries before code, then
  four checks on the sketch: illegal states, operations that run twice, shared state, and the
  smallest interface.
- `ceh-testing:explore-app-for-bugs`: charters over the changed areas of the running app, each bug
  reproduced twice with its evidence, into `.agents_workspace/qa/`. Report-only unless fix mode is
  asked for.
- `ceh-web-frontend:check-visual-parity`: deterministic Playwright screenshots of the old version
  as the baseline, the new version compared on the same machine, and every diff explained.
- `ceh-business-plan:write-investor-materials`: a deck outline and outreach notes from a validated
  plan, every slide citing its plan section and confidence tag, and an ask tied to the milestones
  it reaches. `develop-business-plan` routes "write a pitch deck" to it.
- `ceh-build-planning` 1.0.0, `write-build-plan`: triage, In and Out scope, detail only as far as
  the build is foreseeable, the design decisions a builder would otherwise stop on, and phases that
  each end in a runnable check, saved to `docs/plans/<slug>.md`.
- `ceh-build-from-plan` 1.0.0, `implement-from-plan`: phase by phase, test first, only what the
  phase names, the phase's check run after the last edit, and the evidence recorded in the plan.
  It stops after two fixes of the same failure, and writes a minimal plan first when none exists.
- `ceh-check-build-against-plan` 1.0.0, `check-build-against-plan`: every plan item marked Built,
  Gap, Deviation, Extra, Failing, or Cannot verify with quoted evidence, and each phase check
  rerun. Report-only unless asked to fix.
- `docs/IDEAS.md`: the Project rules generator idea, open, for `ceh-every-session`.

### Changed

- `ceh-workflow-builder` 1.3.5: `build-agentic-workflow` gets a Headless build path (a draft in the
  build directory plus closing questions, open rows never filled, nothing in `.claude/skills/`), a
  native-first rule for stage backends, and a trim from 472 to 376 lines that is not eval-verified.
  `interview-workflow-task` opens with an explicit repetition test. Descriptions, READMEs and
  `docs/ARCHITECTURE.md` speak of repeated product work and drop "building is interactive only".
- `ceh-workflow-runner` 1.0.3: `run-agentic-workflow` states that stages go to native capabilities
  and the runner keeps only approvals, world checks, resume state and the `FLOW STATUS:` line.
- `docs/IDEAS.md` holds every idea for the repo, in two tables: Done, and Open, on hold, and
  rejected. Fan-out and long runs is scoped into three parts and put on hold.
- `CLAUDE.md`: every addition or change must hold up against `docs/VISION.md`.
- `docs/VISION.md`: its opening says every addition or change must hold up against it, matching
  `CLAUDE.md`.
- `.claude/skills/add-plugin-component` step 1: check every new or changed component against
  `docs/VISION.md`, and record a rejection in `docs/IDEAS.md`.
- `branch-guard`, `bulk-read-guard`, and `bulk-read-bash-guard` send their full deny text for
  the first three denials in a session, then one line with the denial's number. Every deny names
  the setting that switches the guard off.
- `docs/IDEAS.md` lists each section as one table instead of one heading per entry.
- `docs/IDEAS.md` triage: Shared-block generator, Transcript reflection, Fact-forcing edit gate,
  Human-steps wizard, Parallel ticket frontier, and Deploy and canary are rejected for now. Sweep on
  Sonnet and Arena with a hidden rubric wait on `ceh-orchestration-lab`. Generated verify skill
  and Trigger-by-name eval cases are dropped for now. Verify gate waits on evidence, and Fan-out
  and long runs needs its scope settled in a follow-up session.
- `ceh-git-workflow:code-review` gains an opt-in Gate mode: two fresh reviewers on the Panel mode
  brief, Approve only when both approve, up to three rounds.
- `ceh-check-build-against-plan:check-build-against-plan` gains step 5, an opt-in gate on fix
  mode: two fresh reviewers recheck the fix, both must pass, the fixer touches only what they
  flagged, and the loop stops after three rounds.
- `ceh-build-planning`'s plan format moves from `write-build-plan`'s `references/` to the plugin's
  `references/`, now that two of its skills read it.
- `ceh-git-workflow:code-review` gains step 2: on a diff with more than about 200 changed lines in
  covered files, or on request, it dispatches the installed stack reviewers in parallel and merges
  their findings before the five-`[blocking]` cap.
- `ceh-git-workflow:branch` offers a Claude Code worktree for a long run while the user keeps
  working in the same checkout.
- `ceh-ui-design:design-ui` gains a Motion section: durations and easing by token, `transform`
  and `opacity` only, no layout shift, and reduced motion honoured by script-driven animation too.
- `validate.py`: `MAX_TOTAL_DESCRIPTION_LEN` rises by the eight new descriptions only.
- `ceh-git-workflow:code-review` gains step 3, the spec checked on its own axis and reported in its
  own Against the spec list, a Fowler-smell baseline for repos with no written standards, and an
  opt-in Panel mode that sends one brief to two or three models and ranks findings by agreement.
- `ceh-coding-conduct:refactor-repo` inventories shallow modules worth deepening, shows each with
  its before and after interface, and settles its design questions before any code.
- `ceh-ui-design:design-ui` gains a Variants board: throwaway HTML options that each differ on one
  design-pass answer, iterated on feedback, also usable for logic prototypes.
- `ceh-codebase-explanation:explain-until-understood` can keep an opt-in learning workspace per
  subject, opened in a later session with two self-test questions.
- `ceh-usability-audit:simulate-newcomer-first-run` ends a library, CLI, or API walk at the first
  real call, and counts a pasted code sample that needs fixing as a stall.
- `ceh-testing` README no longer lists exploratory testing as out of scope.
- `validate.py`: `MAX_TOTAL_DESCRIPTION_LEN` rises by the four new descriptions and the pitch-deck
  trigger added to `develop-business-plan`.
- `docs/VISION.md`: the lifecycle table replaces `ceh-plan-build-review` with one plugin per
  stage, principle 6 adds that a plugin covers one lifecycle stage, and "Where the repo does not
  match yet" lists the pending split.
- `docs/VISION.md`: the split has landed, so "Where the repo does not match yet" lists no gaps.
- The three stack bundles install all three plan plugins in place of `ceh-plan-build-review`, and
  `ceh-scenario-ideation` installs `ceh-build-planning` only, since ideation builds nothing yet.
- `ceh-business-plan` reads build plans from `docs/plans/`, and its `derived_from` names plans by
  path instead of `SKELETON` / `ITER_NN` stems.
- `ceh-git-workflow:code-review` points a whole-codebase plan check at
  `ceh-check-build-against-plan:check-build-against-plan`.
- `ceh-python-service`: `write-fastapi-endpoints` adds that another user's resource answers like a
  missing one, that `@lru_cache` settings need clearing in tests, and that a cookie set by several
  endpoints needs identical parameters. `write-postgresql-code` forbids `SELECT MAX(n) + 1`
  numbering.
- `ceh-web-frontend`: `write-react-vite-code` adds the StrictMode double effect and module-level
  config objects. Both it and `write-sveltekit-code` add three API-client traps: `credentials:
"include"`, one shared token refresh, and `fetch` streaming instead of `EventSource`.
- `docs/CROSS_REFERENCES.md`: one "Build plan format" entry replaces the four `plan-build-review`
  schema entries, and the review rules point at `check-build-against-plan`.

### Removed

- `ceh-plan-build-review` is archived to `archive/ceh-plan-build-review/`, with its four skills
  (`plan-fullstack-app`, `implement-from-plan`, `review-against-plan`,
  `apply-small-fix-to-version`) and its reference files. It leaves the marketplace.

---

## 2026-10-08

A third batch of 15 quick ideas from `docs/IDEAS.md` lands. Reviews get stricter about evidence: a
finding that quotes no code is reported as unverified, a brief cannot cap a finding's severity,
and a review can end in "cannot verify". The receiving side of a review gets its own skill,
`ceh-git-workflow:address-review-comments`, which checks each comment against the code before
acting on it. `ceh-every-session:write-questionnaire` hands open questions to someone outside the
session. `validate.py` now caps the total size of all descriptions with a ratchet, and checks for
invisible characters, personal absolute paths, and components missing from their plugin README.
The phase-boundary idea was dropped for now, because no observable event marks a phase's end.

`docs/IDEAS.md` now covers all five competitor analyses: superpowers, ECC, and mattpocock/skills
join gstack and pstack. Their "What we take" ideas add 40 adopt-now and 15 build entries, and 11
more merge into existing entries as extra sources. The testing ideas follow the analyses' reworked
judgment, which no longer discounts an idea for writing or running tests unasked: "Test-first by
default" is new, and "Opt-in verify gate" becomes "Verify gate". Every guard against dangerous
commands stays rejected, because Claude Code's built-in auto mode is good enough. No plugin version
changes.

The repo now has a stated vision in `docs/VISION.md`: guidance for autonomous agents, written for
agents first and humans second, across a product's life from idea to working software to the people
who should find it. The agent decides by default and asks a human only for facts no one else has
or before an irreversible or outward-facing action. Only an explicit human instruction overrides a
standard. The plugins that contradicted it now follow it. The coding contract and four
`ceh-testing` skills treat proving a change as part of the task, so the agent writes and runs the
tests that show its change works without being asked. Only slow or paid runs wait for a request.
The contract also lets the agent make local, reversible state changes, and a calling agent can
narrow a subagent's scope but no longer counts as user-level authority. The interview skills in
`ceh-business-plan`, `ceh-blog`, and `ceh-workflow-builder` keep adaptive questioning and gain a
path for a run with no human.

Names now say what a component does. `docs/VISION.md` gains principle 10, "Names say what they
do", because the name is the only part an agent always sees in full: descriptions get truncated in
the skill listing. The `ceh-` prefix is exempt as a namespace. Every name that failed the test is
renamed in the same PR. `ceh-core` becomes `ceh-every-session`, named for its admission rule.
`ceh-coding-agent` covered too much, so it splits into `ceh-coding-conduct` (the contract,
write-less-code, refactoring, the output style, the hooks) and the new `ceh-codebase-explanation`
(`explain-codebase`, `explain-until-understood`, `document-architecture`). Both renames break
existing installs: uninstall the old plugin and install the new one, or reinstall a scenario
bundle. Three skills, one agent, and one hook script get names that say what they do. `ceh-ag-ui`
keeps its name as a term of art.

The repo is audited against its vision, and every gap the audit found is closed in one PR, except
the coding hooks, which stay an open question. Skills that stopped for a human now ask once, up
front, with a recommended answer, and every one of them has a path for a run with no human:
`plan-fullstack-app` no longer asks one question per turn, the five business-plan specialists draft
and list their questions, and the plan-family, theme, cluster, and bump-level stops take a
conservative default and say so. Every skill and agent description now fits 600 characters, which
`validate.py` enforces, along with five rules it previously left to review. 61 rules gain the reason
behind them (principle 8). The Cytoscape skill drops its API and stylesheet references, which
restated the library docs. `docs/VISION.md` lists the gaps still open. Every standalone plugin
takes a PATCH bump. One deviation: the vision asks for its own changes in a separate PR, but the
author asked for this audit as one PR.

The two gaps the audit left open are closed. The coding hooks stay as they are, now with the
evidence for each recorded in the `ceh-coding-conduct` README. A softer "load it when you write
code" directive was tried, and the model never loaded the contract. The less-code ladder is a
standing standard, not a moment, so no description fires it, and loaded once it drifted out of
effect in long sessions. Only the three coding scenario bundles install the plugin, so sessions
that write no code elsewhere do not pay for the hooks. Because the hook delivers `write-less-code`,
its description drops its trigger phrases and becomes one line. `design-ui`'s `examples.md` drops
from 551 to 200 lines and keeps only the finishing-recipe markup, the part the core rules' prose
does not already carry.

Handoff becomes a general save and load. `ceh-every-session:hand-off-session` saves a session's
working state to a handoff file on request and loads one back in a later session, checking it
against the repo before resuming. `usage-limit-handoff` keeps its stop protocol and now saves
through it, so the two share one file format and one index. `explain-codebase` now explains
knowledge-base repos of Markdown or text notes as well as code: a component there is a topic area,
links replace calls, and reading paths replace request flows.

Five adopt-now ideas from `docs/IDEAS.md` land as rules in existing skills. The coding contract
lists the one-way doors it never auto-decides, requires a success claim to cite output from after
the last edit, and proves a repeated change complete with a command. `audit-interface` traces every
control, and `analyze-competitor` backs each coverage rating with evidence from both sides. Five
more tighten `ceh-git-workflow`: `code-review` checks scope drift first, names three more lenses,
caps blocking comments at five, and lists what it dismissed. `pull-request` re-checks the patch id
before merging, and `update-readme` hunts the claims a change made false. The last seven finish
the shortlist: a PR body that shows a before and after and names its risk, worktree cleanup after
a merge, a certainty ladder for refactors, a test-polluter bisect, a brief for every subagent, a
plain re-pitch for "wait, what?", and a validator check that the changelog carries every bump.

A second batch of quick ideas from `docs/IDEAS.md` lands as prose in existing skills. The testing
skills agree the test's seam first, call the code the way users do, see the test fail first, and
give each new test a `protects` / `fails_when` / `why_new` line that `audit-test-suite` also uses to
find tests to delete. `write-less-code` looks for an existing helper, package, or skill before
writing custom code, `refactor-repo` hunts information leakage, the React skill gains render-cost
rules, `draft-post` captures the author's voice once in a profile file that `edit-post` reads, and
`compare-competitors` scores each capability 1 to 5 against cited evidence, with no total. The
component templates name a strong model for any agent that gives a final verdict and cut sentences
that change nothing, and `add-plugin-component` describes a five-run micro-test for a doubtful
wording. Two ideas turned out to be built already (Finish-branch menu, On-page SEO metadata), and
"Mine the implied spec" is closed as covered by `verify-behavior-preserved`.

The three ideas that batch deferred are built. `ceh-codebase-explanation:trace-code-rationale`
answers "why is it like this" from git log, blame, PRs, and issues, citing every claim and naming
what the history does not record. It is a new skill because it reads history rather than the
current code. The new `ceh-session-to-skill` plugin turns a task just finished in the session into
a `SKILL.md`, built from the steps that worked, with no interview. It is its own plugin because its
use case, capturing a finished run, differs from the builder's interview-first one, and the two
descriptions now route to each other. `run-agentic-workflow` stops a retry whose failure matches
the attempt before, and fails a stage that edited its own gate's check.

### Plugin versions

| Plugin                     | Version |
| -------------------------- | ------- |
| `ceh-ag-ui`                | 1.1.1   |
| `ceh-blog`                 | 1.0.5   |
| `ceh-business-plan`        | 1.0.7   |
| `ceh-codebase-explanation` | 1.1.0   |
| `ceh-coding-agent`         | 1.0.2   |
| `ceh-coding-conduct`       | 2.0.5   |
| `ceh-competitor-analysis`  | 1.1.5   |
| `ceh-documentation`        | 1.0.4   |
| `ceh-every-session`        | 2.2.0   |
| `ceh-git-datastore`        | 1.0.3   |
| `ceh-git-workflow`         | 1.1.0   |
| `ceh-plan-build-review`    | 1.1.2   |
| `ceh-python-library`       | 1.0.2   |
| `ceh-python-service`       | 1.0.2   |
| `ceh-scenario-editorial`   | 1.1.0   |
| `ceh-scenario-ideation`    | 1.1.0   |
| `ceh-scenario-library`     | 1.1.0   |
| `ceh-scenario-service`     | 1.1.0   |
| `ceh-scenario-webapp`      | 1.1.0   |
| `ceh-seo`                  | 1.1.1   |
| `ceh-session-to-skill`     | 1.0.0   |
| `ceh-testing`              | 1.0.6   |
| `ceh-ui-design`            | 1.0.2   |
| `ceh-usability-audit`      | 1.1.2   |
| `ceh-web-frontend`         | 1.1.4   |
| `ceh-workflow-builder`     | 1.3.4   |
| `ceh-workflow-runner`      | 1.0.2   |

### Added

- `ceh-git-workflow:address-review-comments`: verify each review comment against the code, fix
  what holds, push back with quoted evidence on what does not, reply to every thread
- `ceh-every-session:write-questionnaire`: turn open questions into a self-contained file someone
  outside the session answers, then read the answers back
- `validate.py`: a ratchet on the total description size, and hygiene checks for invisible
  Unicode, personal absolute paths, and components missing from their plugin README
- `docs/VISION.md`: identity, vision, autonomy limits, override rule, product-lifecycle scope,
  goals, non-goals, nine principles, and their priority order when they conflict
- `ceh-business-plan:develop-business-plan`, `ceh-business-plan:find-product-market-fit`,
  `ceh-blog:draft-post`, `ceh-workflow-builder:interview-workflow-task`: a "No human to answer" path
  that drafts or records gaps, asks nothing, and ends with the questions a person must answer
- `docs/VISION.md` principle 10, "Names say what they do", with the `ceh-` prefix exempt as a
  namespace. `plugins/CLAUDE.md` links its naming rule to it and extends the rule to plugins and
  scripts
- `ceh-codebase-explanation` 1.0.0: `explain-codebase`, `explain-until-understood`, and
  `document-architecture`, moved unchanged from `ceh-coding-agent`. The service, library, and
  webapp scenario bundles install it, so a bundle install keeps every skill it had
- `validate.py`: a 600-character description cap, explicit `disable-model-invocation`,
  `user-invocable`, and `license` on every skill, `docs/PLUGIN_VERSIONS.md` matching every
  `plugin.json`, no `dependencies` in a marketplace entry, cross-cutting plugins depending only on
  cross-cutting plugins, and `user-invocable: false` on every skill a hook script names
- A "No human to answer" path in `sharpen-strategy`, `stress-test-unit-economics`,
  `plan-go-to-market`, `run-premortem`, and `set-operating-plan`, registered in
  `docs/CROSS_REFERENCES.md`, and a headless default in `refactor-repo`, `design-ui`, `release`,
  `repurpose-post`, and the plan-build-review skills
- `docs/IDEAS.md`: "Sweep on Sonnet, judge on Opus" and "Scope the coding hooks"
- `docs/ENVIRONMENT_VARIABLES.md`: `NODE_ENV`, read by `ceh-web-frontend`'s `run-e2e.sh`
- `ceh-every-session:hand-off-session`: save a session to a handoff file and load it back
- `agent-coding-contract`: a One-way doors list under Stop conditions, and a "Build the lever"
  core rule
- `audit-interface`: a trace of every control in step 3, with an observed no-op ranked as a finding
- `code-review`: a scope-drift step before the review order, a Dismissed list in the summary, and
  swallowed-error, stale-comment, and weak-type checks in the order
- `pull-request`: a patch-id re-check in the pre-merge gate, and a scope check in self-review
- `update-readme`: step 4, grep the README for every name the diff removed or renamed
- `pull-request`: a before/after line and a `## Risk` section (door and blast radius) in the PR
  body, and worktree cleanup after merge that asks before removing a worktree it did not create
- `verify-behavior-preserved`: step 0, name the fact the change's safety rests on and the rung of
  evidence reached
- `audit-test-suite`: bisecting for the test that pollutes another
- `agent-coding-contract`: what every subagent prompt must carry
- `explain-until-understood`: a plain re-pitch for "wait, what?" before the ladder
- `validate.py`: each plugin's newest `CHANGELOG.md` Plugin versions row matches `plugin.json`, and
  `docs/PLUGIN_VERSIONS.md` dates it to that section
- `design-test-cases`: a "Before the first test" section (name the seam, call the code the way
  users do, see it fail first, no tautological tests) and a value line per new test
- `test-a-bug-fix`: the reproducer calls the public entry point with a literal expected value, and
  the hand-over gives each test a value line
- `audit-test-suite`: step 1 lists a test with no nameable `fails_when` or a duplicate `why_new` as
  a deletion candidate
- `write-less-code`: one search for an existing helper, installed package, or skill before custom
  code
- `refactor-repo`: information leakage in the Phase 1 inventory
- `write-react-vite-code`: a Render cost section
- `draft-post`: a voice profile written once to `.agents_workspace/blog-voice.md`, which
  `edit-post` reads
- `compare-competitors`: a Scores table, 1 to 5 per capability with evidence in each cell and no
  total
- `add-plugin-component`: a five-run micro-test for a doubtful wording, on request only
- `ceh-codebase-explanation:trace-code-rationale`: why code is the way it is, from git history,
  every claim cited
- `ceh-session-to-skill` 1.0.0, with `turn-session-into-skill`: one `SKILL.md` from the steps that
  worked in this session, corrections as rules and per-run values as arguments
- `run-agentic-workflow`: a no-progress stop on retries and a gate-edited check before a green
  gate counts

### Changed

- `code-review`, `review-against-plan`, `audit-test-suite`: quote or suppress, so a finding with
  no quoted code is reported as unverified. `code-review` and `review-against-plan` also judge from
  the code, not the brief, and gain a Cannot verify outcome
- `write-less-code`: check at the boundary and trust inside, and count reader load, not lines.
  `refactor-repo`: migrate callers then delete, and redesign when patches pile up
- CEH Coding Conduct output style: a claim below the table names its evidence in the same sentence
- `plan-fullstack-app`, `interview-workflow-task`: triage first, and a spike gets no plan or spec
- `configure-python-service-env`, `configure-python-library-env`, `configure-bun-vite-env`: a
  pre-commit hook step that runs lint and format on every commit
- `write-fastapi-endpoints`: cursor pagination and deprecation headers. `write-postgresql-code`:
  keyset paging and zero-downtime DDL
- `edit-post` and the `ceh-documentation` docs standard: an AI-writing tells list
- `add-plugin-component`: strictness-graded eval cases, and an "It's working if" line in the
  template's README guidance. `model-audit`'s filter pass also cuts prose that changes no behavior
- `agent-coding-contract`: "No implicit actions" requires a success claim to cite output from a
  command run after the last edit it covers
- `analyze-competitor`: every coverage rating cites the competitor's path or URL and our component,
  and a Covered or Partial rating with no component of ours becomes a Gap
- `code-review`: at most five `[blocking]` comments, the rest deferred to a rework note
- `usage-limit-handoff` saves its artifact through `hand-off-session` instead of carrying its own
  file format and index steps
- `explain-codebase` handles knowledge bases: topic areas as components, links as connections,
  reading paths as key flows

- `plan-fullstack-app` asks once, up front, with a recommended answer for each question, instead of
  one question per turn. With no human, it takes the recommended answers and lists them as
  assumptions
- Plan-build-review skills take the highest plan family and the highest-numbered ITER when the
  user names none, and say which, instead of stopping to ask
- `audit-interface` and `simulate-newcomer-first-run`: the 5/5 gate is the done condition, not a
  user's confirmation
- `ceh-git-workflow:code-review` and `ceh-coding-conduct:shrink-diff` name the built-in
  `/code-review`, `/security-review`, and `/simplify` and state what they add
- Every skill and agent description over 600 characters is cut to fit, keeping its routing clauses
- 61 rules across 19 plugins gain the reason behind them
- `ceh-web-frontend:visualize-graph-cytoscape`: `references/api.md` and `references/style.md` are
  removed, and `references/layouts.md` keeps lifecycle, re-running, and extension choice only
- `docs/VISION.md`: the scope test admits teaching a person who must approve or supply a fact, the
  "Every step" row covers repeatable work, and "Where the repo does not match yet" lists the open
  gaps
- `docs/IDEAS.md`: "Rejection records" points at this file instead of a new `OUT_OF_SCOPE.md`, and
  two new-guard ideas wait on evidence
- `README.md` drops the work-in-progress banner, and `CLAUDE.md` no longer calls the migration in
  progress
- `audits/2026-10-06/SUMMARY.md` notes the plugin renames

- **Breaking:** `ceh-core` is renamed `ceh-every-session` (2.0.0), and `ceh-coding-agent` is
  renamed `ceh-coding-conduct` (2.0.0), with its output style now `CEH Coding Conduct`. Reinstall
  under the new names. Every scenario bundle depends on the new names
- Skills and agent renamed: `ceh-plan-build-review:patch-built-version` →
  `apply-small-fix-to-version`, `ceh-seo:pitch-project` → `write-project-listing-text`,
  `ceh-usability-audit:walk-first-run` → `simulate-newcomer-first-run`, agent `novice-walker` →
  `newcomer-simulator`. Hook script `less-code-payload.sh` → `inject-less-code-reminder.sh`
- `ceh-documentation`, `ceh-git-datastore`, `ceh-testing`, `ceh-web-frontend`: routing mentions
  follow the renames

- `ceh-coding-agent:agent-coding-contract`: the Validation policy makes proving the change and
  local, reversible state changes always allowed. Slow or paid runs and irreversible or
  outward-facing actions need a request or advance authorization from a human. A calling agent can
  narrow scope but cannot switch a standard off or grant authorization
- `ceh-testing:test-a-bug-fix`, `verify-behavior-preserved`, `close-test-risk-gaps`,
  `audit-test-suite`: "When tests were not requested" becomes "What waits for a request", so each
  skill applies unasked and only slow or paid runs wait. `docs/CROSS_REFERENCES.md` and
  `docs/TESTING_WORKFLOW.md` follow
- `ceh-coding-agent` output style: the closing Security / Performance / Architecture / Dependency
  flag line is gone. Such a risk is now a row in the summary table, with a status, since the table
  already lists everything found but not asked for
- `README.md`, `CLAUDE.md`, and the `marketplace.json` description state the agents-first identity
  and point at `docs/VISION.md`
- `docs/IDEAS.md`: every entry checked against the vision, with notes on Finish-branch menu, Claim
  needs fresh evidence, and Test-first by default
- `docs/IDEAS.md`: ideas from all five competitor analyses, with the destructive-shell half of the
  fact-forcing gate rejected alongside Destructive-command guard
- `docs/IDEAS.md`: "Strictness-graded evals" gains the tempt-never-order rule for competing prompts
  and the promote-to-hook rule, a new "Hook fixture tests" entry, and "Fact-forcing edit gate" now
  says nothing checks the stated facts

- `ceh-coding-conduct` README: a "Why each hook exists" section records the failure each hook
  answers (principle 7). `docs/IDEAS.md` drops "Scope the coding hooks" and `docs/VISION.md` drops
  both open gaps
- `ceh-coding-conduct:write-less-code`: the description is one line with no trigger phrases, and
  `plugins/CLAUDE.md` says why a session-long standard needs none
- `ceh-ui-design:design-ui`: `references/examples.md` keeps the command dock, humanized table (now
  with its eyebrow header), lifecycle stepper, monogram, and recessed input. The core-rule
  examples, the scroll-spy script, and the scrollbar CSS are cut, since `SKILL.md` already states
  them

- Agent and skill templates: a final-verdict agent gets the most capable model, and both templates
  ask for sentences that change nothing to be cut
- `docs/IDEAS.md`: statuses for the second batch, Finish-branch menu and On-page SEO metadata marked
  built with no edit, Mine the implied spec closed as covered, and decision notes on Rationale from
  history, Skill from this session, and Loop failure review
- `build-agentic-workflow`: the description routes a task just done in the session to
  `ceh-session-to-skill`, and drops the "evaluating an existing skill" and plugin-repo routes to
  stay within 600 characters
- `docs/VISION.md`, `CLAUDE.md`, `README.md`: `ceh-session-to-skill` in the scope, tier, and plugin
  tables

## 2026-10-07

A new `ceh-competitor-analysis` plugin turns a competitor study into a repeatable workflow. Each
competitor, either a code repo or a product, gets one evidence-anchored report. A comparison then
puts every competitor beside our own work. Repos are shallow-cloned and read as untrusted data, never
run. Every count names the command that measured it. Every "oh wow" mechanism points at the file or
URL it came from, and every incorporate row names where it would land in our work. The comparison is
a comparison only, with no adoption roadmap unless asked.

A new `docs/IDEAS.md` backlog tracks future plugin, skill, and validator ideas taken from the
competitor analyses, with the reason each rejected idea was dropped. No plugin version changes.

The `design-ui` skill now settles navigation for long single pages. Its layout table matched 5
destinations to both the sidebar and the top-nav archetype, so a 5-section report could go either
way. The sidebar now starts at 6, and the surface kind decides before the count. A new "In-page
contents" rule puts a content page's section links in the top bar first, and falls back to a sticky
contents rail only when the bar cannot carry them: 6 or more sections, `h3` links, a bar already
full of site pages, or an app shell.

`design-ui` then moved out of `ceh-web-frontend` into a new standalone `ceh-ui-design` plugin. The
skill was already framework-agnostic, and plugins that render HTML without a frontend stack can now
depend on it alone. `ceh-competitor-analysis` is the first: both of its skills now render their
report as a styled HTML page beside the Markdown on every run, Tidewater by default. `ceh-ag-ui`
depends on `ceh-ui-design` instead of `ceh-web-frontend`, since `design-ui` was the only thing it
called. `ceh-web-frontend` depends on `ceh-ui-design` by deliberate exception to the every-run rule,
so installing the web stack still installs the design skill. The skill's invocation name changes
from `ceh-web-frontend:design-ui` to `ceh-ui-design:design-ui`.

The competitor-analysis pages read like a book: long paragraphs and wide tables a new reader had to
work through before getting to the point. Each report now leads with the decision, a one-line summary
and verdict over an Adopt now / Build / Skip board, so a glance is enough. Detail moves into
expandable cards. A shared page template in the plugin fixes the layout for both skills, so every
run renders the same shape. `docs/IDEAS.md` gains the nine ideas from the pstack analysis.

`docs/IDEAS.md` then started over from the re-run gstack and pstack analyses. It now holds only
their "What we take" ideas, 11 to adopt now and 7 to build, each with where it would land. The two
gstack guard-hook ideas stay out, and so do the ideas both analyses chose to skip. The earlier
entries and the Dropped section are gone; git history keeps them. No plugin version changes.

Competitor reports now account for everything a competitor ships. `analyze-competitor` rates every
skill, agent, workflow, or feature against our work as covered, partial, gap, or N/A, in a new
coverage section, and every partial or gap item must land in Adopt now, Build, or Skip, with each
row naming the items it covers. The analyst agent lists every component instead of a sample and
gives a first-pass rating, and the page template gains the coverage tables. Re-run this way, the
gstack and pstack analyses took 101 partial or gap items, and `docs/IDEAS.md` now holds the
resulting 22 adopt-now and 24 build ideas. gstack's two guard-hook ideas are listed as rejected,
because Claude Code's built-in auto mode is good enough.

### Plugin versions

| Plugin                    | Version |
| ------------------------- | ------- |
| `ceh-ag-ui`               | 1.1.0   |
| `ceh-competitor-analysis` | 1.1.2   |
| `ceh-ui-design`           | 1.0.0   |
| `ceh-usability-audit`     | 1.0.1   |
| `ceh-web-frontend`        | 1.1.0   |

### Added

- `ceh-competitor-analysis` 1.0.0: `analyze-competitor` and `compare-competitors` skills, and the read-only `competitor-analyst` agent that reads one competitor in isolation
- `docs/IDEAS.md`: backlog of future plugin, skill, and validator ideas, with a Dropped section
- `ceh-web-frontend` 1.0.1: `design-ui` "In-page contents" rule, with a worked contents-rail example in `references/examples.md`
- `ceh-ui-design` 1.0.0: standalone plugin holding the `design-ui` skill, its Meridian and Tidewater themes, and `examples.md`
- `ceh-competitor-analysis` 1.1.0: `analyze-competitor` and `compare-competitors` render each report as an HTML page via `ceh-ui-design:design-ui`, with a shared theme under `themes/`

### Changed

- `ceh-web-frontend` 1.1.0: `design-ui` removed (now `ceh-ui-design:design-ui`); depends on `ceh-ui-design`
- `ceh-ag-ui` 1.1.0: depends on `ceh-ui-design` instead of `ceh-web-frontend`; invocations renamed to `ceh-ui-design:design-ui`
- `ceh-usability-audit` 1.0.1: hand-off pointers renamed to `ceh-ui-design:design-ui`
- `ceh-competitor-analysis` 1.1.1: reports lead with a summary, verdict, and Adopt now / Build / Skip board, and both skills render from a shared `references/report-page.html` template with expandable cards; mermaid diagrams dropped
- `docs/IDEAS.md`: nine ideas from the pstack competitor analysis
- `docs/IDEAS.md`: replaced with the 18 adopt-now and build ideas from the gstack and pstack analyses, minus gstack's two guard hooks
- `ceh-competitor-analysis` 1.1.2: `analyze-competitor` rates every competitor component for coverage and requires every partial or gap item in "What we take"; the analyst lists every component with a first-pass rating; the page template gains coverage tables
- `docs/IDEAS.md`: expanded to 22 adopt-now and 24 build ideas covering every partial or gap item from both analyses, with the two guard hooks marked rejected

### Fixed

- `ceh-web-frontend` 1.0.1: `design-ui` archetype table no longer matches 5 destinations to both app shell and top-nav

---

## 2026-10-06

The root `CLAUDE.md` loads in every session, so it now carries only what a session cannot derive
and what applies repo-wide. Plugin-authoring rules load only when working under `plugins/`. No
plugin version changes.

A repo-local `model-audit` skill keeps the plugins aligned with Claude's per-model prompting guides.
It detects guides a plugin has not been checked against, runs headless `/doctor prompt-audit` and
pinned-agent tuning passes, and hands the reports over as a draft PR. It never merges or runs evals.
No plugin version changes.

The first model audit ran on `ceh-core` against the Fable 5.1, Opus 5.5 and Sonnet 5.5 guide
chains and kept no edits, so only its `tuning.json` state is new. The audit scripts now locate
plugins by path instead of assuming `plugins/standalone/`. No plugin version changes.

A second model audit ran on `ceh-coding-agent` and `ceh-git-workflow` against the same guide
chains, and every edit it proposed was kept. These edits remove stale wording and references to
things that do not exist, and make the base branch in `shrink-diff` explicit.

A third model audit ran on `ceh-blog` and `ceh-documentation` against the same guide chains, and
every edit it proposed was kept. It resolves two contradictions: the Launch template's product-line
hook against the no-pitch Opening rule, and runbook page numbers left with gaps under
`write-project-docs`. It also drops rules that other steps already cover. The removed "No fluff
drafts" rule left one point not covered anywhere else, so `draft-post`'s Length line now says
length follows the content, not the source material.

The `model-audit` workflow's weekly schedule is off for now, so it runs only on manual dispatch.
When it runs, it applies the proposed edits by default, since they land on the `audit/<date>`
branch behind a draft PR. Claude Code now comes from the native installer, because the npm package
is deprecated. No plugin version changes.

### Plugin versions

| Plugin              | Version |
| ------------------- | ------- |
| `ceh-blog`          | 1.0.1   |
| `ceh-coding-agent`  | 1.0.1   |
| `ceh-documentation` | 1.0.1   |
| `ceh-git-workflow`  | 1.0.1   |

### Added

- `audits/2026-10-06/`: the `ceh-core`, `ceh-coding-agent` and `ceh-git-workflow` audit reports
- `plugins/standalone/ceh-core/.claude-plugin/tuning.json`: model-audit state recording the guides `ceh-core` was checked against
- `tuning.json` model-audit state for `ceh-coding-agent` and `ceh-git-workflow`
- `audits/2026-10-06/`: the `ceh-blog` and `ceh-documentation` audit reports, with `SUMMARY.md` covering all five plugins audited that day
- `tuning.json` model-audit state for `ceh-blog` and `ceh-documentation`
- `.claude/skills/model-audit/`: the `/model-audit` skill, with the stdlib detector and parallel audit runner in `scripts/`, the filter and tuning prompts in `references/`, and the config and guide state in `assets/`
- `.github/workflows/model-audit.yml`: a weekly (Friday 06:00 UTC) or manual run that opens the audit draft PR
- `tools/model-audit/README.md`, a pointer to the skill folder

### Changed

- Move the Skills and Frontmatter Conventions sections from `CLAUDE.md` to a new `plugins/CLAUDE.md`, leaving a pointer
- Drop the plugin domain table from `CLAUDE.md`, which repeated the root `README.md` Plugins table, and the `find`/`grep` one-liners from Commands
- The `add-plugin-component` new-plugin checklist no longer asks for a `CLAUDE.md` Plugins table row
- `model-audit` `SKILL.md` gains a next-steps section for the reviewer (keep or drop edits, accept or reject pinned tuning, mirror shared content, bump, changelog, re-run failures, merge), and the skill's `README.md` an Arguments table saying what each argument does and its default
- `model-audit`: `--plugins` takes plugin paths from the repo root instead of bare names, and the stale scan finds every plugin under `plugins/` except scenario bundles instead of globbing `plugins/standalone/`
- `ceh-coding-agent:shrink-diff` diffs against the base-branch argument (default `main`) instead of a hard-coded `main`
- `ceh-coding-agent:explain-until-understood` points its honesty rules at the output style, not the contract, and `explain-codebase` drops a closing line about a mapper that does not exist
- `ceh-coding-agent` README: the `agent-coding-contract` row no longer claims a role section, and `explain-codebase` is listed as on demand, matching its model-invocable frontmatter
- `ceh-git-workflow:update-readme` folds the no-marketing rule into "Match existing voice" as plain, technical prose
- `ceh-blog:draft-post` and `edit-post`: the Project / Launch hook opens on the moment that led to building it, with what it does and who it's for inside the first paragraph, instead of a one-line product pitch
- `ceh-blog:draft-post` drops "No fluff drafts" and folds its source-length point into the Length line. `edit-post` drops "Diagnose before editing", "One question after" and "Draft is already good", which its Output, Step 4 and diagnosis sections already state
- `ceh-documentation:write-guides-and-runbooks`: under `write-project-docs`, the runbook renumbers its remaining pages from `OP-01` instead of leaving gaps
- `ceh-documentation:write-project-docs` says delegated skills read the shared `docs-standard.md` instead of shipping their own copy
- `.github/workflows/model-audit.yml`: the weekly schedule is commented out, `apply` defaults to true (scheduled runs always apply), Claude Code installs via `claude.ai/install.sh` instead of npm, `actions/checkout` is `@v6`, and a concurrency group stops runs overlapping

## 2026-10-05

Releases are retired. The changelog now grows one dated section per PR-open day, written in the
PR itself, instead of one section per tagged release.

The workflow runner splits out of `ceh-workflow-builder` into its own `ceh-workflow-runner` plugin.
Building a flow and running it are different moments, and a session that only runs a flow has no
use for the interview and builder skills.

### Plugin versions

| Plugin                 | Version |
| ---------------------- | ------- |
| `ceh-workflow-builder` | 1.3.0   |
| `ceh-workflow-runner`  | 1.0.0   |

### Added

- Add the `ceh-workflow-runner` plugin at 1.0.0, holding `run-agentic-workflow` and its own word-for-word copy of `flow-config-schema.md`, registered in `docs/CROSS_REFERENCES.md`

### Changed

- Move `run-agentic-workflow` from `ceh-workflow-builder` to `ceh-workflow-runner`. Generated `<name>-flow` skills now call `ceh-workflow-runner:run-agentic-workflow` and name that plugin in their `compatibility`. Flows emitted before this change still call `ceh-workflow-builder:run-agentic-workflow` and must have that line updated

- Replace the release process with per-PR changelog entries grouped by the date the PR is opened, in `CLAUDE.md`, the `add-plugin-component` checklist, `README.md`, and `docs/PLUGIN_VERSIONS.md`
- Rename the old release sections `v2026.10.02` and `v2026.10.03` to the date format, here and in `docs/PLUGIN_VERSIONS.md`
- Document in `CLAUDE.md` how landing a branch in this repo differs from `ceh-git-workflow:pull-request`
- `CLAUDE.md` now tells an agent to refuse any release request with a warning that releases are not used in this repo

## 2026-10-03

Built workflows become runnable without a human driving them. `ceh-workflow-builder` now emits a
`flow.yaml` config that a new generic runner executes, interactively or headless with `claude -p`,
with Claude Code dynamic workflows as an optional backend for big fan-out stages. The design rests
on empirical tests of how dynamic workflows behave headless, now recorded in the plugin's docs.

### Plugin versions

| Plugin                 | Version |
| ---------------------- | ------- |
| `ceh-workflow-builder` | 1.2.0   |

### Added

- Add the `ceh-workflow-builder:run-agentic-workflow` skill, a generic runner that executes a built workflow from its `flow.yaml`, interactively or headless (`claude -p`): stages, approvals between stages, gates, run state and resume, ending on a `FLOW STATUS:` line. Stages run as a skill, agent, script, inline instructions, or a saved Claude Code dynamic workflow, which is never assumed: a missing Workflow tool runs the declared fallback or fails, never imitates
- Add `ceh-workflow-builder/references/flow-config-schema.md`, the `flow.yaml` contract shared by the builder and the runner
- Add `ceh-workflow-builder/docs/ARCHITECTURE.md` and `docs/TEST_RESULTS.md`: how build and run fit together, and the empirical dynamic-workflow tests (F1-F14) the design rests on, with the full re-run procedure

### Changed

- `ceh-workflow-builder:build-agentic-workflow` emits a `flow.yaml` plus a thin trigger skill and an invocation guide instead of a pipeline-table flow skill, and its emitted `SKILL.md` templates move to the skill's `references/emitted-templates.md` to keep it under 500 lines
- Align the three `ceh-workflow-builder` skills with the component template: sentence-case titles, "Load this skill when" descriptions, and the runner's sections in template order

## 2026-10-02

First release of this repo. It completes the migration from agent-skills: 16 standalone plugins
restructured onto one `SKILL.md` and agent template, five scenario bundles as the install entry
point, the `validate.py` CI gate, and the maintainer docs. Plugins keep the version they migrated
at, so nothing is bumped. Releases are named by date from here on, and `docs/PLUGIN_VERSIONS.md`
maps each plugin version to the release that last changed it.

### Plugin versions

| Plugin                   | Version |
| ------------------------ | ------- |
| `ceh-ag-ui`              | 1.0.0   |
| `ceh-blog`               | 1.0.0   |
| `ceh-business-plan`      | 1.0.5   |
| `ceh-coding-agent`       | 1.0.0   |
| `ceh-core`               | 1.0.0   |
| `ceh-documentation`      | 1.0.0   |
| `ceh-git-datastore`      | 1.0.1   |
| `ceh-git-workflow`       | 1.0.0   |
| `ceh-plan-build-review`  | 1.0.0   |
| `ceh-python-library`     | 1.0.0   |
| `ceh-python-service`     | 1.0.0   |
| `ceh-seo`                | 1.0.0   |
| `ceh-testing`            | 1.0.0   |
| `ceh-usability-audit`    | 1.0.0   |
| `ceh-web-frontend`       | 1.0.0   |
| `ceh-workflow-builder`   | 1.1.2   |
| `ceh-scenario-editorial` | 1.0.0   |
| `ceh-scenario-ideation`  | 1.0.0   |
| `ceh-scenario-library`   | 1.0.0   |
| `ceh-scenario-service`   | 1.0.0   |
| `ceh-scenario-webapp`    | 1.0.0   |

### Added

- Add `docs/PLUGIN_VERSIONS.md`, the version of every plugin as of the latest release and the release that last changed it

- Add five scenario bundles as the install entry point, each a manifest and README with no skills, agents, or hooks: `ceh-scenario-service`, `ceh-scenario-library`, `ceh-scenario-webapp`, `ceh-scenario-ideation`, and `ceh-scenario-editorial`, all at `1.0.0`. They replace the agent-skills `-iterate` bundles under shorter names. `ceh-scenario-core`, the `-greenfield` bundles, and `ceh-scenario-agent-tooling` are not migrated: the stack bundles list the cross-cutting plugins directly, `ceh-scenario-ideation` covers the greenfield delta, and `ceh-evaluation` is archived
- Migrate `tools/skills-sync` from agent-skills unchanged apart from a stale decision-log pointer in its README: the py, sh, ps1 and html implementations that copy skills into a project's `.claude/skills/`. `tools/skill-evals` stays behind, since the Evaluation section of `CLAUDE.md` replaces it with Anthropic's own eval tools
- Add the `add-plugin-component` repo skill with `SKILL.md` and agent templates as the base for every new component
- Add `tools/validate-plugins/validate.py` and its CI workflow, ported from agent-skills, now also rejecting undocumented frontmatter keys, malformed names, and leftover template guidance
- Add the empty `ceh-claude-code-library` marketplace and skeleton `CLAUDE.md`, `docs/CROSS_REFERENCES.md`, and `docs/PLUGIN_DEPENDENCIES.md` for migrated plugins to land into
- Add a pre-commit config that formats Python with ruff, Markdown and JSON with the official npm prettier, and shell scripts with shfmt
- Migrate `ceh-git-workflow` from agent-skills at `1.0.0`: its 11 skills (branch, commit, open-pr, merge, hotfix, release, code-review, dependency-management, update-changelog, merge-flow, release-flow) restructured onto the repo `SKILL.md` template, plus `scripts/check-semver.py` and its cross-reference entries
- Migrate `ceh-coding-agent` from agent-skills at `1.0.0`: 8 skills, 2 agents, hooks, scripts, and the output style, reshaped to this repo's templates with content unchanged. The `delegate-bulk-reads` eval suite stays in agent-skills
- Add the cross-cutting `ceh-core` plugin for standards that hold however Claude Code is used, seeded with `usage-limit-handoff`, `delegate-bulk-reads`, the `bulk-reader` agent, and their hooks moved out of `ceh-coding-agent`
- Add a `ceh-git-workflow` PreToolUse branch guard that denies file edits on the default branch until a feature branch exists, disabled with `CEH_BRANCH_GUARD=off`
- Add `docs/ENVIRONMENT_VARIABLES.md`, the index of every environment variable any plugin reads
- Migrate `ceh-architecture` from agent-skills at `1.0.0` as a standalone use-case workflow plugin: `document-architecture` and `domain-modeling`, both invocable by name. The SessionStart invariants hook is not migrated: it injected layering rules into every session and pushed unrequested `ARCHITECTURE.md` upkeep, and the skill descriptions already carry the triggers. The README no longer points at plugins that have not migrated
- Migrate `ceh-seo` from agent-skills at `1.0.0` as a standalone use-case workflow plugin: `make-page-crawlable` (was `web-discoverability`), `pitch-project` (was `text-discoverability`), and `write-llms-txt`. The `write-llms-txt` eval suite stays in agent-skills, and references to plugins that have not migrated become prose
- Migrate `ceh-blog` from agent-skills at `1.0.0` as a standalone use-case workflow plugin: `draft-post`, `edit-post`, and `repurpose-post`. `blog-interviewer` and `blog-writer` merge into `draft-post`, which interviews when the material is thin and drafts directly when it is rich, so the shared Voice and post-type blocks exist once
- Add the shared blog voice, blog post-type structures, and GEO writing rules to `docs/CROSS_REFERENCES.md`
- Migrate `ceh-testing` from agent-skills at `1.0.0` as a cross-cutting plugin: `test-a-bug-fix`, `design-test-cases`, `audit-test-suite`, `verify-behavior-preserved`, and `close-test-risk-gaps`. The `test-suite-auditor` agent is not migrated: `audit-test-suite` gains a report-only mode for delegated runs, with the mutation-run cap. The routing doc `docs/TESTING_WORKFLOW.md` stays in agent-skills
- Migrate `ceh-python-service` from agent-skills at `1.0.0` as a stack plugin: seven skills renamed to say what they apply to (`write-fastapi-endpoints`, `write-postgresql-code`, `configure-python-service-env`, `write-pytest-service-tests`, `add-observability`, `secure-service-code`, `model-domain`). `write-postgresql-code` merges the asyncpg, PostgreSQL schema, and Alembic skills, which fire together, the unit, integration, and system tester agents, and the test-runner scripts
- Migrate `ceh-python-library` from agent-skills at `1.0.0` as a stack plugin: `publish-python-library` (packaging, public API, and semver in one skill), `configure-python-library-env`, and `write-pytest-library-tests`
- Migrate `ceh-web-frontend` from agent-skills at `1.0.0` as a stack plugin: `configure-bun-vite-env`, `write-sveltekit-code`, `write-react-vite-code`, `write-vitest-playwright-tests`, `make-ui-accessible`, `design-ui` with its Meridian and Tidewater themes, `visualize-graph-cytoscape` with its references, template, and converter script, the TypeScript tester agents, and the test-runner scripts
- Add the shared Python environment and testing foundations, the design-test-cases hand-off, the asyncpg pool call, the layer boundaries, and the audit findings report to `docs/CROSS_REFERENCES.md`, the three `ceh-testing` dependency edges to `docs/PLUGIN_DEPENDENCIES.md`, and the test-target variables to `docs/ENVIRONMENT_VARIABLES.md`
- Migrate `ceh-plan-build-review` from agent-skills at `1.0.0` as a use-case workflow plugin: `plan-fullstack-app-iteratively`, `plan-fullstack-app-to-mvp`, `implement-from-plan`, `review-against-plan`, and `patch-built-version`, restructured onto the repo `SKILL.md` template with every rule kept. `plan-schema.md`, `section-specs.md`, `audit-checklist.md`, and `implementation-gotchas.md` live once in the plugin-level `references/` folder and are read through `${CLAUDE_PLUGIN_ROOT}`. `plan-schema.md` is the single source for file naming, version families, and frontmatter, and the implement, patch, and review skills read the gotchas as well as the planners
- Migrate `ceh-documentation` from agent-skills at `1.0.0` as a use-case workflow plugin: `write-project-docs`, `write-guides-and-runbooks`, `write-api-reference`, `write-concept-docs`, and `write-examples`, restructured onto the repo `SKILL.md` template with every rule kept. `docs-standard.md` lives once in the plugin-level `references/` folder, read by the four writing skills, and references to plugins that have not migrated become prose
- Add the §02 Mermaid diagram requirement, the patch ITER frontmatter, and the planners' "Plan families and versions" prose to `docs/CROSS_REFERENCES.md`
- Migrate `ceh-ag-ui` from agent-skills at `1.0.0` as a stack plugin: `build-ag-ui`, `add-canvas-component`, `build-ag-ui-agent`, `add-live-state-panel`, and `add-human-approval`, restructured onto the repo `SKILL.md` template with every rule kept, plus the bundled canvas template and agent server unchanged. It depends on `ceh-web-frontend` for the `design-ui` theme, and its worked examples land in a new root `examples/ceh-ag-ui/`
- Migrate `ceh-usability-audit` from agent-skills at `1.0.0` as a use-case workflow plugin: `walk-first-run` (was `first-run-walkthrough`), `audit-interface`, `audit-error-messages`, `write-plain-language` (was `plain-language-pass`), and the `novice-walker` agent, restructured onto the repo templates with every rule kept. Hand-offs point at this repo's skill names. The persona table and severity scale that `walk-first-run` and `audit-interface` each carried now live once in the plugin-level `references/personas-and-severity.md`, both skills run at `high` effort instead of `xhigh`, and `audit-interface` gains a `compatibility` field
- Migrate `ceh-business-plan` (`develop-business-plan`), `ceh-git-datastore` (`build-git-datastore`, `migrate-git-datastore`), and `ceh-workflow-builder` (`build-agentic-workflow`, `interview-workflow-task`) from agent-skills as use-case workflow plugins, each moved as is at its agent-skills version with the content unchanged. Their `repository` URL now points at this repo, and references to `ceh-evaluation` and `ceh-orchestration`, which stay archived, are dropped. `ceh-git-datastore` points at `ceh-python-service:write-postgresql-code` and `ceh-coding-agent:document-architecture`, where the skills it named now live
- Document in `CLAUDE.md` that evals use Anthropic's tools: `skill-creator` for one skill and `claude plugin eval` for a whole plugin, and that the archived `ceh-evaluation` plugin is not to be run. `plugins/*/evals/results/` is git-ignored
- Migrate `ceh-readme` from agent-skills into `ceh-git-workflow` as the `update-readme` skill instead of a one-skill plugin: it fires at the same moment as `update-changelog`, reads the same git diff, and the `pull-request` and `release` sequences already carry a README step, which now names it. Every "the ceh-readme plugin" pointer in `ceh-documentation`, `ceh-seo`, and `ceh-usability-audit` becomes `ceh-git-workflow:update-readme`
- Add the usability persona set and severity scale and the AG-UI styling lock to `docs/CROSS_REFERENCES.md`, and the `ceh-ag-ui` → `ceh-web-frontend` edge to `docs/PLUGIN_DEPENDENCIES.md`
- Add six model-only specialist skills to `ceh-business-plan`, for use once the PMF gate passes: `review-business-plan` (report-only board review on seven lenses), `sharpen-strategy`, `stress-test-unit-economics`, `plan-go-to-market`, `run-premortem`, and `set-operating-plan`. Each writes one subsection into the existing 13-section schema, and `develop-business-plan` stays the only slash command and names the specialist to run next. `business-plan-schema.md` moves to the plugin `references/` because seven skills now share it. No version bump, since no release tag exists yet
- Add a `SubagentStart` hook to `ceh-coding-agent` that gives subagents the contract directive and the less-code digest, which `SessionStart` and `UserPromptSubmit` never deliver inside a subagent. Agents without the Skill tool are pointed at the contract file, and the read-only `Explore`, `Plan` and `bulk-reader` agents are skipped
- Migrate the documentation that still applies from agent-skills: `docs/TESTING_WORKFLOW.md` rewritten for this repo's skill and agent names, five `docs/CROSS_REFERENCES.md` entries (auto-merge probe, blog location and destination, blog repurpose handoff, git datastore hard stops, the workflow spec's nine questions) and its update protocol, the dependency behavior, edge rules, non-edge references, and bundle membership in `docs/PLUGIN_DEPENDENCIES.md`, and the README prerequisites, plugin-agent limitations, and verify step

### Changed

- Split `plugins/` into `plugins/scenarios/` for the five `ceh-scenario-*` bundles and `plugins/standalone/` for every other plugin. Plugin names and versions are unchanged. `validate.py` now globs `plugins/*/ceh-*`, and `marketplace.json`, the README install paths, the docs, and the `add-plugin-component` skill point at the new locations. Local `--plugin-dir` or settings paths that use `plugins/ceh-*` need updating
- Merge `ceh-python-service` from seven skills to four: `add-observability`, `secure-service-code` and `model-domain` fire once per project, so their rules now ride on skills that load on most service work. `write-fastapi-endpoints` absorbs logging, metrics, `/health`, correlation IDs, CORS, rate limiting, input validation and layer boundaries, `write-postgresql-code` absorbs entity IDs, status enums and immutability rules, and `configure-python-service-env` absorbs secrets management. The unused `argon2-cffi` and `pyjwt` requirement, the TypeScript enum snippet and the `ceh-scaffolding` pointer are dropped, and the HTTP status table is cut to the service's own choices
- Clean up `ceh-web-frontend` without merging any skill: `write-sveltekit-code` standardizes on Svelte 5 runes (shared state in `.svelte.ts` modules instead of `writable` / `derived` stores), `make-ui-accessible` and `write-vitest-playwright-tests` serve React as well as Svelte, source-application names (challenges, reasoning panel) become generic items, and `configure-bun-vite-env` drops the naming table, import-order block and Prettier config that the tooling already enforces. The API client and `ApiRequestError` duplication between the React and SvelteKit skills is registered in `docs/CROSS_REFERENCES.md`
- Retire `ceh-architecture` before its first release: `document-architecture` moves into `ceh-coding-agent` beside `explain-codebase`, and `domain-modeling` moves into `ceh-python-service` as `model-domain`. The stack plugins ship no SessionStart invariants hooks, matching the `ceh-architecture` decision, so their skills load from descriptions alone
- Route component authoring through `skill-creator` (no eval loop unless asked) and the plugin-dev agent, hook, and MCP skills; configure plugins through environment variables only
- Point the `ceh-coding-agent` less-code hook at the full `write-less-code` skill so it loads before implementing, and gate the skill's runnable-check rule on tests being in scope
- Consolidate `ceh-git-workflow` from 11 skills to 6: `open-pr`, `merge` and `merge-flow` become `pull-request`, and `release-flow` and `hotfix` fold into `release`, so a compound request loads two skills instead of one per step
- Make `ceh-git-workflow` stack-agnostic: Python and TypeScript checks, the coverage table, and `ARCHITECTURE.md` references are replaced by stack-neutral rules
- State `disable-model-invocation`, `user-invocable`, and `license` in every skill's frontmatter and in the `SKILL.md` template; `agent-coding-contract`, `write-less-code`, `usage-limit-handoff`, `delegate-bulk-reads` and `branch` become model-only, so they no longer appear as slash commands
- Trim the descriptions of the hook-loaded skills `agent-coding-contract`, `usage-limit-handoff` and `delegate-bulk-reads` to one line each, since their hooks name them explicitly and no trigger phrases are needed
- Make `ceh-business-plan:develop-business-plan` a thin entry point that finds the plan, routes to the specialist that owns the moment, and resets `status: draft` when the gate drops below 8/8. The product-market-fit loop moves whole into a new model-only skill, `find-product-market-fit`, and every specialist description shrinks to one sentence because only the entry point triggers. The duplicated `plan-schema.md` is deleted in favour of three inlined rules
- Tighten the `ceh-business-plan` schema and specialists: `business-plan-schema.md` fixes the heading form (`## §NN Title`) and the file location, lists every section each skill writes, and gains a worked example. Each specialist now writes one named subsection before it asks anything, asks at most three questions (five for `sharpen-strategy`), and tags any line it writes outside its subsection. `sharpen-strategy` confirms before removing refused items, `plan-go-to-market` stops on a missing acquisition ceiling, and `review-business-plan` derives its verdict from the scores
- Name repo releases by release date (`vYYYY.MM.DD`) instead of a semantic version. Plugin versions stay semantic
- Require `model` in every agent's frontmatter, enforced by `validate.py`

- Name skills with a verb phrase and agents with a noun, with two exemptions (model-only standards, established terms of art). The rule lives in `CLAUDE.md` and the `SKILL.md` template guidance

- Make four `ceh-testing` skills (`test-a-bug-fix`, `verify-behavior-preserved`, `close-test-risk-gaps`, `audit-test-suite`) write no tests and run no suite unless the user asked for them: each names the test or check it would run and what stays unverified. This follows the agent coding contract without depending on it. The shared section is registered in `docs/CROSS_REFERENCES.md`
- Reword the coverage percentages in `write-pytest-service-tests`, `write-pytest-library-tests`, `write-vitest-playwright-tests` and the `ceh-web-frontend` README as a floor for finding blind spots, not a goal, so they no longer contradict `design-test-cases` and `audit-test-suite`. The `vitest-unit-tester` agent reports the regions still untested instead of a coverage delta
- Warn in `write-sveltekit-code` that shared-state modules are browser-only, because module-level state is shared across every user's request during server rendering, and guard `setSession` with `browser`
- Align the skills and agents of `ceh-testing`, `ceh-python-service`, `ceh-python-library` and `ceh-web-frontend` with the `SKILL.md` and agent templates: every skill gets an intro, `## Procedure`, and `## Rules` (existing topic sections nested under it), with `## Output`, `## Stop conditions`, and `## Hands off to` where the content already existed. The three `design-test-cases` hand-offs move to `## Hands off to`, and every tester agent gains a `Report` step, an output example, and the "not run" rule
- Align `build-agentic-workflow`, `interview-workflow-task`, `build-git-datastore` and `migrate-git-datastore` with the `SKILL.md` template: they gain the always-present `disable-model-invocation`, `user-invocable` and `license` keys, and their sections move under `## Procedure`, `## Rules`, `## Output`, `## Stop conditions` and `## Hands off to` with the existing topic sections nested as H3. `bulk-reader` gains the "cannot ask questions" rule. Body text is otherwise unchanged
- Make the 11 stack-standards skills of `ceh-python-service`, `ceh-python-library` and `ceh-web-frontend` model-only (all but `publish-python-library`, `design-ui` and `visualize-graph-cytoscape`), since they are rule sets applied while writing code, and give the three `ceh-seo` skills their slash commands back, since each is a task asked for by name
- Drop the proactive triggers from `walk-first-run` ("before shipping a README or sign-up flow") and `explain-codebase` ("before making the first change to an unfamiliar codebase"), so neither starts a costly walk nobody asked for
- Merge `plan-fullstack-app-iteratively` and `plan-fullstack-app-to-mvp` into `plan-fullstack-app`, with a mode table (next release, whole build to MVP) in place of two skills that pointed at each other. The complexity gate's STOP now offers next-release mode instead of naming another skill, and the rules that conflict between the modes are scoped to their own mode. The shared plan-file locate step moves into `plan-schema.md` under "Locating plan files", and `implement-from-plan`, `review-against-plan` and `patch-built-version` cite it. The slash commands `/ceh-plan-build-review:plan-fullstack-app-iteratively` and `...-to-mvp` no longer exist

### Fixed

- Fix a renumbered Sequencing line in `verify-behavior-preserved` that read "3. ... 2. refactor → 5."
- Fix the `ceh-python-service` description in `CLAUDE.md`, `README.md`, `plugin.json` and `marketplace.json`, which still advertised observability, security and domain modeling after those skills were removed
- Fix `CLAUDE.md` statements that had drifted from the repo: the bundled-files exemption now covers `ceh-ag-ui` and `ceh-git-datastore`, the version-bump rule says CI only checks that `plugin.json` and `marketplace.json` match, the pre-commit note names the install step and all three formatters, and the always-present frontmatter keys are stated
- Add `CEH_WORKFLOW_BUILD_DIR` and `CEH_WORKFLOW_RUN_DIR` to `docs/ENVIRONMENT_VARIABLES.md`

### Removed

- Archive the `repo-tree-mapper` agent and its `walk-repo.sh` script to `archive/ceh-coding-agent/`
- Archive `ceh-git-workflow:dependency-management` to `archive/ceh-git-workflow/` until a stack plugin can own it
- Archive the eight agent-skills plugins that have not migrated, whole and unchanged, under `archive/`: `ceh-advisor`, `ceh-evaluation`, `ceh-fabled`, `ceh-lessons-learned`, `ceh-ops`, `ceh-orchestration`, `ceh-scaffolding`, and `ceh-summarize-chat`. They are unpublished and not validated
