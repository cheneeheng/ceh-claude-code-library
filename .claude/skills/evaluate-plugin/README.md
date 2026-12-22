# evaluate-plugin

Checks whether a plugin's skills, hooks, agents and MCP servers do what they claim. It writes test
cases, runs the smallest paid check first, fixes one gap at a time, and saves a report. Start it
with `/evaluate-plugin <plugin-dir>`, or ask "does this skill trigger". `SKILL.md` holds every step
an agent follows. This page is for a person who wants to know what runs and what it costs.

You are asked once before anything is paid for: which cases, what a good result is, how many runs,
and a spending ceiling. The dollar figures are list-price estimates. On a subscription the runs
count against your plan's usage limits, which the ceiling does not protect.

## Which tool does what

| Tool                                    | Used for                                                                      | Cost                           |
| --------------------------------------- | ----------------------------------------------------------------------------- | ------------------------------ |
| `validate.py`, `claude plugin validate` | Is the plugin well-formed                                                     | Free                           |
| `claude plugin test`                    | A mod's own tests (a mod is a plugin whose `hooks.json` lists `modules`)      | Free                           |
| `claude plugin eval`                    | Runs each case in a fresh session, with and without the plugin, and scores it | Paid, limited by a ceiling     |
| `--disallow-tools`                      | Takes a built-in tool, such as `Agent`, away from Claude during an eval       | An option of the paid run      |
| Mock replays                            | Answer a repeated call to a stand-in MCP server from a saved recording        | Free after one paid recording  |
| skill-creator's description loop        | Rewrites a skill's description over several rounds                            | Paid, no limit, no cost report |
| `/claude-api hillclimb`                 | Tunes a component over many rounds, through `scripts/plugin_eval_round.py`    | Paid, limited by a ceiling     |

## On native Windows

- Cases that need no shell work, and skill trigger cases are of that kind.
- Cases that grant Bash or PowerShell do not. Windows has no sandbox Claude Code can use, so it
  refuses the run, which usually scores 0. The skill writes a case that needs no shell, or you run
  it under WSL2.
- skill-creator's description loop does not work, and it does not say so.

The loop's script, `run_eval.py`, waits for Claude's output with Python's `select.select` on a pipe.
On Windows `select` accepts only network sockets, so the call raises `OSError: [WinError 10093]`,
and the script counts that query as "did not trigger". You would pay for every query and get a bad
score for a description that may be fine.

So the skill stops before paying. It reads which trigger cases failed, rewrites the description by
hand, and re-runs those same cases with `claude plugin eval`, which works on Windows.

## Not yet verified

Only a paid run can settle these, and none has been run. `<p>` is a plugin that has a case of the
kind named. Each command costs about one run, the timeout check up to three. The first five share
this start:

```bash
claude plugin eval <p> --runs 1 --ablation none --max-cost-usd 1 --no-publish --case <case>
```

| Open question                                       | Add to the command, and the case to use                      | What to look for                                                                            |
| --------------------------------------------------- | ------------------------------------------------------------ | ------------------------------------------------------------------------------------------- |
| Does `tool_used` count a call that a hook denied?   | A hook case with a `tool_used` grader, `min: 0` and `max: 0` | If the grader fails while the deny text is in the trace, denied calls count                 |
| Does a case's `plugins:` list load a second plugin? | `--keep-temp`, a case listing two plugins                    | Both plugins' skills in the `init` event of the kept `trace.jsonl`                          |
| Does a `scaffold_script` run on native Windows?     | `--scaffold`, a case with a `scaffold_script`                | No `scaffold failed` error on the run                                                       |
| Does a run that a mock aborted still carry graders? | A case whose call breaks the mock's `expect:`                | `graders` beside `aborted` in `aggregate-result.json`. The script counts a fail either way  |
| Does a run's `costUsd` include its judge calls?     | A case with an `llm` grader                                  | Whether the top-level `costUsd` equals it, or it plus `judgeCostUsd`. The script checks too |

Two concern the hill-climb script. For whether an interrupted eval still writes its partial result
on Windows, look for exit 124 with rows in `results.jsonl` after:

```bash
python .claude/skills/evaluate-plugin/scripts/plugin_eval_round.py --plugin <p> \
  --flow <empty-folder> --variant baseline --runs 3 --max-cost-usd 1 --timeout-s 60
```

For whether it reads what the current Claude Code writes, run the same with `--runs 1` and no
`--timeout-s`: `errors.jsonl` should be empty, `traces/` filled, and no "not removed" warning
printed. It was last checked on saved results of Claude Code 2.1.347.
