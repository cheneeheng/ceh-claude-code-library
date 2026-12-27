#!/usr/bin/env python3
"""PreToolUse and UserPromptSubmit hook: stop the orchestrator doing delegated work itself.

PreToolUse matches Edit|Write|MultiEdit|NotebookEdit|Agent|Read|Grep|Glob|Bash|PowerShell|Skill. The
session is the orchestrator only when a lock file `load-orchestrator.py` writes names it: the lock
of the cwd's repository by CLAUDE_PID or session id, or any lock by session id, since its cwd may
sit in a nested repository such as `.agents_workspace`. Then it denies an Agent call, and a file
edit inside the locked repository other than the orchestration file, a handoff, the decision log,
the backlog and `.gitignore`.
Until the next incoming message, it also denies an edit outside the repository to a file of the
same name as one it denied, because an orchestrator wrote its denied retro to the scratchpad and
carried on.

It also counts the orchestrator's Read, Grep, Glob, Bash and PowerShell calls on each incoming
message. Past LIMIT it denies each counted call, and the
same call run again passes once. UserPromptSubmit, which fires on typed prompts, messages from
other sessions and subagent reports, starts the count again and clears the denied names. Every
other session is left alone.

In a cloud session no lock is written at session start. The session becomes the orchestrator when it
loads orchestrate-cloud-workers, by a Skill call or a typed command, and this hook then writes its
lock. A worker, known by the start prompt the skill gives it, gets none. A new container has no
lock, so its first event, each Skill call and each prompt also look for that load in the
transcript. There it edits no file of any git repository but the ones listed for the
workspace repository, which is a clone of its own that `.agents_workspace` links to.

Fails open: anything unexpected allows the call, because a guard that blocked ordinary sessions
on a bad temp file would cost more than it saves.
"""

import hashlib
import json
import os
import re
import sys
import tempfile
import time
from pathlib import Path

OFF = (
    "The user can turn this guard off with CEH_DISABLED_HOOKS=orchestrator-scope-guard."
)
# A running cloud session cannot be given a variable.
CLOUD_OFF = "To work without this guard, the user starts a new session."
REASON = (
    "This session is the orchestrator of this repository, so it edits no project file and starts "
    "no subagent. Start a worker for this work, as step 4 of the orchestration skill says. A "
    "worker may start subagents for its own task, so a request for subagents, such as a review on "
    "another model, goes into the worker's brief. With no user present "
    f"and no night run on, start no worker: stop and report this. {OFF}"
)
COPY_REASON = (
    "This session is the orchestrator, and the scope guard already denied {name} in the repository "
    "on this message. Writing it outside the repository is the same work in another place, so it "
    "is denied too. Stop this work and start a worker for it, as step 4 of the "
    "orchestration skill says. A worker's prompt file takes a name of its own. With no user present "
    f"and no night run on, start no worker: stop and report this. {OFF}"
)

# Set from 124 turns of 13 past orchestrator sessions: every turn that did a worker's task
# passed 10, and every worker start came within 5.
LIMIT = 10
COUNTED = ("Read", "Grep", "Glob", "Bash", "PowerShell")
COUNT_REASON = (
    "This session is the orchestrator, and this is call {n} of its Read, Grep, Glob, Bash or "
    "PowerShell calls on this message, past its limit of {limit}, so the task has outgrown a look. "
    "Stop, and start a worker with what you have found so far, as step 4 of the "
    "orchestration skill says. Run a call again only when it is a worker start or the orchestrator's own "
    "bookkeeping: the same call run again passes once. With no user present "
    f"and no night run on, start no worker: stop and report this. {OFF}"
)


def read_lock(path: Path) -> dict | None:
    try:
        held = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return held if isinstance(held, dict) else None


def count(folder: Path, sid: str, tool: str, tool_input: dict) -> str | None:
    """Count one call and return a denial reason past LIMIT, or None.

    The count is the writer's own offset after its append, not the file size, so whichever
    process wrote byte LIMIT + 1 is denied, whatever a parallel batch does."""
    folder.mkdir(parents=True, exist_ok=True)
    # less-code: on Windows an append seeks to the end, then writes, so two parallel calls may
    # land on one byte and both see the same count: two denials, never none. A lock file around
    # the append is the upgrade path.
    with open(folder / f"calls-{sid}", "ab", buffering=0) as f:
        f.write(b"x")
        n = f.tell()
    if n <= LIMIT:
        return None
    # A retry that rewords only its description, timeout or background flag still matches.
    key = (
        [tool, tool_input.get("command")]
        if tool in ("Bash", "PowerShell")
        else [tool, tool_input]
    )
    digest = hashlib.sha256(json.dumps(key, sort_keys=True).encode()).hexdigest()[:16]
    marker = folder / f"denied-{sid}-{digest}"
    if marker.exists():
        marker.unlink()
        return None
    marker.touch()
    return COUNT_REASON.format(n=n, limit=LIMIT)


