# Morning report schema

The report `go-to-bed` saves to
`.agents_workspace/handoff/<YYYYMMDD-HHMMSS>-<session-id>-morning-report.md`, one file per night. A
new report is a copy of `../assets/morning-report.template.md`, relative to this file. The
`schema: morning-report/v1` line stays as written.

The file is also the switch of the night run. The plugin's `night-guard` hook finds it by the
session id in its name and reads `status` and `ends`, so both lines keep this form.

## Frontmatter

Times are local, `YYYY-MM-DD HH:MM`.

- `session`: the whole session id, the same as in the file name.
- `started`: when the user typed the command.
- `ends`: the end time. The hook stops acting one hour after it, whatever `status` says.
- `status`: `running` or `ended`. It stays `running` during a pause.
- `paused_until`: when a pause for the 5-hour limit ends, or `none`.
- `ended`: when the run ended, or `none`.
- `ended_by`: `work done`, `end time`, `user`, `usage limit`, or `none` while it runs.

## Body

Six sections in this order, each `None` when empty. Every entry is understood by itself: the reader
has slept and remembers no name given during the night.

- **Questions:** each deferred question, what it blocks, and 2 to 4 options, the recommended one
  first.
- **Waits for your word:** each push, pull request, merge or other outward action that is ready, with
  its branch, the check that passed, and the words to type.
- **Decided alone:** each choice made without the user, why, and how to undo it.
- **Done:** each finished piece of work with its evidence, and each pause with its start and end.
- **Not finished:** the work list at the start. An entry leaves when its work is done. One that stays
  gets the reason and its next step. A run ended by the usage limit names the reset time and the
  path of its handoff here.
- **Refused:** each denied tool call, in one line with the text of the denial's first sentence.
