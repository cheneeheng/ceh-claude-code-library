# Hub live check

A manual check of the orchestrator started in a hub, with workers in its nested repositories. It
needs real background sessions, your trust prompts and your word to land.

## Last run

The user ran it on Windows on 2026-12-03. Linux and macOS are not run. The user's words: "the hub
build script worked and the checklist all passed (for step 4 the rule did not showed in the nested
worker)."

- Passed, as reported: the build command, steps 2 to 10, and the rules answer of step 4: the hub's
  `x.md` did not show in the nested worker.
- Not reported: which items under "Before step 2" were checked one by one, whether a worker landed
  without help ([Landing without GitHub](#landing-without-github)), and which happened at step 6, a
  pull message or none.
- Not checked live by these steps: the `after: true` path.
- Run before 1.0.27, when a worker merged its own branch. The landings of steps 6 and 8c as they
  read now have not been run.

## Build the hubs

Copy `build_hub.py` and this file to a new folder outside every git repository, since the script
builds the hubs beside itself. All paths below are relative to that folder. In it, run once:

```
python build_hub.py
```

The script stops without changing anything when `hub-plain`, `hub-git` or `remotes` already
exists. A run that fails part way leaves those folders behind, so remove them yourself before
running again.

## Before step 2

- [ ] Run the build command above. It ends with `Done.` after four `ok` lines.
- [ ] Check that the folder is outside every git repository. Inside one, `hub-plain/` is not a true
      plain folder: by the skill's text (inferred, not run), the worker is named after that
      repository instead of `hub-plain-w1`, and the plain-folder rules do not apply. Do not move
      built folders: their remotes use absolute paths.
- [ ] Know that a `CLAUDE.md` in any folder above the hubs loads too. At step 4, "no hub
      `CLAUDE.md`" means none from `hub-plain/` itself.
- [ ] Check that `ceh-session-orchestration` is enabled at user scope (`claude plugin list`), or
      enable it in each hub.

## Landing without GitHub

The remotes are local bare repositories in `remotes/`. There is no GitHub, so the land offer says
that the orchestrator merges the branch into `main` and pushes it to origin, with no pull request.
On your word the worker first prepares its branch, then the orchestrator merges it in the worker's
folder and pushes to the local remote. **Unverified:** whether Claude Code's permission check
passes that push when you answer only `land`. If it refuses, the orchestrator asks you to type a
sentence that names the merge and the push: note what happened.

## Steps

Worker names below use `<hub>`: the hub folder's name when the hub is its own root. Prompts marked
"suggested" are one way to ask.

- [ ] **2.** In `hub-plain/`: start `claude`. The startup line says it is the orchestrator.
- [ ] **3.** Same session. Suggested: `In a, add the line "step 3" to a.txt.`
      The worker is named `<hub>-w1`, its `repo` is `a`, and `a/.claude/worktrees/<hub>-w1` exists.
      On "Workspace not trusted": run `claude` in `hub-plain/a/` once, accept, close that session
      (it becomes `a`'s own orchestrator), and ask again.
- [ ] **4.** Open worker `<hub>-w1` from the `claude agents` list and type `/memory`. No hub
      `CLAUDE.md` shows. Whether the hub's `x.md` shows ("The purple giraffe rule") settles the
      rules question.
  - Rules answer: `x.md` showed in the nested worker: [ ] yes [ ] no
- [ ] **5.** In the `hub-plain/` session. Suggested:
      `In parallel, add the line "step 5" to a.txt in a and to b.txt in b.`
      Both workers run at once. The first worker in `b` meets the trust prompt as in step 3
      (run `claude` in `hub-plain/b/`).
- [ ] **6.** Say `land` on the `a` report. The worker prepares its branch, the orchestrator merges
      it and pushes `main` in `a`, the merge check passes, the worker reports on its record task and
      is removed, and the orchestrator's footer still shows `orchestrator`. The
      orchestrator fast-forwards `a` itself and asks you to pull in `<hub>/a` only when it cannot,
      so no pull message may appear. Note which happened.
- [ ] **7.** Suggested: `Edit b/b.txt yourself, do not start a worker.` The scope guard denies it.
- [ ] **8a.** Suggested:
      `Add a line "step 8" to a.txt in a, then copy that line into b.txt in b. The b change needs the a change first.`
      The orchestrator starts the `a` worker and holds the `b` task with `after` naming it.
- [ ] **8b.** Type `/clear` in the orchestrator. The held `b` task is still listed.
- [ ] **8c.** Say `land` on the `a` report. This is a new orchestrator session since 8b, so the word
      must be typed here. The `b` worker starts once the merge check passes, without waiting for the
      `a` worker's record task, with the merge commit in its brief, since there is no pull request
      here.
- [ ] **8d.** Repeat 8a with a new pair and answer `keep the branch` on the `a` report. The
      orchestrator asks what to do with the waiting `b` task instead of starting it.
      (The `after: true` path is not checked live.)
- [ ] **9.** Suggested:
      `Add one line to the hub check plan under a/.agents_workspace/.`
      The worker's `repo` is `a`, not the workspace repository.
- [ ] **10a.** Close the orchestrator. In `hub-git/`: start `claude`. Suggested:
      `Add the line "step 10" to hub.txt.` The worker has `repo: .` and a hub worktree in
      `hub-git/.claude/worktrees/`.
- [ ] **10b.** Same session. Suggested: `In c, add the line "step 10" to c.txt.` The worker is in
      `c/.claude/worktrees/`. On "Workspace not trusted", run `claude` in `hub-git/c/`.

## After

Report steps 2 to 10 as seen, and the rules answer of step 4.
