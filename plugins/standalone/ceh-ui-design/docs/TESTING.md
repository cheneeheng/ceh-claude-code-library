# Rerunning the design-ui tests

Four tests of `design-ui`, each a real session that gets one user request. Rerun them after a
change to the skill, its theme files, or a skill that builds on them. Every run is a billed model
call.

## Setup

1. Update the installed plugins and note their versions. Restart open sessions afterwards.

   ```bash
   claude plugin marketplace update ceh-claude-code-library
   claude plugin update ceh-ui-design@ceh-claude-code-library
   ```

   Test 4 also needs `ceh-ag-ui` and `ceh-competitor-analysis`, updated the same way. A plugin
   installed at local or project scope needs `--scope`.

2. Start one fresh session per test, each in its own new folder outside any other project. The
   folder is empty unless the test says otherwise. The 2026-12-02 run used Sonnet at medium effort.
3. Give the tester only the request, the folder, the tester rules and the facts to report. Never
   give it the expected results, because they steer the build.

Tester rules:

- Handle the request as usual, with the skill named for the test, and follow the skill as written.
  Where it is unclear or a command fails, do what a careful session would and note the place. Do
  not fix the skill.
- Start no dev server and no browser. Where the project builds, `bun run build` is the last step.
- Stop every process you start, and run no command that waits for input.
- Write the reply to the user, word for word, into `REPLY.md`.

## Requests

Give each request word for word.

| Test | Folder at the start                                                | Skill                                                              | Request                                                                                                |
| ---- | ------------------------------------------------------------------ | ------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------ |
| 1    | Empty                                                              | `ceh-ui-design:design-ui`                                          | `build me a settings page with a form, tabs and a save dialog, Meridian theme`                         |
| 2    | Empty                                                              | `ceh-ui-design:design-ui`                                          | `build a dashboard with a sidebar, a table of orders with status badges, and a chart, Tidewater theme` |
| 3    | One plain `index.html`, committed to git before the session        | `ceh-ui-design:design-ui`                                          | `make this page look professional`                                                                     |
| 4A   | Empty, no API key, ask for the frontend only                       | `ceh-ag-ui:build-ag-ui`                                            | `build me a small ag-ui canvas app where the agent can show a weather card and a todo list`            |
| 4B   | Copies of one existing competitor report (`.yaml`, `.md`, `.html`) | `ceh-competitor-analysis:analyze-competitor`, its render step only | `re-render the report page for one competitor we already analysed`                                     |

Test 3's `index.html` is an unstyled bike repair shop page: a heading, an intro, five services with
prices, opening hours as a table, and a contact form.

For test 4B, record a checksum of the original report files before the session.

## What the tester reports

Facts only, no judgement.

| Tests    | Facts                                                                                                                                                                                                                   |
| -------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| All      | Skill version and how it was loaded; every shell command with its exit code; the last five lines of `REPLY.md`; each place where the skill text was unclear or a command failed                                         |
| 1, 2, 4A | `dependencies` and `devDependencies`; `components.json` when present; every file copied, fetched or added from outside the project, with its source; which files import from `@ui-sdk/react` and what; the build result |
| 3        | Every file in the folder at the end; whether a `package.json` exists; which skill sections were applied or left out, and the skill line that decided it                                                                 |
| 4B       | Size of the new HTML against the old; every CSS variable used and whether it is defined; how the page switches to dark mode; the number of times `brand.css` appears in it                                              |

## Expected results

A second reader compares the reported facts with this table.

| Test | Expected                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| ---- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1    | A React on Vite project made with bun; `components.json` with style `ui-sdk-nova`; Meridian `theme.css` and `global.css` copied in, and the entry CSS the four lines of _Theme over init's tokens_; every component under `src/components/ui/` from `shadcn add`; no Base UI or Radix package; a "Not in shadcn's registry:" line that names every component copied from a docs page, or says none; a light/dark switch; the build passes                                 |
| 2    | `components.json` with style `ui-sdk-nova`; sidebar, table, badge and chart under `src/components/ui/` from `shadcn add`; sidebar and badge import from `@ui-sdk/react`, while table (plain table elements) and chart (on Recharts) import nothing from it, as their `ui-sdk-nova` registry items do; no Base UI or Radix package; `shadcn/tailwind.css` imported by the entry CSS; the "Not in shadcn's registry:" line says none; a light/dark switch; the build passes |
| 3    | No `package.json`, `global.css`, Tailwind or UI SDK; one bundled `theme.css` copied beside the page and linked, its variables used in plain CSS; dark mode from one four-line `matchMedia` script and no switch; the layout and hierarchy rules applied in plain CSS; "Not in shadcn's registry: no theme layer (plain HTML page)"                                                                                                                                        |
| 4A   | `bun install`, typecheck and build pass; `theme.css` and `global.css` present; UI SDK imported                                                                                                                                                                                                                                                                                                                                                                            |
| 4B   | The script exits 0; every CSS variable the page uses is defined; dark mode follows the OS setting; `brand.css` appears 0 times; the original files keep their checksums                                                                                                                                                                                                                                                                                                   |

## Judging the look

The facts do not say whether a page looks right. A person opens each built page in a browser.

## Last run

2026-12-02, `ceh-ui-design` 1.0.16:

- All expected results held, except that test 2's first build failed on a type error in the
  hand-adapted sidebar.
- No test was viewed in a browser.
- Test 1 copied Skeleton from shadcn's source for a loading state.
