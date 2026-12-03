---
name: design-ui
description: >-
  Load this skill when making any frontend visual design decision: page or app-shell layout,
  navigation, hierarchy and spacing, a theme or brand, or a restyle. Trigger on "design the UI",
  "lay out this page", "make it look professional", "polish this UI".
disable-model-invocation: false
user-invocable: true
compatibility: >-
  The theme layer needs Node.js or Bun with a package manager (bun by default), React 19 and Vite,
  and network access to install Tailwind CSS 4 and UI SDK. Without them, or on any other framework,
  the design rules still apply and no theme is installed.
license: Apache-2.0
---

# Design the Frontend UI

Deliver a UI that is modern, intuitive, and coherent. Done when the review pass at the end of the
Rules passes.

## Procedure

Work in this order:

1. **Design pass** — answer the five questions below _before_ writing any markup.
2. **Theme** — on React on Vite, install one of the two bundled themes and build with UI SDK
   components and Tailwind on shadcn's tokens (_Theme layer_, end of this file). Never hand-roll
   colors or fonts.
3. **Build** — apply the _Rules_ below, core rules then _Finishing recipes_, consulting only the
   sections of `references/examples.md` that a rule names.
4. **Review pass** — run the checklist before calling the UI done.

Two failure modes produce almost all bad UI, and this file targets both:

- **Unexamined defaults** — everything centered, everything boxed, uniform spacing, no visual
  priority. The design pass and core rules force those decisions explicitly.
- **The primitive draft** — structurally correct but unfinished: default table styling, raw
  symbols for data, status as plain text, buttons floating in space. The finishing recipes close
  that gap on the first build, not after review.

### The design pass

Answer these five questions before any markup, one line each. State the answers in the
final reply only, per _Output_, so the choices are reviewable and a run with no human never pauses
for them:

1. **What kind of surface is this?** Data-dense tool, content/marketing page, focused single-task
   flow, metric overview, or a document read top to bottom (a plan, report, or spec). This
   classification drives every later choice.
2. **Which layout archetype fits?** (table below)
3. **What is the one primary action per view?** Everything else is visually subordinate. A
   document has none: the reader reads.
4. **Which theme?** (Theme layer below)
5. **What do empty, loading, and error look like?** Designed now, not retrofitted.

The user asks for options ("show me a few directions", "I can't picture it"), the design pass leaves
question 2 or 4 with two answers that both fit, or a flow's behavior is the open question: read
`references/examples.md` § Variants board and build the board before the real UI.

## Rules

### Layout

#### Pick one archetype per surface

| Archetype          | Use for                                               | Structure                                                                            |
| ------------------ | ----------------------------------------------------- | ------------------------------------------------------------------------------------ |
| **App shell**      | Data-dense tools, ≥6 nav destinations, daily-use apps | Fixed sidebar (nav) + scrollable content pane; topbar only for global search/account |
| **Top-nav**        | Content and marketing sites, ≤5 destinations          | Horizontal nav bar + full-width sections below                                       |
| **Focused flow**   | Auth, checkout, onboarding, wizards, single forms     | Single centered column, minimal or no nav, one action per step                       |
| **Dashboard grid** | Metric overviews, monitoring                          | App shell + card grid; cards sized by importance, not uniformly                      |
| **Document**       | Business plans, reports, specs read top to bottom     | One reading column + contents rail; no hero, no primary action, no calls to action   |

The surface kind (design-pass question 1) picks the archetype; the destination count only breaks a
tie between two that both fit. A plan or report is a Document even when it ships as a web page:
it is read, not sold or operated, so site furniture only gets between the reader and the text.

Do not mix archetypes on one surface. An app does not get a marketing hero; a login page does not
get a sidebar. An in-page contents rail (_Navigation_) is the Document's own navigation, and a long
page in another archetype may add one without becoming a second archetype.

#### Content width

- Prose: 65–75 characters per line (`max-width: 65ch`). Never let body text span a wide viewport.
- Forms: 480–640px column, labels above inputs. Full-width forms read as broken.
- Data tables: may use the full content pane — density is the point.
- Page content in an app shell: cap around 1200–1400px and left-align within the pane; do not
  stretch to fill a 4K monitor.
