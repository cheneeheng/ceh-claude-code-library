# UI Design Examples

Worked markup for the `design-ui` finishing recipes, in the skill's order, plus the full rules of
each recipe that applies only when its component is present. `SKILL.md` names the section to read
and when, so read only that section. The core rules (Layout → Density) are fully stated in
`SKILL.md` and need no markup here. All snippets are JSX on the theme layer: shadcn's components on
the UI SDK base, added with `shadcn add`, and Tailwind utilities on shadcn's tokens.

## Variants board

When the user asks for options ("show me a few directions", "I can't picture it"), or the design
pass leaves question 2 or 4 with two answers that both fit, build a board before the real UI:

1. Write two to four throwaway static HTML files to `.agents_workspace/product/design-variants/<surface>/`,
   one per variant, plus an `index.html` that shows them side by side in labelled `<iframe>`s at
   the same width. Each links the chosen theme's `theme.css`, copied into the board's folder, and
   styles itself in plain CSS on its variables (`var(--background)`, `var(--primary)`,
   `var(--font-sans)`), with `.dark` on `<html>` for the dark set. Use real-looking content, never
   lorem ipsum.
2. Make each variant differ from the others on **one** design-pass answer (the archetype, the
   theme, or the density) and label it with that answer. Variants that differ on everything at once
   get feedback like "the second one", which maps to no decision.
3. Show the board's path and ask which to keep. On feedback, keep the chosen answer fixed and vary
   the next open one. Two or three rounds is the usual end.
4. Record the chosen answers in the design-pass list, then build the real UI from them. The board
   stays in `.agents_workspace/` and is never imported by the app.

The same board serves a logic prototype: when a flow's behavior is the open question (a multi-step
form, a drag interaction), make each variant a small self-contained HTML page with inline script
that behaves the way that option would. With no user to choose, pick by the Review pass checklist
and write the reason beside the chosen answer.

## Command dock

When app-wide state exists (a current run, round, or selection) with one primary action on it, do
not cram it into the topbar and do not repeat it per page. The topbar stays brand + nav on
`bg-sidebar` so the chrome recedes; the state gets a **dock**: a bordered, rounded card floating
below the chrome, width-aligned with the content column so its edges share the cards' gutter.

- **Three panels split by hairline vertical rules, each panel's content centered.** Centered
  blocks floating in open space read as accidental; centered inside delineated panels read as
  deliberate — the rules are what license the centering.
- **Left — identity:** eyebrow (`CURRENT ROUND`) → the state's name at heading size (the dock's
  focal point), with metadata as quiet mono chips on the title line, not raw hyperlinks.
- **Center — the action:** the one primary action as a primary-filled pill with a one-line muted
  micro-caption beneath saying what it does ("runs the 2 queued orders"). The center always
  carries the state's _current_ call-to-action — a live progress line while running, the review
  action when finished — and collapses (rules included) when there is no action.
- **Right — outcome:** mirror the left's anatomy with an eyebrow + stat block for the last result;
  the whole panel is a quiet link to the detail/history view.
- Optionally crown the dock with a 2–3px primary rule across its top, echoing the primary button.
- Hide the dock entirely when there is no state and no history — a fresh install gets no empty band.
- **State lives once:** anything the dock shows disappears from individual views — no second
  primary button, no repeated status heading, no duplicate cost readout anywhere in the app.

```tsx
<section className="mx-auto my-4 flex max-w-[1200px] items-stretch rounded-xl border-t-3 border-t-primary bg-card ring-1 ring-foreground/10">
  {/* left: identity */}
  <div className="flex flex-1 flex-col items-center gap-2 p-4">
    <p className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
      Current round
    </p>
    <p className="flex items-center gap-3 font-heading text-xl">
      Round 2
      <a
        className="rounded-full border px-2 py-1 font-mono text-xs no-underline"
        href="#/round"
      >
        2 orders
      </a>
    </p>
    {/* node-and-rail stepper goes here (see lifecycle stepper) */}
  </div>
  {/* center: the action, with a micro-caption */}
  <div className="flex flex-1 flex-col items-center justify-center gap-2 border-x p-4">
    <Button className="rounded-full px-4">End turn</Button>
    <p className="text-xs text-muted-foreground">runs the 2 queued orders</p>
  </div>
  {/* right: outcome stat block, whole panel a quiet link */}
  <a
    href="#/history"
    className="flex flex-1 flex-col items-center gap-2 p-4 no-underline"
  >
    <p className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
      Last round
    </p>
    <div className="flex gap-6">
      <div className="text-center">
        <p className="text-3xl tabular-nums">1</p>
        <p className="font-mono text-xs text-muted-foreground">succeeded</p>
      </div>
      <div className="text-center">
        <p className="text-3xl tabular-nums">$0.12</p>
        <p className="font-mono text-xs text-muted-foreground">est. cost</p>
      </div>
      {/* a "failed" column appears only when nonzero — a red zero is noise */}
    </div>
  </a>
</section>
```

