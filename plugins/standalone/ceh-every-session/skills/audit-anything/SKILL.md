---
name: audit-anything
description: >-
  Load this skill when asked to audit work already marked done or shipped that no other audit
  skill owns (merged docs, a plugin): an independent reader checks it, and the findings are
  saved. Trigger on "audit this", "audit X against Y".
argument-hint: "[subject] [criteria]"
disable-model-invocation: false
user-invocable: true
compatibility: >-
  Uses uv 0.4.19+, which runs scripts/artifact.py with Python 3.10+, pydantic 2 and PyYAML, to check and
  render the general audit. Without uv it is read and written unchecked and unrendered.
license: Apache-2.0
---

# Audit anything

Have work that is already marked done or shipped checked by a reader independent of whoever built
it, and save the findings as written. Done when a new audit file is saved, its HIGH findings
checked against their cited places, and the reply gives the findings worst first and the file
path.

## Procedure

1. **Name the subject, then route it.** The subject is the files or folders to audit. A subject
   given only as text in the conversation is not audited: say to save it to a file first, and
   stop. Then decide the kind from the state of the work, whichever word the user typed. It is
   **done** when it is merged into the default branch, published, released, a plan with
   `status: built`, or the user says it is done. It is **not yet done** when it is uncommitted,
   on a branch that is not merged, a draft, or a plan not yet built. A plan checked against its
   build takes the state of the branch holding the build, not its own `status`: unmerged or
   uncommitted is not yet done, merged is done. When any part of the subject is not yet done,
   such as a merged file with uncommitted edits, the whole subject is not yet done. When the
   state cannot be told, as outside a git repository, the word the user typed decides. Check with
   `git status` and `git log <default-branch> -- <path>`.

   - About how the work went, not the work itself: that is a retro. Name
     `ceh-session-learning:diagnose-session` for a session, or the period retro skill of
     `ceh-git-workflow` for a period, and stop.
   - Not yet done: say in one line that the work is not yet done, so it needs a review, not an
     audit, then Invoke the Skill tool with skill="ceh-every-session:review-anything" and stop
     here. When this skill was itself reached by a hand-over from a review, take the audit kind
     and go on: never hand back, so the two cannot loop.
   - Done: look for an owner of the audit:

     | Subject                | Owner                                        |
     | ---------------------- | -------------------------------------------- |
     | Security of a codebase | `ceh-security-audit:audit-codebase-security` |

     For an owner in the session's skill list, load it, follow it, and stop here. When the owner
     is not installed, say in one line which plugin is missing and go on. With no owner, go on to
     step 2: done work on an interface, error text, a first run or a test suite gets a general
     audit here.

2. **Settle the criteria and the boundary.** The criteria are the files the user named, otherwise
   the repo's vision, the rule files and `CLAUDE.md` that apply to the subject, otherwise the
   subject's own stated purpose. The boundary is which folders and files are the subject. List
   both in the reply before dispatching.
3. **Dispatch one `ceh-every-session:independent-reader`** in the background, on every run. The
   brief holds the kind `audit`, the subject paths and the criteria, and never an earlier audit
   file. The agent is the independent reader an audit needs: it has not seen the session that
   built the work.
4. **Check what came back.** First parse the reader's fenced `yaml` block: write it with the
   Write tool to a scratch file outside the repo, such as in the system temp folder, and run:

   ```bash
   uv run --no-project --with "pyyaml>=6,<7" python -c '
   import sys, yaml
   d = yaml.safe_load(open(sys.argv[1], encoding="utf-8"))
   def need(ok, what):
       if not ok:
           sys.exit("fault: " + what)
   def items(key, fields):
       need(isinstance(d[key], list), key + " is not a list")
       for i in d[key]:
           need(isinstance(i, dict) and set(i) == fields, f"{key} item keys {i}")
       return d[key]
   need(isinstance(d, dict) and set(d) == {"findings", "not_covered", "coverage"}, "top-level keys")
   severities = [f["severity"] for f in items("findings", {"location", "severity", "finding"})]
   need(all(x in ("HIGH", "MEDIUM", "LOW") for x in severities), "severity")
   need(isinstance(d["not_covered"], list) and all(isinstance(x, str) for x in d["not_covered"]), "not_covered")
   need(all(type(c["lines"]) is int for c in items("coverage", {"path", "lines"})), "coverage lines")
   print("ok")
   ' <file>
   ```

   On a fault, or a return with no block, send the reader one SendMessage naming the fault and
   asking for the block alone, since it still holds what it read. On a second failure, read the
   reply as text, apply the same checks by hand, and say so in the reply. Without uv, read the
   block by eye and say the parse was skipped. Nothing is saved until the block passes.

   Then read the cited place of every `HIGH` finding, and drop one whose place does not say what
   it claims. Record each dropped finding in `not_covered` with the reason, so the saved audit
   keeps what the reader said, and name it in the reply.

