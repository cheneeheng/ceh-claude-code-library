# Competitor comparison schema

The comparison `compare-competitors` saves to `.agents_workspace/competitor-analysis/comparison.md`,
rendered to HTML beside it. A new file is a copy of `../assets/competitor-comparison.template.md`,
relative to this file. The `schema: competitor-comparison/v1` line stays as written.
`../scripts/render-page.py` builds the HTML page from it and refuses a file that breaks a rule marked
_checked_. It renders tables, lists, paragraphs and `###` headings, and refuses a code block.

## Frontmatter

- `snapshot`: the date the comparison was taken.
- `competitors`: the slugs of the per-competitor reports compared. Its length sets how many columns
  and rows the tables below need.

## Sections

Every section below is there once (_checked_), and a section the user asks for is added as a further
`##` heading. A table holds a literal `|` as `\|`.

- **Title and detail line:** `# Comparison: ` and each repo joined by `vs`, ours last, then a link
  to each per-competitor report and the snapshot date.
- **At a glance:** one column per competitor plus ours, last (_checked_). The seven rows are fixed
  (_checked_), and a dimension the comparison needs is added as a further row.
- **Inventory by capability:** the same columns (_checked_), one row per capability. `—` means there
  is no equivalent.
- **Scores:** the same columns, and the rows of the inventory in its order (_checked_). A cell is 1
  to 5 with the evidence (for example `4 — a.md Inventory`), or `?` alone where there is none
  (_checked_). No total.
- **Where each one is strongest:** one row per repo, ours included (_checked_), one line each.
- **Positioning in one line:** one or two sentences on how each one positions itself, ours
  included. Plain paragraphs open the HTML page, and a list keeps its own section there.
