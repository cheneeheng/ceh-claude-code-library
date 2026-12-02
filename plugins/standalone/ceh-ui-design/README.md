# ceh-ui-design

Visual design for any UI: a web app, a dashboard, or a standalone HTML page such as a report. Its
one skill settles the layout, hierarchy, navigation and states before any markup is written. On a
React app built with Vite it then builds from [UI SDK](https://ui-sdk.dev/) components, styled the
shadcn way with Tailwind on one of two bundled themes, so the first pass already looks finished.
The design rules work with any framework, and the theme layer covers React on Vite only.

## Install

See [Getting started](../../../docs/GETTING_STARTED.md). The plugin needs nothing else installed.
It also arrives by itself with `ceh-ag-ui`, `ceh-competitor-analysis` and `ceh-web-frontend`, which
depend on it. A themed project also needs Node.js or Bun, a package manager (bun by default),
Tailwind CSS 4 and UI SDK, which the skill installs into the project.

## Skills

| Skill       | Say or type                                                                        | What it does                                                                                              |
| ----------- | ---------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| `design-ui` | "design the UI", "lay out this page", "polish this UI", `/ceh-ui-design:design-ui` | Makes the design decisions first, then builds the page from UI SDK components on one of two shadcn themes |

## Agents

This plugin has no agents.

## Hooks

This plugin has no hooks.

## Settings

This plugin reads no settings.

## How it works

What `design-ui` decides and builds:

- **Layout:** a page archetype, including a Document archetype for plans and reports.
- **Reading order:** hierarchy, density, where the navigation sits, and in-page contents.
- **States:** what the page shows when it is empty, loading, or failed.
- **Options:** a variants board, throwaway HTML pages that each differ on one design answer, so
  you can pick by looking.
- **Finish:** a command dock, readable tables, lifecycle steppers, and Mermaid diagrams.
- **Theme:** Meridian or Tidewater, each a `theme.css` of shadcn's colour and font tokens, wired
  into Tailwind by one shared `global.css`. Components come from UI SDK, shaped like shadcn's nova
  style. A component UI SDK does not have yet comes from shadcn's own source file, and the skill
  tells you which ones did. A page with no build, such as a generated report, links `theme.css`
  and reads its variables in plain CSS.

The themes load their fonts from Google Fonts, so a page viewed offline falls back to system fonts.
UI SDK is in beta, so its API may still change.

### Packages and bun

Three choices the user made on 2026-12-02, kept here so they are remembered:

- **`@base-ui/react` for one helper only.** Eight shadcn files the skill copies (Attachment, Badge,
  Breadcrumb, Bubble, Button Group, Item, Marker, Sidebar) import Base UI's helper for their
  `render` prop. The project installs `@base-ui/react` for that helper alone, so shadcn's files stay
  unchanged. No Base UI component runs.
- **The `shadcn` package for `shadcn/tailwind.css`, its installer never run.** Seven copied files
  (Attachment, Button Group, Code Block, Message Scroller, Questionnaire, Sidebar, Trace) use
  variants and utilities that only `shadcn/tailwind.css` defines. The project installs `shadcn` as
  a dev dependency and imports that file, the way shadcn's manual install does, and never runs
  shadcn's CLI.
- **bun in place of npm.** Every command the skill gives (`bun create vite`, `bun add`,
  `bun install`, `bun run`) uses bun. An existing project keeps the package manager its lockfile
  names.

Both packages are installed only when one of those files is copied.

### Testing the skill

To rerun the four `design-ui` tests, follow [docs/TESTING.md](docs/TESTING.md).

## Not this plugin

- The frontend code itself (SvelteKit or React, tests, accessibility): `ceh-web-frontend`.
- The words on the page (labels, empty states, error text): `ceh-usability-audit`.

## Where its files live

The variants board goes to `.agents_workspace/product/design-variants/<surface>/`. The finished
page goes wherever the project keeps its UI, with `theme.css` and `global.css` beside its entry CSS.