5. **Save a new file on every run**, per Output, never updating an earlier audit. Inside a git
   repository, set `commit` to the output of `git rev-parse --short HEAD`, the commit the subject
   was read at, and leave the key out elsewhere. The plugin's hook checks the YAML on each write,
   renders the `.md` beside it and returns each error to fix. When it says the check could not run,
   or no `.md` appears, run
   `uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py render <file>.yaml`. On exit 2 or 3, or
   without uv, say that the audit went unchecked and unrendered. Reply with the findings worst first, what was not covered, and the
   file path.
6. **Act on findings** only as the next section says.

## Acting on findings

The saved report stays as it is: it records what the audit found, never what came of it. End by
asking the user which findings to act on. Act only on the findings the user chooses in this
session, and fix none directly: each goes to a fix record, a plan or a rule before any edit,
because the audited work has already landed. With no user to choose, as in a headless run or a
report-only subagent, route nothing: the report stands, and a calling agent does any routing.

| Finding is                                         | Route                                                     |
| -------------------------------------------------- | --------------------------------------------------------- |
| A bug in this repo's code or config                | `ceh-coding-conduct:find-root-cause`, writes a fix record |
| A feature, design or any other change in this repo | `ceh-build-plan:write-build-plan`                         |
| A rule for how work is done in this repo           | `ceh-every-session:record-project-decisions`              |
| Outside this repo                                  | Left for the user                                         |

Each chosen finding ends handed off or dropped with a reason, and stays open only while it
waits on a user decision: one outside the repo, or a route whose plugin is not installed. A row in
a backlog file the repo names (in its README, `CLAUDE.md` or `AGENTS.md`) counts as handed off, and
an open finding gets one there too. Every plan, fix record or backlog row inside
`.agents_workspace/` names the audit file and the finding as its source, the finding by its `id`
where the format has one, else by its `location`. Anything written outside it, such as a rule, a row
in a committed backlog or a plan in a committed folder, says what it must in words that stand alone:
it names no file of that workspace, by path or by stem, and gives no figure or quote that stands only
there, because the workspace is private and a pushed file cannot be taken back. The reply lists each
chosen finding with where it went.

## Rules

- The reader judges cold: it gets the subject and the criteria, never this session's reasoning or
  an earlier audit, so its findings are its own.
- Every saved finding cites a place: `path:line`, or for something missing, the file or folder
  it belongs in.
- With no human present the skill still runs whole, and routes nothing.

## Output

A `general-audit/v1` file, saved to
`.agents_workspace/product/audit/general/<YYYYMMDD-HHMMSS>-${CLAUDE_SESSION_ID}-<target>.yaml`,
with its `.md` rendered beside it. Start it with
`uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py new ${CLAUDE_SKILL_DIR}/assets/general-audit.template.yaml .agents_workspace/product/audit/general/STAMP-${CLAUDE_SESSION_ID}-<target>.yaml`,
which prints the path with the time in place of STAMP, then the template to fill. Without uv, take
the time from `date +%Y%m%d-%H%M%S` and read the template. Every key, the target name rule and the
ordering rule are in `${CLAUDE_SKILL_DIR}/references/general-audit-schema.md`. The reader's
findings, each with `location`, `severity` and `finding`, go to `findings` as they are, and its
`not_covered` to `not_covered`. Its `coverage` goes to no key.