- A Document with diagrams: one column, capped around 1100px, holds the title, headings, prose, and
  diagram panels, all ending on the same right edge. This overrides the prose cap above. A narrower
  text column above 1100px panels was rejected on sight as sloppy, so keep the paragraphs short
  instead.

#### Alignment and spacing rhythm

- Pick one alignment axis and keep it: **left-align** text-heavy and app UIs. Center only focused
  flows and marketing heroes. Centered body text is the single most common generic-AI tell.
- Proximity encodes relationship: space **within** a group must be visibly smaller than space
  **between** groups. Section gaps run 2–4× element gaps. If all gaps are equal, the page has no
  structure regardless of how many boxes it has.
- Use only Tailwind's spacing scale (4px steps). No arbitrary values such as `p-[13px]`.
- One gutter width per page. Elements that are conceptually aligned must be pixel-aligned.

#### Responsive behavior

Decide the mobile form of the archetype up front: sidebar collapses to a drawer or bottom tab bar
(pick one, not both); top-nav collapses to a menu button, a `<details>` and `<summary>` on a page
with no JavaScript; dashboard grids stack to one column in
card-importance order; tables wrap their cells first, and only a table whose wrapped cells still
cannot fit reflows to key-value cards or, last, scrolls inside its own container — never squash
columns (see _Humanized tables_).

### Hierarchy

- **One primary action per view.** Exactly one default (filled) button; everything else outline,
  ghost, or link. Two primary buttons means no decision was made.
- **Three visible levels max.** Encode importance with size + weight + color _together_
  (large/bold/`text-foreground` → medium/medium/`text-foreground` →
  small/regular/`text-muted-foreground`). More levels than three and the eye ranks nothing.
- **Max ~4 type sizes per view** from Tailwind's type scale. Needing a fifth means the hierarchy is
  wrong, not the scale.
- **Boxes are not structure.** Use whitespace and alignment first, a border rule second, a card
  last. A card groups a set of _peer_ items that need separation from other sets — it is not a
  default wrapper. **Never nest cards in cards.** If everything is in a box, nothing is grouped.

#### When a page title appears — and when it doesn't

- Show a title (`h1`) when the page has an identity beyond its nav label: an entity name
  ("Invoice #1042"), a scope ("Settings — Billing"), or content the user navigated into.
- Skip the standalone title when it would only repeat the active nav item with zero added
  information — in an app shell, the highlighted nav item already says "Dashboard"; a lone
  "Dashboard" `h1` under it is noise. Either add value (count, date range, status) or drop it and
  promote the content — in app shells, the eyebrow-above-panel header (_Finishing recipes_) is the
  usual replacement.
- Focused flows title the _task_, not the app: "Create your account", not "Signup Page".
- Standard header anatomy when a title exists: optional eyebrow (uppercase micro-label for
  category/context) → title → one-line description → header-level actions right-aligned on the same
  row. One `h1` per page, always.

### Navigation

- **Placement follows the archetype:** sidebar for app shells (vertical scan, scales past 5 items),
  top bar for content sites, **tabs** only for peer views of the _same_ object or section (they
  switch content in place, never navigate away), **breadcrumbs** only when hierarchy is ≥3 levels
  deep.
- **Order by frequency of use**, never alphabetically. The most-used destination sits first/top;
  Settings, account, and sign-out go last (sidebar bottom or top-bar far right).
- **Max 7 top-level items.** Beyond that, group under labeled sections (sidebar) or consolidate:
  past about seven, users scan the list instead of finding the item.
- **The active location must be visibly marked:** the current nav item takes
  `bg-sidebar-accent text-sidebar-accent-foreground` and `aria-current="page"`. A user should know
  where they are from the nav alone. A page with no JavaScript writes both into each page's markup.
- Icons in nav are optional; if used, every item gets one (no partial icon rows) and each icon is
  paired with its text label. Icon-only nav requires an established, unambiguous icon set.

#### In-page contents

A long single document (report, spec, docs page) lists its own sections. Those links scroll, they
do not navigate, so the frequency-order and max-7 rules above do not apply.

- **Show it** when the page has ≥4 `h2` sections or runs past ~3 screens.
- **A Document gets a contents rail.** Its headings go below `h2`, and a top bar cannot carry
  nested levels.
