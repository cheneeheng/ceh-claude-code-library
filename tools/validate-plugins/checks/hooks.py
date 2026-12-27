"""hooks: every script a hooks.json runs has fixtures here. Each fixture pipes a hand-built payload
into the script and checks its exit code and output. No model call."""

from __future__ import annotations

import json
import datetime as dt
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from common import REPO, check_bash, fail, main, plugin_dirs, rel

HOOK_SCRIPT_PAT = re.compile(r"/scripts/([\w.-]+)")
# Seconds until a hook, or the worker it detaches, counts as hung. Not a speed check: on a busy
# machine one hook has taken 54 s, so this is the longest limit any hooks.json sets.
HANG = 120


def settled(ws: Path, *lines: str) -> str | None:
    """Wait up to HANG for the detached end worker: every line in the log of the main workspace
    `ws`, and that workspace idle (no merge, no autostash held, no index lock)."""
    deadline = time.time() + HANG
    while True:
        try:
            log = set((ws / "DECISION_LOG.md").read_text(encoding="utf-8").split())
        except OSError:
            # The worker's merge is replacing the file: missing, or refused on Windows.
            log = set()
        busy = [
            f
            for f in ("MERGE_HEAD", "MERGE_AUTOSTASH", "index.lock")
            if (ws / ".git" / f).exists()
        ]
        if set(lines) <= log and not busy:
            return None
        if time.time() > deadline:
            return f"after {HANG} s, main log {sorted(log)}, still present: {busy}"
        time.sleep(0.2)