`Button` comes from `shadcn add` (`@/components/ui/button`).

## Humanized table

**Bad** — the primitive draft: symbol headers, bare integers, plain-text status, red zero:

```tsx
<Table>
  <TableHeader>
    <TableRow>
      <TableHead>#</TableHead>
      <TableHead>Status</TableHead>
      <TableHead>OK</TableHead>
      <TableHead>Fail</TableHead>
    </TableRow>
  </TableHeader>
  <TableBody>
    <TableRow>
      <TableCell>2</TableCell>
      <TableCell>done</TableCell>
      <TableCell>1</TableCell>
      <TableCell className="text-destructive">0</TableCell>
    </TableRow>
  </TableBody>
</Table>
```

**Good** — eyebrow header above the panel, words, status badge, only what happened, semantic
current-row highlight:

```tsx
<p className="text-xs font-medium uppercase tracking-wide text-muted-foreground">Round history · 2</p>
<p className="mb-3 text-xs text-muted-foreground">each round runs the orders queued when its turn ended</p>
<Card className="py-0">
  <Table>
    <TableHeader>
      <TableRow>
        <TableHead>Round</TableHead>
        <TableHead>Status</TableHead>
        <TableHead>Outcome</TableHead>
        <TableHead className="text-right">Cost</TableHead>
      </TableRow>
    </TableHeader>
    <TableBody>
      {/* current (non-done) row: keyed to state, not position */}
      <TableRow
        tabIndex={0}
        onClick={() => openRound(3)}
        onKeyDown={(e) => e.key === "Enter" && openRound(3)}
        className="cursor-pointer bg-muted"
      >
        <TableCell className="border-l-2 border-primary">Round 3</TableCell>
        <TableCell><Badge>executing</Badge></TableCell>
        <TableCell className="text-muted-foreground">—</TableCell>
        <TableCell className="text-right tabular-nums">0.04</TableCell>
      </TableRow>
      <TableRow
        tabIndex={0}
        onClick={() => openRound(2)}
        onKeyDown={(e) => e.key === "Enter" && openRound(2)}
        className="cursor-pointer"
      >
        <TableCell>Round 2</TableCell>
        <TableCell><Badge variant="outline"><CheckIcon aria-hidden="true" /> done</Badge></TableCell>
        <TableCell className="whitespace-normal">
          1 succeeded · <span className="text-destructive">2 failed</span>
        </TableCell>
        <TableCell className="text-right tabular-nums">0.12</TableCell>
      </TableRow>
    </TableBody>
  </Table>
</Card>
```

`Card`, `Table` and `Badge` come from `shadcn add`, `CheckIcon` is from `lucide-react`, and
`openRound` is the app's own. On a page without Tailwind, the same table is a plain `<table>`
styled in plain CSS on `theme.css`'s variables, per _Humanized tables_ in `SKILL.md`.

## Lifecycle stepper

For any domain state machine (draft → running → review → done):

- Assign each stage one colour from `--chart-1` to `--chart-5` **once** and use it in every
  representation — status badge, stepper node, history pill — so color alone identifies the stage
  anywhere in the app. A failed stage takes `destructive`.
- Show progression as a **node-and-rail stepper**, not text: small nodes joined by a continuous
  rail, stage labels beneath.
- Past stages muted; the current node lit in its stage color with a soft halo, pulsing only while
  actively running (`animate-pulse motion-reduce:animate-none`); future stages ghosted. The rail
  fills through the current node so a transition visibly flows forward.

```tsx
<div role="img" aria-label="Status: executing" className="flex items-center">
  {/* past */}
  <span className="size-2.5 rounded-full bg-muted-foreground" />
  <span className="h-0.5 w-8 bg-primary" />
  {/* current: stage color + halo (add the pulse only while actively running) */}
  <span className="size-2.5 rounded-full bg-chart-3 ring-4 ring-chart-3/20" />
  <span className="h-0.5 w-8 bg-border" />
  {/* future */}
  <span className="size-2.5 rounded-full bg-border" />
</div>
```

## Identity monogram

