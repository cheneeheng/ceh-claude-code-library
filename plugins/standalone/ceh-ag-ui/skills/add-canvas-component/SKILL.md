---
name: add-canvas-component
description: >-
  Load this skill when adding or changing a component in an AG-UI canvas catalogue: a card, chart,
  or form the agent can place on screen. Trigger on "add a component the agent can show", "let the
  agent render a [thing]", or an edit under `catalogue/`.
disable-model-invocation: false
user-invocable: true
compatibility: >-
  Needs the canvas's toolchain: Bun (or Node.js 20+) with zod 4 and @ag-ui/client installed as
  project dependencies, and for verification the mock agent run via uv with Python 3.11+.
license: Apache-2.0
---

# Add a canvas component

A catalogue entry does three jobs: it is a **tool** the agent can call, a **schema** the canvas
enforces, and a **component** the theme styles. Get all three right, or the agent calls the wrong
component, sends content it cannot render, or ends up controlling how it looks. The work is done when
both commands in step 3 pass, and its browser checks pass or are named in the reply as not run.

## Procedure

### 1. Decide whether it earns a slot

Check the existing catalogue first. A new entry costs tokens on every run, since the whole
catalogue is sent as tools each time. It also gives the agent one more option to confuse with the
others.

- **Is it just an existing component with different content?** It is when that component's
  schema holds every field the request needs without packing two facts into one string. Then it
  is not a new component. A "sales table" is `show_table`, and a weather card's facts fit
  `show_key_values`. A todo list with a done state is new, because `show_list` items are plain
  strings.
- **Is its only difference how it looks?** Then there is nothing to add. Look belongs to the theme,
  never to a new variant the agent can pick.
- **Does it show a genuinely different shape of information** (a timeline, a map, a form, a
  comparison)? Then add it.

### 2. Write the entry

One file per component in `catalogue/`, registered with one line in `catalogue/index.ts`. Every
part of it follows the Rules below:

```tsx
import { z } from "zod";
import { card, cardTitle } from "../ui";
import { defineComponent } from "./define";

export const timeline = defineComponent({
  name: "show_timeline",
  description:
    "Dated events in order. Use when the user asks what happened when; use show_table for records without an order.",
  schema: z.object({
    title: z.string(),
    events: z
      .array(
        z.object({ date: z.string().describe("ISO date"), label: z.string() }),
      )
      .min(1)
      .max(20),
  }),
  example: {
    title: "Launch",
    events: [
      { date: "2026-03-01", label: "Beta" },
      { date: "2026-05-10", label: "GA" },
    ],
  },
  Component: ({ title, events }) => (
    <article className={card}>
      <h2 className={cardTitle}>{title}</h2>
      <ol className="flex flex-col gap-1">
        {events.map((e) => (
          <li key={e.date + e.label}>
            <span className="font-mono text-muted-foreground">{e.date}</span>{" "}
            {e.label}
          </li>
        ))}
      </ol>
    </article>
  ),
});
```

### 3. Verify

From `web/`, both pass:

- `bun run test` runs `tests/catalogue.test.tsx` over the whole catalogue: the example renders, an
  added `style` and `className` change nothing, and each required field left out is refused. A canvas
  from before this file existed has no such test: copy it and `parseArgs` from
  `ceh-ag-ui:build-ag-ui`'s bundled template.
- `bun run typecheck`. The `Component` props are inferred from the schema, so a mismatch is a type
  error, not a runtime blank.

Then, when a browser is available, with the mock agent and the canvas running (see the template
`README.md`):

1. **By phrase:** "show a timeline" places it using the example.
2. **Rejected:** `show_timeline {"title":"x"}` is refused, and the chat shows which field failed.
3. **Theme swap:** change `--card` and `--foreground` in `web/src/theme.css`, and any other token the
   component uses, and the component follows. This proves it uses only tokens. Put the values back.

With no browser, read the component for a hex value, a pixel size or an inline style instead of
check 3, and say in the reply that the three were not run.

## Rules

### Name

`show_<noun>` in snake_case. `defineComponent` rejects anything else, and LLM tool APIs reject
spaces and dots. The mock agent listens for the part after `show_`, with underscores turned into
spaces ("show a timeline"). Pick a noun a user would actually say.

### Description, which is written for the agent

The agent chooses a component from its description alone. Say what the component shows and when to
pick it **instead of its nearest neighbour** in the catalogue: "use show_table for records without
an order". Give size limits that affect the choice ("up to 12 bars"). If two descriptions could
both answer the same request, the agent will pick between them at random.

### Schema, content only

- **Every field is content**: text, numbers, dates, lists of records. Use `.describe()` wherever
  the format is not obvious (units, ISO dates, percent vs fraction).
- **No styling keys.** No `style`, `className`, `color`, `size`, `variant`, `width`, `font…`, or
  `theme`. `defineComponent` throws at startup when it finds one, including inside nested objects
  and arrays. Do not rename a styling key to get past the check (`accent`, `look`, `emphasis`). A
  reviewer should reject that just as the regex would.
- **A visual choice that carries meaning becomes a semantic enum**, as with
  `tone: "info" | "success" | "warning" | "danger"` in `show_callout`. The component maps each
  value to token utilities. The agent picks what the content _means_, and the theme decides what that looks like.
- **Put limits on it**: `.min(1)`, `.max(n)` on arrays, `.nonnegative()` on bar values. Limits keep
  a runaway answer from breaking the layout, and the agent sees them in the JSON Schema it receives.
- Use optional fields for content that can really be missing. Give an input with a sensible default
  `.default()` instead of making the component guess.

### Example, which is also the test fixture

Keep the example realistic and small. It is parsed against the schema at startup, so an example
that drifts from the schema fails loudly. The mock agent sends it when the user names the
component. It also shows the agent the expected shape, because it goes out in the tool's metadata.

### Component, theme only

Build against the canvas's own theme: `theme.css` holds shadcn's tokens, and `global.css` beside it
wires them into Tailwind and lists every colour utility there is:

- **UI SDK for interactive parts, Tailwind utilities on the tokens for everything else.** Import
  a button, input, progress bar or any other interactive part from `@ui-sdk/react/<name>`. Style
  it and every other element with token utilities (`bg-card`, `text-muted-foreground`,
  `bg-chart-N`, `font-mono`, `tabular-nums`) and the shared nova-shaped classes in `src/ui.ts`
  (`card`, `cardTitle`, `eyebrow`, the buttons, `input`). No hex values, pixel sizes, arbitrary
  values such as `p-[13px]`, or inline styles.
- **The one exception is geometry that comes from validated numbers**, such as a bar's width
  percentage. It is never a string the agent wrote.
- **Colour follows meaning, not the agent.** A fall in a change takes `text-destructive` and its
  sign carries the direction in words, and a series index picks the `bg-chart-N` colour, written
  as a whole class name so Tailwind finds it.
- **Props in, markup out.** No `fetch`, no global state, and no `dangerouslySetInnerHTML` with
  agent text.
- **Keep it accessible.** Wrap it in a labelled region, use real headings, and put tables in
  `<table>` with `scope`. When a visual (bars, dots) carries meaning, show the value as text too.

### Changing an existing component

Treat the name and schema as a public API that the agent's prompts and past conversations depend
on. Adding an optional field is safe. Renaming or removing a field, or renaming the tool, breaks any
agent prompt or few-shot example that uses the old shape. Update those in the same change.

## Hands off to

- The canvas itself does not exist yet: `ceh-ag-ui:build-ag-ui`.