- **On a Top-nav content page, the top bar comes first.** A page with ≤5 sections and no
  subheadings puts its section links in the top bar, and that is its whole navigation. More than
  that, or a top bar already full of site destinations, gets a rail. In an app shell the rail is
  the only option.
- **Rail placement:** sticky beside the content on wide screens, on the right when a sidebar
  already holds the left. On narrow screens it becomes a static list above the first section,
  never a horizontal scroller.
- **Document order, h2 to h6.** Link every heading from `h2` to `h6` with its heading text, each
  level indented one step further than its parent. Markdown renders all five levels, and a reader
  jumps to a subsection as often as to a chapter.
- **Mark the section in view** with the active nav item's style plus `aria-current="location"`,
  driven by an `IntersectionObserver` on the sections. The URL cannot say where the reader is. A
  page with no JavaScript leaves this marking out, and the reply says so.
- **Offset jumps:** with any sticky header, set `scroll-padding-top` to its height so a jumped-to
  heading never lands under it.

### Color and depth

- **Neutral-dominant:** roughly 90% of any view is `background`, `card`, `muted`, `foreground` and
  `border`. The brand hue lives only in `--primary`, reserved for the primary action,
  active/selected states, and focus — that scarcity is what makes it read as "the important thing".
  shadcn's `--secondary` and `--accent` are neutral surfaces, never the brand.
- **Colour carries meaning only through `destructive`.** Use it when something _is_ destructive or
  failed. Success and warning take no colour of their own: the word carries them ("1 succeeded"),
  with a badge variant and an icon. Never colour for decoration or variety.
- **One depth language, nova's.** Borders and rings as the nova shape table sets them, no shadow
  beyond it. Do not add a border and a shadow and a background tint to the same element.
- **Layer the page with surfaces:** `bg-background` for the page, `bg-sidebar` for chrome (sidebar,
  topbar), `bg-card` with a border or `ring-1 ring-foreground/10` for cards, `bg-muted` for recessed
  wells. In light mode `--background` and `--card` are both white, so a card is told apart by its
  border, never by its fill. When chrome, toolbar, and content all share one surface they blend
  into a single slab.
- Data-viz uses `--chart-1` to `--chart-5` in order; do not invent chart colors.

### States: design the unhappy paths first

Every list, table, and detail view ships with all four states designed:

- **Empty:** not a blank pane — one line of what belongs here plus the primary action to create it.
  First-run empty states are the highest-leverage screen in an app; give them the header anatomy
  (title, one-liner, action).
- **Loading:** skeleton blocks that mirror the real layout for anything structural; a spinner only
  for sub-second, in-place waits (button click). Never a full-page spinner for a partial update.
- **Error:** what happened + what the user can do (retry, go back), in place, in `text-destructive`.
  Never a raw error string as the whole view.
- **Overflow:** long names truncate with ellipsis + title/tooltip; tables cap visible rows and
  paginate; numbers use tabular figures (`tabular-nums`) so columns align.

### Density

Match density to usage frequency: tools someone uses all day run dense (32–36px table rows,
`text-xs` to `text-sm` in tables, compact `p-2` to `p-3` padding); occasional consumer flows run
airy (`py-8` and up between sections, larger type). Choose once per surface and apply consistently
— mixed density inside one view reads as broken.

### Finishing recipes

The core rules make a UI _correct_; these recipes make it _finished_. Apply them on the first
build. In page order: the command dock (global state), section headers, then how data is displayed
(tables, lifecycle colors, monograms, stat blocks, diagrams), then controls and motion. Worked markup
for tables and diagrams lives in `references/examples.md`.

A recipe that applies only when its component is present lives there too. Read only the section
named, when its condition holds:

- App-wide state exists (a current run, round, or selection) with one primary action on it:
  `references/examples.md` § Command dock.
- A domain state machine exists (draft → running → review → done): `references/examples.md` §
  Lifecycle stepper.
- Entity cards or rows need a visual identity: `references/examples.md` § Identity monogram.
- A field sits inside a card, or takes free text of unpredictable length: `references/examples.md` §
  Input as recessed well.

