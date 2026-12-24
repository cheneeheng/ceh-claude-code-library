# skills-sync

Copy Claude Code skills from a GitHub repo or a local folder into a project's
`.claude/skills/` directory — install, update, add, remove, and list skills,
tracked by a small manifest.

This is standalone meta-tooling, separate from the `ceh-*` plugin marketplace
in this repo. It works
against any source repo or folder containing skills (directories with a
`SKILL.md`), detected recursively — no particular layout (e.g. a plugin
marketplace structure) is assumed.

It is one script, `skills-sync.py`, and needs Python 3.8+ and nothing else.

## Commands

- `install` — fresh install of selected skills from a GitHub repo or local folder; writes the manifest
- `update` — re-copy skills already tracked by the manifest from its recorded source (or a `--skills` selection)
- `add` — install additional skills, unioned with what's already tracked
- `remove` — delete a skill's folder and untrack it
- `list` — print the source and tracked skills

`install` replaces the current selection. `update` with no `--skills` re-syncs
the intersection of the manifest and what's currently available from the
source; `update`/`add` with `--skills` union the new selection into the
manifest. `remove` is the only command that deletes a skill's folder and
untracks it. Re-syncing a skill wipes and replaces its folder under
`.claude/skills/<name>/`.

`install`, `update` and `add` replace only skills the manifest lists. When the
source holds a skill with the name of a folder the manifest does not list, such
as a custom skill of your own, the command names that folder, copies nothing
and exits with an error. Rename or delete the folder, or select the other
skills with `--skills`. A skill that a narrower `install` dropped from the
selection keeps its folder but is no longer listed, so delete that folder
before you add the skill again.

`remove` deletes only skills the manifest lists. A name it does not list is
left alone with a warning. A name that is not a plain folder name (it holds
`/`, `\` or `:`, or only dots) is an error, and nothing is deleted.

## Examples

```bash
# Install all skills from a GitHub repo into ./my-project/.claude/skills/
./skills-sync.py install --repo owner/name --target ./my-project

# Install only specific skills
./skills-sync.py install --repo owner/name --skills foo,bar --target ./my-project

# Install from a local folder instead of GitHub
./skills-sync.py install --path ../other-repo --target ./my-project

# Re-sync everything tracked by the manifest from its recorded source
./skills-sync.py update --target ./my-project

# Add another skill to an already-installed project
./skills-sync.py add --skills baz --target ./my-project

# Remove a skill
./skills-sync.py remove --skills baz --target ./my-project

# List what's installed
./skills-sync.py list --target ./my-project
```

Use `--token` for private GitHub repos.

## What gets written

- `.claude/skills/<name>/` — a full copy of each synced skill's directory
- `.claude/skills/.manifest.json` — tracks the source (`github`: `repo` +
  `ref`, or `local`: `path`), the last-updated timestamp, and the list of
  tracked skill names
- `.claude/.gitignore` — ignores `skills/.manifest.json` and `skills/<name>/`
  for each tracked skill, so synced skills aren't committed to your project
  while any custom skills you keep alongside them in `.claude/skills/` stay
  trackable

The manifest and `.gitignore` are written with LF line endings on every system.

If `.claude/.gitignore` already has the older blanket `skills/` line (from a
previous version of this tool), it's migrated away on the next
`install`/`update`/`add` and replaced by the per-manifest/per-skill lines
above. `remove` deletes only that skill's `skills/<name>/` line, leaving
everything else untouched.

## Notes

- Skills are detected recursively by searching for `SKILL.md` files; the
  directory containing `SKILL.md` becomes the skill, named after its own
  directory basename.
- A `.manifest.json` only records skill names, not paths — if a skill moves
  within the source between syncs, `update` still finds it as long as the
  directory basename is unchanged.
