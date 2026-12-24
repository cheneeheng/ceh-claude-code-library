---
name: document-architecture
description: >-
  Load this skill when creating or updating ARCHITECTURE.yaml: diagrams of the built system and a
  Key Decisions log. Trigger on "write the architecture doc", "diagram the system", "record this
  decision". Not for how features connect (use ceh-product-direction:write-functional-architecture).
disable-model-invocation: false
user-invocable: true
compatibility: >-
  Checking and rendering ARCHITECTURE.yaml needs uv 0.4.19+; without it the file is saved unchecked and
  its Markdown is not rendered.
license: Apache-2.0
---

# Document architecture

Maintain one living `.agents_workspace/product/ARCHITECTURE.yaml`, the always-current picture of the
system, with `ARCHITECTURE.md` rendered beside it. It opens with a 3-second **Overview**, then is
**mainly Mermaid diagrams**, then a **Key Decisions** log that holds the durable, cross-version
"why". A file whose technical design was settled before the build also holds a **Technical
Design** section, which this skill leaves as it is. Done when the YAML passes its check, every Mermaid block was rendered and looked at, and
the Markdown is rendered from the last edit.

This is the durable counterpart to the architecture diagram in a plan's `design`. The plan
visualizes one version's _change_; `ARCHITECTURE.yaml` shows the _whole current system_ and the
decision trail behind it. When a plan is built, its lasting Design decisions are copied here as
Key Decisions entries, so a reader gets the reasoning without opening every plan in
`.agents_workspace/product/plan/`.

## Procedure

1. **Check the YAML.** Run
   `uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py check <dir>/ARCHITECTURE.yaml` and stop
   on exit 1 with its errors. With no file yet, start one as Storage says.
2. **Edit the YAML:** the Overview first when it is missing, then each diagram the change touches,
   then any new Key Decisions entry. A diagram marked `planned: true` that you bring in line
   with the code loses the mark, and the built entry of the same `name` that it replaces is
   deleted.
3. **Check the Markdown.** The plugin's hook checks the YAML on each write, renders
   `ARCHITECTURE.md` beside it and returns each error to fix. When it says the check could not run,
   or no `.md` appears, run `artifact.py` with `render`.
4. **Render the Mermaid blocks** of that Markdown and look at the images, with the Mermaid CLI
   command under Rules. After fixing a diagram in the YAML, repeat step 3.

## Rules

- **Mermaid, never ASCII art.** Diagrams must render and stay diffable.
- **Show what exists, not what's aspirational.** If it isn't built, it isn't in the diagram. The
  one exception is a diagram marked `planned: true`, which only
  `ceh-build-plan:write-technical-design` writes, for a design settled before the build. Never
  add the mark here, and remove it when you redraw that diagram from the code.
- How a product's features connect before they are built is
  `ceh-product-direction:write-functional-architecture`'s document, never a diagram here.
- **Leave `technical_design` as written.** The section records the choices several features
  share, and this skill draws what the code is, so write no entry there, change none, and append no `key_decisions` entry on a topic an
  entry covers. A new file drops the template's `technical_design` key. When
  the code contradicts an entry, say so in the report, and that
  `ceh-build-plan:write-technical-design` changes it.
- **The minimum text a newcomer needs, never a wall of text.** Each diagram opens with a short
  walkthrough: one or two sentences on how to read it, then up to three bullets on what to notice
  (the surprising branch, the lock, the two-request round trip). It never restates the diagram,
  its table, or Key Decisions.
- **Split a diagram when it stops reading cleanly**, not only when it stops fitting one screen:
  edges crossing or back-tracking, or more than about a dozen edges. Split by stage or subsystem,
  one numbered subsection each, and never shrink the labels to buy room.