def repo_root(cwd: Path) -> Path:
    """The nearest folder holding a .git entry, so a worktree is its own root.

    Copied from load-orchestrator.py, which is canonical (docs/CROSS_REFERENCES.md)."""
    for d in (cwd, *cwd.parents):
        if (d / ".git").exists():
            return d
    return cwd


CLOUD_SKILL = r"(ceh-session-orchestration:)?orchestrate-cloud-workers"


# How the skill's worker start prompt opens. A cloud worker cannot be given
# CEH_ORCHESTRATION_WORKER, so this is what tells it from an orchestrator.
CLOUD_WORKER = "You are a worker session in an orchestrator setup"


def loads_cloud_skill(payload: dict) -> bool:
    """Whether this event, or an earlier one in the transcript, makes this session the orchestrator
    by loading the cloud skill. A worker that loads it stays a worker. With no transcript to read,
    as on a session's first prompt, the event alone decides."""
    loaded = False
    if payload.get("tool_name") == "Skill":
        name = payload["tool_input"].get("skill")
        loaded = bool(re.fullmatch(CLOUD_SKILL, str(name)))
    elif payload.get("hook_event_name") == "UserPromptSubmit":
        prompt = str(payload.get("prompt"))
        loaded = bool(re.match(rf"\s*/{CLOUD_SKILL}(\s|$)", prompt))
    try:
        lines = Path(payload["transcript_path"]).read_text(encoding="utf-8").split("\n")
    except (KeyError, TypeError, OSError, ValueError):
        return loaded
    for line in lines:
        if "orchestrate-cloud-workers" not in line and CLOUD_WORKER not in line:
            continue
        try:
            entry = json.loads(line)
            content = entry["message"]["content"]
            if entry["type"] == "user" and isinstance(content, str):
                if content.lstrip().startswith(CLOUD_WORKER):
                    return False
                if re.search(rf"<command-name>/{CLOUD_SKILL}</command-name>", content):
                    loaded = True
            elif entry["type"] == "assistant":
                loaded = loaded or any(
                    b.get("name") == "Skill"
                    and re.fullmatch(CLOUD_SKILL, str(b["input"].get("skill")))
                    for b in content
                )
        except (
            ValueError,
            KeyError,
            TypeError,
            AttributeError,
        ):  # not an entry to read
            continue
    return loaded


def cloud_places(path: Path) -> tuple[bool, Path]:
    """Whether the file is in a git repository or the workspace, and the workspace folder it is
    judged by. path is absolute and not resolved, so a workspace link in it still shows."""
    target = path.resolve()
    for p in path.parents:
        # The link's target may not be cloned yet.
        if p.name == ".agents_workspace" and p.is_symlink():
            workspace = p.resolve()
            if workspace in target.parents:
                return True, workspace
    for d in target.parents:
        if (d / ".git").exists():
            # less-code: by its real path, a workspace is recognised only when it is cloned and
            # beside the code repository, where the skill puts it. Only a repository's siblings are
            # looked at, with one check each: a temp folder holds thousands of entries.
            if d.name == ".agents_workspace" or any(
                link.is_symlink() and link.resolve() == d
                for link in (c / ".agents_workspace" for c in d.parent.iterdir())
            ):
                return True, d
            return True, d / ".agents_workspace"
    return False, target


def inside(path: str, folder: str) -> bool:
    return path == folder or path.startswith(folder + os.sep)


