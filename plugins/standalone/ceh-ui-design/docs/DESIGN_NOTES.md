# ceh-ui-design design notes

Maintainer detail moved out of the plugin README on 2026-11-24, when the README was rewritten for
the person installing the plugin. The site does not publish this file.

## Why the skill lives here

The skill's design rules are framework-agnostic: layout, hierarchy, navigation, states and review
hold on any stack. Its theme layer is not, and covers React on Vite only (see below). It moved here
from `ceh-web-frontend` so that plugins which render HTML without a frontend stack, such as
`ceh-competitor-analysis`, can depend on it alone.

## Why UI SDK with shadcn styling

The user's choice on 2026-12-01: "build using ui-sdk with shadcn styling". UI SDK supplies
behaviour, shadcn supplies the tokens, the token wiring and the nova shapes, and Tailwind classes
join the two. The user then chose "UI SDK for every interactive component it has, plain HTML for
the rest, all styled with Tailwind on shadcn's tokens to nova's shapes, with no shadcn installer
and no shadcn components", and on 2026-12-02 replaced "plain HTML for the rest" with shadcn's own
source files for the components UI SDK lacks.

What UI SDK is, as read on 2026-12-01:

- "A library of behaviors for agents to build and drive the next generation of user interfaces",
  under the vercel-labs GitHub org, Apache-2.0, in beta: "some APIs may still change"
  ([ui-sdk.dev](https://ui-sdk.dev/), github.com/vercel-labs/ui README). The npm registry listed
  `0.1.0-beta.23` on 2026-12-02.
- `@ui-sdk/react` with `@ui-sdk/core` as a peer, imported per component
  (`@ui-sdk/react/button`), needing React 19
  ([/docs/react/installation](https://ui-sdk.dev/docs/react/installation)).
- 55 unstyled React components ([/docs/react/components](https://ui-sdk.dev/docs/react/components)).
- Styled per part "from its data-slot and the attributes its state sets, with CSS or Tailwind"
  ([/docs/core/kernel/style-a-component](https://ui-sdk.dev/docs/core/kernel/style-a-component)).
  An optional default look, `@ui-sdk/core/web.css`, is not used: it would fight the nova shapes.
- No page read mentions shadcn, its CLI, its registry or `components.json`.
- The installed package carries its agent docs at `node_modules/@ui-sdk/react/docs/llms.txt`, and
  the `ui-sdk` agent skill installs with `npx skills@latest add vercel-labs/ui --skill ui-sdk`
  ([/docs/agents/skills](https://ui-sdk.dev/docs/agents/skills)).

27 of shadcn's 67 components are not in UI SDK. The comparison, made on 2026-12-02 from
ui.shadcn.com/docs/components and ui-sdk.dev/docs/react/components, is in the build plan named
under "Where the theme source lives".

This section is the history of the route up to 2026-12-04. The next section replaced its
no-installer choice.

## Why shadcn's installer with the ui-sdk base (2026-12-04)

shadcn 4.24.0, published on 2026-12-03, added UI SDK as a base, so the skill now runs shadcn's
installer. This reverses the user's 2026-12-01 choice of "no shadcn installer and no shadcn
components", made when shadcn had no UI SDK base. On 2026-12-04 the user answered "1" to "Yes: w50
writes a plan for the switch, reviewed before any edit to the skill", and "1" to "`bun create
vite`, then Tailwind and the alias, then `shadcn init`: one route for new and existing projects".

The evidence, as read and run on 2026-12-04:

- The [shadcn@4.24.0 release](https://github.com/shadcn-ui/ui/releases) and `packages/shadcn/CHANGELOG.md`
  in that repo say: "Add UI SDK as a base option (`ui-sdk`) for `init`, `add` and presets".
  `bunx shadcn@4.24.0 init --help` lists `-b, --base <base>` with `(base, radix, aria, ui-sdk)`,
  as does the repo's [CLI reference](https://github.com/shadcn-ui/ui/blob/main/skills/shadcn/cli.md).
  [ui.shadcn.com/docs/cli](https://ui.shadcn.com/docs/cli) still listed only `base, radix, aria`
  that day.
- Of the 66 components on [ui.shadcn.com/docs/components](https://ui.shadcn.com/docs/components),
  all but four have a `ui-sdk-nova` registry item at
  `https://ui.shadcn.com/r/styles/ui-sdk-nova/<name>.json`. Data Table, Date Picker, Direction and
  Typography have none. The fetched items import UI SDK, not Base UI or Radix, and take their
  render-prop helper from `@ui-sdk/react/primitive`.
- On a fresh `bun create vite` app, `init` fails until Tailwind and the `@/` alias are in place.
  After that, `init --base ui-sdk --preset nova`, `shadcn add button sidebar badge card table chart`
  and `bun run build` all pass with Meridian's `theme.css` and `global.css` over init's tokens, on
  a new project and on an existing one that keeps a rule of its own (bun 1.3.14, Windows). The
  probe and setup scripts and their output are in the workspace experiment folder
  `.agents_workspace/experiment/20261204-101256-<session-id>-design-ui-shadcn-init/`.

Not tested: Linux and macOS, the app in a browser, `shadcn add` beyond those six components, and
copying Data Table, Date Picker or Typography from their docs pages.

## Why nova

Nova is the only style supported, so one shape language holds across every UI the skill builds. The
skill holds no shape table of its own. Nova's shapes come from shadcn's
`registry/styles/style-nova.css`, as read by the token port: button 32px high and `rounded-lg`, input 32px, a 3px focus ring at
`ring/50`, card `rounded-xl` with 16px padding and a muted footer, dialog 16px padding and 384px
wide over a 10% black overlay, menu `rounded-lg`, slider track 4px and thumb 12px, accordion rows
10px. The button classes were also checked against shadcn's registry item for nova's button on
2026-12-02. The skill adds shadcn's `ui-sdk-nova`
files with `shadcn add`.

## Token mapping

Each theme's values come from its old `brand.css`, mapped onto shadcn's 31 colour and 4 font
tokens per [ui.shadcn.com/docs/theming](https://ui.shadcn.com/docs/theming). The mapping choices:

- `--primary` takes each brand's `--secondary` (Meridian blue, Tidewater teal), because both old
  files filled `.btn-primary` with it, and shadcn's blue and teal themes put the brand hue in
  `--primary`.
- `--secondary`, `--muted` and `--accent` share one neutral step, as in shadcn's neutral base.
- Light background, card and popover take the brand's white `--surface`. Dark background takes the
  brand's darkest `--bg`, and card and popover one step lighter.
- `--sidebar` sits between background and muted in light mode. Tidewater's minty `--bg` is darker
  than its `--surface-2`, so its mint lands in the sidebar and the muted surfaces.
- `--input` equals `--border` in light and takes `--border-strong` in dark. `--ring` takes the
  brand's `--focus-ring`. `--chart-1` to `--chart-5` take `--data-1` to `--data-5`.
- Fonts: `--font-sans` from `--font-ui`, `--font-mono` from `--font-mono`, `--font-heading` from
  `--font-display`, `--font-serif` Tidewater's Fraunces. Meridian has no serif, so its
  `--font-serif` keeps the default stack, the only derived value.

| Token                          | Mode  | Meridian (brand source)                     | Tidewater (brand source)                        |
| ------------------------------ | ----- | ------------------------------------------- | ----------------------------------------------- |
| `--background`                 | light | `#FFFFFF` (--surface)                       | `#FFFFFF` (--surface)                           |
| `--foreground`                 | light | `#18181B` (--fg)                            | `#143230` (--fg)                                |
| `--card`                       | light | `#FFFFFF` (--surface)                       | `#FFFFFF` (--surface)                           |
| `--card-foreground`            | light | `#18181B` (--fg)                            | `#143230` (--fg)                                |
| `--popover`                    | light | `#FFFFFF` (--surface)                       | `#FFFFFF` (--surface)                           |
| `--popover-foreground`         | light | `#18181B` (--fg)                            | `#143230` (--fg)                                |
| `--primary`                    | light | `#2563EB` (--secondary)                     | `#0E7E77` (--secondary)                         |
| `--primary-foreground`         | light | `#FFFFFF` (--on-text)                       | `#FFFFFF` (--on-text)                           |
| `--secondary`                  | light | `#F4F4F6` (--surface-2)                     | `#F0F5F3` (--bg)                                |
| `--secondary-foreground`       | light | `#18181B` (--fg)                            | `#143230` (--fg)                                |
| `--muted`                      | light | `#F4F4F6` (--surface-2)                     | `#F0F5F3` (--bg)                                |
| `--muted-foreground`           | light | `#52525B` (--fg-muted)                      | `#5F7E7A` (--fg-muted)                          |
| `--accent`                     | light | `#F4F4F6` (--surface-2)                     | `#F0F5F3` (--bg)                                |
| `--accent-foreground`          | light | `#18181B` (--fg)                            | `#143230` (--fg)                                |
| `--destructive`                | light | `#DC2626` (--danger)                        | `#C0392B` (--danger)                            |
| `--border`                     | light | `#E4E4E7` (--border)                        | `#DCEAE6` (--border)                            |
| `--input`                      | light | `#E4E4E7` (--border)                        | `#DCEAE6` (--border)                            |
| `--ring`                       | light | `#2563EB` (--focus-ring)                    | `#0E7E77` (--focus-ring)                        |
| `--chart-1`                    | light | `#2563EB` (--data-1)                        | `#0E7E77` (--data-1)                            |
| `--chart-2`                    | light | `#0EA5E9` (--data-2)                        | `#3B82F6` (--data-2)                            |
| `--chart-3`                    | light | `#8B5CF6` (--data-3)                        | `#A855F7` (--data-3)                            |
| `--chart-4`                    | light | `#14B8A6` (--data-4)                        | `#CB6442` (--data-4)                            |
| `--chart-5`                    | light | `#F59E0B` (--data-5)                        | `#22C55E` (--data-5)                            |
| `--sidebar`                    | light | `#FAFAFB` (--bg)                            | `#F3F8F6` (--surface-2)                         |
| `--sidebar-foreground`         | light | `#18181B` (--fg)                            | `#143230` (--fg)                                |
| `--sidebar-primary`            | light | `#2563EB` (--secondary)                     | `#0E7E77` (--secondary)                         |
| `--sidebar-primary-foreground` | light | `#FFFFFF` (--on-text)                       | `#FFFFFF` (--on-text)                           |
| `--sidebar-accent`             | light | `#F4F4F6` (--surface-2)                     | `#F0F5F3` (--bg)                                |
| `--sidebar-accent-foreground`  | light | `#18181B` (--fg)                            | `#143230` (--fg)                                |
| `--sidebar-border`             | light | `#E4E4E7` (--border)                        | `#DCEAE6` (--border)                            |
| `--sidebar-ring`               | light | `#2563EB` (--focus-ring)                    | `#0E7E77` (--focus-ring)                        |
| `--background`                 | dark  | `#0A0A0C` (--bg)                            | `#0C1F1D` (--bg)                                |
| `--foreground`                 | dark  | `#FAFAFA` (--fg)                            | `#E7F1EE` (--fg)                                |
| `--card`                       | dark  | `#1F1F24` (--surface)                       | `#122A27` (--surface)                           |
| `--card-foreground`            | dark  | `#FAFAFA` (--fg)                            | `#E7F1EE` (--fg)                                |
| `--popover`                    | dark  | `#1F1F24` (--surface)                       | `#122A27` (--surface)                           |
| `--popover-foreground`         | dark  | `#FAFAFA` (--fg)                            | `#E7F1EE` (--fg)                                |
| `--primary`                    | dark  | `#60A5FA` (--secondary)                     | `#2FB3A8` (--secondary)                         |
| `--primary-foreground`         | dark  | `#0B1220` (--on-text)                       | `#06201E` (--on-text)                           |
| `--secondary`                  | dark  | `#2A2A30` (--surface-2)                     | `#163230` (--surface-2)                         |
| `--secondary-foreground`       | dark  | `#FAFAFA` (--fg)                            | `#E7F1EE` (--fg)                                |
| `--muted`                      | dark  | `#2A2A30` (--surface-2)                     | `#163230` (--surface-2)                         |
| `--muted-foreground`           | dark  | `#A1A1AA` (--fg-muted)                      | `#7C9590` (--fg-muted)                          |
| `--accent`                     | dark  | `#2A2A30` (--surface-2)                     | `#163230` (--surface-2)                         |
| `--accent-foreground`          | dark  | `#FAFAFA` (--fg)                            | `#E7F1EE` (--fg)                                |
| `--destructive`                | dark  | `#F87171` (--danger)                        | `#E36B5E` (--danger)                            |
| `--border`                     | dark  | `#303036` (--border)                        | `#203F3A` (--border)                            |
| `--input`                      | dark  | `#41414A` (--border-strong)                 | `#2D544D` (--border-strong)                     |
| `--ring`                       | dark  | `#60A5FA` (--focus-ring)                    | `#2FB3A8` (--focus-ring)                        |
| `--chart-1`                    | dark  | `#60A5FA` (--data-1)                        | `#2FB3A8` (--data-1)                            |
| `--chart-2`                    | dark  | `#38BDF8` (--data-2)                        | `#5B9BF8` (--data-2)                            |
| `--chart-3`                    | dark  | `#A78BFA` (--data-3)                        | `#BD7DF0` (--data-3)                            |
| `--chart-4`                    | dark  | `#2DD4BF` (--data-4)                        | `#E98A62` (--data-4)                            |
| `--chart-5`                    | dark  | `#FBBF24` (--data-5)                        | `#4ADE80` (--data-5)                            |
| `--sidebar`                    | dark  | `#1F1F24` (--surface)                       | `#122A27` (--surface)                           |
| `--sidebar-foreground`         | dark  | `#FAFAFA` (--fg)                            | `#E7F1EE` (--fg)                                |
| `--sidebar-primary`            | dark  | `#60A5FA` (--secondary)                     | `#2FB3A8` (--secondary)                         |
| `--sidebar-primary-foreground` | dark  | `#0B1220` (--on-text)                       | `#06201E` (--on-text)                           |
| `--sidebar-accent`             | dark  | `#2A2A30` (--surface-2)                     | `#163230` (--surface-2)                         |
| `--sidebar-accent-foreground`  | dark  | `#FAFAFA` (--fg)                            | `#E7F1EE` (--fg)                                |
| `--sidebar-border`             | dark  | `#303036` (--border)                        | `#203F3A` (--border)                            |
| `--sidebar-ring`               | dark  | `#60A5FA` (--focus-ring)                    | `#2FB3A8` (--focus-ring)                        |
| `--font-sans`                  | both  | Inter, then a system stack (--font-ui)      | Hanken Grotesk, then a system stack (--font-ui) |
| `--font-mono`                  | both  | JetBrains Mono (--font-mono)                | JetBrains Mono (--font-mono)                    |
| `--font-serif`                 | both  | the default serif stack (derived)           | Fraunces, Georgia (--font-display)              |
| `--font-heading`               | both  | Inter, then a system stack (--font-display) | Fraunces, Georgia (--font-display)              |

The full font stacks are in each `theme.css`.

## The three deviations

The user confirmed these three on 2026-12-01:

- The light page background is white, not the brand's `--bg`, so Tidewater's mint shows only in
  the sidebar and the muted surfaces.
- The brand `--accent` (Meridian amber `#D97706`, Tidewater terracotta `#CB6442`) has no slot.
  Tidewater's terracotta shows only as `--chart-4`.
- `--secondary`, `--muted` and `--accent` share one neutral step, so the brand hue lives only in
  `--primary`.

## Not ported, and why

Nothing from the old `brand.css` beyond shadcn's tokens: no amber or terracotta accent, no success
or warning colour or washes, no type scale, spacing, shadows, motion or radius. The user's reading
was that only shadcn's tokens are ported. `--radius` stays shadcn's default `0.625rem`, and sizes,
spacing and shadows follow nova's shapes. Success and warning are carried by words, a badge
variant and an icon instead of a colour.

## React on Vite only

The theme layer covers React on Vite, the stack of `ceh-ag-ui` and `ceh-web-frontend`, because UI
SDK ships React components and the install steps are proven there. The user's answer: leave the
theme layer out for other projects, where the layout, state and review rules still apply. Astro was
dropped on 2026-12-01 because UI SDK does not support it yet, per the user.

## Our edits on top of shadcn

| Edit                 | File                                         | Reason                                                                                         |
| -------------------- | -------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| Meridian theme       | `references/meridian/theme.css`              | Meridian's brand values on shadcn's token names, light and dark                                |
| Tidewater theme      | `references/tidewater/theme.css`             | Tidewater's brand values on shadcn's token names, light and dark                               |
| Global CSS           | `references/global.css`                      | shadcn's token wiring and radius scale, plus `font-heading` on `h1` to `h6` for serif headings |
| Canvas class strings | `ceh-ag-ui` canvas template, `web/src/ui.ts` | base-nova's card, button and input classes, so the canvas copies no shadcn file                |

Later component changes are added here.

## Packages and bun

- **bun in place of npm.** The user said "Use bun instead of npm please". The skill's commands and
  the canvas use bun. The Mermaid CLI line uses `bunx` too. It is a registered copy shared with
  other plugins, so it changed in all of them at once (2026-12-03).

`shadcn init` now installs the packages the copied files once needed by hand (UI SDK, `cn`,
`class-variance-authority`, `lucide-react`, `tw-animate-css` and the `shadcn` package), so the
Base UI helper install and the hand-installed `shadcn` dev dependency of 2026-12-02 are
gone (see "Why shadcn's installer with the ui-sdk base"). `global.css` still does not import
`shadcn/tailwind.css`, because `ceh-ag-ui`'s canvas copies `global.css` without the `shadcn`
package: the four-line entry CSS imports it instead.

## Where the theme source lives

`tokens.json`, `theme_css.py` (which writes and checks both `theme.css` files) and the old-name
check sit in the git-ignored workspace folder
`.agents_workspace/product/design-variants/20261201-221352-shadcn-theme-tokens/`, beside the build
plan `.agents_workspace/product/plan/20261201-225120-ui-design-on-shadcn.yaml`. A later token change
starts there: edit `tokens.json`, run `theme_css.py write`, then `theme_css.py check`. Then copy the
changed `theme.css` or `global.css` to `ceh-ag-ui`'s copies, listed in `docs/CROSS_REFERENCES.md`.
