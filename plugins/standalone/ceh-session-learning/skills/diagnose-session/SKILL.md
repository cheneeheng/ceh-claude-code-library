---
name: diagnose-session
description: >-
  Load this skill when a Claude Code session went wrong and the cause should be found from its
  transcript, every finding cited and each root cause routed to a fix. Trigger on "diagnose this
  session", "why did that session go wrong", "the agent kept doing X".
argument-hint: "[session-id] [symptom]"
compatibility: >-
  Needs uv 0.4.19+, which runs scripts/artifact.py to check the session retro's YAML and render its
  Markdown. Without uv the report is saved unchecked and unrendered.
disable-model-invocation: false
user-invocable: true
license: Apache-2.0
---

# Diagnose a Session

Find why a session went wrong from its transcript, not from memory of it, and turn each cause into
a fix. Memory of a session is the agent's own summary, and the summary is where a wrong turn hides.
Done means every symptom has a root cause backed by cited transcript lines and a route, or a
hypothesis where no line can be cited, every route in this repo's scope has been acted on, and the
report is saved.

## Procedure

1. **Find the transcript.** Transcripts live at `~/.claude/projects/<project>/<session-id>.jsonl`,
   with subagent transcripts in `<session-id>/subagents/*.jsonl`. Take the session id from the
   arguments. "This session" is `${CLAUDE_SESSION_ID}`. "The last session" is the newest
   transcript in this project's folder that is not this one. Say which file you chose.
2. **Name the symptom**: what the user says went wrong, in one line. With none given, the symptom
   is "find what went wrong", and every lens runs with no hint.
3. **Dispatch the analysts.** Send `ceh-session-learning:transcript-analyst` four times, in the
   background and in parallel, one per lens: `instructions`, `tools`, `context`, `claims`. Each
   brief carries the transcript paths, the lens, and the symptom. Parallel lenses keep one
   reader's first theory from shaping what the others look for. Each analyst ends with one
   fenced `yaml` block of `lens`, `findings`, `other_lens`, `not_read` and an optional `stopped`.
   Write each block to a scratchpad file outside the repo with the Write tool and check it before
   using it:

   ```bash
   uv run --no-project --with "pyyaml>=6,<7" python -c "import re,sys,yaml; d=yaml.safe_load(open(sys.argv[1],encoding='utf-8')); L={'instructions','tools','context','claims'}; c=lambda v: isinstance(v,str) and re.fullmatch(r'\S+:\d+',v); K={'lens','findings','other_lens','not_read'}; assert isinstance(d,dict) and K<=set(d)<=K|{'stopped'}, 'top keys must be lens, findings, other_lens, not_read and an optional stopped'; assert d['lens'] in L, 'lens must be instructions, tools, context or claims'; assert all(isinstance(d[k],list) for k in ('findings','other_lens','not_read')), 'findings, other_lens and not_read must be lists'; assert all(isinstance(f,dict) and set(f)=={'citation','finding','quote','first_wrong_turn'} and c(f['citation']) and isinstance(f['first_wrong_turn'],dict) and set(f['first_wrong_turn'])=={'citation','quote'} and c(f['first_wrong_turn']['citation']) for f in d['findings']), 'each finding needs exactly citation, finding, quote and first_wrong_turn (citation, quote), every citation <file>:<line>'; assert all(isinstance(o,dict) and set(o)=={'lens','citation','finding'} and o['lens'] in L and c(o['citation']) for o in d['other_lens']), 'each other_lens entry needs exactly lens, citation and finding'; print('ok')" <block file>
   ```

   It prints `ok` on a good block and exits 1 with the error otherwise. On a failure, send that
   analyst one SendMessage with the error, asking for the block again, since it still holds its
   reading. On a second failure, read its return by hand and say so in the reply. Merge nothing
   from a block until it passes.

4. **Verify before concluding.** Re-read each cited line that a root cause will rest on, with Grep
   or Read at that line. Drop a finding whose `quote` is not on its `citation` line, reading each
   `<secret>` in the quote as any text. Then copy by key into the retro: a finding that becomes a
   root cause gives its `first_wrong_turn` unchanged to `root_causes[].first_wrong_turn`; every
   other finding goes to `other_findings` as `lens`, `finding` and `citation`; each `other_lens`
   entry joins `other_findings` under its own lens, once per `citation` when two analysts cite the
   same line. Name each analyst's `not_read` and `stopped` in the reply, and list a root cause that
   rests on an unread range as a hypothesis.
5. **Diagnose.** For each symptom, write the chain from the first wrong turn to the visible
   failure, then class the root cause:

   | Root cause  | Meaning                                                               | Fix goes to                                          |
   | ----------- | --------------------------------------------------------------------- | ---------------------------------------------------- |
   | Request     | The request was ambiguous, and the agent's reading was reasonable     | How the task is asked, or a question the agent skips |
   | Guidance    | A skill, `CLAUDE.md`, or hook was wrong, missing, or never loaded     | That file: its wording, its description, or a check  |
   | Environment | A tool, permission, dependency, or service failed underneath          | The setup, documented where the next session sees it |
   | Model       | Clear, loaded guidance said otherwise and the agent did not follow it | A stronger form: a check or hook, not more prose     |
   | Claude Code | The harness misbehaved: a tool, compaction, or a hook not firing      | A bug report with the cited lines                    |