- **Write the YAML, never the Markdown.** The document is `ARCHITECTURE.yaml` (`architecture/v3`),
  and `ARCHITECTURE.md` is rendered from it with its numbers, Contents list and anchors, per
  `${CLAUDE_SKILL_DIR}/references/architecture-schema.md`. Before an edit, run
  `uv run --script ${CLAUDE_SKILL_DIR}/scripts/artifact.py check <dir>/ARCHITECTURE.yaml` and stop
  on exit 1 with its errors. The hook renders it after, as step 3 says. On exit 2 or 3, or without uv, say in the report that the file went unchecked
  and unrendered. An `ARCHITECTURE.md` with no YAML beside it is moved first, as the schema says.
- **Render every Mermaid block and look at the images before finishing**, per the last rule
  below. Crossing edges survive a read of the source and show only in the picture. When no
  renderer can run, say so in the report.
- **Update on shape change, not on every commit.** A diagram is stale only when the system no
  longer matches it; then the diagram and any new decision land in that same change.

A diagram can render without an error and still be unreadable:

- Chain subgraphs with invisible links (`A ~~~ B`) and give each `direction LR`, or Mermaid lays
  them out in an arbitrary order.
- In a `gantt` chart with `axisFormat %b %Y`, set `tickInterval 2month` or wider, or the axis
  labels overlap.
- Set a horizontal `xychart-beta`'s height under `config.xyChart.height` in the diagram's front
  matter, or a chart with few bars renders far too tall.
- Validate every diagram with the Mermaid CLI,
  `bunx -p @mermaid-js/mermaid-cli mmdc -i <file>.md -o <out>.md`, then look at the rendered
  result, because overflowing labels and a diagram scaled down to unreadable text both pass the
  CLI.

## The 3-second read

`ARCHITECTURE.md` opens, after its Contents list, with an `## 01. Overview` section a newcomer
absorbs in seconds, before any diagram. It answers "what is this thing?" and nothing else. Two
parts:

1. **A short bullet list**, one bullet per idea: what the system does and for whom (an end user,
   an operator, or the developer importing it), then one bullet per stage of the system.
   Problem-domain words only.
2. **One line of shape** — the whole system as a single left-to-right flow, 3–6 nodes.

````markdown
## 01. Overview

- Shoppers browse a catalogue and place orders, and staff fulfil them from an admin console.
- The storefront takes the order and the Orders API records it.
- Fulfilment books a carrier and ships it.

```mermaid
flowchart LR
    shopper([Shopper]) --> store[Storefront] --> orders[Orders API] --> fulfil[Fulfilment]
```
````

- **A few seconds is the acceptance test.** A few bullets, one flow line, no scrolling. If the
  reader has to parse a branch, a legend, or a dense paragraph, it failed — cut until it passes.
- **Domain nouns, not codebase nouns.** `Orders`, `Fulfilment` — never `OrderAggregateService`,
  and never a framework or database name; those belong in the Components diagram.
- **Linear, never branching.** The overview is the spine. Externals, alternate paths, and every
  other actor go in the System context and Components diagrams — that is what they are for.
- **Rewrite it only when the system's purpose changes.** The spine survives most refactors; if it
  churns commit to commit, it is carrying detail that belongs in a real diagram.
- **An existing doc without one gets one first.** When updating an `ARCHITECTURE.md` that predates
  this section, write the Overview before any other edit — it is the cheapest part to produce and
  the part most readers never get past.

## The standard diagram set

Include the diagrams that apply; omit ones the system doesn't have. Order them outside-in.
**System context earns a separate diagram only when the externals are too many to sit legibly on
Components.** Otherwise draw them on Components, outside the boundary, as the example below does.

