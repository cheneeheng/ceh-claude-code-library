# ceh-usability design notes

Maintainer detail moved out of the plugin README on 2026-11-24, when the README was rewritten for
the person installing the plugin. The site does not publish this file.

## Hand-offs are not dependencies

`ceh-web-frontend:make-ui-accessible` owns the mechanical floor — keyboard reachability, contrast,
ARIA, focus. This plugin owns the comprehension layer and delegates the floor rather than
re-deriving it. `ceh-ui-design:design-ui` owns build-time visual decisions. Both hand-offs are
conditional, so neither `ceh-web-frontend` nor `ceh-ui-design` is a dependency.

## Report render and generated Markdown guard

| Hook                     | Event                                        | Script                    | Default |
| ------------------------ | -------------------------------------------- | ------------------------- | ------- |
| Report render            | `PostToolUse` (`Edit`, `Write`, `MultiEdit`) | `artifact-render-hook.py` | on      |
| Generated Markdown guard | `PreToolUse` (`Edit`, `Write`, `MultiEdit`)  | `generated-md-guard.py`   | on      |

`simulate-newcomer-first-run` and `review-interface` save `UX_REVIEW.yaml` (`first-run-review/v1`
and `interface-review/v1`), and `review-error-messages` saves `ERROR_MESSAGES.yaml`
(`error-messages-review/v1`). An older `*-audit/v2` file has no model left, so the hook stays
silent on it. After every write to one, the render hook picks the model by the
file's `schema:` key, checks the YAML through `uv` and renders the Markdown beside it, or reports
each error back to the agent and leaves the Markdown as it was. The guard denies a direct edit to a
generated Markdown file and names its YAML. Both need `uv`: without it the agent is told once per
session that the file went unchecked. `CEH_ARTIFACT_CHECK=off`, or `CEH_DISABLED_HOOKS` with
`artifact-render-hook` or `generated-md-guard`, switches them off, and these are the only
environment variables the plugin reads.
