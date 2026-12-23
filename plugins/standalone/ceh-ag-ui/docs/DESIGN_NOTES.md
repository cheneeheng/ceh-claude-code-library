# ceh-ag-ui design notes

Maintainer detail moved out of the plugin README on 2026-11-24, when the README was rewritten for
the person installing the plugin. The site does not publish this file.

## Bundled assets

| Path                                            | What it is                                                       |
| ----------------------------------------------- | ---------------------------------------------------------------- |
| `skills/build-ag-ui/assets/canvas-template/`    | The default canvas (`web/`) and the no-LLM mock agent (`agent/`) |
| `skills/build-ag-ui/assets/tidewater/`          | The Tidewater `theme.css`, for a user who names it               |
| `skills/build-ag-ui-agent/assets/agent-server/` | The Claude-backed AG-UI server (`main.py`, `pyproject.toml`)     |

The canvas's `global.css` and `theme.css` and the Tidewater `theme.css` are copies of
`ceh-ui-design:design-ui`'s files, registered in `docs/CROSS_REFERENCES.md`. Until 2026-12-23 the
plugin depended on `ceh-ui-design`, and two skills loaded all of `design-ui` to use them.

The agent server is tested by `tools/validate-plugins/tests/test_ag_ui_agent_server.py`.