| Diagram        | Mermaid type      | Shows                                                                                           |
| -------------- | ----------------- | ----------------------------------------------------------------------------------------------- |
| System context | `flowchart`       | External actors and systems around the boundary — who/what talks to it                          |
| Components     | `flowchart`       | **The expanded Overview** — every internal piece and what crosses each connection (rules below) |
| Key flows      | `sequenceDiagram` | 1–3 critical request/lifecycle paths end to end                                                 |
| Data model     | `erDiagram`       | Core entities and relationships (mirrors the project's own entity rules)                        |
| State machines | `stateDiagram-v2` | Legal status transitions for key entities (mirrors the project's own status rules)              |

**Components is the Overview with the detail put back** — same system, no longer a line. The
Overview is a spine _by rule_; Components branches, fans out, and loops back wherever the real
system does. There is no separate "expanded overview" diagram; when you want more than the spine,
you want this one:

- **Branch freely — that is the point.** The Overview's one-line constraint does not carry over.
  Fan-out, loop-backs, and every external the spine had to drop belong here.
- **Label every edge** with what crosses it — protocol, payload, or verb. A bare arrow says two
  things touch, not how; that is the difference between a picture and a diagram.
- **Draw the trust or deployment boundary as a `subgraph`.** Anything outside it is someone else's
  system: you cannot change it, and it fails independently.
- **Name the technology on the node** (`Orders API · FastAPI`). This is the diagram where stack
  names belong.
- **Cut edges that only repeat.** Many calls into one node can name the endpoint inside each
  calling node instead of drawing every arrow to it. Externals of one kind (inputs, services
  fetched over the network) sit in one `subgraph` with one edge to the group.
- **Split by stage when it stops reading cleanly**, per the Rules. A node two parts share (the
  database, the server) is the join point: it appears in both, and the walkthrough says so.
- **Skip it if it adds nothing.** If Components would be the Overview plus a node or two, the system
  is small enough that the Overview _is_ the whole picture — ship it alone and move on.

```mermaid
flowchart LR
    shopper([Shopper]) -->|HTTPS| fe[Storefront · SvelteKit]
    subgraph platform [Platform boundary]
        fe -->|REST /api| api[Orders API · FastAPI]
        api -->|SQL| db[(PostgreSQL)]
        api -->|enqueue job| queue[[Job Queue]]
        queue --> worker[Fulfilment Worker]
        worker -->|SQL| db
    end
    api -->|charge| stripe([Stripe])
    worker -->|book label| carrier([Carrier API])
```

State-machine diagrams must match the project's own entity and status rules, for example the
`ceh-python-service:write-postgresql-code` rule that not all transitions are legal — draw only the
legal edges:

```mermaid
stateDiagram-v2
    [*] --> active
    active --> archived
    archived --> active
    active --> deleted
    archived --> deleted
```

## Key Decisions

The durable record of significant architectural decisions — ones that would confuse a future
developer without context, or that reversing would require a migration or refactor. This is the
single home for decision rationale; record one whenever you choose a framework/runtime/persistence
strategy, pick between fundamentally different patterns, plan a major dependency upgrade, or reverse
a prior decision in a new version.

Append entries to `key_decisions` in `ARCHITECTURE.yaml`, newest last, in the shape of
`${CLAUDE_SKILL_DIR}/assets/architecture.template.yaml`, per `${CLAUDE_SKILL_DIR}/references/architecture-schema.md`. The rendered
Markdown shows them as the numbered Key Decisions section at the bottom.

- **Never delete a decision.** To change one, append a new entry and mark the old one
  `Superseded by <date title>`. The trail is the cross-version narrative.
- **Never silently diverge** from an accepted decision — supersede it on the record first.
- Keep entries short. The diagrams carry the structure; these carry the reasoning.

## Storage

`.agents_workspace/product/ARCHITECTURE.yaml` and the `ARCHITECTURE.md` rendered beside it, in the
target repo, unless the repo's `CLAUDE.md` names another path. A new file starts as a copy of
`${CLAUDE_SKILL_DIR}/assets/architecture.template.yaml`, and an older Markdown file is moved to the YAML on the next
update. Later planning reads it there, so save it nowhere else unless the repo's `CLAUDE.md` says
so. `.agents_workspace/product/` holds the files the people and agents
building the product read, and `docs/` is left to users of the product. When a
`.agents_workspace/ARCHITECTURE.md` from an earlier version, or an `ARCHITECTURE.md` at the old
root `product/` in a repo whose `CLAUDE.md` names no location, exists and
`.agents_workspace/product/ARCHITECTURE.yaml` does not, move it there first and say so.
The whole document stays in the one YAML, so the spine, the diagrams and the decision trail are
readable and greppable in one place.
