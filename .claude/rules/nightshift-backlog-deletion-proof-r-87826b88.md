---
schema: nightshift-rule/v1
decided: 2026-12-08
source: "nightshift rule r-87826b88"
---

# Backlog deletion proof

Do not promise to delete a backlog row once a fix lands when the fix rests on an unproven cause, such as a fix record still `diagnosed`; keep the row until a run shows the fix works, because a promised deletion had to be reversed.