def main() -> None:
    disabled = os.environ.get("CEH_DISABLED_HOOKS", "").replace(" ", "").split(",")
    # The loader off, a worker, or a headless run: such a session never takes the lock, so a
    # stale lock whose pid it reuses must not guard it.
    if {Path(__file__).stem, "load-orchestrator"} & set(disabled):
        return
    if os.environ.get("CEH_ORCHESTRATION_WORKER"):
        return
    # A background session is unattended too and may hold the lock: load-orchestrator.py says how
    # the two variables tell it from a headless run.
    if (
        os.environ.get("CLAUDE_CODE_SESSION_ATTENDED") == "0"
        and os.environ.get("CLAUDE_CODE_ENTRYPOINT") != "cli"
    ):
        return

    payload = json.load(sys.stdin)
    folder = Path(tempfile.gettempdir()) / "ceh-session-orchestration"
    sid = payload.get("session_id") or ""
    cloud = os.environ.get("CLAUDE_CODE_REMOTE") == "true"
    cloud_lock = folder / f"cloud-{sid}.json"
    scanned = folder / f"scanned-{sid}"
    if (
        cloud
        and sid
        and not payload.get("agent_id")
        and not cloud_lock.exists()
        and (
            payload.get("tool_name") == "Skill"
            or payload.get("hook_event_name") == "UserPromptSubmit"
            or not scanned.exists()
        )
    ):
        try:
            folder.mkdir(parents=True, exist_ok=True)
            scanned.touch()
            if loads_cloud_skill(payload):
                cloud_lock.write_text(json.dumps({"sessionId": sid}), encoding="utf-8")
        except OSError:  # a temp folder that cannot be written never stops the reset
            pass
    if payload.get("tool_name") == "Skill":
        return
    # The count's files are named by session id alone, so the reset needs no cwd.
    if payload.get("hook_event_name") == "UserPromptSubmit":
        for path in (folder / f"calls-{sid}", *folder.glob(f"denied-{sid}-*")):
            path.unlink(missing_ok=True)
        # Ended sessions send no more prompts: remove their day-old files. The *.json locks stay.
        stale = time.time() - 86400
        for old in (*folder.glob("calls-*"), *folder.glob("denied-*")):
            try:
                if old.stat().st_mtime < stale:
                    old.unlink()
            except OSError:
                pass
        return

    cwd = Path(payload.get("cwd") or os.getcwd()).resolve()
    root = os.path.normcase(str(repo_root(cwd)))

    def lock_of(repo: str) -> dict:
        # The lock path, as load-orchestrator.py writes it.
        name = f"{hashlib.sha256(repo.encode()).hexdigest()[:16]}.json"
        return read_lock(folder / name) or {}

    held = lock_of(root)
    pid = os.environ.get("CLAUDE_PID", "")
    here = (pid and isinstance(held.get("pid"), int) and str(held["pid"]) == pid) or (
        sid and held.get("sessionId") == sid
    )
    if cloud:
        here = cloud_lock.exists()
    # Any lock with this session id also makes it the orchestrator, wherever its cwd is: by session
    # id only, since a stale lock of another repository may hold a reused pid.
    is_me = here or (
        sid
        and any(
            (read_lock(p) or {}).get("sessionId") == sid for p in folder.glob("*.json")
        )
    )

    tool = payload.get("tool_name")
    if tool in COUNTED:
        # A subagent's call is not the orchestrator's.
        if payload.get("agent_id") or not is_me:
            return
        reason = count(folder, sid, tool, payload["tool_input"])
        if reason:
            deny(reason)
        return

    if not is_me:
        return

    if payload.get("tool_name") != "Agent":
        ti = payload["tool_input"]
        path = ti.get(
            "notebook_path" if payload["tool_name"] == "NotebookEdit" else "file_path"
        )
        if not isinstance(path, str) or not path:
            return
        resolved = (cwd / path).resolve()
        target = os.path.normcase(str(resolved))
        # The cwd may sit in a nested repository or outside this one, so the repository is the
        # outermost folder above the file whose lock names this session. Outermost, because a
        # compaction in a nested repository writes a second lock there.
        for d in resolved.parents:
            above = os.path.normcase(str(d))
            if sid and lock_of(above).get("sessionId") == sid:
                root, here = above, True
        in_project = here and inside(target, root)
        workspace = os.path.join(root, ".agents_workspace")
        own = [os.path.join(root, ".gitignore")]
        if cloud:
            in_project, place = cloud_places(cwd / path)
            workspace, own = str(place), []

        def at(name: str) -> str:
            return os.path.normcase(os.path.join(workspace, name))

        # less-code: matched by file name, so a copy under a new name passes. Compare the content
        # too if a session shows that.
        name = os.path.basename(target)
        digest = hashlib.sha256(name.encode()).hexdigest()[:16]
        marker = folder / f"denied-{sid}-file-{digest}"
        if not in_project:
            if sid and marker.exists():
                deny(COPY_REASON.format(name=Path(path).name))
            return
        if (
            (not cloud and inside(target, at("orchestration")))
            or inside(target, at("handoff"))
            or target in (at("DECISION_LOG.md"), at("BACKLOG.md"), *own)
        ):
            return
        deny(REASON)
        # After the denial, so a temp folder that cannot be written never turns it into an allow.
        if sid:
            marker.touch()
        return
    deny(REASON)


def deny(reason: str) -> None:
    if os.environ.get("CLAUDE_CODE_REMOTE") == "true":
        reason = reason.replace(OFF, CLOUD_OFF)
    print(
        json.dumps(
            {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": reason,
                }
            }
        )
    )


if __name__ == "__main__":
    try:
        main()
    except Exception:  # fail open
        pass
    sys.exit(0)
