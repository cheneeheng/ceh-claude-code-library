---
schema: nightshift-rule/v1
decided: 2026-12-15
source: "nightshift rule r-6140a04c"
---

# Fix in affected project

When a problem shows up in only one consuming project and the planned fix would change a shared skill, prefer dropping the skill change and fixing it in that project, because a skill change affects every project that uses the skill.