def hook_fixtures(tmp: Path) -> list[dict]:
    """Build the files the fixtures read, then return one dict per fixture.

    Keys: script, stdin (dict), env, args, repeat (runs on one session; the last is checked),
    code (exit code), out (substring of stdout; "" means stdout must be empty), absent (substring
    stdout must not hold), err (substring
    of stderr), before (called just before the script), after (called just after it; returns an
    error message or None). Fixtures run in list order, so a sequence can share one tmp repo.
    """
    big, small = tmp / "big.txt", tmp / "small.txt"
    big.write_text("x\n" * 400, encoding="utf-8")
    small.write_text("x\n" * 5, encoding="utf-8")
    big_p, small_p = big.as_posix(), small.as_posix()

    repos = {}
    for branch in ("main", "feat/x"):
        repo = tmp / branch.replace("/", "-")
        repo.mkdir()
        git = ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t"]
        subprocess.run([*git, "init", "-q", "-b", branch], check=True)
        subprocess.run([*git, "commit", "-q", "--allow-empty", "-m", "x"], check=True)
        repos[branch] = (repo / "f.txt").as_posix()

    # Dated a day ahead: usage-limit-watch ignores a reading over 15 minutes old, and a run on a
    # busy machine can take longer than that to reach its fixtures.
    fresh_ms = (time.time() + 86400) * 1000
    for name, pct in (("home-95", 95), ("home-50", 50)):
        sl = tmp / name / ".claude" / "statusline" / "p"
        sl.mkdir(parents=True)
        record = {
            "ts": fresh_ms,
            "data": {"rate_limits": {"five_hour": {"used_percentage": pct}}},
        }
        (sl / "s.jsonl").write_text(json.dumps(record) + "\n", encoding="utf-8")
    (tmp / "home-empty").mkdir()
    (tmp / "home-export-empty" / ".claude" / "statusline").mkdir(parents=True)

    def home(name: str) -> dict:
        h = str(tmp / name)
        return {"HOME": h, "USERPROFILE": h}

    def edit(path: str, cwd: str | None = None) -> dict:
        # The session's cwd defaults to the file's own repo.
        cwd = cwd or str(Path(path).parent)
        return {"tool_name": "Edit", "tool_input": {"file_path": path}, "cwd": cwd}

    def read(path: str, **extra) -> dict:
        return {"tool_name": "Read", "tool_input": {"file_path": path, **extra}}

    def bash(cmd: str) -> dict:
        return {"tool_name": "Bash", "tool_input": {"command": cmd}}

    def pwsh(cmd: str) -> dict:
        return {"tool_name": "PowerShell", "tool_input": {"command": cmd}}

    bulk = {"CEH_BULK_READER_MIN_LINES": "350"}
    old_bulk = {"BULK_READER_MIN_LINES": "350"}  # the old names, read until 2027-03-31
    main_repo = Path(repos["main"]).parent
    (main_repo / ".gitignore").write_text("ignored.txt\n", encoding="utf-8")
    ignored_p = (main_repo / "ignored.txt").as_posix()
    any_tool = {"tool_name": "Read", "tool_input": {}, "transcript_path": "t.jsonl"}

    # build-record-guard: a plan file, and transcripts with and without implement-from-plan started.
    built = "- 2026-10-26 Built Phase 1: check, 1 passed\n"
    plans = tmp / "product" / "plan"
    plans.mkdir(parents=True)
    plan = plans / "p.md"
    plan.write_text("## Record\n\n" + built, encoding="utf-8")
    plan_p = plan.as_posix()
    tx = {}
    for name, line in (
        ("none", '{"type":"user","message":{"content":"implement-from-plan, later"}}'),
        (
            "skill",
            '{"type":"assistant","message":{"content":[{"type":"tool_use","name":"Skill","input":{"skill":"ceh-build-plan:implement-from-plan"}}]}}',
        ),
        (
            "slash",
            '{"type":"user","message":{"content":"<command-name>/ceh-build-plan:implement-from-plan</command-name>"}}',
        ),
    ):
        (tmp / f"tx-{name}.jsonl").write_text(line + "\n", encoding="utf-8")
        tx[name] = (tmp / f"tx-{name}.jsonl").as_posix()

    def record(tool: str, ti: dict, t: str = "none") -> dict:
        return {
            "tool_name": tool,
            "tool_input": {"file_path": plan_p, **ti},
            "transcript_path": tx[t],
        }

    add_built = {"old_string": "## Record\n", "new_string": "## Record\n" + built}

    # skill-started-guard: a session in tmp/guarded, and transcripts that started one skill.
    guarded = (tmp / "guarded").as_posix()

    def started(skill: str, how: str = "skill") -> str:
        if how == "skill":
            use = {"type": "tool_use", "name": "Skill", "input": {"skill": skill}}
            line = {"type": "assistant", "message": {"content": [use]}}
        else:
            line = {
                "type": "user",
                "message": {"content": f"<command-name>/{skill}</command-name>"},
            }
        p = tmp / f"tx-{how}-{skill.replace(':', '-')}.jsonl"
        p.write_text(json.dumps(line) + "\n", encoding="utf-8")
        return p.as_posix()

    def guard(plugin: str, tool: str, ti: dict, t: str = tx["none"]) -> dict:
        stdin = {
            "tool_name": tool,
            "tool_input": ti,
            "cwd": guarded,
            "transcript_path": t,
        }
        return {"script": f"{plugin}/skill-started-guard.py", "stdin": stdin}

    # A subagent's call carries the session's transcript_path and a bare agent_id. Its own
    # transcript sits under <session>/subagents/, one folder deeper for a Workflow agent.
    def in_subagent(
        case: dict, parent: str, own: str | None, folder: str = "subagents"
    ) -> dict:
        session = Path(tempfile.mkdtemp(dir=tmp)) / "session"
        (session / folder).mkdir(parents=True)
        main_tx = session.with_suffix(".jsonl")
        main_tx.write_text(Path(parent).read_text(encoding="utf-8"), encoding="utf-8")
        if own:
            (session / folder / "agent-a1.jsonl").write_text(
                Path(own).read_text(encoding="utf-8"), encoding="utf-8"
            )
        ids = {"agent_id": "a1", "agent_type": "general-purpose"}
        stdin = {**case["stdin"], **ids, "transcript_path": main_tx.as_posix()}
        return {**case, "stdin": stdin}

    gw = "ceh-git-workflow"

    def wired_for_powershell(script: str) -> str | None:
        """The fixtures start a script themselves, so they never see a matcher that skips it."""
        hooks = REPO / "plugins/standalone" / gw / "hooks/hooks.json"
        groups = json.loads(hooks.read_text(encoding="utf-8"))["hooks"]["PreToolUse"]
        matchers = [g["matcher"] for g in groups if script in str(g)]
        if not any(re.fullmatch(m, "PowerShell") for m in matchers):
            return f"no PreToolUse matcher covers PowerShell, only {matchers}"
        return None

    commit = {"command": "git commit -m x"}
    changelog = {
        "file_path": f"{guarded}/CHANGELOG.md",
        "old_string": "a",
        "new_string": "b",
    }
    readme = {"file_path": f"{guarded}/docs/README.md", "content": "x"}
    review = {
        "file_path": f"{guarded}/.agents_workspace/product/review/code/x.yaml",
        "content": "x",
    }
    tst = "ceh-testing"
    test_file = {"file_path": f"{guarded}/tests/test_check.py", "content": "x"}

    # sync-agents-workspace: a project whose workspace repo is on branch ws, and a linked worktree.
    proj, wt = tmp / "proj", tmp / "wt"
    ws, wt_ws = proj / ".agents_workspace", wt / ".agents_workspace"
    who = {
        f"GIT_{r}_{k}": v
        for r in ("AUTHOR", "COMMITTER")
        for k, v in (("NAME", "t"), ("EMAIL", "t@t"))
    }

    def g(cwd: Path, *args: str) -> str:
        r = subprocess.run(["git", "-C", str(cwd), "-c", "user.name=t", "-c", "user.email=t@t", *args],
                           capture_output=True, text=True)  # fmt: skip
        return r.stdout.strip()

    proj.mkdir()
    (proj / ".gitignore").write_text(".agents_workspace\n", encoding="utf-8")
    for d, branch in ((proj, "main"), (ws, "ws")):
        d.mkdir(exist_ok=True)
        if d == ws:
            (ws / "DECISION_LOG.md").write_text("# Log\n", encoding="utf-8")
        g(d, "init", "-q", "-b", branch)
        g(d, "add", ".")
        g(d, "commit", "-q", "-m", "x")
    g(proj, "worktree", "add", "-q", "-b", "feat", str(wt))

    def sync(event: str, cwd: Path | None, **extra) -> dict:
        stdin = {"cwd": str(cwd)} if cwd else {}
        return {
            "script": "sync-agents-workspace.py",
            "args": [event],
            "stdin": stdin,
            "env": who,
            **extra,
        }

    def on_ws_branch() -> str | None:
        got = g(wt_ws, "branch", "--show-current") if wt_ws.is_dir() else "no folder"
        return (
            None
            if got == "ceh-ws/ws/wt"
            else f"wt/.agents_workspace: expected ceh-ws/ws/wt, got {got!r}"
        )

    pending = ws / ".git" / "ceh-checkpoint-pending"

    def clear_pending() -> None:
        if pending.exists():
            for entry in pending.iterdir():
                entry.unlink()

    def recorded(reference: str | None) -> str | None:
        entries = list(pending.iterdir()) if pending.exists() else []
        if reference is None:
            return "unexpected checkpoint entry" if entries else None
        if len(entries) != 1:
            return f"expected one checkpoint entry for {reference}, got {len(entries)}"
        expected = f"{wt.as_posix()}\n{reference}\n"
        if entries[0].read_text(encoding="utf-8").replace("\\", "/") != expected:
            return "checkpoint entry lost its checkout or reference"
        valid = (
            entries[0].name == f"pr-{reference}"
            if reference.isdigit()
            else re.fullmatch(r"branch-[0-9a-f]{64}", entries[0].name)
        )
        return None if valid else "wrong checkpoint entry name"

    def recording(command: str, reference: str | None, **extra) -> dict:
        return {
            **sync("merge", wt),
            "stdin": {"cwd": str(wt), "tool_input": {"command": command}},
            "before": clear_pending,
            "after": lambda: recorded(reference),
            "out": "",
            **extra,
        }

    def append(repo: Path, line: str) -> None:
        with open(repo / "DECISION_LOG.md", "a", encoding="utf-8") as f:
            f.write(line + "\n")

    gh_stub = tmp / "gh-stub"
    gh_stub.mkdir()
    (gh_stub / "gh").write_text(
        '#!/bin/sh\ndir=${0%/*}\necho called >> "$dir/calls"\ncat "$dir/$3.json"\nexit "$(cat "$dir/code")"\n',
        encoding="utf-8",
        newline="\n",
    )
    (gh_stub / "gh").chmod(0o755)
    (gh_stub / "gh.cmd").write_text(
        '@echo off\necho called >> "%~dp0calls"\ntype "%~dp0%~3.json"\nset /p stub_code=<"%~dp0code"\nexit /b %stub_code%\n',
        encoding="utf-8",
    )
    checkpoint_env = {
        **who,
        "PATH": str(gh_stub) + os.pathsep + os.environ.get("PATH", ""),
    }
    checkpoint_before = {}

    def checkpoint_setup(
        refs, checkout, owner, state, dirty, age, merged_age, busy, code
    ):
        clear_pending()
        pending.mkdir(exist_ok=True)
        checkpoint_before["sequence"] = checkpoint_before.get("sequence", 0) + 1
        if not owner.exists():
            oid = g(
                ws, "commit-tree", "HEAD^{tree}", "-p", "HEAD", "-m", "orphan workspace"
            )
            g(ws, "update-ref", f"refs/heads/ceh-ws/ws/{owner.name}", oid)
        checkpoint_before["head"] = g(
            checkout / ".agents_workspace", "rev-parse", "HEAD"
        )
        (gh_stub / "calls").unlink(missing_ok=True)
        (gh_stub / "code").write_text(str(code), encoding="utf-8")
        for n in refs:
            entry = pending / f"pr-{n}"
            entry.write_text(f"{owner.as_posix()}\n{n}\n", encoding="utf-8")
            stamp = time.time() - age * 86400
            os.utime(entry, (stamp, stamp))
            result = {
                "state": state,
                "number": n,
                "url": f"https://github.com/example/project/pull/{n}",
                "mergeCommit": {"oid": f"merge-{n}-{checkpoint_before['sequence']}"},
                "mergedAt": (
                    dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=merged_age)
                ).isoformat(),
            }
            (gh_stub / f"{n}.json").write_text(json.dumps(result), encoding="utf-8")
        if dirty:
            append(checkout / ".agents_workspace", "checkpoint content")
        if busy:
            (ws / ".git" / busy).touch()

    def checkpoint_result(refs, checkout, committed, kept, no_call, busy, dirty=False):
        if busy:
            (ws / ".git" / busy).unlink()
        head = g(checkout / ".agents_workspace", "rev-parse", "HEAD")
        if (head != checkpoint_before["head"]) != committed:
            return f"checkpoint commit expected={committed}, HEAD changed={head != checkpoint_before['head']}"
        entries = list(pending.iterdir()) if pending.exists() else []
        if len(entries) != (len(refs) if kept else 0):
            return "checkpoint pending entries were not kept or cleared correctly"
        if committed:
            repo = checkout / ".agents_workspace"
            # The checkpoint is an empty marker; a dirty workspace adds a sync commit after it.
            if g(repo, "rev-list", "--count", f"{checkpoint_before['head']}..HEAD") != (
                "2" if dirty else "1"
            ):
                return "expected one checkpoint commit, then a sync commit when dirty"
            marker = "HEAD~1" if dirty else "HEAD"
            if g(repo, "show", "--format=", "--name-only", marker):
                return "checkpoint commit holds files"
            subject = (
                f"chore(workspace): checkpoint source pr #{refs[0]}"
                if len(refs) == 1
                else "chore(workspace): checkpoint source prs "
                + ", ".join(f"#{n}" for n in refs)
            )
            if len(subject) > 72:
                subject = f"chore(workspace): checkpoint {len(refs)} source prs"
            if g(repo, "log", "-1", "--format=%s", marker) != subject:
                return "wrong checkpoint subject"
            body = g(repo, "log", "-1", "--format=%b", marker)
            for n in refs:
                if (
                    f"https://github.com/example/project/pull/{n} merged as merge-{n}-{checkpoint_before['sequence']}"
                    not in body
                ):
                    return "checkpoint body lost the PR URL or merge commit"
            if g(repo, "status", "--porcelain"):
                return "the Stop left workspace changes uncommitted"
        if no_call and (gh_stub / "calls").exists():
            return "gh should not have been called"
        return None

    def checkpoint(
        refs=(12,),
        checkout=proj,
        owner=None,
        state="MERGED",
        dirty=False,
        age=0,
        merged_age=0,
        busy=None,
        code=0,
        committed=True,
        kept=False,
        no_call=False,
        out="",
        **extra,
    ):
        return {
            **sync("commit", checkout),
            "env": checkpoint_env,
            "out": out,
            "before": lambda: checkpoint_setup(
                refs,
                checkout,
                owner or checkout,
                state,
                dirty,
                age,
                merged_age,
                busy,
                code,
            ),
            "after": lambda: checkpoint_result(
                refs, checkout, committed, kept, no_call, busy, dirty
            ),
            **extra,
        }

    def branch_checkpoint():
        checkpoint_setup((12,), proj, proj, "MERGED", False, 0, 0, None, 0)
        (pending / "pr-12").unlink()
        (
            pending / ("branch-" + hashlib.sha256(b"feature-checkpoint").hexdigest())
        ).write_text(f"{proj.as_posix()}\nfeature-checkpoint\n", encoding="utf-8")
        shutil.copyfile(gh_stub / "12.json", gh_stub / "feature-checkpoint.json")

    def refused_commit():
        checkpoint_setup((12,), proj, proj, "MERGED", False, 0, 0, None, 0)
        hooks_dir = tmp / "refuse-commit"
        hooks_dir.mkdir(exist_ok=True)
        hook = hooks_dir / "pre-commit"
        hook.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8", newline="\n")
        hook.chmod(0o755)
        g(ws, "config", "core.hooksPath", hooks_dir.as_posix())

    def replay_checkpoint():
        checkpoint_setup((12,), proj, proj, "MERGED", False, 0, 0, None, 0)
        body = f"https://github.com/example/project/pull/12 merged as merge-12-{checkpoint_before['sequence']}"
        g(
            ws,
            "commit",
            "-q",
            "--allow-empty",
            "-m",
            "chore(workspace): checkpoint source pr #12",
            "-m",
            body,
        )
        checkpoint_before["head"] = g(ws, "rev-parse", "HEAD")

    def kept_after_refusal():
        g(ws, "config", "--unset", "core.hooksPath")
        return checkpoint_result((12,), proj, False, True, False, None)

    # A main checkout's Stop commits pending workspace changes (sync_main), unless busy.
    stop_before = {}

    def stop_setup(dirty=True, busy=None, refuse=False):
        def before() -> None:
            clear_pending()
            stop_before["head"] = g(ws, "rev-parse", "HEAD")
            if dirty:
                append(ws, "s1")
            if busy:
                (ws / ".git" / busy).write_text(
                    stop_before["head"] + "\n", encoding="utf-8"
                )
            if refuse:
                refused_commit()
                clear_pending()

        return before

    def stop_result(committed, busy=None, refuse=False):
        def after() -> str | None:
            if busy:
                (ws / ".git" / busy).unlink()
            if refuse:
                g(ws, "config", "--unset", "core.hooksPath")
            head = g(ws, "rev-parse", "HEAD")
            problem = None
            if (head != stop_before["head"]) != committed:
                problem = f"main workspace commit expected={committed}"
            elif committed:
                if g(ws, "rev-list", "--count", f"{stop_before['head']}..HEAD") != "1":
                    problem = "expected exactly one workspace commit"
                elif (
                    g(ws, "log", "-1", "--format=%s")
                    != "chore(workspace): sync session abcdef12"
                ):
                    problem = "wrong workspace commit subject"
                elif g(ws, "log", "-1", "--format=%b") != "DECISION_LOG.md":
                    problem = "workspace commit body should list the staged path"
                elif g(ws, "status", "--porcelain"):
                    problem = "workspace commit left changes behind"
            g(ws, "commit", "-qam", "stop fixture cleanup")  # no-op when clean
            return problem

        return after

    def stop(committed=True, dirty=True, busy=None, refuse=False, out=""):
        return {
            **sync("commit", proj),
            "stdin": {"cwd": str(proj), "session_id": "abcdef1234567890"},
            "out": out,
            "before": stop_setup(dirty, busy, refuse),
            "after": stop_result(committed, busy, refuse),
        }

    # attribution.commit: a user settings file sets the line, a project-local file may hide it.
    signer = tmp / "claude-config-signed"
    signer.mkdir()
    (signer / "settings.json").write_text(
        '{"attribution": {"commit": "Signed T"}}', encoding="utf-8"
    )
    signed_env = {**who, "CLAUDE_CONFIG_DIR": str(signer)}
    local_settings = proj / ".claude" / "settings.local.json"

    def hide_line() -> None:
        local_settings.parent.mkdir(exist_ok=True)
        local_settings.write_text('{"attribution": {"commit": ""}}', encoding="utf-8")
        stop_setup()()

    def stop_body(expected: str):
        def after() -> str | None:
            local_settings.unlink(missing_ok=True)
            got = g(ws, "log", "-1", "--format=%b")
            g(ws, "commit", "-qam", "stop fixture cleanup")  # no-op when clean
            return None if got == expected else f"workspace commit body {got!r}"

        return after

    def signed_stop(expected: str, before) -> dict:
        return {
            **sync("commit", proj),
            "stdin": {"cwd": str(proj), "session_id": "abcdef1234567890"},
            "env": signed_env,
            "out": "",
            "before": before,
            "after": stop_body(expected),
        }

    def main_appends() -> None:
        # The main checkout commits m1 and leaves m2 uncommitted, as a live session would.
        append(ws, "m1")
        g(ws, "commit", "-q", "-am", "m1")
        append(ws, "m2")

    def merging(repo: Path) -> bool:
        return subprocess.run(["git", "-C", str(repo), "rev-parse", "-q", "--verify", "MERGE_HEAD"],
                              capture_output=True).returncode == 0  # fmt: skip

    def merged_with_dirty_log() -> str | None:
        if problem := settled(ws, "w1", "m1", "m2"):
            return problem
        if "DECISION_LOG.md" not in g(ws, "status", "--porcelain"):
            return "m2 should stay uncommitted"
        return None

    wt2 = tmp / "wt2"

    def commit_v1() -> None:
        append(wt2 / ".agents_workspace", "v1")
        g(wt2 / ".agents_workspace", "commit", "-q", "-am", "v1")

    def caught_up_at_end() -> str | None:
        if problem := settled(ws, "v1", "m2"):
            return problem
        return (
            None
            if (ws / "notes.txt").read_text(encoding="utf-8") == "m"
            else "notes.txt changed"
        )

    def both_edit_notes() -> None:
        for repo, text in ((wt_ws, "w"), (ws, "m")):
            (repo / "notes.txt").write_text(text, encoding="utf-8")
            g(repo, "add", "notes.txt")
            g(repo, "commit", "-q", "-m", "notes")

    def conflict_aborted() -> str | None:
        if merging(ws) or (ws / "notes.txt").read_text(encoding="utf-8") != "m":
            return (
                "a failed merge should be aborted, leaving the main notes.txt as it was"
            )
        return (
            None
            if "m2" in (ws / "DECISION_LOG.md").read_text(encoding="utf-8")
            else "m2 lost"
        )

    # sync-agents-workspace create(): a plan left uncommitted in the main workspace reaches a new
    # worktree's workspace, on its own project so the sequence above is untouched.
    proj2 = tmp / "proj2"
    ws2 = proj2 / ".agents_workspace"
    for d, branch in ((proj2, "main"), (ws2, "ws")):
        d.mkdir(parents=True)
        (d / "README.md").write_text("x\n", encoding="utf-8")
        g(d, "init", "-q", "-b", branch)
        g(d, "add", ".")
        g(d, "commit", "-q", "-m", "x")
    plan_rel = Path("product") / "plan"
    sync_subject = "chore(workspace): sync main before worktree {}"

    def pending_plan(name: str, branch_first: bool = False, merge_head: bool = False):
        def before() -> None:
            if branch_first:  # the ceh-ws/ branch exists from an earlier session
                g(ws2, "branch", f"ceh-ws/ws/{name}")
            if merge_head:  # the user's own merge in progress
                (ws2 / ".git" / "MERGE_HEAD").write_text(
                    g(ws2, "rev-parse", "HEAD") + "\n", encoding="utf-8"
                )
            (ws2 / plan_rel).mkdir(parents=True, exist_ok=True)
            (ws2 / plan_rel / f"{name}.yaml").write_text("x\n", encoding="utf-8")
            g(proj2, "worktree", "add", "-q", "-b", name, str(tmp / name))

        return before

    def plan_reached(name: str) -> str | None:
        if not (tmp / name / ".agents_workspace" / plan_rel / f"{name}.yaml").is_file():
            return (
                f"{name}: the uncommitted plan did not reach the worktree's workspace"
            )
        got = g(ws2, "log", "-1", "--format=%s")
        return (
            None
            if got == sync_subject.format(name)
            else f"{name}: main workspace commit {got!r}"
        )

    def no_commit_in_merge() -> str | None:
        got = g(ws2, "log", "-1", "--format=%s")
        (ws2 / ".git" / "MERGE_HEAD").unlink()
        return (
            f"committed during the user's merge: {got!r}"
            if got == sync_subject.format("wt5")
            else None
        )

    create_fixtures = [
        {**sync("start", tmp / "wt3"), "out": "", "before": pending_plan("wt3"), "after": lambda: plan_reached("wt3")},
        {**sync("start", tmp / "wt4"), "out": "", "before": pending_plan("wt4", branch_first=True), "after": lambda: plan_reached("wt4")},
        {**sync("start", tmp / "wt5"), "out": "", "before": pending_plan("wt5", merge_head=True), "after": no_commit_in_merge},
        # SessionStart tells the agent to commit its own workspace files, in either checkout.
        {**sync("start", tmp / "wt3"), "stdin": {"hook_event_name": "SessionStart", "cwd": str(tmp / "wt3")}, "out": "commit skill's Workspace section"},
        {**sync("start", proj2), "stdin": {"hook_event_name": "SessionStart", "cwd": str(proj2)}, "out": "commit skill's Workspace section"},
    ]  # fmt: skip

    # sync-agents-workspace on SubagentStart and SubagentStop: a subagent in its own worktree,
    # agent-<agent_id>, gets a workspace and merges it back, on its own project.
    proj3 = tmp / "proj3"
    ws3 = proj3 / ".agents_workspace"
    for d, branch in ((proj3, "main"), (ws3, "ws")):
        d.mkdir(parents=True)
        (d / "README.md").write_text("x\n", encoding="utf-8")
        g(d, "init", "-q", "-b", branch)
        g(d, "add", ".")
        g(d, "commit", "-q", "-m", "x")
    a1, a2, a3, sess = (
        tmp / "agents" / n for n in ("agent-a1", "agent-a2", "agent-a3", "sess")
    )
    pending3 = ws3 / ".git" / "ceh-checkpoint-pending"
    sub_before = {}

    def subagent(arg: str, hook: str, cwd: Path, agent_id: str, **extra) -> dict:
        return {
            **sync(arg, cwd),
            "env": checkpoint_env,
            "stdin": {"hook_event_name": hook, "cwd": str(cwd), "agent_id": agent_id, "agent_type": "general-purpose"},
            "out": "",
            **extra,
        }  # fmt: skip

    def add_wt(path: Path) -> None:
        g(proj3, "worktree", "add", "-q", "-b", path.name, str(path))
        sub_before["head"] = g(ws3, "rev-parse", "HEAD")

    def ws_branch(path: Path, expected: str) -> str | None:
        got = (
            g(path / ".agents_workspace", "branch", "--show-current")
            if (path / ".agents_workspace").is_dir()
            else "no folder"
        )
        return None if got == expected else f"{path.name}: expected workspace branch {expected}, got {got!r}"  # fmt: skip

    def hold_lock() -> None:
        """Hold the main workspace's index lock for one second, as a concurrent git process would."""
        if timer := sub_before.get(
            "timer"
        ):  # an earlier fixture's timer must not free this lock
            timer.join()
        lock = ws3 / ".git" / "index.lock"
        lock.write_text("", encoding="utf-8")
        sub_before["timer"] = threading.Timer(1.0, lambda: lock.unlink(missing_ok=True))
        sub_before["timer"].start()

    def unchanged_main(problem: str) -> str | None:
        return problem if g(ws3, "rev-parse", "HEAD") != sub_before["head"] else None

    def dirty_main() -> None:
        sub_before["head"] = g(ws3, "rev-parse", "HEAD")
        (ws3 / "main.txt").write_text("m\n", encoding="utf-8")

    def main_untouched() -> str | None:
        (ws3 / "main.txt").unlink()
        return unchanged_main(
            "a subagent event in the main checkout committed the main workspace"
        )

    def agent_record() -> None:
        pending3.mkdir(exist_ok=True)
        (pending3 / "pr-31").write_text(f"{a1.as_posix()}\n31\n", encoding="utf-8")
        (gh_stub / "code").write_text("0", encoding="utf-8")
        merged = dt.datetime.now(dt.timezone.utc).isoformat()
        (gh_stub / "31.json").write_text(json.dumps({"state": "MERGED", "number": 31, "url": "https://github.com/example/project/pull/31",
                                                     "mergeCommit": {"oid": "merge-31"}, "mergedAt": merged}), encoding="utf-8")  # fmt: skip
        (a1 / ".agents_workspace" / "rec.txt").write_text("r\n", encoding="utf-8")

    def agent_merged() -> str | None:
        if g(ws3, "show", "HEAD:rec.txt") != "r":
            return "the subagent's record did not reach the main workspace"
        if not g(
            ws3,
            "log",
            "--format=%s",
            "--fixed-strings",
            "--grep=checkpoint source pr #31",
        ):
            return "the subagent's PR checkpoint did not reach the main workspace"
        return "the pending entry was not cleared" if any(pending3.iterdir()) else None

    def main_entry() -> None:
        pending3.mkdir(exist_ok=True)
        (pending3 / "pr-32").write_text(f"{proj3.as_posix()}\n32\n", encoding="utf-8")

    def entry_kept() -> str | None:
        kept = (pending3 / "pr-32").is_file()
        (pending3 / "pr-32").unlink(missing_ok=True)
        return (
            None
            if kept
            else "a SubagentStop in the main checkout took the main session's pending entry"
        )

    def session_worktree() -> None:
        add_wt(sess)
        g(
            ws3,
            "worktree",
            "add",
            "-q",
            "-b",
            "ceh-ws/ws/sess",
            str(sess / ".agents_workspace"),
        )
        (sess / ".agents_workspace" / "s.txt").write_text("s\n", encoding="utf-8")

    def session_untouched() -> str | None:
        if not g(sess / ".agents_workspace", "status", "--porcelain"):
            return "a subagent stop committed the session's worktree workspace"
        return unchanged_main("a subagent stop merged the session's worktree workspace")

    def locked_record() -> None:
        (a2 / ".agents_workspace" / "lock.txt").write_text("l\n", encoding="utf-8")
        hold_lock()

    def locked_plan() -> None:
        (ws3 / "plan.yaml").write_text("p\n", encoding="utf-8")
        add_wt(a3)
        hold_lock()

    subagent_fixtures = [
        subagent("start", "SubagentStart", a1, "a1", before=lambda: add_wt(a1), after=lambda: ws_branch(a1, "ceh-ws/ws/agent-a1")),
        subagent("start", "SubagentStart", a2, "agent-a2", before=lambda: add_wt(a2), after=lambda: ws_branch(a2, "ceh-ws/ws/agent-a2")),
        subagent("start", "SubagentStart", proj3, "a1", before=dirty_main, after=main_untouched),
        subagent("subagent-end", "SubagentStop", a1, "a1", before=agent_record, after=agent_merged),
        subagent("subagent-end", "SubagentStop", proj3, "a1", before=main_entry, after=entry_kept),
        subagent("subagent-end", "SubagentStop", sess, "a9", before=session_worktree, after=session_untouched),
        subagent("subagent-end", "SubagentStop", a2, "agent-a2", before=locked_record,
                 after=lambda: None if g(ws3, "show", "HEAD:lock.txt") == "l" else "a held index lock stopped the merge"),
        subagent("start", "SubagentStart", a3, "a3", before=locked_plan,
                 after=lambda: None if (a3 / ".agents_workspace" / "plan.yaml").is_file() else "a held index lock kept the plan from the new workspace"),
    ]  # fmt: skip

    # artifact-render-hook and generated-md-guard: plan/v2 YAML in tmp/product/plan.
    good_plan = (
        "schema: plan/v2\ntitle: Count words\nstatus: ready\ncreated: 2026-11-06\n"
        "goal: |\n  A CLI that counts words.\nscope:\n  in:\n    - Count the words in a file\n"
        "  out: []\ndesign:\n  - topic: Stack.\n    decision: |\n      Python stdlib.\n"
        "phases:\n  - name: CLI\n    builds: |\n      The counter.\n    check: |\n"
        "      `python wc.py README.md` prints a number.\n    status: todo\nopen: []\n"
        "record:\n  - date: 2026-11-06\n    event: Planned\n    details: status ready\n"
    )
    no_check = good_plan.replace(
        "    check: |\n      `python wc.py README.md` prints a number.\n", ""
    )
    yamls = {
        "ok": good_plan,
        "broken": no_check,
        "dashed": "---\n# a comment first\n" + no_check,
        "no-schema": good_plan.replace("schema: plan/v2\n", ""),
    }
    for name, text in yamls.items():
        (plans / f"{name}.yaml").write_text(text, encoding="utf-8")
    # The same keyless plan in a workspace, where its place alone makes it a plan.
    ws_plans = tmp / "keyless" / ".agents_workspace" / "product" / "plan"
    ws_plans.mkdir(parents=True)
    (ws_plans / "no-schema.yaml").write_text(yamls["no-schema"], encoding="utf-8")
    # A plan outside a workspace whose key is there but names no version.
    (plans / "bad-key.yaml").write_text("schema: plan\n", encoding="utf-8")
    other_yaml = tmp / "config.yaml"
    other_yaml.write_text("key: value\n", encoding="utf-8")
    generated = plans / "gen.md"
    generated.write_text(
        "---\nschema: plan/v2\ngenerated_from: gen.yaml\n---\n", encoding="utf-8"
    )

    def write(name: str) -> dict:
        return {
            "tool_name": "Write",
            "tool_input": {"file_path": (plans / name).as_posix()},
        }

    def rendered(name: str) -> str | None:
        md = plans / f"{name}.md"
        ok = md.is_file() and "generated_from: ok.yaml" in md.read_text(
            encoding="utf-8"
        )
        return None if ok else f"{md.name} was not rendered"

    def not_rendered(name: str):
        return lambda: (
            f"{name}.md was rendered" if (plans / f"{name}.md").exists() else None
        )

    no_uv = {"PATH": str(tmp / "no-uv")}
    have_uv = shutil.which("uv") is not None

    def artifact_fixtures(plugin: str, full: bool) -> list[dict]:
        """The artifact hooks of one plugin. The copies are byte-identical (checks/artifact_models.py),
        so the full set runs once and each other copy runs a smoke test of each path."""
        rh, mg = f"{plugin}/artifact-render-hook.py", f"{plugin}/generated-md-guard.py"
        # Running artifact.py needs uv: skipped without it, as shellcheck is in checks/scripts.py.
        uv = [
            {"script": rh, "stdin": write("ok.yaml"), "out": "", "after": lambda: rendered("ok")},
            {"script": rh, "stdin": write("broken.yaml"), "out": '"decision": "block"', "after": not_rendered("broken")},
        ] + ([
            {"script": rh, "stdin": write("dashed.yaml"), "out": "phases.0.check"},
            {"script": rh, "stdin": write_at(ws_plans / "no-schema.yaml"), "out": "no 'schema:"},
            {"script": rh, "stdin": write("bad-key.yaml"), "out": "no 'schema:"},
            # Outside a workspace and with no key, it is the project's own file.
            {"script": rh, "stdin": write("no-schema.yaml"), "out": ""},
            # One write seen by two installed copies: the first claims it, the second stays quiet.
            # One copy run twice, because each batch has its own temp folder.
            {"script": rh, "stdin": {**write("broken.yaml"), "session_id": "claim", "tool_use_id": "toolu_claim"}, "out": '"decision": "block"'},
            {"script": rh, "stdin": {**write("broken.yaml"), "session_id": "claim", "tool_use_id": "toolu_claim"}, "out": ""},
        ] if full else [])  # fmt: skip
        smoke = [
            {
                "script": rh,
                "stdin": write("broken.yaml"),
                "env": no_uv,
                "out": "uv is not installed",
            },
            {"script": mg, "stdin": edit(generated.as_posix()), "out": "gen.yaml"},
            {"script": mg, "stdin": edit(plan_p), "out": ""},
        ]
        rest = [
            {"script": rh, "stdin": {"tool_name": "Write", "tool_input": {"file_path": other_yaml.as_posix()}}, "env": no_uv, "out": ""},
            {"script": rh, "stdin": write("p.md"), "env": no_uv, "out": ""},
            {"script": rh, "stdin": write("broken.yaml"), "env": no_uv, "repeat": 2, "out": ""},
            {"script": rh, "stdin": write("broken.yaml"), "env": {**no_uv, "CEH_ARTIFACT_CHECK": "off"}, "out": ""},
            {"script": rh, "stdin": write("broken.yaml"), "env": {**no_uv, "CEH_DISABLED_HOOKS": "artifact-render-hook"}, "out": ""},
            {"script": mg, "stdin": edit(generated.as_posix()), "out": "Edit "},
            {"script": mg, "stdin": edit(generated.as_posix()), "env": {"CEH_ARTIFACT_CHECK": "off"}, "out": ""},
            {"script": mg, "stdin": edit(generated.as_posix()), "env": {"CEH_DISABLED_HOOKS": "generated-md-guard"}, "out": ""},
        ] if full else []  # fmt: skip
        return (uv if have_uv else []) + smoke + rest

    # evidence/v2 in ceh-testing: each EVIDENCE.yaml in its own product/ folder, since the hook
    # finds a spine file by its stem.
    na = "{status: not run}"
    good_ev = (
        "schema: evidence/v2\nproduct: Demo\nruns:\n  - date: 2026-11-07\n    sha: abc1234\n"
        "    tree: clean\n    areas:\n"
        "      tests: {status: passed, result: 3 passed, checked_at: abc1234}\n"
        f"      qa: {na}\n      performance: {na}\n      security: {na}\n"
        f"      usability: {na}\n      plan: {na}\n"
        "    open_issues: []\n    claims: []\n    not_run:\n"
        + "".join(
            f"      - {{area: {a}, reason: none, skill: x}}\n"
            for a in ("qa", "performance", "security", "usability", "plan")
        )
    )
    stray = tmp / "notes" / "STRATEGY.yaml"
    stray.parent.mkdir(exist_ok=True)
    stray.write_text("key: value\n", encoding="utf-8")

    def write_at(p) -> dict:
        return {"tool_name": "Write", "tool_input": {"file_path": p.as_posix()}}

    def spine_fixtures(
        plugin: str,
        stem: str,
        good: str,
        bad: str,
        field: str,
        marker: str | tuple[str, ...],
    ) -> list[dict]:
        """One spine format's hooks in the plugin that owns it: render a valid file, block a bad
        one naming `field`, report a missing schema key in a workspace, leave a project's own file
        of that name and plan YAML alone, warn without uv."""
        keyless = good.split("\n", 1)[1]
        files = {
            "ok": (good, "product"),
            "bad": (bad, "product"),
            "no-schema": (keyless, ".agents_workspace/product"),
            "own": (keyless, "product"),
            "own-business": (keyless, "business"),
            "own-beside-md": (keyless, "docs"),
        }
        at = {}
        for name, (text, place) in files.items():
            folder = tmp / f"{stem}-{name}" / place
            folder.mkdir(parents=True, exist_ok=True)
            at[name] = folder / f"{stem}.yaml"
            at[name].write_text(text, encoding="utf-8")
        at["own-beside-md"].with_suffix(".md").write_text("# Ours\n", encoding="utf-8")

        def rendered() -> str | None:
            md = at["ok"].with_suffix(".md")
            markers = (marker,) if isinstance(marker, str) else marker
            ok = md.is_file() and all(
                m in md.read_text(encoding="utf-8") for m in markers
            )
            return None if ok else f"{stem}.md was not rendered"

        rh = f"{plugin}/artifact-render-hook.py"
        return ([
            {"script": rh, "stdin": write_at(at["ok"]), "out": "", "after": rendered},
            {"script": rh, "stdin": write_at(at["bad"]), "out": field},
            {"script": rh, "stdin": write_at(at["no-schema"]), "out": "no 'schema:"},
            # A plan plugin holds no model of this format, so the file is not its to check.
            {"script": "ceh-check-build-against-plan/artifact-render-hook.py", "stdin": write_at(at["no-schema"]), "out": ""},
        ] if have_uv else []) + [
            {"script": rh, "stdin": write_at(at["bad"]), "env": no_uv, "out": "uv is not installed"},
            # A checked file without uv warns, so an empty output shows each of these was skipped.
            *[{"script": rh, "stdin": write_at(at[n]), "env": no_uv, "out": ""} for n in ("own", "own-business", "own-beside-md")],
            {"script": f"{plugin}/generated-md-guard.py", "stdin": edit(generated.as_posix()), "out": "gen.yaml"},
            # A relative file_path resolves against the payload cwd, not the hook's own cwd.
            {"script": f"{plugin}/generated-md-guard.py", "stdin": edit("gen.md", cwd=str(plans)), "out": "gen.yaml"},
        ]  # fmt: skip

    good_arch = (
        "schema: architecture/v3\noverview:\n  bullets:\n    - It counts words.\n"
        "  flow: |\n    flowchart LR\n        a --> b\ndiagrams:\n"
        "  - {name: Components, planned: true, walkthrough: Read left to right., notice: [],"
        " mermaid: flowchart LR}\n"
        "technical_design:\n  - {topic: Stack, choice: Python., reason: One file.,"
        " parts: [{title: Runtime, body: uv.}]}\n"
        "key_decisions: []\n"
    )
    # A part one line over the limit: it has to become a topic of its own.
    long_part = tmp / "ARCHITECTURE-long-part" / "product" / "ARCHITECTURE.yaml"
    long_part.parent.mkdir(parents=True, exist_ok=True)
    long_part.write_text(
        good_arch.replace("body: uv.", 'body: "' + "\\n".join(["x"] * 31) + '"'),
        encoding="utf-8",
    )
    # Two topics that differ only in case: a plan cites an entry by its topic.
    twice = tmp / "ARCHITECTURE-twice" / "product" / "ARCHITECTURE.yaml"
    twice.parent.mkdir(parents=True, exist_ok=True)
    twice.write_text(
        good_arch.replace(
            "key_decisions: []",
            "  - {topic: stack, choice: Go., reason: Two.}\nkey_decisions: []",
        ),
        encoding="utf-8",
    )
    # A heading the renderer did not number: it would break the numbering and the Contents list.
    heading = tmp / "ARCHITECTURE-heading" / "product" / "ARCHITECTURE.yaml"
    heading.parent.mkdir(parents=True, exist_ok=True)
    heading.write_text(
        good_arch.replace("choice: Python.", 'choice: "a\\n\\n## H"'), encoding="utf-8"
    )
    good_vision = (
        "schema: vision/v2\nstatus: draft\nupdated: 2026-11-07\nidentity:\n  name: Wordy\n"
        "  sentence: a CLI.\n  is:\n    - {trait: Small, meaning: One file.}\n  is_not: [An editor.]\n"
        "vision: Counted. [assumed]\nscope: {text: Text., test: Does it count, refuses: Spelling.}\n"
        "goals:\n  - {goal: Fast, measure: Under a second.}\nnon_goals: []\n"
        "principles:\n  - {name: Simple, rule: Few flags., ask: Can it go}\n"
        "conflicts:\n  order:\n    - {principle: Simple, protects: ease}\n  example: For example, none.\n"
        "gaps: []\nextra_sections: []\nchanging: A PR.\n"
    )
    good_prd = (
        "schema: prd/v2\nstatus: draft\nupdated: 2026-11-22\nfeatures:\n"
        "  - {id: F01, name: Count words, user: A writer, requirements: [R1. Wordy always prints the count.],"
        ' acceptance: ["A1 (R1, test). Given an empty file, then it prints 0."], depends_on: [], status: todo, plans: []}\n'
        "non_functional: []\nnon_goals: []\n"
    )
    good_fa = (
        "schema: functional-architecture/v1\nstatus: draft\nupdated: 2026-12-13\n"
        "product: Wordy\nsummary: What Wordy does.\n"
        'system: {how_to_read: Top to bottom., diagram: "flowchart TD\\n  you --> F01",'
        " not_drawn: []}\n"
        "features:\n  - {id: F01, name: Count words, summary: Counts the words.,"
        " takes_in: A file., does: Counts., passes_on: The count., user_steps_in: nowhere.,"
        " cases: []}\n"
        "states: []\n"
    )
    # F02 replaced F03, so the file renders its history section.
    replaced_prd = (
        good_prd.replace(
            "non_functional",
            "  - {id: F02, name: Count lines, user: A writer, requirements: [R1. Wordy always prints the lines.],"
            ' acceptance: ["A1 (R1, test). Given an empty file, then it prints 0."], depends_on: [], status: built, plans: []}\n'
            "non_functional",
        )
        + "replaced:\n  - {id: F03, name: Count pages, date: 2026-11-22, replaced_by: [F02],"
        " reason: Pages depend on the font., plans: []}\n"
    )
    good_bp = (
        "schema: business-plan/v3\nstatus: draft\ncreated: 2026-11-07\nupdated: 2026-11-07\n"
        "product: Wordy\nstage: idea\nderived_from: []\npmf_gate: 2\nsections:\n"
        + "".join(
            f"  {k}: {{body: '', subsections: []}}\n"
            for k in (
                "executive_summary", "problem", "target_customer", "value_proposition",
                "solution", "alternatives", "market", "business_model", "go_to_market",
                "traction", "financials", "risks", "milestones",
            )
        )
    )  # fmt: skip

    def report_fixtures(
        plugin: str,
        stem: str,
        good: str,
        bad: str,
        field: str,
        marker: str,
        tag: str = "",
    ) -> list[dict]:
        """One report format's render hook: render a valid file, block a bad one naming `field`,
        and skip one with no schema key, since a report is found by its key, not its place. Each
        file is `<stem>.yaml` in its own folder, `report-<tag or stem>/<ok|bad|none>/`."""
        at = {}
        for name, text in {
            "ok": good,
            "bad": bad,
            "none": good.split("\n", 1)[1],
        }.items():
            folder = tmp / f"report-{tag or stem}" / name
            folder.mkdir(parents=True, exist_ok=True)
            at[name] = folder / f"{stem}.yaml"
            at[name].write_text(text, encoding="utf-8")

        def rendered() -> str | None:
            md = at["ok"].with_suffix(".md")
            ok = md.is_file() and marker in md.read_text(encoding="utf-8")
            return None if ok else f"{md.name} was not rendered"

        rh = f"{plugin}/artifact-render-hook.py"
        return [
            {"script": rh, "stdin": write_at(at["ok"]), "out": "", "after": rendered},
            {"script": rh, "stdin": write_at(at["bad"]), "out": field},
            {"script": rh, "stdin": write_at(at["none"]), "out": ""},
        ] if have_uv else []  # fmt: skip

    good_qa = (
        "schema: qa-report/v2\napp: Wordy\ncommit: abc1234\nmode: report\ndate: 2026-11-10 12:04\n"
        "launched_with: {command: wordy, entry: CLI}\ncharters:\n"
        "  - {charter: Explore counting with inputs to find crashes, actions_used: 20, bugs: []}\n"
        "bugs: []\nusability_notes: []\nnot_explored: []\n"
    )
    good_perf = (
        "schema: perf-report/v2\nmetric: search\ncommit: abc1234\ncommand: wordy search\n"
        "machine: laptop\ninput: 10k docs\nunit: ms\nspread: range\nattempts:\n"
        "  - {attempt: baseline, change: abc1234, median: 120, low: 110, high: 130,"
        " within_noise: false, kept: false}\n"
    )
    good_sec = (
        "schema: security-audit/v2\nrepo: wordy\ncommit: abc1234\ndate: 2026-11-10\n"
        "attack_surface: |\n  One CLI entry point.\nfindings:\n"
        "  - {severity: high, confidence: confirmed, category: Injection, attacker: local user,"
        " location: 'wordy.py:12', attack: Shell from a file name, fix: Pass a list}\n"
        "possible: []\nnot_checked: []\n"
    )
    sec = "ceh-security-audit"
    security_fixtures = [
        *report_fixtures(sec, "SECURITY_AUDIT", good_sec, good_sec.replace("severity: high", "severity: severe"), "findings.0.severity", "# Security audit: wordy"),
        # report_fixtures writes its files with or without uv.
        {"script": f"{sec}/artifact-render-hook.py", "stdin": write_at(tmp / "report-SECURITY_AUDIT" / "bad" / "SECURITY_AUDIT.yaml"), "env": no_uv, "out": "uv is not installed"},
        # ceh-security-audit holds no plan model, so a plan YAML is not its to check.
        {"script": f"{sec}/artifact-render-hook.py", "stdin": write("broken.yaml"), "env": no_uv, "out": ""},
        {"script": f"{sec}/generated-md-guard.py", "stdin": edit(generated.as_posix()), "out": "gen.yaml"},
    ]  # fmt: skip
    # The three usability reviews. Two share the name UX_REVIEW.yaml, and a missing top-level
    # commit is blocked under each schema.
    rounds_4_5 = "rounds:\n  - {date: 2026-11-10, commit: abc1234, gate: {score: 4, out_of: 5, na: 0}}\n"
    good_fr = (
        "schema: first-run-review/v1\ntarget: wordy\ndate: 2026-11-10\ncommit: abc1234\n"
        "verdict: Not yet\nverdict_detail: One criterion fails.\n"
        + rounds_4_5
        + "goal: Count words\nmilestones:\n  - {name: M1, budget: 5}\naudience: A terminal user.\n"
        "frozen_set: The README.\nwalkers: {run: [Novice], skipped: [], mode: serially}\n"
        "gate: {score: 4, out_of: 5, na: 0}\nresults: []\nminutes: 5\nfindings: []\n"
        "hypotheses: []\nnot_covered: []\n"
    )
    good_ia = (
        "schema: interface-review/v1\ntarget: wordy\nsurface: CLI\ndate: 2026-11-10\n"
        "commit: abc1234\nverdict: Done\nverdict_detail: The gate passes.\nrounds:\n"
        "  - {date: 2026-11-10, commit: abc1234, gate: {score: 4, out_of: 4, na: 1}}\n"
        "goals:\n  - {goal: Count words, budget: 5}\naudience: A terminal user.\n"
        "allowlist: The help text.\nwalkers: {run: [Novice], skipped: []}\n"
        "gate: {score: 4, out_of: 4, na: 1}\nfive_questions: []\nfindings: []\nhypotheses: []\n"
        "delegated: []\nnot_covered: []\n"
    )
    good_em = (
        "schema: error-messages-review/v1\ntarget: wordy\ndate: 2026-11-10\n"
        "commit: abc1234\nverdict: Done\nverdict_detail: No Blocker row is open.\n"
        "rounds:\n  - {date: 2026-11-10, commit: abc1234}\n"
        "harvested: 2\nalready_complete: 1\nrows: []\nsystemic: []\n"
    )
    # An old interface-audit/v2 report: no model reads it any more, so the hook stays silent.
    old_ia = tmp / "report-old-interface" / "UX_AUDIT.yaml"
    old_ia.parent.mkdir(parents=True, exist_ok=True)
    old_ia.write_text(
        "schema: interface-audit/v2\ntarget: wordy\nrun: 7\n", encoding="utf-8"
    )
    ux = "ceh-usability"

    def no_commit(text: str) -> str:
        return text.replace("\ncommit: abc1234\n", "\n", 1)

    usability_fixtures = [
        *report_fixtures(ux, "UX_REVIEW", good_fr, no_commit(good_fr), "commit", "**Gate:** 4/5", "first-run"),
        *report_fixtures(ux, "UX_REVIEW", good_ia, no_commit(good_ia), "commit", "**Gate:** 4/4, 1 N/A", "interface"),
        *report_fixtures(ux, "ERROR_MESSAGES", good_em, good_em.replace("already_complete: 1", "already_complete: 3"), "already_complete", "# Error messages review: wordy"),
        {"script": f"{ux}/artifact-render-hook.py", "stdin": write_at(old_ia), "out": ""},
        {"script": f"{ux}/artifact-render-hook.py", "stdin": write_at(tmp / "report-first-run" / "bad" / "UX_REVIEW.yaml"), "env": no_uv, "out": "uv is not installed"},
        {"script": f"{ux}/artifact-render-hook.py", "stdin": write("broken.yaml"), "env": no_uv, "out": ""},
        {"script": f"{ux}/generated-md-guard.py", "stdin": edit(generated.as_posix()), "out": "gen.yaml"},
    ]  # fmt: skip
    # The fix record: ceh-coding-conduct writes it and ceh-testing completes it, so both check it.
    good_fix = (
        "schema: fix-record/v3\nstatus: diagnosed\ndate: 2026-11-10\ntitle: Word counting\n"
        "issues:\n  - title: Count drops the last word\n    status: diagnosed\n"
        "    symptom: {command: wordy count a.txt, output: 2 words instead of 3}\n    diagnosis:\n      rows:\n"
        "        - {hypothesis: The split drops a trailing token, refuted_by: Three words with a newline count 3,"
        " result: confirmed, output: counts 2}\n"
        "    cause: {location: 'wordy.py:12', chain: The loop stops one short.}\n    prediction: []\n"
        "    tests: []\n    unverified: none\n"
    )
    cc = "ceh-coding-conduct"
    no_confirmed = good_fix.replace("result: confirmed", "result: standing")
    # A source backslash before a pipe must survive into the rendered cell.
    fix_pipe = tmp / "report-fix-pipe" / "count-drops-last-word.yaml"
    fix_pipe.parent.mkdir(parents=True)
    fix_pipe.write_text(
        good_fix.replace(
            "hypothesis: The split drops a trailing token", "hypothesis: 'a \\| b'"
        ),
        encoding="utf-8",
    )

    def fix_pipe_kept() -> str | None:
        md = fix_pipe.with_suffix(".md")
        ok = md.is_file() and "a &#92;\\| b" in md.read_text(encoding="utf-8")
        return None if ok else f"{md.name} lost the backslash before a pipe"

    # plan and previous: the workspace path, the plural folders and the old root form a record
    # saved earlier holds, and a path outside both, which the model rejects.
    fix_paths = {
        "new": (
            ".agents_workspace/product/plan/wordy.yaml",
            ".agents_workspace/product/fix/old.yaml",
        ),
        "plural": (
            ".agents_workspace/product/plans/wordy.yaml",
            ".agents_workspace/product/fixes/old.yaml",
        ),
        "old": ("product/plans/wordy.md", "product/fixes/old.md"),
        "bad": ("product/plan/wordy.yaml", "docs/fixes/old.md"),
    }
    for form, (plan_path, previous) in fix_paths.items():
        p = tmp / "report-fix-paths" / form / "count-drops-last-word.yaml"
        p.parent.mkdir(parents=True)
        p.write_text(
            good_fix + f"plan: {plan_path}\nprevious: {previous}\n", encoding="utf-8"
        )

    def fix_path(form: str, plugin: str, out: str) -> dict:
        p = tmp / "report-fix-paths" / form / "count-drops-last-word.yaml"
        return {
            "script": f"{plugin}/artifact-render-hook.py",
            "stdin": write_at(p),
            "out": out,
        }

    fix_record_fixtures = ([
        {"script": f"{cc}/artifact-render-hook.py", "stdin": write_at(fix_pipe), "out": "", "after": fix_pipe_kept},
        *[fix_path(form, plugin, "previous" if form == "bad" else "")
          for plugin in (cc, "ceh-testing") for form in fix_paths],
    ] if have_uv else []) + [
        *report_fixtures(cc, "count-drops-last-word", good_fix, no_confirmed, "issues.0: Value error, diagnosis.rows", "## 1. Count drops the last word", "fix-cc"),
        *report_fixtures("ceh-testing", "count-drops-last-word", good_fix, no_confirmed, "issues.0: Value error, diagnosis.rows", "## 1. Count drops the last word", "fix-testing"),
        {"script": f"{cc}/artifact-render-hook.py", "stdin": write_at(tmp / "report-fix-cc" / "bad" / "count-drops-last-word.yaml"), "env": no_uv, "out": "uv is not installed"},
        # ceh-coding-conduct holds no plan model, so a plan YAML is not its to check.
        {"script": f"{cc}/artifact-render-hook.py", "stdin": write("broken.yaml"), "env": no_uv, "out": ""},
        {"script": f"{cc}/generated-md-guard.py", "stdin": edit(generated.as_posix()), "out": "gen.yaml"},
    ]  # fmt: skip
    # The session handoff: hand-off-session writes and loads it, whats-next reads it.
    good_handoff = (
        'schema: handoff/v2\nsaved: "2026-11-10 12:00"\nsession: abcd1234\n'
        "header:\n  - '**Window:** 5h at 92%, resets at 14:00'\nrepo: '/work/wordy'\nbranch: main\n"
        "fields: []\ngoal: [Count words]\ndone: []\nin_flight: []\nopen: [Run the tests]\n"
        "decisions_pending: []\nresume_with: git checkout main\n"
    )
    es = "ceh-every-session"
    handoff_fixtures = [
        *report_fixtures(es, "20261110-120000-7c9e6679-7425-40de-944b-e07fc1f90ae7-handoff", good_handoff, good_handoff.replace("open: [Run the tests]", "open: []"), "open", "# Handoff — 2026-11-10 12:00", "handoff"),
        {"script": f"{es}/artifact-render-hook.py", "stdin": write_at(tmp / "report-handoff" / "bad" / "20261110-120000-7c9e6679-7425-40de-944b-e07fc1f90ae7-handoff.yaml"), "env": no_uv, "out": "uv is not installed"},
    ]  # fmt: skip
    # The orchestration file, one per repo per machine: orchestrate-worker-sessions writes it after
    # every event. Each bad file breaks one rule only.
    good_oi = (
        "schema: orchestration-instance/v2\nworkers_started: 1\nworkers:\n"
        "  - name: docs-sweep-w1\n    session_id: 2a219246\n    reports_to: main-1\n    model: inherit\n"
        "    worktree: .claude/worktrees/docs-sweep-w1\n"
        '    branch: worktree-docs-sweep-w1\n    status: idle\n    started: "2026-11-25 12:01"\n'
        '    last_active: "2026-11-25 12:20"\n    tasks:\n'
        "      - id: t1\n        goal: Fix the typo in docs/a.md\n        scope: docs/a.md only\n"
        "        inputs: [docs/a.md]\n        done_when: grep finds no typo\n        commit: true\n"
        '        sent: "2026-11-25 12:02"\n        status: reported\n        report:\n'
        '          received: "2026-11-25 12:20"\n          status: done\n          summary: Fixed it\n'
        "          files: [docs/a.md]\n          checks: [{command: grep -c teh docs/a.md, result: '0'}]\n"
        "          needs_user: none\n"
    )
    oi_stem = "my-machine"
    oi = "ceh-session-orchestration"
    oi_task = (
        "      - {id: t1, goal: Again, scope: docs, inputs: [], done_when: x, commit: false,"
        ' sent: "2026-11-25 12:21", status: sent}\n'
    )

    def oi_worker(name: str) -> str:
        return (
            f"  - {{name: {name}, reports_to: main-1, model: inherit, worktree: none, branch: none,"
            ' status: closed, started: "2026-11-25 12:21", last_active: "2026-11-25 12:21", tasks: []}\n'
        )

    # Held tasks: one queued for a worker with a named model, one fresh, one that follows it. The
    # task is `answered`, which keeps its report.
    oi_held = (
        "held:\n"
        '  - {goal: Land it, scope: x, inputs: [], done_when: x, commit: true, held: "2026-11-25 12:22", model: sonnet, worker: docs-sweep-w1}\n'
        '  - {goal: Next, scope: x, inputs: [], done_when: x, commit: true, held: "2026-11-25 12:23"}\n'
        '  - {goal: After, scope: x, inputs: [], done_when: x, commit: true, held: "2026-11-25 12:23", follows: true}\n'
    )
    good_held = good_oi.replace("status: reported", "status: answered") + oi_held
    # A worker in a hub's nested repository, and held entries that carry a repository or wait for
    # a worker: a fresh one, its chain, one waiting for the worker that fresh entry will start,
    # and one waiting for a named worker.
    oi_repo = good_oi.replace(
        "    model: inherit\n", "    model: inherit\n    repo: apps/billing\n", 1
    )
    oi_wait = (
        "held:\n"
        '  - {goal: First, scope: x, inputs: [], done_when: x, commit: true, held: "2026-11-25 12:21", repo: apps/billing}\n'
        '  - {goal: Chain, scope: x, inputs: [], done_when: x, commit: true, held: "2026-11-25 12:22", follows: true}\n'
        '  - {goal: Second, scope: x, inputs: [], done_when: x, commit: true, held: "2026-11-25 12:23", repo: apps/web, after: true}\n'
        '  - {goal: Third, scope: x, inputs: [], done_when: x, commit: true, held: "2026-11-25 12:24", repo: apps/billing, after: docs-sweep-w1}\n'
    )

    def oi_one(entry: str) -> str:
        return f'  - {{goal: A, scope: x, inputs: [], done_when: x, commit: true, held: "2026-11-25 12:21"{entry}}}\n'

    # A worker and held entries that carry an effort. good_oi, with `model: inherit` and no
    # effort, stays the older file that must still pass.
    oi_effort = (
        good_oi.replace("model: inherit\n", "model: opus\n    effort: high\n")
        + "held:\n"
        + oi_one(", model: sonnet, effort: low")
        + oi_one(", effort: max")
    )
    # A task that carries the session that received it. The renderer does not show it.
    oi_task_session = good_oi.replace(
        '        sent: "2026-11-25 12:02"\n',
        '        sent: "2026-11-25 12:02"\n        session_id: "3b1c0d2e"\n',
    )
    # A file written up to plugin version 1.0.37: a rejected task, and an accepted one the user
    # kept the worker open after. It must stay readable, and the worker waits for an answer.
    oi_old = good_oi.replace(
        "status: reported", "status: accepted\n        kept: true"
    ).replace(
        "    tasks:\n",
        "    tasks:\n      - {id: t2, goal: Again, scope: x, inputs: [], done_when: x, commit: true,"
        ' sent: "2026-11-25 12:01", status: rejected, report: {received: "2026-11-25 12:01",'
        " status: done, summary: x, files: [], checks: [], needs_user: none}}\n",
    )

    # A worker with its decision cards: an answered one, and an open one with every line.
    oi_card = good_oi.replace(
        "    tasks:\n",
        '    decisions:\n      - {id: w1.1, asked: "2026-11-25 12:20", state: answered, question: "Land it?", options: [Land, Close]}\n'
        '      - {id: w1.2, asked: "2026-11-25 12:21", state: open, question: "Keep a.md?", about: The old file,'
        " example: A reader opens both, waits_on: The landing, options: [Keep it (recommended), Delete it]}\n"
        "    tasks:\n",
    )

    # A report that lists its questions. good_oi's `needs_user: none` and oi_text are the older
    # one-text form, which must still pass.
    def oi_needs(value: str) -> str:
        return good_oi.replace("needs_user: none", f"needs_user: {value}")

    oi_asks = oi_needs(
        "[{question: 'Keep a.md?', options: ['Keep it', 'Delete it']},"
        " {question: 'May I install uv?', options: ['Yes', 'No']}]"
    ).replace(
        "    tasks:\n",
        '    decisions:\n      - {id: w1.1, asked: "2026-11-25 12:20", state: answered, question: "Keep a.md?", options: [Keep it, Delete it], answer: Keep it}\n'
        '      - {id: w1.2, asked: "2026-11-25 12:20", state: open, question: "May I install uv?", options: ["Yes", "No"]}\n'
        "    tasks:\n",
    )
    oi_text = oi_needs("'Question 1: keep a.md? Question 2: may I install uv?'")
    # A prepare report that asks nothing is a landing under way, however "nothing" is written.
    oi_prepare = good_oi.replace(
        "goal: Fix the typo in docs/a.md", "goal: Prepare branch x for landing"
    )

    oi_bad = {
        # Valid, among the bad ones: a list that holds one text.
        "needs-text-item": oi_needs("['Keep a.md?']"),
        "needs-one-option": oi_asks.replace("['Yes', 'No']", "['Yes']"),
        "needs-no-options": oi_needs("[{question: 'Keep a.md?'}]"),
        "card-other-worker": oi_card.replace("id: w1.2", "id: w2.2"),
        "card-twice": oi_card.replace("id: w1.2", "id: w1.1"),
        "card-one-option": oi_card.replace("options: [Land, Close]", "options: [Land]"),
        **{
            f"repo-{n}": oi_repo.replace("repo: apps/billing", f"repo: {v}")
            for n, v in (
                ("root", "/x"),
                ("drive", "C:/x"),
                ("backslash", "a\\b"),
                ("dot", ".claude/worktrees"),
            )
        },
        "repo-no-worktree": oi_repo.replace(
            "worktree: .claude/worktrees/docs-sweep-w1", "worktree: none"
        ),
        "held-worker-repo": good_oi
        + oi_held.replace("worker: docs-sweep-w1}", "worker: docs-sweep-w1, repo: a}"),
        "held-follows-repo": good_oi
        + oi_held.replace("follows: true}", "follows: true, repo: a}"),
        "after-worker": good_oi
        + oi_held.replace(
            "worker: docs-sweep-w1}", "worker: docs-sweep-w1, after: docs-sweep-w1}"
        ),
        "after-first": good_oi + "held:\n" + oi_one(", after: true"),
        "after-past-worker": good_oi
        + "held:\n"
        + oi_one(", worker: docs-sweep-w1")
        + oi_one(", after: true"),
        "after-past-waiting": good_oi
        + "held:\n"
        + oi_one("")
        + oi_one(", after: docs-sweep-w1")
        + oi_one(", after: true"),
        # Valid, among the bad ones: after: true right after a fresh entry.
        "after-past-fresh": good_oi + "held:\n" + oi_one("") + oi_one(", after: true"),
        "held-first-follows": good_oi
        + oi_held.replace(
            "held:\n",
            'held:\n  - {goal: First, scope: x, inputs: [], done_when: x, commit: true, held: "2026-11-25 12:21", follows: true}\n',
            1,
        ),
        "held-both": good_oi
        + oi_held.replace(
            "worker: docs-sweep-w1}", "worker: docs-sweep-w1, follows: true}"
        ),
        "dup-task": good_oi + oi_task,
        "dup-worker": good_oi + oi_worker("docs-sweep-w1"),
        "over-count": good_oi + oi_worker("docs-sweep-w2"),
        "bad-name": good_oi.replace("workers_started: 1", "workers_started: 2")
        + oi_worker("docs-sweep"),
        "no-report": good_oi.split("        report:\n")[0],
    }
    for name, text in oi_bad.items():
        (tmp / f"oi-{name}").mkdir()
        (tmp / f"oi-{name}" / f"{oi_stem}.yaml").write_text(text, encoding="utf-8")
    # The Markdown view's block for good_oi's one worker, which waits for the user's answer.
    oi_block = (
        "### docs-sweep-w1\n\n- Job: t1: Fix the typo in docs/a.md\n"
        "- Status: waiting for you: answer on t1\n- Model: inherit\n- Branch: worktree-docs-sweep-w1"
    )
    orchestration_fixtures = [
        *report_fixtures(oi, oi_stem, good_oi, good_oi.replace("status: reported", "status: sent"), "t1 has a report while sent", oi_block, "orchestration"),
        *report_fixtures(oi, oi_stem, good_held, good_held.replace("worker: docs-sweep-w1}", "worker: docs-sweep-w9}"), "held.0 names worker docs-sweep-w9, which is not in the file", "| 2026-11-25 12:22 | Land it | sonnet | docs-sweep-w1 | - |", "orchestration-held"),
        *report_fixtures(oi, oi_stem, oi_repo, oi_repo.replace("repo: apps/billing", "repo: ../x"), "workers.0.repo: String should match pattern", "- Branch: worktree-docs-sweep-w1\n- Repo: apps/billing", "orchestration-repo"),
        *report_fixtures(oi, oi_stem, oi_effort, oi_effort.replace("effort: high", "effort: huge"), "workers.0.effort: Input should be", "- Model: opus (high)", "orchestration-effort"),
        *report_fixtures(oi, oi_stem, oi_task_session, oi_task_session.replace('session_id: "3b1c0d2e"', "session_id: 31002"), "workers.0.tasks.0.session_id: Input should be a valid string", oi_block, "orchestration-task-session"),
        *report_fixtures(oi, oi_stem, oi_old, oi_old.replace("kept: true", "kept: false"), "workers.0.tasks.1.kept: Input should be True", oi_block, "orchestration-old-values"),
        *report_fixtures(oi, oi_stem, oi_effort, oi_effort.replace("effort: max", "effort: huge"), "held.1.effort: Input should be", "| A | sonnet (low) | fresh | . |\n| 2026-11-25 12:21 | A | by task (max) |", "orchestration-held-effort"),
        *report_fixtures(oi, oi_stem, good_oi + oi_wait, good_oi + oi_wait.replace("after: docs-sweep-w1}", "after: docs-sweep-w9}"), "held.3 waits for worker docs-sweep-w9, which is not in the file", "| 2026-11-25 12:21 | First | by task | fresh | apps/billing |\n| 2026-11-25 12:22 | Chain | by task | follows | - |\n| 2026-11-25 12:23 | Second | by task | after previous | apps/web |\n| 2026-11-25 12:24 | Third | by task | after docs-sweep-w1 | apps/billing |", "orchestration-wait"),
        *report_fixtures(oi, oi_stem, oi_card, oi_card.replace("state: open", "state: closed"), "workers.0.decisions.1.state: Input should be", "- Status: waiting for you: answer on t1\n- Decision w1.2: Keep a.md?\n- Model: inherit", "orchestration-card"),
        *report_fixtures(oi, oi_stem, oi_asks, oi_asks.replace("options: ['Keep it', 'Delete it']", "answers: ['Keep it', 'Delete it']"), "needs_user", "- Status: waiting for you: answer on t1\n- Decision w1.2: May I install uv?\n- Model: inherit", "orchestration-asks"),
        *report_fixtures(oi, oi_stem, oi_text, oi_needs("''"), "needs_user", oi_block, "orchestration-asks-text"),
        *report_fixtures(oi, oi_stem, oi_prepare.replace("needs_user: none", "needs_user: []"), oi_needs("3"), "needs_user", "- Status: landing, no answer needed", "orchestration-asks-empty"),
        *report_fixtures(oi, oi_stem, oi_prepare.replace("needs_user: none", "needs_user: [none]"), oi_needs("[3]"), "needs_user", "- Status: landing, no answer needed", "orchestration-asks-none"),
        *(
            {"script": f"{oi}/artifact-render-hook.py", "stdin": write_at(tmp / f"oi-{name}" / f"{oi_stem}.yaml"), "out": out}
            for name, out in (
                ("card-other-worker", "w2.2 is not a decision of docs-sweep-w1"),
                ("card-twice", "docs-sweep-w1 uses decision id w1.1 twice"),
                ("card-one-option", "workers.0.decisions.0.options: List should have at least 2 items"),
                ("needs-text-item", ""),
                ("needs-one-option", "options: List should have at least 2 items"),
                ("needs-no-options", "options: Field required"),
                *((f"repo-{n}", "workers.0.repo: String should match pattern") for n in ("root", "drive", "backslash", "dot")),
                ("repo-no-worktree", "docs-sweep-w1 has repo apps/billing with worktree none"),
                ("held-worker-repo", "held.0 has repo with worker or follows"),
                ("held-follows-repo", "held.2 has repo with worker or follows"),
                ("after-worker", "held.0 has after with worker or follows"),
                ("after-first", "held.0 has after true with no fresh entry before it"),
                ("after-past-worker", "held.1 has after true with no fresh entry before it"),
                ("after-past-waiting", "held.2 has after true with no fresh entry before it"),
                ("after-past-fresh", ""),
            )
        ),
        {"script": f"{oi}/artifact-render-hook.py", "stdin": write_at(tmp / "oi-held-first-follows" / f"{oi_stem}.yaml"), "out": "held.0 has follows with no entry before it"},
        {"script": f"{oi}/artifact-render-hook.py", "stdin": write_at(tmp / "oi-held-both" / f"{oi_stem}.yaml"), "out": "held.0 has both worker and follows"},
        {"script": f"{oi}/artifact-render-hook.py", "stdin": write_at(tmp / "oi-dup-task" / f"{oi_stem}.yaml"), "out": "docs-sweep-w1 uses task id t1 twice"},
        {"script": f"{oi}/artifact-render-hook.py", "stdin": write_at(tmp / "oi-dup-worker" / f"{oi_stem}.yaml"), "out": "worker name docs-sweep-w1 is used twice"},
        {"script": f"{oi}/artifact-render-hook.py", "stdin": write_at(tmp / "oi-over-count" / f"{oi_stem}.yaml"), "out": "docs-sweep-w2 is numbered above workers_started 1"},
        {"script": f"{oi}/artifact-render-hook.py", "stdin": write_at(tmp / "oi-bad-name" / f"{oi_stem}.yaml"), "out": "workers.1.name: String should match pattern"},
        {"script": f"{oi}/artifact-render-hook.py", "stdin": write_at(tmp / "oi-no-report" / f"{oi_stem}.yaml"), "out": "t1 is reported with no report"},
        {"script": f"{oi}/artifact-render-hook.py", "stdin": write_at(tmp / "report-orchestration" / "bad" / f"{oi_stem}.yaml"), "env": no_uv, "out": "uv is not installed"},
        # ceh-session-orchestration holds no plan model, so a plan YAML is not its to check.
        {"script": f"{oi}/artifact-render-hook.py", "stdin": write("broken.yaml"), "env": no_uv, "out": ""},
        {"script": f"{oi}/generated-md-guard.py", "stdin": edit(generated.as_posix()), "out": "gen.yaml"},
    ]  # fmt: skip
    # The competitor report: analyze-competitor writes it, compare-competitors reads it.
    good_cr = (
        "schema: competitor-report/v2\ncompetitor: Acme\nsource: https://github.com/acme/kit\n"
        "analysed: 2026-11-11\nsummary: A kit that gates changes.\nverdict: Take the gate.\n"
        "fields: {read: shallow clone, author: Acme, version: 1.0.0, version_from: package.json,"
        " license: MIT, size: 2 skills, size_command: ls skills}\n"
        "take:\n  adopt_now:\n    - {idea: Gate, lands_in: ceh-git-workflow:pull-request, why: Stops a bad merge.,"
        " covers: [gate]}\n  build: []\n  skip: []\n"
        "how_it_works: [Init, Gate, Merge]\noh_wow: []\n"
        "inventory:\n  groups:\n    - {group: Skills, count: 2, items: 'gate, review'}\n"
        "coverage:\n  - group: Skills\n    rows:\n"
        "      - {component: gate, evidence: skills/gate, what: Gates a merge, rating: Partial,"
        " ours: ceh-git-workflow:pull-request}\n"
        "      - {component: review, evidence: skills/review, what: Reviews, rating: Covered,"
        " ours: ceh-git-workflow:write-code-review}\n"
    )
    ca = "ceh-competitor-analysis"
    competitor_report_fixtures = [
        *report_fixtures(ca, "acme", good_cr, good_cr.replace("covers: [gate]", "covers: []"), "no take row covers", "**Tally (2 components):** 1 covered, 1 partial, 0 gaps, 0 N/A.", "competitor-report"),
        {"script": f"{ca}/artifact-render-hook.py", "stdin": write_at(tmp / "report-competitor-report" / "bad" / "acme.yaml"), "env": no_uv, "out": "uv is not installed"},
        # ceh-competitor-analysis holds no plan model, so a plan YAML is not its to check.
        {"script": f"{ca}/artifact-render-hook.py", "stdin": write("broken.yaml"), "env": no_uv, "out": ""},
        {"script": f"{ca}/generated-md-guard.py", "stdin": edit(generated.as_posix()), "out": "gen.yaml"},
    ]  # fmt: skip
    # The formats that were Markdown-only (.agents_workspace/product/plan/markdown-formats-yaml.yaml): each is found
    # by its schema key alone, so a file without one is skipped.
    good_pr = (
        "schema: plan-review/v4\nplan: .agents_workspace/product/plan/wordy.yaml\nrounds:\n"
        "  - date: 2026-11-15\n    verdict: Revise first\n    lenses: [Scope, Engineering]\n"
        "    skipped: [{lens: Design, reason: no UI}]\n"
        "    questions: []\n    unverified: []\n    fixes_made: null\nfindings:\n"
        "  - {round: 1, lens: Engineering, severity: blocking, plan_line: 'Phase 2 Check: \"it runs\"',"
        " finding: Proves nothing, fix: Run the tests, status: open}\n"
    )
    good_bpr = (
        "schema: business-plan-review/v4\nplan: BUSINESS_PLAN.yaml\nproduct: Wordy\nrounds:\n"
        "  - date: 2026-11-15\n    verdict: fix first\n    verdict_reason: No channel.\n    score: 11\n"
        "    headline_finding: No channel.\n    lenses:\n"
        # Money scores 1 and Reach 0, so the total is 11 and the verdict is fix first.
        + "".join(
            f"      - {{lens: {lens}, score: {dict(Money=1, Reach=0).get(lens, 2)}, evidence: nothing found, gap: none}}\n"
            for lens in ("Customer", "Edge", "Focus", "Money", "Reach", "Survival", "Execution")
        )
        + "    fresh_owner: {stop: features, start: calls}\n    strongest_part: {quote: '\"x\"', why: real.}\n"
        "    run_next:\n      - {skill: stress-test-unit-economics, lens: Money}\n      - {skill: plan-go-to-market, lens: Reach}\n"
        "findings:\n  - {round: 1, lens: Money, gap: no unit price, status: open}\n"
        "  - {round: 1, lens: Reach, gap: no channel, status: open}\n"
    )  # fmt: skip
    good_deck = (
        "schema: investor-deck/v2\nplan: BUSINESS_PLAN.yaml\npmf_gate: 8\nplan_updated: 2026-11-10\n"
        "draft: false\ncompany: Wordy\none_liner: counts words\nslides:\n"
        "  - headline: Writers lose an hour\n    lines: [{text: Ana counts by hand, tag: evidence}]\n    source: 2\n"
    )
    good_out = (
        "schema: investor-outreach/v2\nplan: BUSINESS_PLAN.yaml\npmf_gate: 8\ndraft: false\n"
        "fit: {stage: pre-seed, cheque: 50k, sector: tools, thesis: writers}\ninvestors: []\n"
        "email: {subject: Wordy, body: Wordy counts words.}\nfollow_up: 60 users now.\n"
    )
    good_rr = (
        "schema: refactor-report/v2\ndate: 2026-11-15\ncommit: abc1234\nclusters:\n"
        "  - name: Parsers\n    applied: [{candidate: merge parsers, before: '+40 -12', after: '+10 -30'}]\n"
        "    skipped: [{candidate: inline helper, reason: coverage, note: untested}]\n    bugs: []\n"
    )
    good_tr = (
        "schema: test-review/v2\ntarget: tests\nrounds:\n"
        "  - {date: 2026-11-15, commit: abc1234, mode: report-only, verdict: Not yet,"
        " verdict_detail: Mutants survive, commands: [{command: pytest, verdict: passed}], unverified: []}\n"
        "findings:\n"
        "  - {round: 1, label: advisory, location: 'tests/test_parse.py:12', finding: 1.4s of real I/O, status: open}\n"
        "  - {round: 1, label: blocking, location: src/discount.py, finding: 3 surviving mutants, status: open}\n"
        "fixed: []\n"
    )
    # An old test-audit/v2 report: no model reads it any more, so the hook stays silent.
    old_ta = (
        tmp
        / "report-old-test-audit"
        / "20261115-120000-7c9e6679-7425-40de-944b-e07fc1f90ae7-test-audit.yaml"
    )
    old_ta.parent.mkdir(parents=True, exist_ok=True)
    old_ta.write_text(
        "schema: test-audit/v2\ndate: 2026-11-15\ncommit: abc1234\n", encoding="utf-8"
    )
    good_st = (
        "schema: stress-test/v3\ndate: 2026-11-15\ntopic: cache-layer\nverdict: Not yet\nplan: |\n  Add a cache.\n"
        "decisions:\n  - {question: Which store, answer: Redis, reason: already deployed}\n"
        "open:\n  - {question: Which TTL, state: blocked, detail: the store answer}\n"
    )
    good_lr = (
        "schema: learning/v2\nsubject: rust-lifetimes\ngoal: read borrow errors\nnext: structs\n"
        "terms: [{term: borrow, definition: a tracked pointer}]\nrules: [A reference never outlives its owner.]\n"
        "self_test:\n  - {question: Why not, last_answer: not asked, date: null}\nopen_questions: []\n"
    )
    good_bd = (
        "schema: blog-draft/v2\ntitle: 'Part 3: the parser'\ndescription: A hand-written parser.\n"
        "type: Lessons Learned\nstatus: draft\ndate: 2026-11-15\nbody: |\n  I wrote the parser by hand.\n"
    )
    good_rp = (
        "schema: repurposed-post/v2\nsource: post.md\nformat: thread\ndate: 2026-11-15\n"
        "text: |\n  1/ I wrote the parser by hand.\n"
    )
    good_cr2 = (
        "schema: code-review/v4\nbranch: feat/export\nrounds:\n"
        "  - date: 2026-11-15\n    verdict: Request changes\n    verdict_detail: fix the swallowed error\n"
        "    summary: |\n      Adds CSV export.\n"
        "findings:\n  - {round: 1, location: 'app/export.py:42', label: blocking, comment: the except swallows it,"
        " status: open}\n"
    )
    good_pr3 = (
        "schema: period-retro/v3\nsince: 2026-11-01\nuntil: 2026-11-14\n"
        "shipped: [{group: feat(plugins), change: YAML formats, refs: ['#290']}]\nflow:\n"
        "  prs_merged: {value: '6', source: gh pr list}\n"
        "  median_time_to_merge: {value: 0.4 d, source: createdAt to mergedAt}\n"
        "  reverts: {value: '0', source: git log}\nhotspots: [{path: hooks.py, commits: 9}]\n"
        "issues: []\nquestions: []\n"
    )
    gw = "ceh-git-workflow"
    # A rendered Markdown in a plugin that had no artifact hooks before: the guard denies its edit.
    gw_md = (
        tmp
        / "report-period-retro-guard"
        / "20261115-120000-7c9e6679-7425-40de-944b-e07fc1f90ae7-period.md"
    )
    gw_md.parent.mkdir(parents=True, exist_ok=True)
    gw_md.write_text(
        "---\nschema: period-retro/v3\ngenerated_from: 20261115-120000-7c9e6679-7425-40de-944b-e07fc1f90ae7-period.yaml\n---\n",
        encoding="utf-8",
    )
    good_sr = (
        "schema: session-retro/v3\nsession: de93dc4b\ndate: 2026-11-15\ntranscript: de93dc4b.jsonl\n"
        "subagent_transcripts: 0\nsymptom: wrote code before a plan\nroot_causes:\n"
        "  - kind: Guidance\n    cause: the plan skill did not fire\n"
        "    first_wrong_turn: {citation: 'de93dc4b.jsonl:41', quote: I will start with the parser}\n"
        "    chain: ['de93dc4b.jsonl:41 edit', 'de93dc4b.jsonl:90 stopped']\n"
        "    route: ceh-every-session:prevent-repeat-mistake\n    status: open\n    status_detail: not routed yet\n"
        "other_findings: []\nhypotheses: []\n"
    )
    sl = "ceh-session-learning"
    stem_sr = "20261115-120000-7c9e6679-7425-40de-944b-e07fc1f90ae7-session-de93dc4b"
    sl_dir = tmp / "report-session-retro-guard"
    sl_dir.mkdir(parents=True, exist_ok=True)
    (sl_dir / f"{stem_sr}.md").write_text(
        f"---\nschema: session-retro/v3\ngenerated_from: {stem_sr}.yaml\n---\n",
        encoding="utf-8",
    )
    # The scrubbed copy for sharing drops generated_from, so the guard lets its scrub edits pass.
    (sl_dir / f"{stem_sr}-shareable.md").write_text(
        "---\nschema: session-retro/v3\nsession: de93dc4b\n---\n", encoding="utf-8"
    )
    good_gr = (
        "schema: general-review/v2\ntarget: docs-pricing-md\nsubject: [docs/pricing.md]\n"
        "criteria: [docs/VISION.md]\nrounds:\n"
        "  - date: 2026-11-19\n    verdict: Not yet\n    verdict_detail: name the price\n"
        "    summary: |\n      A pricing draft.\n    not_covered: []\n"
        "findings:\n  - {round: 1, location: 'docs/pricing.md:3', label: blocking, comment: no price given,"
        " status: open}\n"
    )
    good_ga = (
        "schema: general-audit/v1\ndate: 2026-11-19\ntarget: docs\nsubject: [docs/]\n"
        "criteria: [docs/VISION.md]\nsummary: |\n  The docs drift from the vision.\n"
        "findings:\n  - {severity: HIGH, location: 'docs/STRATEGY.md:12', finding: names a retired plugin}\n"
        "not_covered: []\n"
    )
    pd = "ceh-product-direction"
    markdown_format_fixtures = [
        *report_fixtures(sl, stem_sr, good_sr, good_sr.replace("kind: Guidance", "kind: Luck"), "root_causes.0.kind", "- **Chain:** de93dc4b.jsonl:41 edit → de93dc4b.jsonl:90 stopped", "session-retro"),
        {"script": f"{sl}/generated-md-guard.py", "stdin": edit((sl_dir / f"{stem_sr}.md").as_posix()), "out": f"{stem_sr}.yaml"},
        {"script": f"{sl}/generated-md-guard.py", "stdin": edit((sl_dir / f"{stem_sr}-shareable.md").as_posix()), "out": ""},
        {"script": f"{sl}/artifact-render-hook.py", "stdin": write_at(tmp / "report-session-retro" / "bad" / f"{stem_sr}.yaml"), "env": no_uv, "out": "uv is not installed"},
        *report_fixtures(gw, "20261115-120000-7c9e6679-7425-40de-944b-e07fc1f90ae7-feat-export", good_cr2, good_cr2.replace("Request changes", "Approve"), "allows no blocking comment", "- `app/export.py:42` [blocking] the except swallows it", "code-review"),
        *report_fixtures(gw, "20261115-120000-7c9e6679-7425-40de-944b-e07fc1f90ae7-period", good_pr3, good_pr3.replace("until: 2026-11-14", "until: 2026-10-14"), "is after until", "Churn hotspots: `hooks.py` (9 commits)", "period-retro"),
        *report_fixtures("ceh-codebase-explanation", "rust-lifetimes", good_lr, good_lr.replace("date: null", "date: 2026-11-14"), "date is null exactly when", "| Why not | — | — |", "learning"),
        *report_fixtures("ceh-blog-and-seo", "2026-11-15-part-3-the-parser", good_bd, good_bd.replace("type: Lessons Learned", "type: Rant"), "type", "I wrote the parser by hand.", "blog-draft"),
        *report_fixtures("ceh-blog-and-seo", "part-3-the-parser-thread", good_rp, good_rp.replace("format: thread", "format: tiktok"), "format", "1/ I wrote the parser by hand.", "repurposed-post"),
        *report_fixtures("ceh-coding-conduct", "20261115-120000-7c9e6679-7425-40de-944b-e07fc1f90ae7-refactor", good_rr, good_rr.replace("reason: coverage", "reason: taste"), "clusters.0.skipped.0.reason", "| inline helper | coverage: untested |", "refactor-report"),
        *report_fixtures("ceh-testing", "20261115-120000-tests", good_tr, good_tr.replace("label: advisory", "label: CRITICAL"), "findings.0.label", "- `src/discount.py` [blocking] 3 surviving mutants (round 1, open)", "test-review"),
        *report_fixtures("ceh-testing", "20261115-120000-tests", good_tr, good_tr.replace("verdict: Not yet", "verdict: Done"), "allows no blocking finding", "- `src/discount.py` [blocking] 3 surviving mutants (round 1, open)", "test-review-verdict"),
        {"script": "ceh-testing/artifact-render-hook.py", "stdin": write_at(old_ta), "out": ""},
        *report_fixtures("ceh-every-session", "20261115-120000-7c9e6679-7425-40de-944b-e07fc1f90ae7-cache-layer", good_st, good_st.replace("state: blocked", "state: pending"), "open.0.state", "- Which TTL — blocked on the store answer", "stress-test"),
        *report_fixtures("ceh-every-session", "20261119-120000-docs-pricing-md", good_gr, good_gr.replace("label: blocking", "label: urgent"), "findings.0.label", "- `docs/pricing.md:3` [blocking] no price given", "general-review"),
        *report_fixtures("ceh-every-session", "20261119-120000-7c9e6679-7425-40de-944b-e07fc1f90ae7-docs", good_ga, good_ga.replace("severity: HIGH", "severity: URGENT"), "findings.0.severity", "- HIGH `docs/STRATEGY.md:12` names a retired plugin", "general-audit"),
        *report_fixtures("ceh-build-plan", "20261115-120000-7c9e6679-7425-40de-944b-e07fc1f90ae7-wordy", good_pr, good_pr.replace("Revise first", "Ready to build"), "allows no blocking finding", "| 1 | 1 | Engineering | blocking | Phase 2 Check: \"it runs\" |", "plan-review"),
        *report_fixtures(pd, "20261115-120000-business-plan-review", good_bpr, good_bpr.replace("score: 11", "score: 12"), "not the lens total", "**Run next:** stress-test-unit-economics for Money, plan-go-to-market for Reach", "business-plan-review"),
        *report_fixtures(pd, "INVESTOR_DECK", good_deck, good_deck.replace("pmf_gate: 8", "pmf_gate: 6"), "needs draft: true", "Source: §02", "investor-deck"),
        *report_fixtures(pd, "INVESTOR_OUTREACH", good_out, good_out.replace("investors: []", "investors: ['']"), "investors.0", "**Investors:** none supplied", "investor-outreach"),
        # ceh-git-workflow's new hooks: the guard denies an edit to a rendered retro, and the render
        # hook warns once without uv.
        {"script": f"{gw}/generated-md-guard.py", "stdin": edit(gw_md.as_posix()), "out": "-period.yaml"},
        {"script": f"{gw}/generated-md-guard.py", "stdin": edit(gw_md.as_posix()), "env": {"CEH_DISABLED_HOOKS": "generated-md-guard"}, "out": ""},
        {"script": f"{gw}/artifact-render-hook.py", "stdin": write_at(tmp / "report-period-retro" / "bad" / "20261115-120000-7c9e6679-7425-40de-944b-e07fc1f90ae7-period.yaml"), "env": no_uv, "out": "uv is not installed"},
    ]  # fmt: skip
    # The glossary: maintain-glossary writes it, record-project-decisions reads it. It is found by
    # its schema key, or at the session root or docs/ beside its GLOSSARY.md, so a schema-less one
    # there is reported and any other GLOSSARY.yaml is left alone. Paths are given relative to the
    # payload cwd, which differs from the fixture's process cwd (the repo).
    good_gl = (
        "schema: glossary/v2\nentries:\n"
        "  - {term: Stage, definition: One step of a workflow., avoid: [step], not_confused_with: []}\n"
        "  - {term: Artifact, definition: A file a stage writes., avoid: [], not_confused_with: [Stage]}\n"
        "open: []\n"
    )
    gl = tmp / "glossary"
    gl_files = {
        "ok/GLOSSARY": good_gl,
        "bad/GLOSSARY": good_gl.replace("avoid: [step]", "avoid: [stage]"),
        # A definition is one paragraph: a blank line inside it fails the check.
        "para/GLOSSARY": good_gl.replace(
            "definition: One step of a workflow.",
            'definition: "One step.\\n\\nOf a workflow."',
        ),
        "root/GLOSSARY": "key: value\n",
        "root/docs/GLOSSARY": "key: value\n",
        "root/sub/GLOSSARY": "key: value\n",
        "root/docs/other": "key: value\n",
        "alone/GLOSSARY": "key: value\n",
    }
    for name, text in gl_files.items():
        (gl / name).parent.mkdir(parents=True, exist_ok=True)
        (gl / f"{name}.yaml").write_text(text, encoding="utf-8")
        if name != "alone/GLOSSARY":
            (gl / f"{name}.md").write_text("# Glossary\n", encoding="utf-8")
    gl_generated = gl / "gen" / "GLOSSARY.md"
    gl_generated.parent.mkdir()
    gl_generated.write_text(
        "---\nschema: glossary/v2\ngenerated_from: GLOSSARY.yaml\n---\n",
        encoding="utf-8",
    )

    def write_rel(cwd: Path, path: str) -> dict:
        return {
            "tool_name": "Write",
            "tool_input": {"file_path": path},
            "cwd": str(cwd),
        }

    def gl_rendered(where: str):
        def after() -> str | None:
            text = (gl / where / "GLOSSARY.md").read_text(encoding="utf-8")
            ok = "generated_from: GLOSSARY.yaml" in text and text.index(
                "**Artifact**"
            ) < text.index("**Stage**")
            return None if ok else f"{where}/GLOSSARY.md was not rendered in order"

        return after

    ce, rh_ce = (
        "ceh-codebase-explanation",
        "ceh-codebase-explanation/artifact-render-hook.py",
    )
    glossary_fixtures = ([
        {"script": rh_ce, "stdin": write_rel(gl / "ok", "GLOSSARY.yaml"), "out": "", "after": gl_rendered("ok")},
        {"script": rh_ce, "stdin": write_at(gl / "bad" / "GLOSSARY.yaml"), "out": "entries.0"},
        {"script": rh_ce, "stdin": write_at(gl / "para" / "GLOSSARY.yaml"), "out": "entries.0.definition: Value error, one paragraph"},
        {"script": rh_ce, "stdin": write_rel(gl / "root", "GLOSSARY.yaml"), "out": "no 'schema:"},
        {"script": rh_ce, "stdin": write_rel(gl / "root", "docs/GLOSSARY.yaml"), "out": "no 'schema:"},
        # record-project-decisions carries the model, so ceh-every-session's hook checks it too.
        {"script": f"{es}/artifact-render-hook.py", "stdin": write_rel(gl / "ok", "GLOSSARY.yaml"), "out": ""},
    ] if have_uv else []) + [
        # A matched file without uv warns, so an empty output shows each of these was skipped.
        {"script": rh_ce, "stdin": write_rel(gl / "root", "docs/GLOSSARY.yaml"), "env": no_uv, "out": "uv is not installed"},
        {"script": rh_ce, "stdin": write_rel(gl / "alone", "GLOSSARY.yaml"), "env": no_uv, "out": ""},
        {"script": rh_ce, "stdin": write_rel(gl / "root", "docs/other.yaml"), "env": no_uv, "out": ""},
        {"script": rh_ce, "stdin": write_rel(gl / "root", "sub/GLOSSARY.yaml"), "env": no_uv, "out": ""},
        {"script": rh_ce, "stdin": write_at(gl / "root" / "sub" / "GLOSSARY.yaml"), "env": no_uv, "out": ""},
        {"script": f"{ce}/generated-md-guard.py", "stdin": edit(gl_generated.as_posix()), "out": "GLOSSARY.yaml"},
    ]  # fmt: skip
    # The blog voice profile: draft-post writes it, edit-post reads it. It is found by its schema
    # key, or at .agents_workspace/product/blog/blog-voice.yaml or the older
    # .agents_workspace/product/blog-voice.yaml under the payload cwd, with no Markdown needed. ceh-blog-and-seo also carries the evidence model, so its hook renders EVIDENCE.yaml
    # too.
    good_bv = (
        "schema: blog-voice/v2\nblog: content/posts\nposts_read: 3\ndate: 2026-11-12\n"
        "rhythm:\n  - point: Short, then long\n    quote: |\n      It broke.\n      Then it broke again.\n"
        "    source: content/posts/one.md\n"
        "register:\n  - {point: Casual, quote: Honestly., source: null}\n"
        "recurring_words: []\nnever_used: []\nopenings_closings: []\n"
    )
    bv = tmp / "blog-voice"
    bv_ws = Path(".agents_workspace") / "product"
    bv_blog = bv_ws / "blog"
    bv_files = {
        f"ok/{bv_ws.as_posix()}/blog-voice.yaml": good_bv,
        f"bad/{bv_ws.as_posix()}/blog-voice.yaml": good_bv.replace(
            "quote: Honestly.", "quote: '   '"
        ),
        f"none/{bv_ws.as_posix()}/blog-voice.yaml": "key: value\n",
        f"none/{bv_ws.as_posix()}/other.yaml": "key: value\n",
        f"none/{bv_blog.as_posix()}/blog-voice.yaml": "key: value\n",
        f"none/{bv_blog.as_posix()}/other.yaml": "key: value\n",
        "none/blog-voice.yaml": "key: value\n",
        "ev/product/EVIDENCE.yaml": good_ev,
    }
    for name, text in bv_files.items():
        (bv / name).parent.mkdir(parents=True, exist_ok=True)
        (bv / name).write_text(text, encoding="utf-8")
    bv_generated = bv / "gen" / "blog-voice.md"
    bv_generated.parent.mkdir()
    bv_generated.write_text(
        "---\nschema: blog-voice/v2\ngenerated_from: blog-voice.yaml\n---\n",
        encoding="utf-8",
    )

    def bv_rendered() -> str | None:
        md = bv / "ok" / bv_ws / "blog-voice.md"
        text = md.read_text(encoding="utf-8") if md.is_file() else ""
        ok = (
            "## Recurring words and phrases\n\nNone established." in text
            and "  Then it broke again." in text
        )
        return None if ok else "blog-voice.md was not rendered"

    def ev_rendered() -> str | None:
        md = bv / "ev" / "product" / "EVIDENCE.md"
        ok = md.is_file() and "| Tests | passed |" in md.read_text(encoding="utf-8")
        return None if ok else "EVIDENCE.md was not rendered by ceh-blog-and-seo's hook"

    rh_bl = "ceh-blog-and-seo/artifact-render-hook.py"
    blog_voice_fixtures = ([
        {"script": rh_bl, "stdin": write_rel(bv / "ok", f"{bv_ws.as_posix()}/blog-voice.yaml"), "out": "", "after": bv_rendered},
        {"script": rh_bl, "stdin": write_at(bv / "bad" / bv_ws / "blog-voice.yaml"), "out": "register.0.quote"},
        {"script": rh_bl, "stdin": write_rel(bv / "none", f"{bv_ws.as_posix()}/blog-voice.yaml"), "out": "no 'schema:"},
        {"script": rh_bl, "stdin": write_rel(bv / "none", (bv / "none" / bv_ws / "blog-voice.yaml").as_posix()), "out": "no 'schema:"},
        {"script": rh_bl, "stdin": write_rel(bv / "none", f"{bv_blog.as_posix()}/blog-voice.yaml"), "out": "no 'schema:"},
        {"script": rh_bl, "stdin": write_rel(bv / "none", (bv / "none" / bv_blog / "blog-voice.yaml").as_posix()), "out": "no 'schema:"},
        {"script": rh_bl, "stdin": write_at(bv / "ev" / "product" / "EVIDENCE.yaml"), "out": "", "after": ev_rendered},
    ] if have_uv else []) + [
        {"script": rh_bl, "stdin": write_rel(bv / "none", f"{bv_ws.as_posix()}/blog-voice.yaml"), "env": no_uv, "out": "uv is not installed"},
        {"script": rh_bl, "stdin": write_rel(bv / "none", f"{bv_ws.as_posix()}/other.yaml"), "env": no_uv, "out": ""},
        {"script": rh_bl, "stdin": write_rel(bv / "none", f"{bv_blog.as_posix()}/blog-voice.yaml"), "env": no_uv, "out": "uv is not installed"},
        {"script": rh_bl, "stdin": write_rel(bv / "none", f"{bv_blog.as_posix()}/other.yaml"), "env": no_uv, "out": ""},
        {"script": rh_bl, "stdin": write_rel(bv / "none", "blog-voice.yaml"), "env": no_uv, "out": ""},
        {"script": rh_bl, "stdin": write_at(bv / "none" / bv_ws / "blog-voice.yaml"), "env": no_uv, "out": ""},
        {"script": "ceh-blog-and-seo/generated-md-guard.py", "stdin": edit(bv_generated.as_posix()), "out": "blog-voice.yaml"},
    ]  # fmt: skip
    # The repeat-mistake report: prevent-repeat-mistake writes and reads it. It is found by its
    # schema key, or by its dated name in product/retro/ or .agents_workspace/product/retro/
    # under the payload cwd. A labelled name and the dated name anywhere else are left alone.
    good_rm = (
        "schema: repeat-mistake/v2\ndate: 2026-11-12\nother_file: null\nfixes:\n"
        "  - id: 1\n    mistake: Dates written as 10/09/2026\n    evidence: 'roadmap.md:14'\n"
        '    rung: 3\n    fix: A date hook\n    proof: "yes"\n    status: awaiting approval\n'
        "    why_rung: A pattern match catches it.\n    draft: |\n      ```python\n      deny()\n      ```\n"
    )
    rm = tmp / "repeat-mistake"
    day = "2026-11-12-repeat-mistake"
    # The newer name form, start time and session id first, and the same with a label.
    stamped = "20261112-103000-7c9e6679-7425-40de-944b-e07fc1f90ae7-repeat-mistake"
    stamped_label = (
        "20261112-103000-7c9e6679-7425-40de-944b-e07fc1f90ae7-cockpit-repeat-mistake"
    )
    # The id shapes the Claude Code docs show besides a lowercase UUID, then names that are no report.
    other_ids = [
        f"20261112-103000-{sid}-repeat-mistake"
        for sid in (
            "5B3F2C1A-8D4E-4F6B-9A7C-2E1D0F9B8A6C",
            "session_01HJKLMNOPQRSTUVWXYZ",
            "cse_01HJKLMNOPQRSTUVWXYZ",
            "abc123",
        )
    ]
    other_labels = [
        f"20261112-103000-{label}-repeat-mistake"
        for label in ("session_01HJKLMNOPQRSTUVWXYZ-cockpit", "cockpit")
    ]
    rm_files = {
        **{
            f"none/product/retro/{name}.yaml": "key: value\n"
            for name in (*other_ids, *other_labels)
        },
        f"none/product/retro/{stamped}.yaml": "key: value\n",
        f"none/product/retro/{stamped_label}.yaml": "key: value\n",
        f"ok/product/retro/{day}.yaml": good_rm,
        f"bad/product/retro/{day}.yaml": good_rm.replace(
            "status: awaiting approval", "status: done"
        ),
        f"none/product/retro/{day}.yaml": "key: value\n",
        f"none/.agents_workspace/product/retro/{day}.yaml": "key: value\n",
        "none/product/retro/notes.yaml": "key: value\n",
        "none/product/retro/2026-11-12-cockpit-repeat-mistake.yaml": "key: value\n",
        f"none/{day}.yaml": "key: value\n",
        # A source backslash before a pipe must survive into the rendered cell.
        f"pipe/product/retro/{day}.yaml": good_rm.replace(
            "mistake: Dates written as 10/09/2026", "mistake: 'a \\| b'"
        ),
    }
    for name, text in rm_files.items():
        (rm / name).parent.mkdir(parents=True, exist_ok=True)
        (rm / name).write_text(text, encoding="utf-8")
    rm_generated = rm / "gen" / f"{day}.md"
    rm_generated.parent.mkdir()
    rm_generated.write_text(
        f"---\nschema: repeat-mistake/v2\ngenerated_from: {day}.yaml\n---\n",
        encoding="utf-8",
    )

    def rm_rendered() -> str | None:
        md = rm / "ok" / "product" / "retro" / f"{day}.md"
        text = md.read_text(encoding="utf-8") if md.is_file() else ""
        ok = "### 1: Dates written as 10/09/2026\n\n```python\ndeny()\n```" in text
        return None if ok else f"{day}.md was not rendered"

    def rm_pipe_kept() -> str | None:
        md = rm / "pipe" / "product" / "retro" / f"{day}.md"
        text = md.read_text(encoding="utf-8") if md.is_file() else ""
        return (
            None
            if "a &#92;\\| b" in text
            else f"{day}.md lost the backslash before a pipe"
        )

    rh_es = f"{es}/artifact-render-hook.py"
    local = (
        rm / "none" / ".agents_workspace" / "product" / "retro" / f"{day}.yaml"
    ).as_posix()
    repeat_mistake_fixtures = ([
        {"script": rh_es, "stdin": write_rel(rm / "ok", f"product/retro/{day}.yaml"), "out": "", "after": rm_rendered},
        {"script": rh_es, "stdin": write_rel(rm / "pipe", f"product/retro/{day}.yaml"), "out": "", "after": rm_pipe_kept},
        {"script": rh_es, "stdin": write_at(rm / "bad" / "product" / "retro" / f"{day}.yaml"), "out": "fixes.0.status"},
        {"script": rh_es, "stdin": write_rel(rm / "none", f"product/retro/{day}.yaml"), "out": "no 'schema:"},
        {"script": rh_es, "stdin": write_rel(rm / "none", local), "out": "no 'schema:"},
    ] if have_uv else []) + [
        {"script": rh_es, "stdin": write_rel(rm / "none", f".agents_workspace/product/retro/{day}.yaml"), "env": no_uv, "out": "uv is not installed"},
        {"script": rh_es, "stdin": write_rel(rm / "none", f"product/retro/{stamped}.yaml"), "env": no_uv, "out": "uv is not installed"},
        {"script": rh_es, "stdin": write_rel(rm / "none", f"product/retro/{stamped_label}.yaml"), "env": no_uv, "out": ""},
        *[{"script": rh_es, "stdin": write_rel(rm / "none", f"product/retro/{n}.yaml"), "env": no_uv, "out": "uv is not installed"} for n in other_ids],
        *[{"script": rh_es, "stdin": write_rel(rm / "none", f"product/retro/{n}.yaml"), "env": no_uv, "out": ""} for n in other_labels],
        {"script": rh_es, "stdin": write_rel(rm / "none", "product/retro/notes.yaml"), "env": no_uv, "out": ""},
        {"script": rh_es, "stdin": write_rel(rm / "none", "product/retro/2026-11-12-cockpit-repeat-mistake.yaml"), "env": no_uv, "out": ""},
        {"script": rh_es, "stdin": write_rel(rm / "none", f"{day}.yaml"), "env": no_uv, "out": ""},
        {"script": rh_es, "stdin": write_at(rm / "none" / "product" / "retro" / f"{day}.yaml"), "env": no_uv, "out": ""},
        {"script": f"{es}/generated-md-guard.py", "stdin": edit(rm_generated.as_posix()), "out": f"{day}.yaml"},
        {"script": f"{es}/generated-md-guard.py", "stdin": edit(rm_generated.as_posix()), "out": "The user can turn this guard off with"},
        # A hook that fails says so once per session, so a second session hears it too.
        {"script": rh_es, "stdin": {"session_id": "broken-1", "tool_input": "not a dict"}, "out": "the hook failed"},
        {"script": rh_es, "stdin": {"session_id": "broken-2", "tool_input": "not a dict"}, "out": "the hook failed"},
    ]  # fmt: skip
    evidence_fixtures = [
        *glossary_fixtures,
        *blog_voice_fixtures,
        *repeat_mistake_fixtures,
        *spine_fixtures(
            "ceh-testing", "EVIDENCE", good_ev,
            good_ev.replace("status: passed", "status: passing"),
            "runs.0.areas.tests.status", "| Tests | passed |",
        ),
        *spine_fixtures(
            "ceh-codebase-explanation", "ARCHITECTURE", good_arch,
            good_arch.replace("  bullets:\n    - It counts words.\n", "  bullets: []\n"),
            "overview.bullets",
            (
                # The planned line, then the Technical Design section with its part.
                "**Planned:** not built yet.\n\nRead left to right.\n\n```mermaid\nflowchart LR\n```\n\n"
                "## 03. Technical Design\n\n### 03.01 Stack\n\nPython.\n\n**Reason:** One file.\n\n"
                "#### 03.01.01 Runtime\n\nuv.",
                "    - [03.01.01 Runtime](#030101-runtime)",
            ),
        ),
        *([
            {"script": "ceh-codebase-explanation/artifact-render-hook.py", "stdin": write_at(twice), "out": "appears twice"},
            {"script": "ceh-codebase-explanation/artifact-render-hook.py", "stdin": write_at(long_part), "out": "make it its own topic"},
            {"script": "ceh-codebase-explanation/artifact-render-hook.py", "stdin": write_at(heading), "out": "choice holds a heading line, use parts"},
        ] if have_uv else []),  # fmt: skip
        *spine_fixtures(
            "ceh-product-direction", "VISION", good_vision,
            good_vision.replace("status: draft", "status: adopted"),
            "status adopted allows no [assumed]", "## Identity",
        ),
        *spine_fixtures(
            "ceh-product-direction", "BUSINESS_PLAN", good_bp,
            good_bp.replace("pmf_gate: 2", "pmf_gate: 9"),
            "pmf_gate", "## §01 Executive Summary",
        ),
        # PRD is not in the hook's SPINE table, so a copy with no schema key is skipped.
        *report_fixtures("ceh-product-direction", "PRD", good_prd, good_prd.replace("status: todo", "status: planned"), "F01: status planned needs a plan", "## 01. Features"),
        *report_fixtures("ceh-product-direction", "PRD", replaced_prd, replaced_prd.replace("[F02]", "[F09]"), "F03: replaced_by names F09", "## 04. Replaced features", tag="PRD-replaced"),
        *report_fixtures("ceh-product-direction", "FUNCTIONAL_ARCHITECTURE", good_fa, good_fa.replace("What Wordy does", "As F09, what Wordy does"), "names F09, which has no section", "## 02. The features"),
        *report_fixtures("ceh-testing", "QA_REPORT", good_qa, good_qa.replace("bugs: []", "bugs: [B3]", 1), "charters.0.bugs", "# QA report: Wordy"),
        *report_fixtures("ceh-testing", "search", good_perf, good_perf.replace("low: 110", "low: 125"), "attempts.0", "# Performance: search"),
        *security_fixtures,
        *usability_fixtures,
        *fix_record_fixtures,
        *handoff_fixtures,
        *orchestration_fixtures,
        *competitor_report_fixtures,
        *markdown_format_fixtures,
        # write-evidence-report adds a Record line to a plan, so ceh-testing holds the plan model and checks one.
        *([{"script": "ceh-testing/artifact-render-hook.py", "stdin": write("broken.yaml"), "out": '"decision": "block"'}] if have_uv else []),
        {"script": "ceh-testing/artifact-render-hook.py", "stdin": write_at(stray), "env": no_uv, "out": ""},
    ]  # fmt: skip

    # The one product path: a plan, a spine file and a repeat-mistake report under
    # .agents_workspace/product/ each render, as they do under a repo's own product/. The plan
    # and the report sit in the older plural folders, which the hooks still accept.
    awp = tmp / "awp" / ".agents_workspace" / "product"
    aw_files = {
        awp / "plans" / "ok.yaml": (good_plan, "generated_from: ok.yaml"),
        awp / "EVIDENCE.yaml": (good_ev, "generated_from: EVIDENCE.yaml"),
        awp / "retros" / f"{day}.yaml": (good_rm, "### 1: Dates written as 10/09/2026"),
    }
    for p, (text, _) in aw_files.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def aw_rendered(p: Path):
        marker = aw_files[p][1]

        def after() -> str | None:
            md = p.with_suffix(".md")
            ok = md.is_file() and marker in md.read_text(encoding="utf-8")
            return None if ok else f"{rel_aw(md)} was not rendered"

        return after

    def rel_aw(p: Path) -> str:
        return p.relative_to(tmp / "awp").as_posix()

    workspace_path_fixtures = [
        {"script": script, "stdin": write_rel(tmp / "awp", rel_aw(p)), "out": "", "after": aw_rendered(p)}
        for script, p in (
            ("ceh-build-plan/artifact-render-hook.py", awp / "plans" / "ok.yaml"),
            ("ceh-testing/artifact-render-hook.py", awp / "EVIDENCE.yaml"),
            (rh_es, awp / "retros" / f"{day}.yaml"),
        )
    ] if have_uv else []  # fmt: skip

    # build-record-guard on a plan/v2 YAML: a new `event: Built Phase` entry needs the skill.
    built_entry = (
        "  - date: 2026-10-26\n    event: Built Phase\n    phase: 1\n    details: x\n"
    )
    yaml_plan = (plans / "ok.yaml").as_posix()

    def record_yaml(t: str = "none", path: str = yaml_plan) -> dict:
        ti = {
            "file_path": path,
            "old_string": "record:\n",
            "new_string": "record:\n" + built_entry,
        }
        return {"tool_name": "Edit", "tool_input": ti, "transcript_path": tx[t]}

    # load-orchestrator: each case has its own repository folder, a fake `claude` whose
    # `agents --json` prints the case's listing, and an explicit CLAUDE_PID, so the developer's
    # real sessions never reach a case.
    orc = tmp / "orchestrator"
    claude_stub = orc / "bin"
    claude_stub.mkdir(parents=True)
    (claude_stub / "claude").write_text(
        '#!/bin/sh\ncat "$CLAUDE_STUB_OUT"\nexit "${CLAUDE_STUB_CODE:-0}"\n',
        encoding="utf-8",
        newline="\n",
    )
    (claude_stub / "claude").chmod(0o755)
    (claude_stub / "claude.cmd").write_text(
        '@echo off\ntype "%CLAUDE_STUB_OUT%"\nif defined CLAUDE_STUB_CODE exit /b %CLAUDE_STUB_CODE%\n',
        encoding="utf-8",
    )
    (orc / "empty-bin").mkdir()
    orc_locks = tmp / "state" / "ceh-session-orchestration"
    loads = "Before answering the user, invoke the Skill tool"
    # The startup line of a session that loads, then the note: proves both at once.
    unchecked = "Send any message to start. The check for another orchestrator in this repository could not run"

    def orc_lock(root: Path) -> Path:
        key = os.path.normcase(str(root.resolve())).encode()
        return orc_locks / f"{hashlib.sha256(key).hexdigest()[:16]}.json"

    def orc_case(
        name: str,
        listing: object = (),
        lock: dict | None = None,
        cwd: str = "",
        env: dict | None = None,
        source: str = "startup",
        **checks,
    ) -> dict:
        root = orc / name
        (root / cwd).mkdir(parents=True)
        (root / ".git").mkdir()
        out_file = orc / f"{name}.json"
        out_file.write_text(
            listing if isinstance(listing, str) else json.dumps(list(listing)),
            encoding="utf-8",
        )

        def before() -> None:
            if lock is not None:
                orc_locks.mkdir(exist_ok=True)
                orc_lock(root).write_text(json.dumps(lock), encoding="utf-8")

        return {
            "script": "load-orchestrator.py",
            "stdin": {"cwd": str(root / cwd), "session_id": "me", "source": source},
            "env": {
                "PATH": str(claude_stub) + os.pathsep + os.environ.get("PATH", ""),
                "CLAUDE_PID": "",
                # The runner passes the developer's environment through, and a headless run's
                # CLAUDE_CODE_SESSION_ATTENDED=0 would make every case exit silently.
                "CLAUDE_CODE_SESSION_ATTENDED": "",
                "CLAUDE_CODE_ENTRYPOINT": "",
                # A cloud session sets it to true, which would silence every case there.
                "CLAUDE_CODE_REMOTE": "",
                # Blank, so a developer who sets them does not change the default cases.
                "CEH_ORCHESTRATION_DEFAULT_MODEL": "",
                "CEH_ORCHESTRATION_DEFAULT_EFFORT": "",
                "CLAUDE_STUB_OUT": str(out_file),
                **(env or {}),
            },
            "before": before,
            **checks,
        }

    def held_by(root: str, pid: object) -> callable:
        def after() -> str | None:
            held = json.loads(orc_lock(orc / root).read_text(encoding="utf-8"))
            return (
                None if held.get("pid") == pid else f"lock holds {held}, not pid {pid}"
            )

        return after

    other = {"pid": 101, "startedAt": 1000, "sessionId": "other", "name": "orch"}
    other_live = dict(other)
    # The environment Claude Code gives a background session's hooks, attached or not, and a
    # headless `claude -p` run's, seen on 2.1.346. The job folder is inherited by a `claude -p`
    # started from a background session, so it tells the two apart no better than ATTENDED.
    background = {"CLAUDE_CODE_SESSION_ATTENDED": "0", "CLAUDE_CODE_ENTRYPOINT": "cli", "CLAUDE_JOB_DIR": "x", "CLAUDE_PID": "500"}  # fmt: skip
    headless = {**background, "CLAUDE_CODE_ENTRYPOINT": "sdk-cli"}
    moved = {"pid": 500, "startedAt": 3000, "sessionId": "me", "name": "orch-2"}

    def fork_wired() -> str | None:
        hooks = REPO / "plugins/standalone/ceh-session-orchestration/hooks/hooks.json"
        groups = json.loads(hooks.read_text(encoding="utf-8"))["hooks"]["SessionStart"]
        matchers = [g["matcher"] for g in groups if "load-orchestrator.py" in str(g)]
        if not any(re.fullmatch(m, "fork") for m in matchers):
            return f"the loader does not run on a fork, its matchers are {matchers}"
        return held_by("moved", 500)()

    worktree_case = orc_case(
        "worktree", [other_live], other, cwd=".claude/worktrees/w1", out=loads
    )
    (orc / "worktree" / ".claude/worktrees/w1/.git").write_text(
        "gitdir: x", encoding="utf-8"
    )
    orchestrator_fixtures = [
        # A session a person starts loads the standard, and prints a startup line for the user.
        orc_case("fresh", out="ceh-session-orchestration:orchestrate-worker-sessions"),
        orc_case("fresh-line", out='"systemMessage": "ceh-session-orchestration: this session runs your tasks in separate worker sessions and lands their work on your word. Send any message to start.'),
        orc_case("worker", env={"CEH_ORCHESTRATION_WORKER": "x"}, out=""),
        orc_case("disabled", env={"CEH_DISABLED_HOOKS": "x, load-orchestrator"}, out=""),
        # A headless `claude -p` run is marked CLAUDE_CODE_SESSION_ATTENDED=0: no standard, no lock.
        orc_case("headless", env={"CLAUDE_CODE_SESSION_ATTENDED": "0"}, out="", after=lambda: "headless run wrote a lock" if orc_lock(orc / "headless").exists() else None),
        orc_case("attended", env={"CLAUDE_CODE_SESSION_ATTENDED": "1"}, out=loads),
        # A cloud session, orchestrator or worker: no standard, and no lock for the scope guard to act on.
        orc_case("cloud", env={"CLAUDE_CODE_REMOTE": "true"}, out="", after=lambda: "cloud session wrote a lock" if orc_lock(orc / "cloud").exists() else None),
        # Session 3dd0f958 moved to the background as the fork fb5f016c: the old session is no
        # longer listed, and the role follows to the new one.
        orc_case("moved", [moved], other, env=background, source="fork", out=loads, after=fork_wired),
        # Later starts of the moved session: the lock names it, by session id or, after /clear, by pid.
        orc_case("moved-compact", [moved], moved, env=background, source="compact", out=loads),
        orc_case("moved-clear", [moved], {**moved, "sessionId": "before-clear"}, env=background, source="clear", out=loads),
        # A /fork copy, whose original still runs, is refused, with no advice to /clear, which would do nothing there.
        orc_case("fork-copy", [other_live, moved], other, env=background, source="fork", out="is already the orchestrator", absent="run /clear", after=held_by("fork-copy", 101)),
        # A background session that never was the orchestrator stays out.
        orc_case("background", [moved], other, env=background, out="", after=held_by("background", 101)),
        # A headless run stays out, even forked, or resuming the session the lock names.
        orc_case("headless-fork", [moved], other, env=headless, source="fork", out="", after=held_by("headless-fork", 101)),
        orc_case("headless-resume", [moved], moved, env=headless, source="resume", out=""),
        # Another live orchestrator blocks: the user is told who, and the model not to load it.
        orc_case("blocked", [other_live], other, out="orch (pid 101) is already the orchestrator of this repository", absent=loads),
        orc_case("blocked-context", [other_live], other, out="do not invoke ceh-session-orchestration:orchestrate-worker-sessions", absent=loads),
        orc_case("blocked-subfolder", [other_live], other, cwd="src/deep", out="is already the orchestrator", absent=loads),
        # A lock written before its session was listed, with no CLAUDE_PID, matches by session id.
        orc_case("blocked-no-pid", [other_live], {**other, "pid": None}, out="is already the orchestrator", absent=loads),
        # A reused pid started after the lock was written is another process: not live.
        orc_case("reused-pid", [{**other_live, "startedAt": 2000}], other, out=loads, after=held_by("reused-pid", None)),
        # This session holds the lock: by CLAUDE_PID after /clear, or by session id.
        orc_case("self-pid", [other_live], other, env={"CLAUDE_PID": "101"}, out=loads),
        orc_case("self-session", [{**other_live, "sessionId": "me"}], other, out=loads),
        # The lock's process is gone, as after `claude --resume`: this session takes it over.
        orc_case("resumed", [{"pid": 500, "startedAt": 3000, "sessionId": "me", "name": "new"}], other, env={"CLAUDE_PID": "500"}, out=loads, after=held_by("resumed", 500)),
        # A worktree holds its own .git file, so it is its own repository root.
        worktree_case,
        # An older session that never took the lock (an ordinary or a blocked one) does not block.
        orc_case("no-lock", [{**other_live, "startedAt": 1}], out=loads),
        # The listing cannot be read: load anyway, and say the check could not run.
        orc_case("no-claude", env={"PATH": str(orc / "empty-bin")}, out=f"{unchecked}: claude is not on PATH"),
        orc_case("exit-1", env={"CLAUDE_STUB_CODE": "1"}, out=unchecked),
        orc_case("not-json", "not json", out=unchecked),
        orc_case("not-list", '{"pid": 1}', out=unchecked),
        # The worker limit: 5 by default, set by CEH_ORCHESTRATION_MAX_WORKERS, 5 on a bad value.
        orc_case("limit-default", out="at most 5 workers at once"),
        orc_case("limit-3", env={"CEH_ORCHESTRATION_MAX_WORKERS": "3"}, out="at most 3 workers at once", absent="so the limit is 5"),
        *(
            orc_case(f"limit-bad-{n}", env={"CEH_ORCHESTRATION_MAX_WORKERS": v}, out=f"{v} is not a whole number of at least 1, so the limit is 5")
            for n, v in enumerate(("zero", "0", "-1"))
        ),
        # A worker's default model and effort: opus and medium, set by the two variables, and
        # the built-in value with a note on a bad one. The model goes into a shell command.
        orc_case("default-model", out="A worker runs on model opus and at effort medium", absent="is not a model name"),
        orc_case("default-set", env={"CEH_ORCHESTRATION_DEFAULT_MODEL": " us.anthropic.claude-opus-5-5[1m] ", "CEH_ORCHESTRATION_DEFAULT_EFFORT": "xhigh"}, out="A worker runs on model us.anthropic.claude-opus-5-5[1m] and at effort xhigh", absent="is not"),
        orc_case("default-blank", env={"CEH_ORCHESTRATION_DEFAULT_MODEL": " ", "CEH_ORCHESTRATION_DEFAULT_EFFORT": " "}, out="A worker runs on model opus and at effort medium", absent="is not"),
        orc_case("default-bad-effort", env={"CEH_ORCHESTRATION_DEFAULT_EFFORT": "huge"}, out="CEH_ORCHESTRATION_DEFAULT_EFFORT=huge is not one of low, medium, high, xhigh, max, so the effort is medium.", absent="at effort huge"),
        *(
            orc_case(f"default-bad-model-{n}", env={"CEH_ORCHESTRATION_DEFAULT_MODEL": v}, out=f"CEH_ORCHESTRATION_DEFAULT_MODEL={v} is not a model name, so the model is opus.", absent=f"on model {v}")
            for n, v in enumerate(("opus;x", "-p", "opus x"))
        ),
    ]  # fmt: skip

    # orchestrator-scope-guard: each case has its own repository folder and writes its lock
    # through orc_lock(), the path the loader cases above prove the loader writes.
    me = {"pid": 101, "startedAt": 1000, "sessionId": "me"}
    not_me = {"pid": 202, "startedAt": 1000, "sessionId": "other"}
    deny = '"permissionDecision": "deny"'

    def guard_case(
        name: str,
        tool: str,
        tool_input: object,
        lock: object = None,
        cwd: str = "",
        session_id: str = "me",
        env: dict | None = None,
        hub: bool = False,
        event: str = "",
        extra: object = None,
        setup: callable | None = None,
        **checks,
    ) -> dict:
        # hub: a plain-folder hub, with no .git of its own and a nested repository at nested/.
        # event: hook_event_name, and with an event tool may be None, as in a UserPromptSubmit
        # payload. extra: merged into the stdin, a dict or a function of the root. setup: runs
        # with the root after the lock write, so a case's setup never replaces it.
        root = orc / f"guard-{name}"
        (root / cwd).mkdir(parents=True)
        (root / "nested" / ".git" if hub else root / ".git").mkdir(parents=True)

        def before() -> None:
            if lock is not None:
                orc_locks.mkdir(exist_ok=True)
                orc_lock(root).write_text(
                    lock if isinstance(lock, str) else json.dumps(lock),
                    encoding="utf-8",
                )
            if setup:
                setup(root)

        stdin = {"cwd": str(root / cwd), "session_id": session_id}
        if tool is not None:
            stdin["tool_name"] = tool
            stdin["tool_input"] = (
                tool_input(root) if callable(tool_input) else tool_input
            )
        if event:
            stdin["hook_event_name"] = event
        if extra:
            stdin.update(extra(root) if callable(extra) else extra)
        return {
            "script": "orchestrator-scope-guard.py",
            "stdin": stdin,
            "env": {
                "CLAUDE_PID": "",
                "CLAUDE_CODE_SESSION_ATTENDED": "",
                "CLAUDE_CODE_ENTRYPOINT": "",
                "CLAUDE_CODE_REMOTE": "",
                **(env or {}),
            },
            "before": before,
            **checks,
        }

    def at(rel_path: str) -> callable:
        return lambda root: {"file_path": str(root / rel_path)}

    cloud_skill = "ceh-session-orchestration:orchestrate-cloud-workers"
    skill_call = {
        "type": "assistant",
        "message": {
            "content": [
                {"type": "tool_use", "name": "Skill", "input": {"skill": cloud_skill}}
            ]
        },
    }
    cloud_text = (
        REPO
        / "plugins/standalone/ceh-session-orchestration/skills/orchestrate-cloud-workers/SKILL.md"
    ).read_text(encoding="utf-8")
    worker_start = {
        "type": "user",
        "message": {"content": cloud_text.split("```text\n", 1)[1].split("```", 1)[0]},
    }
    typed_call = {
        "type": "user",
        "message": {"content": f"<command-name>/{cloud_skill}</command-name>"},
    }

    def cloud_guard(
        name: str,
        load: dict | None,
        out: str,
        target: str = "code/src/a.py",
        tool: str = "Write",
        transcript: dict | None = None,
        remote: str = "true",
        linked: bool = True,
        cloned: bool = True,
    ) -> list[dict]:
        """Two runs in one session: the event that loads the skill, then one tool call. The cwd is
        the folder above a code repository and the workspace repository its .agents_workspace
        links to, as in a cloud container. load None is the Skill call."""
        home = orc / f"guard-{name}"
        for repo in ("code", "ws") if cloned else ("code",):
            (home / repo / ".git").mkdir(parents=True)
        log = home / "transcript.jsonl"
        # A line that names the skill and is no JSON, as one half written, never ends the scan.
        log.write_text(
            f"orchestrate-cloud-workers\n{json.dumps(transcript or {})}\n",
            encoding="utf-8",
        )
        link = home / "code" / ".agents_workspace"
        try:
            if linked:
                link.symlink_to(home / "ws", target_is_directory=True)
        except OSError:  # Windows without the symlink right
            if ".agents_workspace" in target or target.startswith("ws/"):
                return []
        base = {"cwd": str(home), "session_id": name, "transcript_path": str(log)}
        env = {
            "CLAUDE_PID": "",
            "CLAUDE_CODE_SESSION_ATTENDED": "",
            "CLAUDE_CODE_ENTRYPOINT": "",
            "CLAUDE_CODE_REMOTE": remote,
        }
        load = load or {"tool_name": "Skill", "tool_input": {"skill": cloud_skill}}
        call = {"tool_name": tool, "tool_input": {"file_path": str(home / target)}}
        return [
            {"script": "orchestrator-scope-guard.py", "stdin": {**base, **e}, "env": env, "out": o}
            for e, o in ((load, ""), (call, out))
        ]  # fmt: skip

    plan_write = at(".agents_workspace/product/plan/x.yaml")
    guard_fixtures = [
        # Deny: the real mistake replayed, matched by session id, then by CLAUDE_PID after /clear.
        guard_case("plan", "Write", plan_write, me, out=deny),
        guard_case("plan-reason", "Write", plan_write, me, out="goes into the worker's brief"),
        guard_case("plan-night", "Write", plan_write, me, out="no night run on, start no worker"),
        guard_case("plan-pid", "Write", plan_write, {**me, "sessionId": "other"}, session_id="new", env={"CLAUDE_PID": "101"}, out=deny),
        guard_case("relative", "Edit", {"file_path": "src/a.py"}, me, out=deny),
        guard_case("subfolder", "Edit", {"file_path": "a.py"}, me, cwd="src/deep", out=deny),
        # The prefix tests need the separator, and the file tests need equality.
        guard_case("orch-prefix", "Write", at(".agents_workspace/orchestration-x/a.yaml"), me, out=deny),
        guard_case("handoff-prefix", "Write", at(".agents_workspace/handoff-x/a.md"), me, out=deny),
        guard_case("log-suffix", "Write", at(".agents_workspace/DECISION_LOG.md.bak"), me, out=deny),
        guard_case("backlog-suffix", "Write", at(".agents_workspace/BACKLOG.md.bak"), me, out=deny),
        guard_case("gitignore-suffix", "Write", at(".gitignore.bak"), me, out=deny),
        guard_case("multiedit", "MultiEdit", at("src/a.py"), me, out=deny),
        guard_case("notebook", "NotebookEdit", lambda root: {"notebook_path": str(root / "a.ipynb")}, me, out=deny),
        guard_case("worktree", "Write", at(".claude/worktrees/w1/a.md"), me, out=deny),
        guard_case("agent", "Agent", {"prompt": "x"}, me, out=deny),
        # A hub's orchestrator editing inside a nested repository of the hub.
        guard_case("hub-nested", "Write", at("nested/a.py"), me, hub=True, out=deny),
        # Allow: the orchestrator's own files, and paths outside its repository.
        guard_case("orch-file", "Write", at(".agents_workspace/orchestration/m.yaml"), me, out=""),
        guard_case("handoff", "Write", at(".agents_workspace/handoff/h.md"), me, out=""),
        guard_case("log", "Edit", at(".agents_workspace/DECISION_LOG.md"), me, out=""),
        guard_case("backlog", "Edit", at(".agents_workspace/BACKLOG.md"), me, out=""),
        guard_case("gitignore", "Write", at(".gitignore"), me, out=""),
        guard_case("outside", "Write", lambda root: {"file_path": str(orc / "scratch" / "prompt.txt")}, me, out=""),
        guard_case("sibling", "Write", lambda root: {"file_path": str(orc / "guard-sibling-x" / "only-sibling.md")}, me, out=""),
        # Allow: input the guard cannot read fails open.
        guard_case("no-path", "Write", {"content": "x"}, me, out=""),
        guard_case("list-input", "Write", ["x"], me, out=""),
        # Allow: every session that is not this repository's orchestrator.
        # "stranger", since the locks of the cases above name "me", and any lock naming a session counts.
        guard_case("agent-no-lock", "Agent", {"prompt": "x"}, session_id="stranger", out=""),
        guard_case("agent-worker", "Agent", {"prompt": "x"}, me, env={"CEH_ORCHESTRATION_WORKER": "x"}, out=""),
        guard_case("other", "Write", plan_write, not_me, session_id="stranger", env={"CLAUDE_PID": "101"}, out=""),
        guard_case("no-lock", "Write", plan_write, session_id="stranger", out=""),
        guard_case("null-pid", "Write", plan_write, {**not_me, "pid": None}, session_id="stranger", out=""),
        guard_case("empty-id", "Write", plan_write, {**not_me, "sessionId": ""}, session_id="", out=""),
        guard_case("bad-lock", "Write", plan_write, "not json", session_id="stranger", out=""),
        guard_case("list-lock", "Write", plan_write, "[]", session_id="stranger", out=""),
        guard_case("worker", "Write", plan_write, me, env={"CEH_ORCHESTRATION_WORKER": "x"}, out=""),
        guard_case("disabled", "Write", plan_write, me, env={"CEH_DISABLED_HOOKS": "x, orchestrator-scope-guard"}, out=""),
        guard_case("loader-off", "Write", plan_write, me, env={"CEH_DISABLED_HOOKS": "load-orchestrator"}, out=""),
        guard_case("headless", "Write", plan_write, me, env={"CLAUDE_CODE_SESSION_ATTENDED": "0"}, out=""),
        guard_case("headless-nested", "Write", plan_write, me, env=headless, out=""),
        # An orchestrator moved to the background is guarded, another background session is not.
        guard_case("moved", "Write", plan_write, me, env=background, out=deny),
        guard_case("background", "Write", plan_write, not_me, session_id="stranger", env=background, out=""),
        # A cloud session: loading orchestrate-cloud-workers makes it an orchestrator, by a Skill
        # call, a typed command, or, in a new container, its transcript.
        *cloud_guard("cloud-skill", {"tool_name": "Skill", "tool_input": {"skill": cloud_skill}}, deny),
        *cloud_guard("cloud-typed", {"hook_event_name": "UserPromptSubmit", "prompt": f"/{cloud_skill} split this"}, deny),
        *cloud_guard("cloud-reopened", {"hook_event_name": "UserPromptSubmit", "prompt": "go on"}, deny, transcript=skill_call),
        *cloud_guard("cloud-reopened-typed", {"hook_event_name": "UserPromptSubmit", "prompt": "go on"}, deny, transcript=typed_call),
        # Not an orchestrator: another skill, a prompt or a tool result that only names this one, and a local session.
        *cloud_guard("cloud-other-skill", {"tool_name": "Skill", "tool_input": {"skill": "x:commit"}}, ""),
        *cloud_guard("cloud-mention", {"hook_event_name": "UserPromptSubmit", "prompt": f"review {cloud_skill}"}, "", transcript={"type": "user", "message": {"content": [{"type": "tool_result", "content": cloud_skill}]}}),
        *cloud_guard("cloud-local", {"tool_name": "Skill", "tool_input": {"skill": cloud_skill}}, "", remote=""),
        # What a cloud orchestrator may write: the listed workspace files, through the link or not, and the scratchpad.
        *cloud_guard("cloud-link-plan", None, deny, target="code/.agents_workspace/product/plan/x.yaml"),
        *cloud_guard("cloud-real-plan", None, deny, target="ws/product/plan/x.yaml"),
        *cloud_guard("cloud-gitignore", None, deny, target="code/.gitignore"),
        *cloud_guard("cloud-code-backlog", None, deny, target="code/BACKLOG.md"),
        *cloud_guard("cloud-link-handoff", None, "", target="code/.agents_workspace/handoff/h.md"),
        *cloud_guard("cloud-real-log", None, "", target="ws/DECISION_LOG.md"),
        *cloud_guard("cloud-scratch", None, "", target="scratch/body.md"),
        *cloud_guard("cloud-agent", None, deny, tool="Agent"),
        # A restart in the middle of a turn: the first event is a tool call, not a prompt.
        *cloud_guard("cloud-midturn", {"tool_name": "Read", "tool_input": {}}, deny, transcript=skill_call),
        *cloud_guard("cloud-midturn-worker", {"tool_name": "Read", "tool_input": {}}, "", transcript=worker_start),
        *cloud_guard("cloud-typed-short", {"hook_event_name": "UserPromptSubmit", "prompt": "/orchestrate-cloud-workers x"}, deny),
        *cloud_guard("cloud-reason", None, "the user starts a new session"),
        # A workspace link whose target is not cloned yet is still the workspace.
        *cloud_guard("cloud-dangling-plan", None, deny, target="code/.agents_workspace/product/plan/x.yaml", cloned=False),
        *cloud_guard("cloud-dangling-log", None, "", target="code/.agents_workspace/DECISION_LOG.md", cloned=False),
        *cloud_guard("cloud-orchestration", None, deny, target="ws/orchestration/m.yaml"),
        *cloud_guard("cloud-folder-plan", None, deny, target="code/.agents_workspace/product/plan/x.yaml", linked=False),
        *cloud_guard("cloud-folder-log", None, "", target="code/.agents_workspace/DECISION_LOG.md", linked=False),
        # A worker that loads the skill is never held. Its start prompt is the one the skill gives.
        *cloud_guard("cloud-worker", None, "", transcript=worker_start),
        *cloud_guard("cloud-worker-reopened", {"hook_event_name": "UserPromptSubmit", "prompt": f"/{cloud_skill}"}, "", transcript=worker_start),
    ]  # fmt: skip

    # The guard's tool-call counter. Its files are named by session id alone, and the cases of
    # one batch share orc_locks in sequence, so each case has its own session id, c-<case name>,
    # and no case name is a prefix of another, since the reset deletes denied-<session id>-*.
    guard_script = (
        REPO
        / "plugins/standalone/ceh-session-orchestration/scripts/orchestrator-scope-guard.py"
    )
    # As run_batch builds base_env: the developer's CEH_* settings never reach a setup run.
    guard_env = {
        **{
            k: v
            for k, v in os.environ.items()
            if not k.startswith(("CEH_", "BULK_READER_"))
        },
        **{v: str(tmp / "state") for v in ("TMP", "TEMP", "TMPDIR")},
        "CLAUDE_PID": "",
        "CLAUDE_CODE_REMOTE": "",
        "CLAUDE_CODE_SESSION_ATTENDED": "",
    }
    denial = "start a worker with what you have found"
    ls = {"command": "ls"}

    def seed(sid: str, n: int) -> None:
        orc_locks.mkdir(exist_ok=True)
        (orc_locks / f"calls-{sid}").write_bytes(b"x" * n)

    def run_guard(root: Path, sid: str, payload: dict) -> None:
        """Put the guard in a state through its own code, so no case computes its paths."""
        subprocess.run(
            [sys.executable, "-I", "-S", str(guard_script)],
            input=json.dumps({"cwd": str(root), "session_id": sid, **payload}),
            capture_output=True, text=True, env=guard_env, timeout=HANG,
        )  # fmt: skip

    def deny_ls(root: Path, sid: str) -> None:
        run_guard(root, sid, {"tool_name": "Bash", "tool_input": ls})

    def nest(root: Path, sid: str = "") -> None:
        (root / ".agents_workspace" / ".git").mkdir(parents=True, exist_ok=True)

    def nest_locked(root: Path, sid: str) -> None:
        nest(root)
        orc_lock(root / ".agents_workspace").write_text(
            json.dumps({**me, "sessionId": sid}), encoding="utf-8"
        )

    def nested_cwd(root: Path) -> dict:
        return {"cwd": str(root / ".agents_workspace")}

    def gone(sid: str) -> callable:
        def check() -> str:
            left = [
                p.name
                for p in orc_locks.glob(f"*-{sid}*")
                if p.name.startswith(("calls-", "denied-"))
            ]
            return f"the reset left {left}" if left else ""

        return check

    def still(sid: str, n: int) -> callable:
        def check() -> str:
            size = (orc_locks / f"calls-{sid}").stat().st_size
            return "" if size == n else f"calls-{sid} holds {size} bytes, not {n}"

        return check

    copy_denial = "already denied retro.yaml in the repository"

    def retro_copy(root: Path) -> dict:
        return {"file_path": str(orc / "scratch" / "retro.yaml")}

    def deny_retro(root: Path, sid: str) -> None:
        retro = at(".agents_workspace/product/retro/retro.yaml")(root)
        run_guard(root, sid, {"tool_name": "Write", "tool_input": retro})

    def count_case(
        name: str,
        tool: str | None,
        tool_input: object,
        n: int = 0,
        then=None,
        lock: dict = me,
        **kw,
    ) -> dict:
        sid = f"c-count-{name}"

        def setup(root: Path) -> None:
            if n:
                seed(sid, n)
            if then:
                then(root, sid)

        own = {**lock, "sessionId": sid} if lock is me else lock
        return guard_case(
            f"count-{name}", tool, tool_input, own, session_id=sid, setup=setup, **kw
        )

    guard_fixtures += [
        count_case("10", "Bash", ls, repeat=10, out=""),
        count_case("11", "Bash", ls, repeat=11, out=denial),
        count_case("11-night", "Bash", ls, repeat=11, out="no night run on, start no worker"),
        # The 11th is denied and its identical retry passes, once.
        count_case("retry-once", "Bash", ls, repeat=12, out=""),
        count_case("retry-twice", "Bash", ls, repeat=13, out=denial),
        # A retry that rewords only its description still passes.
        count_case("reworded", "Bash", {"command": "ls", "description": "b"}, 10,
                   lambda root, sid: run_guard(root, sid, {"tool_name": "Bash", "tool_input": {"command": "ls", "description": "a"}}), out=""),
        # A different call of the same tool past the limit is denied.
        count_case("next", "Bash", {"command": "pwd"}, 10, deny_ls, out=denial),
        # A counted Read never reaches the edit branch.
        count_case("read", "Read", at("src/a.py"), out=""),
        count_case("glob", "Glob", {"pattern": "*.py"}, 10, out=denial),
        count_case("powershell", "PowerShell", ls, 10, out=denial),
        count_case("reset", None, None, 10, deny_ls, event="UserPromptSubmit", out="", after=gone("c-count-reset")),
        count_case("nested-reset", None, None, 10, lambda root, sid: (nest(root), deny_ls(root, sid)),
                   event="UserPromptSubmit", extra=nested_cwd, out="", after=gone("c-count-nested-reset")),
        # A call from a nested cwd is still counted, through the lock's session id.
        count_case("nested-call", "Bash", ls, 10, nest, extra=nested_cwd, out=denial),
        count_case("after-reset", "Bash", ls, 10, lambda root, sid: run_guard(root, sid, {"hook_event_name": "UserPromptSubmit"}), out=""),
        # Sessions left alone: one the lock does not name, which must not even count, and the env cases.
        count_case("other", "Bash", ls, 10, lock=not_me, out="", after=still("c-count-other", 10)),
        count_case("worker", "Bash", ls, 10, env={"CEH_ORCHESTRATION_WORKER": "x"}, out=""),
        count_case("disabled", "Bash", ls, 10, env={"CEH_DISABLED_HOOKS": "orchestrator-scope-guard"}, out=""),
        count_case("headless", "Bash", ls, 10, env={"CLAUDE_CODE_SESSION_ATTENDED": "0"}, out=""),
        count_case("subagent", "Bash", ls, 10, extra={"agent_id": "a1"}, out=""),
        # From a nested cwd, or one outside the repository, the repository the lock names is still guarded.
        count_case("nested-edit", "Write", at(".agents_workspace/a.md"), then=nest, extra=nested_cwd, out=deny),
        count_case("nested-relative", "Edit", {"file_path": "../src/a.py"}, then=nest, extra=nested_cwd, out=deny),
        count_case("nested-agent", "Agent", {"prompt": "x"}, then=nest, extra=nested_cwd, out=deny),
        count_case("away-edit", "Edit", at("src/a.py"), extra={"cwd": str(orc)}, out=deny),
        count_case("nested-copy", "Write", retro_copy, then=lambda root, sid: (nest(root), deny_retro(root, sid)), extra=nested_cwd, out=copy_denial),
        # A start or compaction in the nested repository wrote a second lock: the outer repository stays guarded.
        count_case("nested-lock-src", "Edit", at("src/a.py"), then=nest_locked, extra=nested_cwd, out=deny),
        count_case("nested-lock-log", "Edit", at(".agents_workspace/DECISION_LOG.md"), then=nest_locked, extra=nested_cwd, out=""),
        # The orchestrator's own files, a path outside, another repository, and a session no lock names still pass.
        count_case("away-repo", "Edit", {"file_path": "a.py"}, then=lambda root, sid: (orc / "away" / ".git").mkdir(parents=True, exist_ok=True), extra={"cwd": str(orc / "away")}, out=""),
        count_case("nested-log", "Edit", {"file_path": "DECISION_LOG.md"}, then=nest, extra=nested_cwd, out=""),
        count_case("nested-prompt", "Write", lambda root: {"file_path": str(orc / "scratch" / "prompt.txt")}, then=nest, extra=nested_cwd, out=""),
        count_case("nested-other-write", "Write", at("src/a.py"), then=nest, lock=not_me, extra=nested_cwd, out=""),
        count_case("nested-other-agent", "Agent", {"prompt": "x"}, then=nest, lock=not_me, extra=nested_cwd, out=""),
        # Session 2cdd014c, lines 269 and 277: a denied retro is not written to the scratchpad instead.
        count_case("copy", "Write", retro_copy, then=deny_retro, out=copy_denial),
        count_case("copy-night", "Write", retro_copy, then=deny_retro, out="no night run on, start no worker"),
        count_case("copy-edit", "Edit", retro_copy, then=deny_retro, out=copy_denial),
        # No retry passes, unlike a counted call.
        count_case("copy-twice", "Write", retro_copy, then=deny_retro, repeat=2, out=copy_denial),
        # A worker's prompt file, and a file of that name with no denial before it, are written.
        count_case("copy-prompt", "Write", lambda root: {"file_path": str(orc / "scratch" / "prompt.txt")}, then=deny_retro, out=""),
        count_case("copy-first", "Write", retro_copy, out=""),
        # An allowed edit in the repository records no name.
        count_case("copy-allowed", "Write", lambda root: {"file_path": str(orc / "scratch" / "BACKLOG.md")},
                   then=lambda root, sid: run_guard(root, sid, {"tool_name": "Edit", "tool_input": at(".agents_workspace/BACKLOG.md")(root)}), out=""),
        # The next message clears the denied names.
        count_case("copy-reset", "Write", retro_copy,
                   then=lambda root, sid: (deny_retro(root, sid), run_guard(root, sid, {"hook_event_name": "UserPromptSubmit"})), out=""),
    ]  # fmt: skip

    # A hook that writes a marker in the temp folder removes the day-old ones of its kind.
    def swept(case: dict, *old: str, keep: tuple[str, ...] = ()) -> dict:
        state = tmp / "state"
        fresh = [f"{name}-fresh" for name in old]
        stamp = time.time() - 2 * 86400

        def before() -> None:
            if "before" in case:
                case["before"]()
            for name in (*old, *keep, *fresh):
                (state / name).parent.mkdir(exist_ok=True)
                (state / name).write_text("1", encoding="utf-8")
                if name not in fresh:
                    os.utime(state / name, (stamp, stamp))

        def after() -> str | None:
            problem = case["after"]() if "after" in case else None
            left = [name for name in old if (state / name).exists()]
            lost = [name for name in (*keep, *fresh) if not (state / name).exists()]
            for name in (*old, *keep, *fresh):
                (state / name).unlink(missing_ok=True)
            if left or lost:
                return f"day-old markers left {left}, files wrongly removed {lost}"
            return problem

        return {**case, "before": before, "after": after}

    # night-guard: one report per session id, in a project whose subfolder the calls run in.
    night = tmp / "night"
    (night / "sub").mkdir(parents=True)
    reports = night / ".agents_workspace" / "handoff"
    reports.mkdir(parents=True)

    def night_report(session: str, status: str, hours: float) -> str:
        ends = dt.datetime.now() + dt.timedelta(hours=hours)
        path = reports / f"20261227-230000-{session}-morning-report.md"
        path.write_text(
            f"---\nschema: morning-report/v1\nends: {ends:%Y-%m-%d %H:%M}\nstatus: {status}\n---\n",
            encoding="utf-8",
        )
        return path.as_posix()

    night_p = night_report("night-on", "running", 8)
    night_report("night-late", "running", -0.5)
    night_report("night-old", "running", -2)
    night_report("night-ended", "ended", 8)

    def night_case(
        stdin: dict,
        out: str,
        session: str = "night-on",
        event: str = "PreToolUse",
        **extra,
    ) -> dict:
        call = {
            "cwd": str(night / "sub"),
            "hook_event_name": event,
            "session_id": session,
        }
        return {
            "script": "night-guard.py",
            "stdin": {**call, **stdin},
            "out": out,
            **extra,
        }

    push, prompt = "wait for the user's word", "nobody is there to answer"
    ask = {"event": "PermissionRequest"}
    mcp_pr = {
        "tool_name": "mcp__github__create_pull_request",
        "tool_input": {"title": "x"},
    }
    night_fixtures = [
        *(
            night_case(bash(command), push)
            for command in (
                "git push",
                "git -C ../other push -u origin feat/x",
                'git -c "user.name=x y" push',
                "npm test && git push",
                "timeout 60 git push",
                "GIT_TRACE=1 git push",
                "git commit -F - <<'EOF' && git push\nfix: don't\nEOF",
                "bash -c 'git push'",
                "git add . # don't\ngit push",
                "gh pr create --fill",
                "gh -R o/r pr merge 12 --merge",
                "gh pr -R o/r ready 12",
                "gh release create v1",
            )
        ),
        night_case(pwsh("if ($?) { git push }"), push),
        night_case(mcp_pr, push),
        night_case(bash("git push"), push, "night-late"),
        night_case({**bash("git push"), "agent_id": "a1"}, push),
        night_case({**bash("git push"), "cwd": str(tmp)}, push, env={"CLAUDE_PROJECT_DIR": str(night)}),
        *(
            night_case(bash(command), "")
            for command in (
                "git stash push -m x",
                'git commit -m "docs: say when to git push; git push waits"',
                "git commit -m \"$(cat <<'EOF'\nfix: a \"b\" c\n\ngit push waits\nEOF\n)\"",
                "git add push.md",
                "git log --grep push",
                "gh pr view 12",
                "echo git push",
            )
        ),
        night_case({"tool_name": "WebFetch", "tool_input": {"url": "x"}}, prompt, **ask),
        night_case(edit(small_p, str(night)), prompt, **ask),
        night_case(edit(night_p, str(night)), '"allow"', **ask),
        *(
            night_case(call, "", session, **extra)
            for session in ("night-ended", "night-old", "night-none")
            for call, extra in ((bash("git push"), {}), (bash("curl x"), ask))
        ),
        night_case(bash("git push"), "", env={"CEH_DISABLED_HOOKS": "night-guard"}),
    ]  # fmt: skip

    claimed = tmp / "claimed.yaml"
    claimed.write_text("schema: plan/v2\n", encoding="utf-8")
    sweep_fixtures = [
        swept({"script": "branch-guard.py", "stdin": edit(repos["main"]), "out": "On the default branch"}, "ceh-denials-branch-guard-old"),
        swept({"script": "bulk-read-guard.py", "stdin": read(big_p), "env": bulk, "out": "is 400 lines"}, "ceh-denials-bulk-read-guard-old"),
        swept({"script": "bulk-read-bash-guard.py", "stdin": bash(f"cat {big_p}"), "env": bulk, "out": "is 400 lines"}, "ceh-denials-bulk-read-bash-guard-old"),
        swept({"script": "ceh-build-plan/artifact-render-hook.py", "stdin": {**read(claimed.as_posix()), "tool_use_id": "toolu_sweep"}},
              "ceh-artifact-claim-old", "ceh-artifact-check-old"),
        # Both writers of usage-limit-watch: a warn-once marker, and the last band it fired at.
        *[swept({"script": "usage-limit-watch.py", "stdin": any_tool, **case}, "ceh-usage-nosensor-old", "ceh-usage-stale-old", "ceh-usage-limit-old")
          for case in ({"env": home("home-export-empty"), "code": 1}, {"env": home("home-95"), "code": 2})],
        # The lock of another repository stays, however old: its session may still run.
        swept({"script": "orchestrator-scope-guard.py", "stdin": {"hook_event_name": "UserPromptSubmit"}, "env": {"CLAUDE_CODE_SESSION_ATTENDED": ""}, "out": ""},
              "ceh-session-orchestration/calls-old", "ceh-session-orchestration/denied-old-x", keep=("ceh-session-orchestration/old.json",)),
    ]  # fmt: skip

    return [
        # artifact-render-hook: block an invalid plan YAML, render a valid one, skip other files,
        # and warn once when uv is missing. generated-md-guard: deny an edit to a generated .md,
        # naming its YAML.
        *artifact_fixtures("ceh-build-plan", True),
        *artifact_fixtures("ceh-check-build-against-plan", False),
        # ceh-every-session holds the plan model for whats-next, so its hook checks plans too.
        *artifact_fixtures("ceh-every-session", False),
        *evidence_fixtures,
        {"script": "build-record-guard.py", "stdin": record_yaml(), "out": "implement-from-plan"},
        {"script": "build-record-guard.py", "stdin": record_yaml("skill"), "out": ""},
        # The one product path: a hand-written Built Phase entry in a workspace plan is denied too,
        # in the older plans/ folder as well.
        {"script": "build-record-guard.py", "stdin": record_yaml(path=(awp / "plans" / "x.yaml").as_posix()), "out": "implement-from-plan"},
        *workspace_path_fixtures,
        # branch-guard: deny on the session repo's default branch, allow elsewhere, in another
        # repo, or when switched off.
        {"script": "branch-guard.py", "stdin": edit(repos["main"]), "out": "On the default branch"},
        {"script": "branch-guard.py", "stdin": edit(repos["feat/x"]), "out": ""},
        {"script": "branch-guard.py", "stdin": edit(repos["main"], str(tmp / "feat-x")), "out": ""},
        {"script": "branch-guard.py", "stdin": edit(repos["main"], str(tmp)), "out": ""},
        {"script": "branch-guard.py", "stdin": edit(repos["main"]), "env": {"CEH_BRANCH_GUARD": "off"}, "out": ""},
        {"script": "branch-guard.py", "stdin": edit(repos["main"]), "env": {"CEH_DISABLED_HOOKS": "x, branch-guard"}, "out": ""},
        {"script": "branch-guard.py", "stdin": edit(repos["main"]), "repeat": 4, "out": "denial 4"},
        # A git-ignored file is nobody's commit, so it is allowed on the default branch.
        {"script": "branch-guard.py", "stdin": edit(ignored_p), "out": ""},
        # bulk-read-guard: whole reads of a large file only, and only when opted in.
        {"script": "bulk-read-guard.py", "stdin": read(big_p), "env": bulk, "out": "Blocked:"},
        {"script": "bulk-read-guard.py", "stdin": read(big_p, limit=20), "env": bulk, "out": ""},
        {"script": "bulk-read-guard.py", "stdin": read(small_p), "env": bulk, "out": ""},
        {"script": "bulk-read-guard.py", "stdin": read(big_p), "out": ""},
        {"script": "bulk-read-guard.py", "stdin": read(big_p), "env": {**bulk, "CEH_DISABLED_HOOKS": "bulk-read-guard"}, "out": ""},
        {"script": "bulk-read-guard.py", "stdin": read(big_p), "env": bulk, "repeat": 4, "out": "denial 4"},
        # The agent the guard sends work to reads whole files, and a pattern with a drive letter stays whole.
        {"script": "bulk-read-guard.py", "stdin": {**read(big_p), "agent_type": "ceh-every-session:bulk-reader"}, "env": bulk, "out": ""},
        {"script": "bulk-read-guard.py", "stdin": read(big_p), "env": {**bulk, "CEH_BULK_READER_ALLOW": os.pathsep.join(["*.nope", big_p])}, "out": ""},
        # Both guards: an old name still works and the deny text names it, and the new name wins.
        *(
            {"script": script, "stdin": stdin, "env": env, "out": out}
            for script, stdin in (("bulk-read-guard.py", read(big_p)), ("bulk-read-bash-guard.py", bash(f"cat {big_p}")))
            for env, out in (
                (old_bulk, "unset BULK_READER_MIN_LINES"),
                (bulk, "unset CEH_BULK_READER_MIN_LINES"),
                ({**old_bulk, "CEH_BULK_READER_MIN_LINES": "999999"}, ""),
                ({**old_bulk, "CEH_BULK_READER_MIN_LINES": ""}, ""),
                ({**bulk, "BULK_READER_ALLOW": "*.txt"}, ""),
                ({**bulk, "BULK_READER_ALLOW": "*.txt", "CEH_BULK_READER_ALLOW": "*.nope"}, "Blocked:"),
            )
        ),
        # bulk-read-bash-guard: dumps are denied, narrowed commands pass.
        {"script": "bulk-read-bash-guard.py", "stdin": bash(f"cat {big_p}"), "env": bulk, "out": "Blocked:"},
        {"script": "bulk-read-bash-guard.py", "stdin": bash(f"cat {big_p} | grep x"), "env": bulk, "out": ""},
        {"script": "bulk-read-bash-guard.py", "stdin": bash(f"head -n 5 {big_p}"), "env": bulk, "out": ""},
        {"script": "bulk-read-bash-guard.py", "stdin": bash(f"tail -n +2 {big_p}"), "env": bulk, "out": "Blocked:"},
        {"script": "bulk-read-bash-guard.py", "stdin": bash(f"cat {big_p}"), "env": bulk, "repeat": 4, "out": "denial 4"},
        {"script": "bulk-read-bash-guard.py", "stdin": bash(f"cat {big_p}"), "env": {**bulk, "CEH_BULK_READER_ALLOW": os.pathsep.join(["*.nope", big_p])}, "out": ""},
        # Each line of a script is a command, but not a line of a quote, a heredoc, a group or a continued pipe.
        {"script": "bulk-read-bash-guard.py", "stdin": bash(f"echo hi\ncat {big_p}"), "env": bulk, "out": "Blocked:"},
        {"script": "bulk-read-bash-guard.py", "stdin": bash(f"# don't\ncat {big_p}\n# can't"), "env": bulk, "out": "Blocked:"},
        {"script": "bulk-read-bash-guard.py", "stdin": bash(f"cat <<'EOF' > x\nhi\nEOF\ncat {big_p}"), "env": bulk, "out": "Blocked:"},
        {"script": "bulk-read-bash-guard.py", "stdin": bash(f"git commit -m 'fix\ncat {big_p}\n'"), "env": bulk, "out": ""},
        {"script": "bulk-read-bash-guard.py", "stdin": bash(f"cat <<'EOF' > x\ncat {big_p}\nEOF"), "env": bulk, "out": ""},
        {"script": "bulk-read-bash-guard.py", "stdin": bash(f"x=$(\ncat {big_p}\n)"), "env": bulk, "out": ""},
        {"script": "bulk-read-bash-guard.py", "stdin": bash(f"cat {big_p} \\\n  | grep x"), "env": bulk, "out": ""},
        # PowerShell's own dump commands, in any case, with a backslash path on Windows.
        {"script": "bulk-read-bash-guard.py", "stdin": pwsh(f"Get-Content {Path(big_p)}"), "env": bulk, "out": "Blocked:"},
        {"script": "bulk-read-bash-guard.py", "stdin": pwsh(f"cd .\ngc -Raw -Path:'{Path(big_p)}'"), "env": bulk, "out": "Blocked:"},
        {"script": "bulk-read-bash-guard.py", "stdin": pwsh(f"type {small_p},{big_p}"), "env": bulk, "out": "Blocked:"},
        {"script": "bulk-read-bash-guard.py", "stdin": pwsh(f"Get-Content {big_p} -Tail 360"), "env": bulk, "out": "is 360 lines"},
        {"script": "bulk-read-bash-guard.py", "stdin": pwsh(f"Get-Content {big_p} -TotalCount 5"), "env": bulk, "out": ""},
        {"script": "bulk-read-bash-guard.py", "stdin": pwsh(f"Get-Content {big_p} -First $n"), "env": bulk, "out": ""},
        {"script": "bulk-read-bash-guard.py", "stdin": pwsh(f"Get-Content {big_p}\n  | Select-String x"), "env": bulk, "out": ""},
        {"script": "bulk-read-bash-guard.py", "stdin": pwsh(f"$t = @'\ndon't\nGet-Content {big_p}\n'@"), "env": bulk, "out": ""},
        {"script": "bulk-read-bash-guard.py", "stdin": bash(f"type {big_p}"), "env": bulk, "out": ""},
        # usage-limit-watch: quiet unless configured, warn with no sensor, block over threshold.
        {"script": "usage-limit-watch.py", "stdin": any_tool, "env": home("home-empty"), "out": ""},
        {"script": "usage-limit-watch.py", "stdin": any_tool, "env": {**home("home-empty"), "CEH_USAGE_LIMIT_THRESHOLD": "90"}, "code": 1, "err": "INACTIVE"},
        {"script": "usage-limit-watch.py", "stdin": any_tool, "env": home("home-export-empty"), "code": 1, "err": "INACTIVE"},
        {"script": "usage-limit-watch.py", "stdin": any_tool, "env": home("home-95"), "code": 2, "err": "usage-limit-handoff"},
        {"script": "usage-limit-watch.py", "stdin": any_tool, "env": home("home-50"), "out": ""},
        {"script": "usage-limit-watch.py", "stdin": any_tool, "env": {**home("home-empty"), "CEH_DISABLED_HOOKS": "usage-limit-watch"}, "out": ""},
        # One session over the threshold, under it after a reset, then over it again: it warns twice.
        {"script": "usage-limit-watch.py", "stdin": {**any_tool, "session_id": "reset"}, "env": home("home-95"), "code": 2, "err": "usage-limit-handoff"},
        {"script": "usage-limit-watch.py", "stdin": {**any_tool, "session_id": "reset"}, "env": home("home-50"), "out": ""},
        {"script": "usage-limit-watch.py", "stdin": {**any_tool, "session_id": "reset"}, "env": home("home-95"), "code": 2, "err": "usage-limit-handoff"},
        # A subagent's payload names the session's transcript and an agent_id: it reports upward. A
        # session started with --agent has an agent_type only, and writes the handoff itself.
        {"script": "usage-limit-watch.py", "stdin": {**any_tool, "agent_id": "a1", "agent_type": "Explore"}, "env": home("home-95"), "code": 2, "err": "You are a subagent"},
        {"script": "usage-limit-watch.py", "stdin": {**any_tool, "agent_type": "Explore"}, "env": home("home-95"), "code": 2, "err": "usage-limit-handoff"},
        # A setting that is no number falls back to its default, so the guard still fires, and the
        # session is told once.
        {"script": "usage-limit-watch.py", "stdin": {**any_tool, "session_id": "bad-pct"}, "env": {**home("home-50"), "CEH_USAGE_LIMIT_THRESHOLD": "90%"}, "code": 1, "err": "CEH_USAGE_LIMIT_THRESHOLD='90%' is not a whole number"},
        {"script": "usage-limit-watch.py", "stdin": {**any_tool, "session_id": "bad-pct"}, "env": {**home("home-50"), "CEH_USAGE_LIMIT_THRESHOLD": "90%"}, "out": ""},
        {"script": "usage-limit-watch.py", "stdin": {**any_tool, "session_id": "bad-pct"}, "env": {**home("home-95"), "CEH_USAGE_LIMIT_THRESHOLD": "90%"}, "code": 2, "err": "(threshold 90%)"},
        {"script": "usage-limit-watch.py", "stdin": {**any_tool, "session_id": "bad-age"}, "env": {**home("home-50"), "CEH_USAGE_STALE_MINUTES": "abc"}, "code": 1, "err": "CEH_USAGE_STALE_MINUTES='abc' is not a number"},
        {"script": "usage-limit-watch.py", "stdin": {**any_tool, "session_id": "bad-age"}, "env": {**home("home-95"), "CEH_USAGE_STALE_MINUTES": "abc"}, "code": 2, "err": "usage-limit-handoff"},
        # ask-user-question-guard: deny the dialog, pass other tools and when switched off.
        {"script": "ask-user-question-guard.py", "stdin": {"tool_name": "AskUserQuestion", "tool_input": {}}, "out": "decision block"},
        {"script": "ask-user-question-guard.py", "stdin": {"tool_name": "AskUserQuestion", "tool_input": {}}, "out": "no user is present"},
        {"script": "ask-user-question-guard.py", "stdin": read(small_p), "out": ""},
        # build-record-guard: a new Built Phase line needs implement-from-plan started this session.
        {"script": "build-record-guard.py", "stdin": record("Edit", add_built), "out": "implement-from-plan"},
        {"script": "build-record-guard.py", "stdin": record("Edit", add_built), "out": "The user can turn this guard off with"},
        {"script": "build-record-guard.py", "stdin": record("Edit", add_built, "skill"), "out": ""},
        {"script": "build-record-guard.py", "stdin": record("Edit", add_built, "slash"), "out": ""},
        {"script": "build-record-guard.py", "stdin": record("Edit", {"old_string": "a", "new_string": "- 2026-10-26 PR: #1 x"}), "out": ""},
        {"script": "build-record-guard.py", "stdin": {**record("Edit", add_built), "tool_input": {"file_path": small_p, **add_built}}, "out": ""},
        {"script": "build-record-guard.py", "stdin": record("Write", {"content": "## Record\n\n" + built + "- x\n"}), "out": ""},
        {"script": "build-record-guard.py", "stdin": record("MultiEdit", {"edits": [{"old_string": built, "new_string": built + "- x\n"}]}), "out": ""},
        {"script": "build-record-guard.py", "stdin": record("Edit", add_built), "env": {"CEH_BUILD_RECORD_GUARD": "off"}, "out": ""},
        {"script": "build-record-guard.py", "stdin": record("Edit", add_built), "env": {"CEH_DISABLED_HOOKS": "build-record-guard"}, "out": ""},
        # A subagent's own start counts and the session's start does not.
        in_subagent({"script": "build-record-guard.py", "stdin": record("Edit", add_built), "out": ""}, tx["none"], tx["skill"]),
        in_subagent({"script": "build-record-guard.py", "stdin": record("Edit", add_built), "out": "implement-from-plan"}, tx["skill"], tx["none"]),
        in_subagent({"script": "build-record-guard.py", "stdin": record("Edit", add_built), "out": ""}, tx["none"], None),
        {"script": "ask-user-question-guard.py", "stdin": {"tool_name": "AskUserQuestion", "tool_input": {}}, "env": {"CEH_DISABLED_HOOKS": "ask-user-question-guard"}, "out": ""},
        # skill-started-guard (ceh-git-workflow): commit, CHANGELOG.md, README.md and a code review file need their skill started.
        {**guard(gw, "Bash", commit), "out": "ceh-git-workflow:commit"},
        {**guard(gw, "Bash", commit, started("ceh-git-workflow:commit")), "out": ""},
        {**guard(gw, "Bash", commit, started("ceh-git-workflow:commit", "slash")), "out": ""},
        {**guard(gw, "Bash", {"command": "cd x && git -C y commit -m z"}), "out": "ceh-git-workflow:commit"},
        {**guard(gw, "Bash", {"command": "git add -A\ngit commit -m z"}), "out": "ceh-git-workflow:commit"},
        {**guard(gw, "Bash", commit), "out": "The user can turn this guard off with"},
        {**guard(gw, "Bash", {"command": "git status"}), "out": ""},
        # The PowerShell tool runs git too. `if ($?) { ... }` is how Windows PowerShell 5.1, which has no `&&`, chains.
        {**guard(gw, "PowerShell", commit), "out": "ceh-git-workflow:commit", "after": lambda: wired_for_powershell("skill-started-guard.py")},
        {**guard(gw, "PowerShell", {"command": "git add -A; if ($?) { git commit -m z }"}), "out": "ceh-git-workflow:commit"},
        {**guard(gw, "PowerShell", commit, started("ceh-git-workflow:commit")), "out": ""},
        {**guard(gw, "PowerShell", {"command": 'Select-String "git commit" f'}), "out": ""},
        {**guard(gw, "Bash", {"command": 'grep "git commit" f'}), "out": ""},
        {**guard(gw, "Edit", changelog), "out": "ceh-git-workflow:update-changelog"},
        {**guard(gw, "Edit", changelog, started("ceh-git-workflow:update-changelog")), "out": ""},
        {**guard(gw, "Edit", changelog, started("ceh-git-workflow:release")), "out": ""},
        {**guard(gw, "Write", readme), "out": "ceh-git-workflow:update-readme"},
        {**guard(gw, "Write", readme, started("ceh-git-workflow:update-readme")), "out": ""},
        {**guard(gw, "Write", {**readme, "file_path": (tmp / "elsewhere" / "README.md").as_posix()}), "out": ""},
        {**guard(gw, "Write", review), "out": "ceh-git-workflow:write-code-review"},
        {**guard(gw, "Write", review, started("ceh-git-workflow:write-code-review")), "out": ""},
        {**guard(gw, "Write", review, started("ceh-git-workflow:address-review-comments")), "out": ""},
        {**guard(gw, "Write", {**review, "file_path": review["file_path"].replace("/code/", "/plan/")}), "out": ""},
        {**guard(gw, "Bash", commit), "env": {"CEH_SKILL_STARTED_GUARD": "off"}, "out": ""},
        {**guard(gw, "Bash", commit), "env": {"CEH_DISABLED_HOOKS": "skill-started-guard"}, "out": ""},
        # skill-started-guard (ceh-testing): a test file needs a testing skill started.
        {**guard(tst, "Write", test_file), "out": "ceh-testing:write-test-first"},
        {**guard(tst, "Write", test_file), "out": "The user can turn this guard off with"},
        {**guard(tst, "Edit", {**test_file, "file_path": f"{guarded}/web/a.spec.ts"}), "out": "ceh-testing:write-test-first"},
        *[{**guard(tst, "Write", test_file, started(s)), "out": ""} for s in (
            "ceh-testing:write-test-first", "ceh-testing:test-a-bug-fix", "ceh-testing:verify-behavior-preserved",
            "ceh-testing:close-test-risk-gaps", "ceh-testing:design-test-cases", "ceh-testing:review-test-suite",
            "ceh-web-frontend:check-visual-parity",
            "ceh-python-library:write-pytest-library-tests", "ceh-python-service:write-pytest-service-tests",
            "ceh-web-frontend:write-vitest-playwright-tests")],
        {**guard(tst, "Write", {**test_file, "file_path": f"{guarded}/src/check.py"}), "out": ""},
        {**guard(tst, "Write", {**test_file, "file_path": (tmp / "elsewhere" / "test_x.py").as_posix()}), "out": ""},
        {**guard(tst, "Write", test_file), "env": {"CEH_SKILL_STARTED_GUARD": "off"}, "out": ""},
        {**guard(tst, "Write", test_file), "env": {"CEH_DISABLED_HOOKS": "skill-started-guard"}, "out": ""},
        # A tester agent preloads a testing skill, so its own test file passes. Any other agent does not.
        {**guard(tst, "Write", test_file), "stdin": {**guard(tst, "Write", test_file)["stdin"], "agent_type": "ceh-python-service:pytest-unit-tester"}, "out": ""},
        {**guard(tst, "Write", test_file), "stdin": {**guard(tst, "Write", test_file)["stdin"], "agent_type": "general-purpose"}, "out": "ceh-testing:write-test-first"},
        # A subagent's own load counts and the session's load does not. With no transcript of its own
        # found, the guard allows the call.
        in_subagent(guard(gw, "Write", {**readme, "content": "y"}) | {"out": ""}, tx["none"], started("ceh-git-workflow:update-readme")),
        in_subagent(guard(gw, "Write", readme) | {"out": ""}, tx["none"], started("ceh-git-workflow:update-readme"), "subagents/workflows/wf_1"),
        in_subagent(guard(gw, "Write", readme) | {"out": "ceh-git-workflow:update-readme"}, started("ceh-git-workflow:update-readme"), tx["none"]),
        in_subagent(guard(gw, "Write", readme) | {"out": ""}, tx["none"], None),
        in_subagent(guard(tst, "Write", test_file) | {"out": ""}, tx["none"], None),
        in_subagent(guard(tst, "Write", test_file) | {"out": ""}, tx["none"], started("ceh-testing:write-test-first")),
        in_subagent(guard(tst, "Write", test_file) | {"out": "ceh-testing:write-test-first"}, started("ceh-testing:write-test-first"), tx["none"]),
        # sync-agents-workspace: one sequence on the tmp project above, in this order.
        {**sync("start", wt), "env": {**who, "CEH_DISABLED_HOOKS": "sync-agents-workspace"}, "out": "",
         "after": lambda: "created despite the kill switch" if os.path.lexists(wt_ws) else None},
        {**sync("start", wt), "out": "", "after": on_ws_branch},
        {**sync("commit", wt), "out": "", "before": lambda: append(wt_ws, "w1"),
         "after": lambda: None if g(wt_ws, "log", "-1", "--format=%s") == "chore(workspace): sync worktree wt" else "no workspace sync commit"},
        {**sync("commit", wt), "env": signed_env, "out": "", "before": lambda: append(wt_ws, "w2"),
         "after": lambda: None if g(wt_ws, "log", "-1", "--format=%b") == "Signed T" else "worktree commit lacks the attribution line"},
        recording("gh pr merge 12 --merge", "12"),
        recording("gh pr merge --subject 'fix; ship' 12 --merge", "12"),
        recording("gh pr merge --subject 'fix | ship' 12 --merge", "12"),
        recording("printf '%s' '; gh pr merge 12 ;'", None),
        recording("gh pr merge feat/a", "feat/a"),
        recording("gh pr merge feat_a", None, before=lambda: None,
                  after=lambda: None if len(list(pending.iterdir())) == 2 else "branch references overwrote each other"),
        recording("gh pr merge feat/A", None, before=lambda: None,
                  after=lambda: None if len(list(pending.iterdir())) == 3 else "case-only branch reference was overwritten"),
        recording("gh pr merge " + "a" * 130 + "/" + "b" * 130, "a" * 130 + "/" + "b" * 130),
        recording("gh pr merge https://github.com/example/project/pull/12 --merge", "12"),
        recording("gh pr merge feat/checkpoint --merge", "feat/checkpoint"),
        recording("gh pr merge --merge", "feat"),
        recording("sleep 30 && gh pr merge --merge", "feat"),
        recording("if true; then gh pr merge 12 --merge; fi", "12"),
        recording("GH_PAGER= gh pr merge 12 --merge", "12"),
        recording("gh pr merge 12 --merge", "12", repeat=2),
        recording("git push; if ($?) { gh pr merge 12 --merge }", "12",
                  after=lambda: recorded("12") or wired_for_powershell("sync-agents-workspace.py")),
        recording("gh pr merge 12 --repo example/other", None),
        recording("gh pr merge 12 --repo=example/other", None),
        recording("gh pr merge 12 -Rexample/other", None),
        recording("git status", None),
        recording('gh pr create --body "run gh pr merge 12"', None),
        recording("gh pr merge 12", None, env={**who, "CEH_DISABLED_HOOKS": "sync-agents-workspace"}),
        recording("gh pr merge 12", None, stdin={"cwd": str(repos["main"]), "tool_input": {"command": "gh pr merge 12"}}),
        # Reset before the detached worker starts: these recording cases do not confirm a merge.
        {**sync("merge", wt), "stdin": {"cwd": str(wt), "tool_input": {"command": "git status"}}, "before": clear_pending, "out": ""},
        checkpoint(dirty=True),
        checkpoint(checkout=wt, dirty=True),
        checkpoint(repeat=2),  # A clean workspace gets exactly one empty checkpoint commit.
        checkpoint(before=branch_checkpoint),
        checkpoint(before=replay_checkpoint, committed=False),
        checkpoint(refs=(12, 13)),
        # Three long numbers pass the 72-character subject. More refs mean more gh calls, and the
        # hook leaves what its 12 s deadline cuts off for the next Stop.
        checkpoint(refs=(1000000001, 1000000002, 1000000003)),
        checkpoint(state="OPEN", committed=False, kept=True),
        checkpoint(state="CLOSED", committed=False),
        checkpoint(merged_age=1, committed=False),
        checkpoint(age=15, committed=False, no_call=True),
        checkpoint(owner=wt, committed=False, kept=True, no_call=True),
        checkpoint(owner=tmp / "gone", committed=False, kept=True, no_call=True),
        checkpoint(busy="MERGE_AUTOSTASH", committed=False, kept=True, no_call=True),
        checkpoint(code=1, committed=False, kept=True, out="systemMessage", stdin={"cwd": str(proj), "session_id": "checkpoint-failure"}),
        {**sync("commit", proj), "env": checkpoint_env, "stdin": {"cwd": str(proj), "session_id": "checkpoint-failure"}, "out": "",
         "after": lambda: checkpoint_result((12,), proj, False, True, False, None)},
        checkpoint(before=refused_commit, after=kept_after_refusal, out="git checkpoint commit failed"),
        stop(),
        stop(committed=False, dirty=False),
        stop(committed=False, busy="MERGE_HEAD"),
        stop(committed=False, busy="MERGE_AUTOSTASH"),
        swept(stop(committed=False, refuse=True, out="git workspace commit failed"), "ceh-checkpoint-warning-old"),
        signed_stop("DECISION_LOG.md\n\nSigned T", stop_setup()),
        signed_stop("DECISION_LOG.md", hide_line),
        {**sync("merge", wt), "stdin": {"cwd": str(wt), "tool_input": {"command": "git status"}}, "before": clear_pending, "out": ""},
        {**sync("end", wt), "out": "", "before": main_appends, "after": merged_with_dirty_log},
        {**sync("start", proj), "out": "ceh-ws/ws/wt", "before": both_edit_notes, "after": conflict_aborted},
        {**sync("start", wt), "out": "", "before": lambda: shutil.rmtree(wt_ws), "after": on_ws_branch},
        # EnterWorktree mid-session: PostToolUse runs start with the worktree as cwd.
        {**sync("start", wt2), "stdin": {"hook_event_name": "PostToolUse", "tool_name": "EnterWorktree", "tool_input": {}, "cwd": str(wt2)}, "out": "",
         "before": lambda: g(proj, "worktree", "add", "-q", "-b", "feat2", str(wt2)),
         "after": lambda: None if g(wt2 / ".agents_workspace", "branch", "--show-current") == "ceh-ws/ws/wt2" else "no wt2 workspace"},
        # A session that ends in the main checkout catches up: wt2 merges, wt's conflict aborts.
        {**sync("end", proj), "out": "", "before": commit_v1, "after": caught_up_at_end},
        {**sync("start", None), "out": ""},
        *create_fixtures,
        *subagent_fixtures,
        # Context injectors: valid JSON naming their skill, silent when switched off.
        {"script": "load-contract.sh", "stdin": {}, "out": "ceh-coding-conduct:agent-coding-contract"},
        {"script": "load-contract.sh", "stdin": {}, "args": ["SubagentStart"], "out": '"hookEventName": "SubagentStart"'},
        # Some tester agents can write the decision log and have no Skill tool to load its format.
        {"script": "load-contract.sh", "stdin": {}, "args": ["SubagentStart"], "out": "/skills/log-decision/SKILL.md"},
        {"script": "load-contract.sh", "stdin": {}, "env": {"CEH_DISABLED_HOOKS": "load-contract"}, "out": ""},
        {"script": "inject-less-code-reminder.sh", "stdin": {}, "out": "WRITE LESS CODE"},
        {"script": "inject-less-code-reminder.sh", "stdin": {}, "env": {"CEH_DISABLED_HOOKS": "inject-less-code-reminder"}, "out": ""},
        *orchestrator_fixtures,
        *guard_fixtures,
        *night_fixtures,
        *sweep_fixtures,
    ]  # fmt: skip