#### Section headers — eyebrow above the panel

- Label every list, table, and grid section with an uppercase eyebrow plus count (`PROJECTS · 2`)
  and a one-line muted caption explaining what the section is. The eyebrow is
  `text-xs font-medium uppercase tracking-wide text-muted-foreground`. On a page without Tailwind,
  write the same in plain CSS: `font-size: 0.75rem; font-weight: 500; text-transform: uppercase;`
  `letter-spacing: 0.025em; color: var(--muted-foreground)`.
- The header sits on the page **above** the panel — never inside the card.
- Use the same vocabulary on every view (`PROJECTS`, `QUEUED ORDERS`, `ROUND HISTORY`) so the
  pages read as one system. This replaces the redundant page title.

#### Humanized tables

Default table styling is the strongest primitive tell. Every data table gets this treatment:

- **Frame it:** shadcn's `Table` sits alone in a card; its eyebrow header sits above the card.
- **Cells read as words, not symbols:** "Round 2", not a `#` column with a bare integer; outcomes
  as words ("1 succeeded", and "2 failed" in `text-destructive`).
- **Show only what happened:** a red zero is noise — omit zero counts, use an em dash when
  nothing ran.
- **Status is shadcn's `Badge`** in one of its variants (default, secondary, outline,
  destructive), with the lifecycle colour from its stage, never plain text and never a pill of your
  own.
- Numbers use `tabular-nums`; rows get a `hover:bg-muted/50` wash and pointer; rows that navigate
  are keyboard operable (`tabindex="0"` + Enter); the last row drops its separator.
- **Highlight the semantically current row, not the first row:** key the highlight to state
  ("the open one") so it retires when the state closes: `bg-muted` on the row and
  `border-l-2 border-primary` on its first cell.
- Any table containing form fields uses `table-fixed` so content cannot renegotiate column widths.
- **Wrap before scrolling:** cells wrap (`wrap-anywhere`, and drop shadcn's `whitespace-nowrap` on
  a column that holds sentences), so a wide table fits its column. Give a `Badge` with long text
  inside a cell `whitespace-normal`, because one long label that does not wrap forces the whole
  table to scroll. Scroll the table's own container only when wrapped cells still cannot fit, as
  with a wide table on a phone.
- **On a page without Tailwind,** apply the same rules in plain CSS on `theme.css`'s variables: a
  plain `<table>` in a panel with `background: var(--card)`, `border: 1px solid var(--border)`
  and `border-radius: var(--radius)`, and a status as a `<span>` styled like the badge variant
  (`background: var(--secondary)`, or `var(--destructive)` for a failure).

#### Stat blocks

- Summary numbers are stats, not sentences: the value at stat size (`text-3xl`, `tabular-nums`)
  over a tiny muted label, an eyebrow above the group.
- `text-destructive` on the value only when it carries a failure, and only when nonzero.
- A stat block that navigates is one quiet link — no underline; tint the eyebrow on hover.

#### Diagrams

Diagrams are Mermaid, each in a plain panel beside the text it illustrates. A diagram can render
without an error and still be unreadable:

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

On a page that renders Mermaid itself:

- Pass `flowchart: { wrappingWidth: 200 }` to `mermaid.initialize`. Mermaid 12 wraps node labels at
  120px, so flowcharts render as tall, narrow boxes; a larger value scales wide diagrams down until
  the text is too small to read.
- `await document.fonts.ready` before `mermaid.run()`, so labels are measured in the web font, not
  the fallback.
- Give every diagram the same fit rule, never a cutoff that treats some differently: fit its panel,
  do not grow past natural size, and do not draw labels below 12px. Past that, the panel scrolls
  on screen and the diagram scales to one page in print (worked markup in `references/examples.md`).
- Past about 9 nodes or 12 edges, split the diagram into an overview and a detail before fitting it,
  or use a table if the relationships are only pairs. A bigger diagram shrinks until it is unreadable.
- Measure each diagram's natural width against the column. Flowchart, sequence, and state labels are
  16px, so a diagram past the panel width divided by 11/16, about 1550px in a 1100px column, cannot
  fit readably. Break long labels with `<br/>`, then turn the flow top to bottom, then split it at a
  natural pause. Check after a split that no node or edge was lost. `xychart-beta` labels start at
  14px and `gantt` labels at 10px, so check those two by eye.
