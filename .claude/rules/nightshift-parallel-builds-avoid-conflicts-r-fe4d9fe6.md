---
schema: nightshift-rule/v1
decided: 2026-12-22
source: "nightshift rule r-fe4d9fe6"
---

# Parallel builds avoid conflicts

When designing how dependent plans are built in parallel, minimise conflicts before building and do not use files touched as the measure of conflict, because conflicts found at merge can force a rebuild, while many changes to the same files merge without trouble.
