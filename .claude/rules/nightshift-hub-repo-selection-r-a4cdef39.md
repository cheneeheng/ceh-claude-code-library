---
schema: nightshift-rule/v1
decided: 2026-12-01
source: "nightshift rule r-a4cdef39"
---

# Hub repo selection

When designing per-task repo selection, test the rule against `.agents_workspace` and exclude it from nested repos, because a reviewed hub plan chose the nearest folder with a `.git` entry and would have started plan or backlog workers inside the workspace repo with no access to the code.