- Put the panel's scroller inside any `overflow: hidden` card, or the diagram clips with no scrollbar.

#### Micro-interactions

Exactly one small motion per interactive element, using Tailwind's `duration-*` and `ease-*`
utilities: affordances (the monogram `→`) slide in on hover/focus; state changes transition color
rather than snapping. Never animate more than one property group per element, and never decorate
static content with motion.

#### Motion

Motion explains a change: where an element came from, where it went, or that the app heard the
input. Motion that explains nothing is decoration, and it gets cut.

- **Pick the duration by distance and size:** `duration-150` for hover, press, and color changes;
  `duration-200` for an element entering, expanding, or a menu opening; `duration-300` for an
  overlay, drawer, or route change. Nothing in product UI runs longer.
- **Pick the easing by direction.** Entering or settling uses `ease-out`, so it starts fast and
  lands soft. Moving between two on-screen positions uses `ease-in-out`. An exit runs at the next
  shorter duration than its enter, because the user has already moved on.
- **Keep the layout still.** Content that appears pushes nothing that the user is reading or about
  to click: reserve its space or overlay it.
- **Show progress, not suspense.** A skeleton or shadcn's `Spinner` after about 300 ms of waiting;
  no entrance animation on page load, no staggered list reveals, no looping motion outside a
  loading state.
- **Reduced motion covers every motion.** Give each CSS transition and animation a
  `motion-reduce:` override (`motion-reduce:transition-none`, `motion-reduce:animate-none`). Motion
  driven from script (the Web Animations API, a motion library, a scroll handler) checks
  `matchMedia('(prefers-reduced-motion: reduce)')` itself and swaps the movement for an instant
  change or a fade.

### Anti-patterns — reject on sight

- Gradient hero / glassmorphism on an app surface, or on every page of a content site.
- Emoji as icons or bullet decoration in product UI.
- Brand color as background wash for entire sections "to add visual interest".
- A state machine rendered as plain text when its stages are known.
- OS-default scrollbars inside a themed surface. Theme scrollbars app-wide:
  `scrollbar-width: thin` with `scrollbar-color: var(--input) transparent` — the OS-default chunky
  scrollbar breaks any polished surface it appears on.

### Review pass

Before calling the UI done, verify the items below. With no browser in the session, judge items 1
to 3 from the code, and name each in the reply as unchecked on screen.

1. **Squint test:** blur your mental view — does the primary action and the page's structure still
   read? If it's a uniform gray blur, hierarchy failed.
2. **Alignment audit:** every element sits on the grid; one gutter; no accidental center/left mix.
3. **Spacing audit:** within-group < between-group everywhere; only Tailwind's spacing scale, no
   arbitrary values.
4. **One primary action** per view; active nav state visible; title rule applied.
5. **State coverage:** empty, loading, error, overflow all handled.
6. **Token compliance:** no hex value, no colour variable this build defined outside `theme.css`,
   no arbitrary colour or font size. Every colour is a token utility (`bg-primary`,
   `text-muted-foreground`), or, on a page without Tailwind, a `var(--<token>)` from `theme.css`
   or from the project's own existing tokens. The one colour that is not a token is nova's
   overlay, `bg-black/10` (`rgb(0 0 0 / 0.1)` in plain CSS). A px value is
   allowed for a fixed component dimension the scale does not cover (a stepper node, a monogram
   tile, a content-column cap).
7. **Finish audit:** surfaces distinct (chrome vs cards vs recessed wells); table cells read as
   words with lifecycle colors consistent across every representation; section eyebrows share one
   vocabulary; global state and its action appear exactly once.
8. **Theme audit:** `theme.css` and `global.css` installed whole, per Install, with the theme's
   fonts, or, on a page with no theme layer and no styles of its own, `theme.css` alone, whole and
   linked, per _Which projects take it_; a light/dark switch per _Dark mode_; every interactive
   component from UI SDK, and every component UI SDK lacks from shadcn's nova source with its
   source named to the user; a contents list where In-page contents calls for
   one; for a Mermaid page, `document.fonts.ready` awaited and every diagram measured. A `less-code`
   comment is no exemption: the theme is the shortcut, and a partial copy of it is the drift
   Install warns about.