- Entity cards and rows lead with a small rounded monogram tile: the entity's initial on a faint
  tint of one `--chart-*` colour picked by a stable name hash, with a matching hairline border —
  every entity keeps its color everywhere it appears.
- On hover or keyboard focus, slide in a `→` at the card's corner so "this opens" is unmistakable.

```tsx
{
  /* write the five classes out in full in a lookup, so Tailwind finds them */
}
<span
  aria-hidden="true"
  className="inline-grid size-7 place-items-center rounded-md border border-chart-3 bg-chart-3/15 text-xs font-bold text-chart-3"
>
  A
</span>;
```

## Mermaid diagrams in a column

Each diagram fits its panel, stops at natural size, and keeps 16px labels at 11px or larger. Past
that the panel scrolls, and in print the diagram scales to one page. `.diagram` and `.doc-column`
are the page's own classes, not the theme's.

```html
<div class="diagram rounded-xl bg-card ring-1 ring-foreground/10">
  <pre class="mermaid">
flowchart LR
  a["Written"]:::ok --> b["Reviewed"]
</pre>
</div>
```

Colour nodes from page CSS, not `classDef`. Mermaid's parser rejects `var()` there, and a dark-theme
`rgba()` wash breaks on its commas. `:::ok` still adds the class, and the tokens follow the theme:

```css
.doc-column {
  min-width: 0; /* the grid or flex column beside the contents rail */
}
.diagram {
  padding: 1rem;
  overflow-x: auto;
}
html:not(.no-diagrams) pre.mermaid:not([data-processed]) {
  visibility: hidden;
}
pre.mermaid svg {
  display: block;
  margin-inline: auto;
  height: auto;
  max-width: var(--natural);
  min-width: calc(var(--natural) * 11 / 16);
}
.node.ok :is(rect, path, polygon) {
  fill: color-mix(in oklab, var(--chart-2) 15%, transparent) !important;
  stroke: var(--chart-2) !important;
}
@media print {
  .diagram {
    overflow-x: visible;
    break-inside: avoid;
  }
  pre.mermaid svg {
    min-width: 0;
    max-height: 90vh;
  }
}
```

`themeVariables` also needs real colours, so read each from `getComputedStyle` before
`mermaid.initialize`. If the CDN fails, each panel shows its source text.

```html
<script type="module">
  const mermaid = (
    await import("https://cdn.jsdelivr.net/npm/mermaid@12/dist/mermaid.esm.min.mjs").catch(
      () => null,
    )
  )?.default;
  if (!mermaid) {
    document.documentElement.classList.add("no-diagrams");
  } else {
    const token = (name) =>
      getComputedStyle(document.documentElement).getPropertyValue(name).trim();
    mermaid.initialize({
      startOnLoad: false,
      deterministicIds: true,
      theme: "base",
      flowchart: { useMaxWidth: false, wrappingWidth: 200 },
      themeVariables: {
        background: token("--card"),
        primaryTextColor: token("--foreground"),
        lineColor: token("--muted-foreground"),
        clusterBkg: token("--muted"),
        clusterBorder: token("--border"),
        titleColor: token("--foreground"),
        edgeLabelBackground: token("--card"),
        fontFamily: token("--font-sans"),
      },
    });
    await document.fonts.ready;
    await mermaid.run();
    document.querySelectorAll("pre.mermaid svg").forEach((s) => {
      s.style.setProperty("--natural", s.viewBox.baseVal.width + "px");
      s.setAttribute("width", "100%");
      s.removeAttribute("height");
    });
  }
</script>
```

## Input as recessed well, auto-growing

- A field inside a card is a **recessed well**: `bg-muted` fill one rung below its card, hairline
  `border-input`, brightening on hover, `focus-visible:border-ring` on focus — visible at rest,
  never a ghost that only appears on hover.
- Free text of unpredictable length is an auto-growing textarea: `field-sizing-content` with a
  one-line min-height and a viewport-relative max, plus `wrap-anywhere` so an unbroken string wraps
  instead of widening the layout.
- Placeholders are ≤3 words ("add instruction…"); the full explanation goes in the tooltip. A long
  placeholder wraps and forces scrollbars in an empty field.

```tsx
<TableCell>
  {/* parent table uses table-fixed */}
  <Textarea
    placeholder="add instruction…"
    title="optional — blank uses the project's instruction template"
    className="max-h-[40vh] min-h-9 resize-y bg-muted py-1 font-mono text-xs wrap-anywhere hover:bg-muted/70 md:text-xs dark:bg-muted dark:hover:bg-muted/70"
  />
</TableCell>
```

`Textarea` comes from `shadcn add` (`@/components/ui/textarea`).
