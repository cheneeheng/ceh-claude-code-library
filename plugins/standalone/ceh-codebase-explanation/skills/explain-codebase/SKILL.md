---
name: explain-codebase
description: >-
  Load this skill when a whole repo or knowledge base must be understood and the understanding
  written to .agents_workspace/CODEBASE_EXPLAINED.md, component by component. Trigger on "explain
  this codebase", "walk me through this project", "I inherited this repo".
disable-model-invocation: false
user-invocable: true
allowed-tools: Bash(python3 ${CLAUDE_SKILL_DIR}/scripts/list-uncovered-files.py *)
compatibility: >-
  Uses the git CLI on PATH to list files and check tracking. Outside a git working tree it lists
  files with `find` instead. Listing the files the document leaves out needs python3 3.7+; without
  it the agent compares them itself.
license: Apache-2.0
---

# Explain codebase

One pass over the repository produces one file — `.agents_workspace/CODEBASE_EXPLAINED.md` — that
explains what every component does and how they connect. The reader is a developer or agent who has
never seen the repo and will change it tomorrow, so the file must be readable top to bottom, not
just greppable.

The hard requirement is **accounting**: every file in the repo belongs to an explained component, to
an explicit group rule, or to a named exclusion. A file that belongs to none of the three is a gap
you report, not an omission you make quietly.