### Theme layer

The theme layer is UI SDK components for behaviour, styled the shadcn way: Tailwind utilities on
shadcn's colour and font tokens, shaped like shadcn's nova style. The theme files hold only the
tokens, so the whole app re-themes from one file.

#### Which projects take it

Take the first that holds:

1. A new project, or none yet: React on Vite. When the user asks for another framework, no theme
   layer, as in 3.
2. An existing project whose `package.json` depends on `react` and `vite`: the theme layer.
3. Any other existing project (Astro, SvelteKit, Next.js, a static HTML page): no theme layer. The
   rest of the rules still apply, built on the project's own styles. SvelteKit also has a
   `vite.config`, which is why 2 reads `package.json` for `react`. A page with no styles of its
   own, such as a plain HTML page, or a page a calling skill renders without a build, copies one
   bundled `references/<theme>/theme.css` beside it, links it, and uses its variables in plain CSS
   (`var(--primary)`). That is still no theme layer, which means Tailwind with UI SDK and both
   theme files.

#### Choose

| Theme         | Feel                                      | Type                                       | Palette                                       |
| ------------- | ----------------------------------------- | ------------------------------------------ | --------------------------------------------- |
| **Meridian**  | Restrained mainstream SaaS, calm neutrals | Inter · JetBrains Mono                     | Cool-gray neutrals, blue primary              |
| **Tidewater** | Editorial / boutique, serif headings      | Fraunces · Hanken Grotesk · JetBrains Mono | Mint sidebar and muted surfaces, teal primary |

Ask the user to pick one unless they already named one. With no human to answer, take Meridian,
the neutral default, and say so. Both define the same shadcn tokens, so the choice is look and
feel: swap later by replacing `theme.css`.

#### Install

`<pm>` below is `bun`: an existing project keeps its own package manager, read from its lockfile,
and `bun` is the default when it has none.

| Step                         | React on Vite                                                                                                                                                                                                                                                                                                                                                                                                             |
| ---------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| New project                  | `bun create vite <name> --template react-ts --no-interactive`, then `bun install`. When the project folder already exists and is empty, run it inside that folder with `.` as the name: `bun create vite . --template react-ts --no-interactive`                                                                                                                                                                          |
| Tailwind                     | `bun add tailwindcss @tailwindcss/vite`, and `tailwindcss()` from `@tailwindcss/vite` in `vite.config.ts` `plugins`                                                                                                                                                                                                                                                                                                       |
| UI SDK                       | `bun add @ui-sdk/react @ui-sdk/core` (needs React 19). Do not import `@ui-sdk/core/web.css`: its default look fights the nova shapes                                                                                                                                                                                                                                                                                      |
| Global CSS, new project      | copy `references/global.css` to `src/global.css`, change `main.tsx`'s `import './index.css'` to `import './global.css'`, delete `src/index.css`, and delete `src/App.css` and its import, so no template style fights the theme                                                                                                                                                                                           |
| Global CSS, existing project | keep the entry CSS. Add `@import "./theme.css";` as its first line. When it has no `@import "tailwindcss"`, add the rest of `global.css` below its first line. When it already has Tailwind, add only the `@custom-variant`, `:root { --radius }`, `@theme` and `@layer base` blocks it lacks. When it already holds shadcn's `:root` and `.dark` token blocks, delete them, because `theme.css` now defines those tokens |
| Theme                        | copy `references/<theme>/theme.css` beside the global CSS, as `theme.css`                                                                                                                                                                                                                                                                                                                                                 |
| Dark mode                    | toggle `.dark` on `<html>` from a light/dark switch, per _Dark mode_ below                                                                                                                                                                                                                                                                                                                                                |

`global.css` imports `theme.css` first, so the theme's web-font import lands above Tailwind, then
wires each token into a Tailwind colour (`bg-primary`, `text-muted-foreground`, `bg-chart-1`),
sets shadcn's radius scale, and gives `body` the background, foreground and `font-sans`, and `h1`
to `h6` `font-heading`, so Tidewater's Fraunces headings need no class.

