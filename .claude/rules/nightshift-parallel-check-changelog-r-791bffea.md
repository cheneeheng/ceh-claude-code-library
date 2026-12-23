---
schema: nightshift-rule/v1
decided: 2026-12-08
source: "nightshift rule r-791bffea"
---

# Parallel check changelog

When a landing runs alongside a live check of the same change, give the check's result to the landing worker before it writes the changelog, or hold the landing, because a changelog line was already false at landing and needed a follow-up PR.