def run_batch(
    batch: int, batches: int, bash: str | None, claims: dict[str, int]
) -> list[tuple[int, str, str]]:
    """Run this batch's fixtures. `claims`, shared by all batches, says who took which group."""
    problems = []
    i = -1

    def fail(where: str, message: str) -> None:
        problems.append((i, where, message))

    # Keyed by <plugin>/<script>, and by the bare name while only one plugin ships it (else None).
    scripts: dict[str, Path | None] = {}
    for d in plugin_dirs():
        hooks = d / "hooks" / "hooks.json"
        if hooks.is_file():
            for name in HOOK_SCRIPT_PAT.findall(hooks.read_text(encoding="utf-8")):
                path = d / "scripts" / name
                scripts[f"{d.name}/{name}"] = path
                scripts[name] = path if scripts.get(name, path) == path else None

    # The developer's own CEH_* and BULK_READER_* settings must not change a fixture's result.
    base_env = {
        k: v
        for k, v in os.environ.items()
        if not k.startswith(("CEH_", "BULK_READER_"))
    }
    # A detached hook worker may still hold a file when the fixtures end, and Windows refuses to
    # delete it: report the fixture, not a cleanup traceback.
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp_dir:
        tmp = Path(tmp_dir)
        state = tmp / "state"  # denial counters and warn-once markers land here
        state.mkdir()
        base_env.update({"TMP": str(state), "TEMP": str(state), "TMPDIR": str(state)})
        # An empty Claude Code config folder: the developer's attribution.commit must not leak in.
        (tmp / "claude-config").mkdir()
        base_env["CLAUDE_CONFIG_DIR"] = str(tmp / "claude-config")
        fixtures = hook_fixtures(tmp)
        groups: dict[str, list[tuple[int, dict]]] = {}
        for n, f in enumerate(fixtures):
            groups.setdefault(f["script"].split("/", 1)[0], []).append((n, f))
        # Largest group first. Each batch owns one group, then takes the next one nobody has
        # claimed (setdefault is atomic), so a slow group never holds up the groups after it.
        turns = (
            turn
            for n, name in enumerate(sorted(groups, key=lambda g: -len(groups[g])))
            if (n if n < batches else claims.setdefault(name, batch)) == batch
            for turn in groups[name]
        )

        # CI installs uv, so a skip there would hide the artifact fixtures: fail instead.
        if batch == 0 and os.environ.get("CI") and not shutil.which("uv"):
            fail(
                ".github/workflows/validate.yml",
                "uv is not installed, the artifact fixtures did not run",
            )
        if batch == 0:
            covered = {scripts.get(f["script"]) for f in fixtures}
            for path in sorted({p for p in scripts.values() if p} - covered):
                fail(
                    rel(path),
                    "hook script has no fixture in checks/hooks.py hook_fixtures()",
                )

        for i, f in turns:
            script = scripts.get(f["script"])
            where = f"hook fixture {i} ({f['script']})"
            if script is None:
                fail(
                    where,
                    "several plugins ship this script, name it <plugin>/<script>"
                    if f["script"] in scripts
                    else "no hooks.json runs this script",
                )
                continue
            if script.suffix == ".sh" and not bash:
                continue
            # -I -S as in hooks.json, so a script that needs site-packages fails here too.
            cmd = [sys.executable, "-I", "-S"] if script.suffix == ".py" else [bash]
            stdin = json.dumps({"session_id": f"fixture-{i}", **f["stdin"]})
            env = {**base_env, **f.get("env", {})}
            try:
                if "before" in f:
                    f["before"]()
                # Every run must exit as expected and print valid JSON. The output checks below
                # apply to the last run only, since a repeat fixture expects earlier runs to differ
                # ("denial 1" before "denial 4", a once-per-session warning before silence).
                for n in range(1, f.get("repeat", 1) + 1):
                    r = subprocess.run(
                        # cwd=REPO + POSIX-relative path so Git Bash on Windows resolves it.
                        [*cmd, rel(script), *f.get("args", [])],
                        cwd=REPO,
                        input=stdin,
                        capture_output=True,
                        text=True,
                        env=env,
                        timeout=HANG,
                    )
                    run = f" (run {n})" if f.get("repeat") else ""
                    if r.returncode != f.get("code", 0):
                        fail(
                            where,
                            f"exit {r.returncode}{run}, expected {f.get('code', 0)}: {r.stderr.strip()}",
                        )
                    if r.stdout.strip():
                        try:
                            json.loads(r.stdout)
                        except ValueError:
                            fail(
                                where,
                                f"stdout{run} is not valid JSON: {r.stdout.strip()[:200]}",
                            )
            except subprocess.TimeoutExpired as e:
                fail(where, str(e))
                continue
            if f.get("out") == "" and r.stdout.strip():
                fail(where, f"expected no output, got: {r.stdout.strip()[:200]}")
            elif f.get("out") and f["out"] not in r.stdout:
                fail(where, f"stdout lacks {f['out']!r}: {r.stdout.strip()[:200]}")
            if f.get("absent") and f["absent"] in r.stdout:
                fail(where, f"stdout holds {f['absent']!r}: {r.stdout.strip()[:200]}")
            if f.get("err") and f["err"] not in r.stderr:
                fail(where, f"stderr lacks {f['err']!r}: {r.stderr.strip()[:200]}")
            if "after" in f and (problem := f["after"]()):
                fail(where, problem)
    return problems


def check() -> None:
    bash = check_bash()
    batches = min(4, os.cpu_count() or 1)
    # less-code: rebuild private fixture trees; share setup only if its cost becomes dominant.
    claims: dict[str, int] = {}
    with ThreadPoolExecutor(max_workers=batches) as pool:
        results = list(
            pool.map(
                lambda batch: run_batch(batch, batches, bash, claims), range(batches)
            )
        )
    for _, where, message in sorted(
        (problem for batch in results for problem in batch),
        key=lambda problem: problem[0],
    ):
        fail(where, message)


if __name__ == "__main__":
    sys.exit(main(check))
