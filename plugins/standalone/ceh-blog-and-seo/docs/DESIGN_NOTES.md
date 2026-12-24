# ceh-blog-and-seo design notes

Maintainer detail moved out of the plugin README on 2026-11-24, when the README was rewritten for
the person installing the plugin. The site does not publish this file.

## Ask-the-author rules

The rules live in `references/ask-the-author.md`, copied into each of the three blog skills.

## Post-type outlines

The six outlines live in `references/post-type-structures.md`, copied into `draft-post` and
`edit-post`. They left the skill bodies because a run follows one outline of the six, and the two
bodies had drifted into two versions.

## Discoverability skill split

Discoverability is one activity applied to many surfaces. The skills split on surface mechanics,
which is also where their trigger moments and file types are disjoint.

## Scripts the skills run

Since 2026-12-24, from audit findings A102 and A103 of 2026-12-23:

- `read-handoff-files.py`, the same file in `draft-post` and `write-project-listing-text`, checks the
  vision, PRD, business plan and evidence through the `artifact.py` beside it and prints only the
  fields the two skills use. Before, the agent read each file whole, prices and kill criteria
  included. It prints a business plan section's `body` and never a subsection, because the
  specialists write channel tests, customer names and costs there. It prints only the claims of a
  `passed` area.
- `check-page-head.py` in `make-page-crawlable` and `check-llms-txt.py` in `write-llms-txt` print the
  check that ends each skill. Both use only the standard library, so they need no uv.

## Saved formats

On a blog with three or more posts, `draft-post` captures the author's voice once, into
`.agents_workspace/product/blog/blog-voice.yaml` (`blog-voice/v2`, checked by a model), with
`blog-voice.md` rendered beside it. Every new observation quotes a post word for word and names
it; one carried from an older profile that never named its post keeps its quote with no source.
A profile saved before `v2` stays as `blog-voice.md`, which both skills still read.

A draft or revision (`blog-draft/v2`) and each repurposed format (`repurposed-post/v2`) is YAML with
its Markdown rendered beside it. A post in a blog repo is not: it is what the user ships, so it keeps
its site's front matter and gets no YAML. From 2026-11-14 to 2026-12-23 the format was rendered over
such a post too, which dropped its slug, tags, image and layout, because the model allows no other
key. The user chose the post's own format on 2026-12-23, over giving the format a place for site
keys.

## Hooks

Two hooks on `Edit|Write|MultiEdit`, both Python scripts that need `python3` on `PATH`:

- `artifact-render-hook.py` (PostToolUse) checks a written voice profile, blog draft or
  repurposed post YAML against its model and renders its Markdown. Because `draft-post` and
  `write-project-listing-text` also carry the vision, PRD, evidence and business plan models, it
  checks and renders `VISION.yaml`, `PRD.yaml`, `EVIDENCE.yaml` and `BUSINESS_PLAN.yaml` writes too.
  The vision and PRD models came on 2026-12-23, because a project built for its owner's own use has
  no business plan, and the two skills then read nothing about who it is for. The check needs `uv`; without it
  the agent is told once per session that the file went unchecked.
- `generated-md-guard.py` (PreToolUse) denies a hand edit to the generated Markdown, which the
  next render would overwrite.

`CEH_ARTIFACT_CHECK=off` turns both off, and `CEH_DISABLED_HOOKS` turns off either by name.

## Product file location

Since 2026-11-14 this plugin saves and reads product files in `.agents_workspace/product/`.
