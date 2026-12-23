# ceh-ag-ui design notes

Maintainer detail moved out of the plugin README on 2026-11-24, when the README was rewritten for
the person installing the plugin. The site does not publish this file.

## Bundled assets

| Path                                            | What it is                                                       |
| ----------------------------------------------- | ---------------------------------------------------------------- |
| `skills/build-ag-ui/assets/canvas-template/`    | The default canvas (`web/`) and the no-LLM mock agent (`agent/`) |
| `skills/build-ag-ui/assets/tidewater/`          | The Tidewater `theme.css`, for a user who names it               |
| `skills/build-ag-ui-agent/assets/agent-server/` | The Claude-backed AG-UI server and its test                      |

The canvas's `global.css` and `theme.css` and the Tidewater `theme.css` are copies of
`ceh-ui-design:design-ui`'s files, registered in `docs/CROSS_REFERENCES.md`. Until 2026-12-23 the
plugin depended on `ceh-ui-design`, and two skills loaded all of `design-ui` to use them.

## Bundled tests

Each half ships with a test an agent can run with no browser and no API key, so a skill's done
condition is one command (since 2026-12-23):

- `canvas-template/web/tests/catalogue.test.tsx`, run by `bun run test`. It sits outside
  `tsconfig.json`'s `include`, so `typecheck` needs no bun types. CI does not run it, because it
  needs the template's npm packages: run it in a copy of the template after a change to `web/`.
- `agent-server/test_main.py`, run by `uv run python -m unittest`. In this repo
  `tools/validate-plugins/tests/test_ag_ui_agent_server.py` runs the same cases in CI, with stubs
  for the server's packages.

`add-live-state-panel` and `add-human-approval` add code the template does not hold, so each carries
its test in the skill text.