#### Dark mode

Every UI gets a light/dark switch, because both themes carry a dark set and a reader picks it.

- **React on Vite:** shadcn's Vite `ThemeProvider` pattern: light, dark and system, kept in
  `localStorage`, toggling `.dark` on `<html>`, with the switch a UI SDK `Menu` or button.
- **A page with no JavaScript:** no switch. Dark mode follows the system setting through one
  inline script of about four lines in `<head>`, its only script, toggling `.dark` from
  `matchMedia("(prefers-color-scheme: dark)")` and listening for changes. The reply says there is
  no switch.
- **Any other existing project (rule 3):** a switch with the project's own controls only when its
  styles already define dark colours. Otherwise the reply says the project has no dark mode.

#### The nova shape table

Our own edit on top of shadcn: nova's shapes, taken from shadcn's `style-nova.css`, for styling UI
SDK's parts. A copied shadcn file already carries them.

| Part      | Shape                                                                                                                                                                                |
| --------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Button    | `h-8 rounded-lg px-2.5 text-sm font-medium`; variants default (`bg-primary text-primary-foreground`, one per view), outline, secondary, ghost, destructive, link; size `sm` is `h-7` |
| Input     | `h-8 rounded-lg border border-input bg-transparent px-2.5`, no shadow                                                                                                                |
| Focus     | `focus-visible:ring-3 focus-visible:ring-ring/50 focus-visible:border-ring` on every focusable part                                                                                  |
| Card      | `rounded-xl bg-card ring-1 ring-foreground/10`, 16px (`p-4`) padding, footer `bg-muted/50`                                                                                           |
| Dialog    | 16px padding, 384px wide (`max-w-sm`), overlay `bg-black/10`                                                                                                                         |
| Menu      | `rounded-lg`, items `px-1.5 py-1`                                                                                                                                                    |
| Slider    | track 4px (`h-1`), thumb 12px round (`size-3 rounded-full`)                                                                                                                          |
| Accordion | rows `py-2.5`                                                                                                                                                                        |

Style each UI SDK part through its `data-slot` and state attributes (`data-pending`,
`data-checked`, `data-open`, and the others its docs list), with Tailwind utilities on the tokens,
to the table's shapes.

#### Build rules

- **UI SDK for every interactive component it has.** Import each from `@ui-sdk/react/<name>`.
  Its API and parts are in the installed package, not to be guessed:
  `node_modules/@ui-sdk/react/docs/llms.txt` holds the conventions every part shares and indexes
  the components, and `docs/components/<name>.md` beside it holds each component's API. Read the
  page of every component you use.
- **Not in UI SDK: take shadcn's nova source and tell the user.** A component the design needs that
  is not in UI SDK comes from shadcn's base-nova source file, per _Copied shadcn file_ below. Tell
  the user, naming the component, that UI SDK does not have it yet, and where it came from:
  "shadcn's source", or "shadcn's source with swapped imports" when one of its imports was swapped
  for a UI SDK part. For a component neither has, UI SDK's own `ui-sdk` agent skill
  guides building it on `@ui-sdk/core`. Its page gives `npx skills@latest add vercel-labs/ui
--skill ui-sdk`; the bun form, `bunx skills@latest add vercel-labs/ui --skill ui-sdk`, is
  unverified.
- **Tailwind utilities on the tokens for everything else.** Never a hex value, never a new colour
  variable, never an arbitrary colour.
- **Nova only.** Every other shadcn style is unsupported.

The components UI SDK lacks, from shadcn's list (each triggers the notice above):

- **No behaviour, shadcn's source as is (19):** Alert, Aspect Ratio, Attachment, Badge,
  Breadcrumb, Bubble, Button Group, Card, Empty, Input Group, Item, Kbd, Marker, Message, Native
  Select, Skeleton, Spinner, Table, Typography.
- **With a separate package (5):** Chart (`recharts`), Code Block (`shiki`), Data Table
  (`@tanstack/react-table`), Message Scroller and Questionnaire (`@shadcn/react`).
- **Needing Radix or Base UI (3):** Sidebar (swap its sheet for UI SDK's `Drawer` and its tooltip
  for `Tooltip`) and Trace (swap its collapsible for `Collapsible`). Direction is not offered: it
  only provides right-to-left support to Radix and Base UI components, and this layer uses neither.