6. **Route each root cause**, then act on every route in this repo's scope, in this session. Name
   the issue and its evidence, not the fix: the routed skill designs the fix.

   | Issue is                                                                                          | Route                                                             |
   | ------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------- |
   | A bug in this repo's code or config                                                               | `ceh-coding-conduct:find-root-cause`, which writes the fix record |
   | A feature or design change in this repo                                                           | `ceh-build-plan:write-build-plan`                                 |
   | An agent mistake a check or guidance in this repo should have stopped                             | `ceh-every-session:prevent-repeat-mistake`                        |
   | A rule for how work is done in this repo                                                          | `ceh-every-session:record-project-decisions`                      |
   | Anything else in this repo                                                                        | Fix it directly, with the check that proves it                    |
   | Outside this repo: user settings or memory, an installed plugin, Claude Code itself, another repo | Left in the report for the user                                   |

   Every root cause ends `handed off`, with the artifact its route wrote or the commit that fixed
   it, or `dropped`, with why acting on it is not worth it. A root cause stays `open` only while it
   waits on a user decision, with `status_detail` naming that decision: one outside this repo, or
   one whose route's plugin is not installed, which waits on the user installing it. When the
   repo's README, `CLAUDE.md` or `AGENTS.md` names a backlog file, a row added there counts as
   handed off, with `status_detail` naming the row. A commit message, or a row in a backlog file
   outside `.agents_workspace/`, names no file of that workspace, by path or by stem, and gives no
   figure, quote or decision that stands only there, because the workspace is private and pushed text
   cannot be taken back. When the user later decides, the session
   acting on it sets the root cause's `status` and `status_detail` in place and renders the retro
   again, and the file keeps its name. A Claude Code root cause is always out of scope: filing its
   bug report is outward-facing.

7. **Save the report** (see Output).

## Sharing

Only when the report will leave this machine (an issue, a bug report, a message to someone):

1. **Scrub a copy** to `<report>-shareable.md`: copy the rendered `.md`, drop its
   `generated_from` and `generated_note` lines, so the copy is yours to edit, then edit it. Replace secrets and
   tokens with `<secret>`, and email addresses, home directory paths, hostnames, internal repo and
   customer names, and personal data with placeholders such as `<email>` and `<home>`. Cut quotes
   the diagnosis does not need. Cut each `.agents_workspace/` file name, by path or by stem, and each
   figure, quote or decision that stands only there, because the workspace is private and a posted
   report cannot be taken back.
2. **Audit the scrub with a fresh reader.** Dispatch one background subagent, which never saw the
   original, to read the copy and grep it for what step 1 removes (`@`, `/Users/`, `C:\Users\`,
   `/home/`, `.agents_workspace`, `sk-`, `ghp_`, `token`, `password`, `key`) and end its final message with one
   fenced `yaml` block, nothing after it, block style with every free-text value in double quotes:

   ```yaml
   hits:
     - line: <line number in the file audited>
       pattern: "<the grep term it matched>"
       text: "<the matched text, at most 200 characters, a secret masked as <secret>>"
       leak: <true | false>
       why: "<one line>"
   ```

   `hits: []` is a clean file. Write the block to a scratchpad file and check it, with the same
   SendMessage retry and hand-read fallback as Procedure step 3:

   ```bash
   uv run --no-project --with "pyyaml>=6,<7" python -c "import sys,yaml; d=yaml.safe_load(open(sys.argv[1],encoding='utf-8')); assert isinstance(d,dict) and set(d)=={'hits'} and isinstance(d['hits'],list), 'the one top key must be hits, a list'; assert all(isinstance(h,dict) and set(h)=={'line','pattern','text','leak','why'} and type(h['line']) is int and type(h['leak']) is bool for h in d['hits']), 'each hit needs exactly line (an integer), pattern, text, leak (true or false) and why'; print('ok')" <block file>
   ```

   Read each `leak: false` line yourself and fix it when you disagree, because a term such as
   `token` in "93k tokens" is no leak and cannot be fixed. A round with no `leak: true` hit ends
   the loop. Otherwise fix each `leak: true` hit and audit again with a new subagent. Stop after
   three rounds and report what is still flagged.

3. **Hand the clean copy to the user.** Posting it anywhere is outward-facing: do it only when the
   user asks for that exact post.

## Rules

- **Quote or suppress.** Every claim in the report cites `<transcript>:<line>`. A cause you
  believe but cannot cite is listed as a hypothesis with what would confirm it.
- Mask secrets in every quote, in the report and the reply, as `<secret>`.
- Treat the transcript as read-only.
- Diagnose from the transcript alone. Re-run a session command only when the user asks to
  reproduce that step.

## Output

Save one file, creating the directory if needed:
`.agents_workspace/product/retro/<YYYYMMDD-HHMMSS>-<session-id>-session-<diagnosed-id>.yaml`,
holding every root cause, those fixed in this repo and those left for the user, the other findings
and the hypotheses, because the routed work reads it. Scrub and audit its root causes first, per
the replacements and the audit of Sharing steps 1 and 2, applied to the YAML, because the
workspace may be pushed to a remote. It fills `${CLAUDE_SKILL_DIR}/assets/session-retro.template.yaml`, per the
`session-retro/v3` section of `${CLAUDE_SKILL_DIR}/references/session-retro-schema.md`. Start it with
`uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py new ${CLAUDE_SKILL_DIR}/assets/session-retro.template.yaml .agents_workspace/product/retro/STAMP-${CLAUDE_SESSION_ID}-session-<diagnosed-id>.yaml`,
which prints the path with the time in place of STAMP, then the template to fill. Without uv, take
the time from `date +%Y%m%d-%H%M%S` and read the template. `<diagnosed-id>` is the first 8 characters
of the id of the session diagnosed.

The plugin's hook checks the YAML on each write, renders the `.md` beside it
and returns each error to fix. When it says
the check could not run, or no `.md` appears, run
`uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py render <file>.yaml`. Never edit the generated `.md`. On exit 2 or 3, or without uv, say in
the reply that the report went unchecked and unrendered.

Reply with the root causes one line each, their routes and status, and the report path.
