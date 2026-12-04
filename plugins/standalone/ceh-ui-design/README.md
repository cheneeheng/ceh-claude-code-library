# ceh-ui-design

Visual design for any UI: a web app, a dashboard, or a standalone HTML page such as a report. Its
one skill settles the layout, hierarchy, navigation and states before any markup is written. On a
React app built with Vite it then sets the project up with shadcn's installer on the
[UI SDK](https://ui-sdk.dev/) base and builds from shadcn's components, styled with Tailwind on one
of two bundled themes, so the first pass already looks finished.
The design rules work with any framework, and the theme layer covers React on Vite only.

## Install

See [Getting started](../../../docs/GETTING_STARTED.md). The plugin needs nothing else installed.
It also arrives by itself with `ceh-ag-ui`, `ceh-competitor-analysis` and `ceh-web-frontend`, which
depend on it. A themed project also needs Node.js or Bun, a package manager (bun by default),
Tailwind CSS 4 and shadcn's CLI (4.24.0 or later), which the skill installs or runs in the
project.

## Skills

| Skill       | Say or type                                                                        | What it does                                                                                                                    |
| ----------- | ---------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| `design-ui` | "design the UI", "lay out this page", "polish this UI", `/ceh-ui-design:design-ui` | Makes the design decisions first, then builds the page from shadcn's components on the UI SDK base, on one of two shadcn themes |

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
  into Tailwind by one shared `global.css`. The project is set up with
  `shadcn init --base ui-sdk --preset nova`, and every component comes from `shadcn add`, shaped
  like shadcn's nova style. Only a component with a UI SDK part imports from `@ui-sdk/react`:
  sidebar and badge do, while table (plain table elements) and chart (on Recharts) do not. A component with no registry item (Data Table,
  Date Picker, Typography) is copied from shadcn's docs, and the skill tells you which ones were.
  A page with no build, such as a generated report, links `theme.css`
  and reads its variables in plain CSS.

The themes load their fonts from Google Fonts, so a page viewed offline falls back to system fonts.
UI SDK is in beta, so its API may still change.

### Packages and bun

- **shadcn's installer on the UI SDK base.** `shadcn init` installs UI SDK, `cn`, `lucide-react`
  and the `shadcn` package, writes `components.json`, and adds `shadcn/tailwind.css` to the entry
  CSS. The skill then puts the chosen theme over shadcn's neutral tokens and removes the Geist
  font `init` adds. Chosen on 2026-12-04, once shadcn 4.24.0 added the `ui-sdk` base.
- **bun in place of npm.** Every command the skill gives (`bun create vite`, `bun add`,
  `bunx shadcn`, `bun run`) uses bun. An existing project keeps the package manager its lockfile
  names.

### Testing the skill

To rerun the four `design-ui` tests, follow [docs/TESTING.md](docs/TESTING.md).

## Not this plugin

- The frontend code itself (SvelteKit or React, tests, accessibility): `ceh-web-frontend`.
- The words on the page (labels, empty states, error text): `ceh-usability`.

## Where its files live

The variants board goes to `.agents_workspace/product/design-variants/<surface>/`. The finished
page goes wherever the project keeps its UI, with `theme.css` and `global.css` beside its entry CSS.