UI SDK names some shadcn components differently: Context Menu and Dropdown Menu are `Menu`, Input
OTP is `OTP Input`, Radio Group is `Radio`, Sheet is `Drawer`, Sonner is `Toast`, Toggle Group is
`Segmented Control`.

#### Copied shadcn file

shadcn's installer is never run. For each component:

1. Fetch `https://ui.shadcn.com/r/styles/base-nova/<name>.json` (lowercase, hyphenated: `button-group`).
   Data Table and Typography have no registry item: copy them from their docs page,
   `https://ui.shadcn.com/docs/components/<name>`.
2. Write each entry of `files[]` from its `content`: a component to `src/components/ui/<file>`, a
   hook to `src/hooks/<file>`.
3. Rewrite the imports the registry leaves for its installer: `@/registry/base-nova/ui/<x>` to
   `./<x>`, `@/registry/base-nova/hooks/<x>` to `../../hooks/<x>`, and `IconPlaceholder` to the
   `lucide-react` icon its `lucide="..."` attribute names. Then delete the `IconPlaceholder` import
   line and import each icon from `lucide-react`.
4. Each `registryDependencies` entry: a component UI SDK has (button, input, textarea, separator,
   sheet, tooltip, collapsible) is swapped for UI SDK's part, so a project never holds two Buttons.
   One UI SDK lacks is copied the same way. The parts' APIs differ, so check each swapped part
   against its `docs/components/<name>.md`. In Sidebar the swap changes this, or the build fails:
   - `Sheet` becomes `Drawer` with `side` on the `Drawer` root, and `SheetContent` becomes
     `DrawerContent` with a `DrawerBackdrop` before it, styled `bg-black/10`.
   - The sheet header becomes a `<div className="sr-only">` holding `DrawerTitle` and
     `DrawerDescription`.
   - `TooltipProvider` is dropped: UI SDK has no providers.
   - `SidebarTrigger` passes no `variant` or `size` to UI SDK's `Button`: write the nova classes
     from the shape table instead. Its `onClick` forwards every argument,
     `onClick={(...args) => { onClick?.(...args); toggleSidebar() }}`, because UI SDK's handler
     takes more than the event (`TS2554` otherwise).
5. Install every package the file imports, not only the item's `dependencies`, which can miss some
   (`class-variance-authority` in Badge): the npm package `cn` always, the class-name helper every
   file imports. Give every `animate-*` class in a copied file its `motion-reduce:animate-none`
   (Skeleton's `animate-pulse` ships without it), per _Motion_.
   For Attachment, Badge, Breadcrumb, Bubble, Button Group, Item, Marker or Sidebar also
   `@base-ui/react`, which they import only for the helper behind their `render` prop. For
   Attachment, Button Group, Code Block, Message Scroller, Questionnaire, Sidebar or Trace also
   `bun add -d shadcn` and `@import "shadcn/tailwind.css";` below `@import "tailwindcss";` in the
   global CSS: it holds the variants and utilities those files use (`data-horizontal:`,
   `scroll-fade-*`, `shimmer`), and `shadcn`'s CLI is never run.

Accessibility comes with UI SDK's parts and the focus ring above. Keep semantic HTML (`<button>`,
`<nav>`, `<main>`) — see `ceh-web-frontend:make-ui-accessible` when that plugin is installed.

## Output

The built UI in the project's own files, with the chosen theme's `theme.css` and `global.css`
installed whole on React on Vite. Done when every item of the review pass holds. The session's
output style sets the reply's shape: whatever it puts first, such as a summary list, comes first,
and the five design-pass answers open the body right after it, one labeled line each (Surface,
Layout, Primary action, Theme, States). Then one line "Not in UI SDK:" listing each component
taken from shadcn's source with where it came from ("shadcn's source" or "shadcn's source with
swapped imports"), "none" when every component came from UI SDK, or "no theme layer (<reason>)",
such as "Not in UI SDK: no theme layer (plain HTML page)"; with no human present the line still
goes in the reply. Then name any review-pass item that does not hold, with the reason.
