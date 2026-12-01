---
schema: nightshift-rule/v1
decided: 2026-12-01
source: "nightshift rule r-4b2f4a71"
---

# Readme user behaviour

Before moving README text to `docs/DESIGN_NOTES.md`, grep hook messages and skill text for pointers to the README and keep every user-visible behaviour (off switches, warnings, auto-loading) in the README, because the usage-limit guard's export path, off switch and warnings moved to the unpublished notes while its warning sends users to the README, and the README stopped saying `write-build-plan` loads by itself.
