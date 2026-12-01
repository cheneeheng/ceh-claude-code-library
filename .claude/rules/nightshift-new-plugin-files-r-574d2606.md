---
schema: nightshift-rule/v1
decided: 2026-12-01
source: "nightshift rule r-574d2606"
---

# New plugin files

When planning a new plugin with a hook, list the hook fixtures (`checks/hooks.py`) and the `tools/setup/setup.py` entry among the phase's files before review, because the `ceh-session-orchestration` plan omitted both and `validate.py` could not have passed.
