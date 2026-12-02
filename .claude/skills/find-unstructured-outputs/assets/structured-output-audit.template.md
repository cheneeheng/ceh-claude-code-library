---
schema: structured-output-audit/v1
target: <target>
date: YYYY-MM-DD
code_ref: <short commit sha>
---

# Structured-output audit: <target>

## Subject

- `<path>`

## Summary

<summary>

## Counts

| Verdict | Outputs |
| ------- | ------- |
| already | <n>     |
| should  | <n>     |
| prose   | <n>     |
| unclear | <n>     |
| total   | <n>     |

## Should be structured, strongest first

### <id>. <component>: <output>

- Written at: `<path:line>`
- Reader: <reader>, at `<path:line>`
- Fields the reader uses: <field>, <field>
- Interprets prose at: `<path:line>`
- Shape today: <none defined | a line grammar>
- Evidence: <a recorded failure or sample variance, or none found>

## Unclear

- <id>. <component>: <output>. Settle by: <what would settle it>

## Inventory

| Id   | Component   | Output   | Written at    | Reader   | Read at       | Verdict   |
| ---- | ----------- | -------- | ------------- | -------- | ------------- | --------- |
| <id> | <component> | <output> | `<path:line>` | <reader> | `<path:line>` | <verdict> |

## Notes

- <what was seen outside the subject>

## Not covered

- <what was not judged, and why>