The repo need not hold code. A knowledge base — Markdown, text, or other prose files on one or
more subjects — gets the same pass, read as documents instead of programs. See
[Code or knowledge base](#code-or-knowledge-base).

## Procedure

### Scope

Build the inventory from version control, not from a manual walk:

```bash
git ls-files                               # tracked files
git ls-files --others --exclude-standard   # untracked, not ignored
```

Outside a git repo, fall back to `find . -type f` with the usual noise pruned (`node_modules/`,
`.venv/`, `__pycache__/`, `dist/`, `build/`, `.next/`).

Excluded by default — and **each exclusion is named in the doc**, never silent:

- Agent and session workspaces: `.agents_workspace/`, session artifacts under `.claude/`
- Lockfiles, vendored dependencies, build output, generated code
- Binary assets — count and classify them, do not read them
- Anything the user names as out of scope

Everything else belongs to a component. Repetitive sets inside a component are collapsed to a group
rule rather than enumerated, in both modes:

> `migrations/` — 42 sequential Alembic revisions, `001_init` … `042_add_audit`; each adds tables
> or columns and is applied in filename order.

### Code or knowledge base

Decide from the inventory which kind of repo this is, and record it in the `kind` frontmatter key.
Mostly source files and manifests is a code repo. Mostly prose files (`.md`, `.txt`, `.rst`,
`.org`, notes exported from a notes app) with little or no code is a knowledge base. A repo with
both, such as a docs site with a build config, explains each part in its own terms.

In a knowledge base, a component is a **topic area**: a directory or a cohesive set of documents
on one subject. Everything else in this skill holds, with these readings:

| Code repo                                | Knowledge base                                                                                                                            |
| ---------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| Entry points, manifests                  | Index, README, table-of-contents, or map-of-content files, and any site config (`mkdocs.yml`, a vault config)                             |
| Core domain, then supporting code        | Core subjects, then reference material (glossaries, sources, templates), then drafts and archives                                         |
| What calls it, what it calls             | What links to it and what it links to; which documents build on which                                                                     |
| Key flows: a request, a build, a CLI run | Reading paths: the order a newcomer reads to learn a subject, or the documents one question passes through                                |
| A constraint the code imposes            | A link target other documents depend on, a naming or front-matter convention, a generated index, two documents that cover the same ground |

Explain what each document says, not just what it is called: the claim, the definition, the
procedure it carries. Summarize, never quote more than a sentence, and do not judge whether the
content is correct. Contradictions between documents go into _Gaps and oddities_ as facts.

### Granularity

**Default: component level.** A component is a directory or a cohesive set of files with one
responsibility — `src/api/`, `store/`, the CI workflows, the packaging config. Individual files are
named inside a component's explanation only when they carry weight: entry points, the file holding
the core logic, a file whose role contradicts its name.

**Per-file only on an explicit ask** — "per file", "file by file", "every file", "explain each
file". Then every non-excluded file gets its own entry under its component. Do not volunteer this
mode: on a large repo it multiplies both the reading and the document length, and the result is a
worse orientation doc than the component view.

If the ask is per-file for one area only ("explain every file in `src/api/`"), do it there and stay
at component level everywhere else. Say which mode you used in the first line of Components.

### Workflow

1. **Inventory.** Run the listing above. Record the total count; you will reconcile against it.
2. **Partition into components.** Every non-excluded file lands in exactly one. Rank the
   components: entry points first, then core domain, then supporting code, then config and repo
   meta. The ranking becomes the document's order.
3. **Budget the reading.** Read in full: entry points, manifests, configs, and one or two
   representative files per component. Skim the rest; grep imports and call sites when a
   component's role is ambiguous. A 500-file repo does not need 500 reads — but every claim in the
   doc must be one you can point at a file for.
4. **Explain each component** using the four-part shape below.
5. **Trace 1–3 end-to-end flows** — a request, a build, a CLI invocation, or in a knowledge base
   a reading path — naming the components and files each step passes through. This is what turns a list of parts into an explanation.
6. **Reconcile.** Write the `- Group rule:` and `- Excluded:` lines of the Accounting section, then
   run this from the repo root:

   ```bash
   python3 "${CLAUDE_SKILL_DIR}/scripts/list-uncovered-files.py" .agents_workspace/CODEBASE_EXPLAINED.md
   ```

   It prints the counts and every file that no component heading, group rule or exclusion covers.
   Add `--per-file` in per-file mode, or `--per-file <path>` when only one area is per file. On
   exit 1, read the listed files, give each its component, group rule or exclusion, and run it
   again until it exits 0. On exit 2, fix what it names. A path listed under "Matches no file" is a
   typo, unless it is an exclusion git ignores. Then copy the counts into the Accounting table and
   the frontmatter. Without `python3`, diff the inventory against the doc yourself.

### The four-part shape

Every component gets these four, in this order:

- **What it is** — one sentence of responsibility.
- **What's inside** — the notable files and what they actually do; the rest as a group rule. In
  per-file mode, one line per file instead.
- **How it connects** — what it calls, what calls it, what data it owns.
- **Before you change it** — the non-obvious constraint: an invariant, an ordering requirement, a
  duplicated copy elsewhere, a generated file, a config that must move with it.

A description that restates the name is a failure. `utils.py — utilities` says nothing; say _which_
utilities and who imports them. Write what the reader cannot guess.

## Rules

- **Evidence over inference.** Unclear purpose is written as "purpose unclear — checked imports and
  call sites, no references found", never guessed at. Never invent a responsibility.
- **Not a code review.** No quality verdicts, no refactor proposals. Problems you notice go into
  _Gaps and oddities_ as facts.
- **Describe what exists today**, not what was planned or is half-built.
- **Don't paste code.** A signature or a three-line snippet is the ceiling. A literal that _is_ the
  behavior — a constant, a threshold, a regex, a status string — is quoted verbatim and does not
  count against that ceiling; paraphrasing a value loses the mechanism.
- **Depth follows weight.** Core components earn paragraphs; repo meta earns a clause.
- **Regenerate, don't patch.** Re-run the skill and overwrite when the repo has moved on. A patched
  file mixes stale and fresh claims, while a regenerated one is accurate at the commit it names.

## Output

### Output contract

- **Path:** `.agents_workspace/CODEBASE_EXPLAINED.md`. Create the directory if missing. Honor any
  path the user names instead.
- **Git-ignored, never tracked.** The doc is a regenerable local artifact, not repo content:

  ```bash
  git check-ignore -q .agents_workspace/CODEBASE_EXPLAINED.md \
    || echo '.agents_workspace/CODEBASE_EXPLAINED.md' >> "$(git rev-parse --git-path info/exclude)"
  ```

  Git's local exclude file is the right home — it ignores the file without modifying a tracked
  `.gitignore`, so no teammate inherits the rule and no repo file changes. Use the repo `.gitignore`
  instead only when the user asks for a shared rule. If a previous run left the file tracked
  (`git ls-files --error-unmatch <path>` succeeds), report that it is tracked, with
  `git rm --cached <path>` as the command that untracks it, and leave the untracking to the user.

- **Overwrite** an existing one — it is generated, never hand-maintained.
- **The output file and its ignore entry are the only writes.** This skill reads the repo; it changes nothing else in it.

### Template

Fill `${CLAUDE_SKILL_DIR}/assets/codebase-explained.template.md`: its frontmatter, then its sections in that
order, per `${CLAUDE_SKILL_DIR}/references/codebase-explained-schema.md`, whose worked example shows the four-part
component shape and a key flow.

## Hands off to

| Want                                                                              | Use                                                                                                                      |
| --------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| Diagrams of the system's shape + decision log                                     | `ceh-codebase-explanation:document-architecture`                                                                         |
| Docs for people who _use_ or _operate_ the product                                | `ceh-documentation:write-guides-and-runbooks` for the tasks, `ceh-documentation:write-project-docs` for a whole docs set |
| Explain one subsystem to someone who is in the session and can say "still blurry" | `ceh-codebase-explanation:explain-until-understood`                                                                      |
| Explain what is in the repo and how it works, component by component              | **this skill**                                                                                                           |
