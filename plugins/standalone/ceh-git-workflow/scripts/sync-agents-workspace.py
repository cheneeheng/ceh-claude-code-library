#!/usr/bin/env python3
"""SessionStart, PreToolUse (Bash), PostToolUse (EnterWorktree), Stop, SessionEnd, SubagentStart and
SubagentStop hook: give a linked git worktree its own worktree of the main checkout's
.agents_workspace repo, and merge it back.

Claude Code's worktree isolation refuses Edit and Write through a link to the main checkout, so
the worktree gets a real git worktree of the workspace repo instead, at
<worktree>/.agents_workspace, on the branch ceh-ws/<X>/<worktree folder>, where <X> is the
branch the main workspace has checked out.

Arguments, one per event:
  start   in a linked worktree, start copy-worker detached and wait for it until the hook's budget
          ends, then tell the session how to wait for the rest; in a main checkout, catch up: merge
          every ceh-ws/<X>/ branch not yet merged, and report each merge that failed. On
          SessionStart, in either checkout, also tell the agent to commit its own workspace files.
  copy-worker <worktree> <tries>
          commit the main workspace's pending changes, so an uncommitted plan reaches the copy,
          then create the worktree's workspace, however slow the machine is.
  commit  commit the workspace changes, so a removed worktree loses nothing and a main checkout's
          plans and records are committed in the session that wrote them. Check pending source
          PR merges and commit their workspace checkpoints first.
  merge   record a gh pr merge command as pending, without calling gh or changing the command.
  end     start end-worker detached and return, because the SessionEnd budget (1.5 s, which a
          plugin cannot raise) can kill a merge in progress.
  end-worker <cwd>
          in a linked worktree, commit, then merge its branch into <X>; in a main checkout,
          catch up, since Claude Code may report the main checkout as cwd when a session ends.
  subagent-end
          SubagentStop: the commit event's checkpoints and commit, then the merge into <X>,
          synchronously, since the hook has the time and the caller reads the records next.
  push-worker <path>
          push the workspace repo at <path>, see push().

After start, commit, subagent-end and end-worker, a main workspace branch ahead of its upstream
is pushed: end-worker pushes inline, the others start push-worker detached, so a slow network
never holds up the session. A branch with no upstream is never pushed, so setting the upstream
is what turns the push on. SessionStart in the main checkout notes a branch still ahead.

SubagentStart (start) and SubagentStop (subagent-end) act only in the subagent's own worktree,
agent-<agent_id>, and return before any git call otherwise. There, a step another git process
may hold the index for is retried.

Reads cwd from the hook payload (end-worker: from argv), never os.getcwd(), and does nothing
without it. A cwd inside a checkout's own .agents_workspace counts as that checkout, and a main
checkout cwd counts as the linked worktree of it that CLAUDE_PROJECT_DIR names. Every commit ends
with the user's attribution.commit line, see attribution(). Fails open: anything unexpected exits 0. Checkpoint lookup and commit failures print
one systemMessage per session and reason, because a convenience hook must never stop a session.
"""

import datetime as dt
import hashlib
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

WORKSPACE = ".agents_workspace"
PREFIX = "ceh-ws/"
# Seconds from the script's start until it stops waiting for a copy or stops a repair, before Claude
# Code stops the hook at 30 s and discards its note. docs/DESIGN_NOTES.md, "Cut-off workspace copies".
HOOK_BUDGET = 20
# Seconds a detached copy-worker may take, so a hung git ends and repair() can take over.
COPY_TIME = 600
# Seconds between two touches of the hold while a copy is being made, well below CUT_OFF_AGE.
BEAT = 10
# Seconds without a change to its locks before a cut-off copy is repaired: longer than any hook
# runs, and a copy-worker keeps its hold fresh, so an add or a repair at work is never disturbed.
CUT_OFF_AGE = 60
# Seconds of the budget a commit or merge after a repair needs, as git()'s own timeout.
MERGE_TIME = 10
# Parallel checkout: 2 to 3 times faster than git's default of one worker on a busy Windows machine.
WORKERS = ("-c", "checkout.workers=8")
# DECISION_LOG.md merge=union: two sessions appending to the log keep both sides' lines.
UNION = Path(__file__).resolve().parent / "union.attributes"
# Words that may stand before a command in its segment without changing which command runs.
SHELL_WORDS = {"if", "then", "elif", "else", "do", "while", "until", "!", "{", "time"}
COMMIT = re.compile(r"[0-9a-f]{40}([0-9a-f]{24})?")  # a full SHA-1 or SHA-256 id
# Plain words, not the skill's plugin:name, so /commit stays a slash command (repo_rules.py).
WORKSPACE_NOTE = (
    f"{WORKSPACE} is a git repo of its own. Before a turn that wrote files there ends, commit "
    "them in it yourself, as the commit skill's Workspace section says: stage only your own "
    "files, with a subject naming what was written, a body saying why, and the attribution "
    "line. The Stop hook commits only what is left, under a generic subject."
)
MISSING_NOTE = (
    f"This worktree has no {WORKSPACE} copy: the hook could not add it as a worktree of the main "
    f"checkout's workspace. Write nothing under {WORKSPACE}/: no hook commits or merges a file "
    "there, and removing the worktree deletes it. Tell the user, and if you are a worker "
    "session, report it as blocked."
)
CUT_OFF_NOTE = (
    f"This worktree's {WORKSPACE} copy is only half made: its checkout was cut off, so git shows "
    "files as deleted that are not. Unless a step below says so, write and commit nothing there, "
    "and do not delete its index.lock. No hook commits or merges from it until it is whole. Tell the user, and if you "
    "are a worker session, report it as blocked."
)


def copying_note(path, hold):
    """For a session whose copy is not whole when its hook must end."""
    return (
        f"This worktree's {WORKSPACE} copy is still being made by a background process, because "
        "the machine is slow. Until it is whole, git shows files as deleted that are not, so write "
        "and commit nothing there, and do not delete its index.lock. Before work that needs the "
        "folder, wait for it with this Bash command, run in the background: "
        f'until [ -e "{path.as_posix()}/.git" ] && [ ! -e "{hold.as_posix()}" ]; do sleep 2; done '
        f"If it has not ended after {COPY_TIME // 60} minutes, stop it and tell the user, and if "
        "you are a worker session, report it as blocked. Once the copy is whole:"
    )


def git(cwd, *args, timeout=10, env=None):
    """(exit code, stdout). A call past the timeout returns 124 like a failed command, so its
    caller reports it: raised, it escaped catch_up and main()'s fail-open hid the failure. env
    is added to the inherited environment."""
    try:
        out = subprocess.run(
            ["git", "-C", str(cwd), *args],
            capture_output=True,
            text=True,
            timeout=timeout,
            env={**os.environ, **env} if env else None,
        )
    except subprocess.TimeoutExpired:
        return 124, ""
    return out.returncode, out.stdout.strip()


def attribution(project, main_checkout):
    """The user's attribution.commit line, read in Claude Code's precedence order: local, project,
    user. The first file holding the key decides, and false or "" hides the line. Hooks receive no
    settings, so the script reads the files itself. Managed settings and --settings are left out."""
    config = os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude"
    for path in (
        main_checkout / ".claude" / "settings.local.json",
        project / ".claude" / "settings.json",
        Path(config) / "settings.json",
    ):
        try:
            value = json.loads(path.read_text(encoding="utf-8"))["attribution"][
                "commit"
            ]
        except (OSError, ValueError, KeyError, TypeError):
            continue
        if value is False or isinstance(value, str):
            return value or ""
    return ""


def signed(line):
    """The -m arguments that end a commit message with the attribution line, if there is one."""
    return ["-m", line] if line else []


def same(a, b):
    return os.path.normcase(os.path.normpath(str(a))) == os.path.normcase(
        os.path.normpath(str(b))
    )


def checkouts(cwd):
    """(top level, main checkout) in a linked worktree, (top level, None) in a main checkout,
    None outside git or when the main checkout cannot be found."""
    code, out = git(
        cwd,
        "rev-parse",
        "--path-format=absolute",
        "--show-toplevel",
        "--git-dir",
        "--git-common-dir",
    )
    lines = out.splitlines()
    if code or len(lines) != 3:
        return None
    top, git_dir, common = (Path(p) for p in lines)
    if same(git_dir, common):
        return top, None
    if common.name != ".git":  # bare repo or separate git dir
        return None
    return top, common.parent


def workspace_repo(checkout):
    """(<checkout>/.agents_workspace, True when its branch has an upstream), or (None, False) when
    that is not a git repo of its own. Git prints the top level before it fails on a missing @{u}."""
    ws = checkout / WORKSPACE
    if not ws.is_dir():
        return None, False
    code, out = git(
        ws, "rev-parse", "--path-format=absolute", "--show-toplevel", "@{u}"
    )
    if not out or not same(out.splitlines()[0], ws):
        return None, False
    return ws, code == 0


def cut_off(record):
    """True when the add behind a worktree's git folder never finished. Git locks the folder as
    "initializing" until the add ends, and writes its index last. index.lock is no sign: people
    delete it, and then every file not yet checked out reads as deleted."""
    try:
        if (record / "locked").read_text().startswith("initializing"):
            return True
    except OSError:
        pass
    return not (record / "index").exists()


def hold_file(main_ws, branch):
    """The marker that keeps a branch from being committed or merged: written before an add starts
    and removed once the copy is whole. It holds the commit the copy started from. It lives in the
    main workspace's git folder, so clearing git's lock, filling the index or removing the
    worktree does not release the branch."""
    return git_folder(main_ws) / "ceh-held" / pending_name(branch)


def head_folder(repo):
    """The git folder of this checkout alone, with its HEAD, MERGE_HEAD and index: <repo>/.git, or
    the folder a .git file names. Reading it saves a git start, about 0.1 s on Windows."""
    folder = repo / ".git"
    if not folder.is_file():
        return folder
    target = folder.read_text(encoding="utf-8").partition("gitdir:")[2].strip()
    return repo / target


def git_folder(repo):
    """The git folder all worktrees of <repo> share, with its branches."""
    folder = repo / ".git"
    if folder.is_dir():
        return folder
    _, common = git(repo, "rev-parse", "--path-format=absolute", "--git-common-dir")
    return Path(common) if common else folder


def write_hold(hold, commit):
    """Written whole or not at all: an empty hold could never be checked."""
    hold.parent.mkdir(exist_ok=True)
    new = hold.with_name(f"{hold.name}.{os.getpid()}")
    new.write_text(commit, encoding="utf-8")
    os.replace(new, hold)


def adopt(record, hold):
    """Write the hold of a copy cut off by a version that wrote none, dated as its lock."""
    if not hold.exists():
        locked = record / "locked"
        since = locked.stat().st_mtime if locked.exists() else 1
        base = (record / "logs" / "HEAD").read_text(encoding="utf-8").split()[1]
        write_hold(hold, base)
        os.utime(hold, (since, since))


def half_made(checkout, hold):
    """The git folder of <checkout>/.agents_workspace when that copy is not known to be whole,
    else None. None too when git no longer knows the folder: no repair can help there."""
    if not (checkout / WORKSPACE / ".git").is_file():
        return None
    record = head_folder(checkout / WORKSPACE)
    return record if record.is_dir() and (hold.exists() or cut_off(record)) else None


def cut_off_branches(main_ws):
    """{branch: git folder} of every cut-off workspace worktree."""
    found = {}
    for record in (git_folder(main_ws) / "worktrees").glob("*"):
        if cut_off(record):
            try:
                head = (record / "HEAD").read_text(encoding="utf-8").strip()
            except OSError:
                continue
            found[head.removeprefix("ref: refs/heads/")] = record
    return found


def settled(*files):
    """True when no add or repair can still be at work, by the times of its lock files."""
    times = [file.stat().st_mtime for file in files if file.exists()]
    return time.time() - max(times, default=0) > CUT_OFF_AGE


def current_branch(repo):
    """The checked-out branch, "" when detached or on error. HEAD is read in the locale's encoding,
    as git() reads output. Git answers when HEAD names no branch, as in a reftable repo."""
    try:
        head = (head_folder(repo) / "HEAD").read_text().strip()
    except (OSError, ValueError):
        head = ""
    if head.startswith("ref: refs/heads/") and not head.endswith("/.invalid"):
        return head.removeprefix("ref: refs/heads/")
    code, out = git(repo, "branch", "--show-current")
    return "" if code else out


def tip(main_ws, branch):
    """The commit <branch> stands at, "" when there is no such branch. A branch's own file outranks
    packed-refs, so git is asked only when there is none."""
    try:
        commit = (git_folder(main_ws) / "refs" / "heads" / branch).read_text().strip()
    except (OSError, ValueError):
        commit = ""
    if COMMIT.fullmatch(commit):
        return commit
    ref = f"refs/heads/{branch}"
    return git(main_ws, "rev-parse", "--verify", "--quiet", ref)[1]


def pending_name(reference):
    if reference.isdigit():
        return f"pr-{reference}"
    return "branch-" + hashlib.sha256(reference.encode()).hexdigest()


def record_merge(top, main_ws, command):
    # less-code: simple shell segments; use a shell parser if nested shell syntax is required.
    parts = re.split(r"""('[^']*'|"(?:\\.|[^"\\])*"|\\.|[;&|()\n]+)""", command)
    segment = ""
    for part in [*parts, ";"]:
        if re.fullmatch(r"[;&|()\n]+", part):
            tokens = shlex.split(segment, comments=True)
            segment = ""
            # `then gh pr merge` and `GH_PAGER= gh pr merge` still run the merge.
            while tokens and (
                tokens[0] in SHELL_WORDS
                or re.fullmatch(r"[A-Za-z_]\w*=.*", tokens[0], re.S)
            ):
                del tokens[0]
            if tokens[:3] == ["gh", "pr", "merge"]:
                tokens = tokens[3:]
                break
        else:
            segment += part
    else:
        return
    if any(
        t == "-R" or t.startswith("-R") or t == "--repo" or t.startswith("--repo=")
        for t in tokens
    ):
        return
    values = {
        "-b",
        "--body",
        "-F",
        "--body-file",
        "-t",
        "--subject",
        "-A",
        "--author-email",
        "--match-head-commit",
    }
    reference = ""
    skip = False
    for token in tokens:
        if skip:
            skip = False
        elif token in values:
            skip = True
        elif not token.startswith("-"):
            reference = token
            break
    # The hook sees the command before the shell expands $N or `...`, and the
    # session is still on the PR branch at merge time.
    if not reference or "$" in reference or "`" in reference:
        reference = current_branch(top)
    url = re.fullmatch(r"https?://[^/]+/[^/]+/[^/]+/pull/(\d+)/?", reference)
    if url:
        reference = url[1]
    if not reference or "\n" in reference or "\r" in reference:
        return
    folder = main_ws / ".git" / "ceh-checkpoint-pending"
    folder.mkdir(exist_ok=True)
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=folder, prefix=".pending-", delete=False
    ) as stream:
        stream.write(f"{top.as_posix()}\n{reference}\n")
        temporary = Path(stream.name)
    try:
        os.replace(temporary, folder / pending_name(reference))
    finally:
        temporary.unlink(missing_ok=True)


def warn_once(session, reason, text):
    key = hashlib.sha1(f"{session}\n{reason}".encode()).hexdigest()[:16]
    marker = Path(tempfile.gettempdir()) / f"ceh-checkpoint-warning-{key}"
    try:
        marker.touch(exist_ok=False)
    except FileExistsError:
        return
    # Ended sessions leave their markers behind: remove the day-old ones.
    stale = time.time() - 86400
    for old in marker.parent.glob("ceh-checkpoint-warning-*"):
        try:
            if old.stat().st_mtime < stale:
                old.unlink()
        except OSError:
            pass
    print(json.dumps({"systemMessage": text}))


def checkpoint_warning(session, reference, reason, folder):
    warn_once(
        session,
        reason,
        f"Workspace checkpoint for {reference} is pending: {reason}. Pending folder: {folder}",
    )


def sync_main(main_ws, session, line):
    """Commit every pending change in the main checkout's workspace, unless a merge, autostash or
    index lock is in progress. A clean workspace commits nothing, so a retry is harmless."""
    if any(
        (main_ws / ".git" / name).exists()
        for name in ("MERGE_HEAD", "MERGE_AUTOSTASH", "index.lock")
    ):
        return
    code, status = git(main_ws, "status", "--porcelain")
    if code or not status:
        return
    try:
        failed = git(main_ws, "add", "-A")[0]
        if not failed:
            paths = git(main_ws, "diff", "--cached", "--name-only")[1].splitlines()
            body = paths[:20] + (
                [f"and {len(paths) - 20} more"] if len(paths) > 20 else []
            )
            failed = git(
                main_ws,
                "commit",
                "-q",
                "-m",
                f"chore(workspace): sync session {session[:8]}",
                "-m",
                "\n".join(body),
                *signed(line),
            )[0]
    except (OSError, subprocess.TimeoutExpired):
        failed = True
    if failed:
        warn_once(
            session,
            "git workspace commit failed",
            f"The {WORKSPACE} changes were not committed: git workspace commit failed. "
            "The next Stop tries again.",
        )


def checkpoints(top, main_ws, x, folder, session, linked, line):
    repo = workspace_repo(top)[0] if linked else main_ws
    if not repo or (linked and current_branch(repo) != f"{PREFIX}{x}/{top.name}"):
        return
    if any(
        (head_folder(repo) / name).exists()
        for name in ("MERGE_HEAD", "MERGE_AUTOSTASH", "index.lock")
    ):
        return
    deadline = time.monotonic() + 12
    gh = shutil.which("gh")
    claims = []
    merged = {}
    merged_claims = []
    try:
        for entry in sorted(folder.iterdir()):
            if not entry.name.startswith(("pr-", "branch-")):
                continue
            try:
                stamp = entry.stat().st_mtime
                if time.time() - stamp > 14 * 86400:
                    entry.unlink(missing_ok=True)
                    continue
                owner, reference = entry.read_text(encoding="utf-8").splitlines()
                if entry.name != pending_name(reference):
                    continue  # A live claim belongs to another Stop. Crashed claims expire above.
                if not same(owner, top):
                    if linked or Path(owner).exists():
                        continue
                    code, unmerged = git(
                        main_ws,
                        "for-each-ref",
                        "--no-merged=HEAD",
                        f"refs/heads/{PREFIX}{x}/{Path(owner).name}",
                    )
                    if code or unmerged:
                        continue
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    break
                claim = entry.with_name(
                    f"{entry.name}.{re.sub(r'[^A-Za-z0-9_-]', '_', session)}"
                )
                os.replace(entry, claim)
            except FileNotFoundError:
                continue  # Another Stop claimed or removed this entry first.
            claims.append((entry, claim))
            try:
                if not gh:
                    raise ValueError("gh is not available")
                result = subprocess.run(
                    [
                        gh,
                        "pr",
                        "view",
                        reference,
                        "--json",
                        "state,number,url,mergeCommit,mergedAt",
                    ],
                    cwd=top,
                    capture_output=True,
                    text=True,
                    timeout=remaining,
                )
                if result.returncode:
                    raise ValueError("gh pr view failed")
                data = json.loads(result.stdout)
                if not isinstance(data, dict):
                    raise ValueError("gh returned no PR object")
                state = data["state"]
                if state == "CLOSED":
                    claim.unlink()
                elif state == "MERGED":
                    timestamp = data["mergedAt"]
                    if not isinstance(timestamp, str):
                        raise ValueError("gh returned no merge time")
                    when = dt.datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
                    if when.tzinfo is None:
                        raise ValueError("gh returned a merge time without a timezone")
                    if when.timestamp() < stamp - 60:
                        claim.unlink()
                        continue
                    number, url, oid = (
                        data["number"],
                        data["url"],
                        data["mergeCommit"]["oid"],
                    )
                    if (
                        type(number) is not int
                        or number < 1
                        or not isinstance(url, str)
                        or not url
                        or not isinstance(oid, str)
                        or not oid
                    ):
                        raise ValueError("gh returned incomplete merge details")
                    body = f"{url} merged as {oid}"
                    code, existing = git(
                        repo,
                        "log",
                        "--all",
                        "-1",
                        "--format=%H",
                        "--fixed-strings",
                        f"--grep={body}",
                    )
                    if code:
                        checkpoint_warning(
                            session,
                            reference,
                            "git checkpoint history lookup failed",
                            folder,
                        )
                        continue
                    if existing:
                        claim.unlink()
                        continue
                    merged[number] = body
                    merged_claims.append(claim)
                elif state != "OPEN":
                    raise ValueError("gh returned an unknown PR state")
            except (
                OSError,
                subprocess.TimeoutExpired,
                ValueError,
                KeyError,
                TypeError,
            ):
                checkpoint_warning(
                    session,
                    reference,
                    "gh is not available"
                    if not gh
                    else "gh pr view failed or returned invalid merge details",
                    folder,
                )
        if merged:
            numbers = sorted(merged)
            subject = (
                f"chore(workspace): checkpoint source pr #{numbers[0]}"
                if len(numbers) == 1
                else "chore(workspace): checkpoint source prs "
                + ", ".join(f"#{n}" for n in numbers)
            )
            if len(subject) > 72:
                subject = f"chore(workspace): checkpoint {len(numbers)} source prs"
            try:
                # An empty marker: --only with no paths leaves even staged files out, so
                # pending changes fall through to sync_main's own commit.
                failed = git(
                    repo,
                    "commit",
                    "-q",
                    "--only",
                    "--allow-empty",
                    "-m",
                    subject,
                    "-m",
                    "\n".join(merged[n] for n in numbers),
                    *signed(line),
                )[0]
            except (OSError, subprocess.TimeoutExpired):
                failed = True
            if failed:
                checkpoint_warning(
                    session,
                    ", ".join(f"#{n}" for n in numbers),
                    "git checkpoint commit failed",
                    folder,
                )
            else:
                for claim in merged_claims:
                    claim.unlink()
    finally:
        for entry, claim in claims:
            if claim.exists():
                try:
                    os.link(
                        claim, entry
                    )  # Preserve a newer merge event at entry, if one arrived.
                except FileExistsError:
                    pass
                claim.unlink()


def create(top, main_ws, x, branch, line, deadline, tries=1):
    """Add <top>/.agents_workspace as a worktree of the main workspace repo. The main workspace's
    pending changes are committed first, because a worktree holds only committed files and a plan
    written in the main checkout must reach it. With tries > 1, a commit that leaves changes
    pending, as when another process holds the index, is retried 0.5 s apart. The copy is whole
    once its hold is gone."""
    path = top / WORKSPACE
    if os.path.lexists(path):
        return
    if not merging(main_ws):  # the user's own merge: never conclude it
        subject = f"chore(workspace): sync main before worktree {top.name}"[:72]
        for attempt in range(tries):
            git(main_ws, "add", "-A")
            git(
                main_ws, "commit", "-q", "-m", subject, *signed(line)
            )  # exits 1 when nothing is pending
            if attempt + 1 == tries or not git(main_ws, "status", "--porcelain")[1]:
                break
            time.sleep(0.5)
    prune(main_ws)
    start = tip(main_ws, branch)
    new = not start
    if new:
        start = tip(main_ws, x)
    hold = hold_file(main_ws, branch)
    if os.path.lexists(path):  # another start added it since the check above
        return
    # A hold on commits not merged yet is an earlier copy's: keep it, and the commit it names.
    fresh = new or not hold.exists() or merged(main_ws, branch)
    if fresh:
        write_hold(hold, start)
    args = ("-b", branch, str(path)) if new else (str(path), branch)
    whole = add_worktree(main_ws, deadline, hold, *args)
    if whole and not new and start != tip(main_ws, x):
        whole = take_in(path, x, deadline, hold)
    if fresh and (whole or not os.path.lexists(path)):
        hold.unlink()


def merged(main_ws, branch):
    return git(main_ws, "merge-base", "--is-ancestor", branch, "HEAD")[0] == 0


def take_in(path, x, deadline, hold):
    """Merge <x> into a copy whose branch may predate the main workspace's last commits. A conflict
    is aborted and left to the later merge into <x>. False when the merge was cut off."""
    code, _ = run_until(
        deadline,
        path,
        *("-c", f"core.attributesFile={UNION}", "merge", "--no-edit", "-q", x),
        hold=hold,
    )
    if code and merging(path):
        git(path, "merge", "--abort")
    return code != 124


def run_until(deadline, repo, *args, stdin=b"", hold=None):
    """(exit code, stdout bytes) of a git call that may take until the deadline. Past it, kill
    git's whole process tree and return 124: the checkout child outlives a kill of git alone and
    keeps writing (seen on Windows). A hold is touched every BEAT seconds meanwhile, so that no
    repair() takes this call for a cut-off one."""
    group = {} if os.name == "nt" else {"start_new_session": True}
    process = subprocess.Popen(
        ["git", "-C", str(repo), *WORKERS, *args],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        **group,
    )
    while True:
        left = max(1, deadline - time.monotonic())
        try:
            out, _ = process.communicate(stdin, min(left, BEAT) if hold else left)
            return process.returncode, out
        except subprocess.TimeoutExpired:
            stdin = None  # communicate() takes input on its first call only
            if not hold or time.monotonic() >= deadline:
                break
            try:
                os.utime(hold)
            except OSError:
                pass  # released by hand
    if os.name == "nt":
        subprocess.run(
            ["taskkill", "/F", "/T", "/PID", str(process.pid)], capture_output=True
        )
    else:
        os.killpg(process.pid, signal.SIGKILL)
    process.wait()
    return 124, b""


def add_worktree(main_ws, deadline, hold, *args):
    """git worktree add. Cut off at the deadline, it leaves a half-made copy that repair() goes on
    with, so a slow machine keeps what it already wrote. False on failure."""
    return (
        run_until(deadline, main_ws, "worktree", "add", "-q", *args, hold=hold)[0] == 0
    )


def repair(main_ws, path, record, x, branch, deadline):
    """Finish a cut-off copy: read the index from HEAD, write the files that are missing or cut
    short, and take in <x>. Returns "" when the copy is whole, else why it is not.

    A file is cut short when it is the beginning of the committed one and was last written while
    an add or a repair ran. Every other file stays as it is. The copy stays held when that is not
    safe to merge: when a commit made there changed or deleted an older file, or when a file lacks
    lines the committed one has, because a worker may have written over a missing or short one.
    The hold goes last, so a repair that is itself cut off is taken up again."""
    if (current := current_branch(path)) != branch:
        return (
            f"The copy is on the branch {current or '(none)'}, but the main workspace is on {x}, "
            f"so its branch would be {branch}. The hook goes on with it once the two match again."
        )
    hold = hold_file(main_ws, branch)
    locked, index_lock = record / "locked", record / "index.lock"
    adopt(record, hold)
    later = f"The hook at the end of a later turn goes on with it. It is whole once {hold} is gone."

    def failed(command, code):
        if code == 124:  # out of time
            return later
        return (
            f"git {command} failed there. {later} If this message comes back, start over: move the "
            f'files written there to another folder, then run git -C "{main_ws}" worktree remove '
            f'-f -f "{path}". The next session start adds a new copy.'
        )

    if not settled(locked, index_lock, hold):
        return (
            f"Git may still be at work there, so nothing is done for a minute. {later}"
        )
    index_lock.unlink(missing_ok=True)  # it would also block `git merge --abort`
    if merging(path):
        return f"A merge is in progress there: finish or abort it. {later}"
    base = hold.read_text(encoding="utf-8").strip()
    since = hold.stat().st_mtime
    starts = [file.stat().st_mtime for file in (locked, hold) if file.exists()]
    os.utime(hold)  # tells another hook that this repair is at work
    if code := run_until(deadline, path, "read-tree", "HEAD")[0]:
        return failed("read-tree", code)
    code, listed = run_until(deadline, path, "ls-files", "-m", "-z")
    if code:
        return failed("ls-files", code)
    missing, doubtful = [], []
    for raw in sorted(set(listed.split(b"\0")) - {b""}):
        name = os.fsdecode(raw)
        file = path / name
        if file.is_file():
            code, whole = run_until(
                deadline, path, "cat-file", "--filters", f"HEAD:{name}"
            )
            if code:
                return failed(f"cat-file HEAD:{name}", code)
            now, written = file.read_bytes(), file.stat().st_mtime
            if not (
                whole.startswith(now)
                and any(-2 <= written - start <= CUT_OFF_AGE for start in starts)
            ):
                if Counter(whole.splitlines()) - Counter(now.splitlines()):
                    doubtful.append(name)
                continue
            file.unlink()
        elif os.path.lexists(file):  # a folder or a broken link took its place
            doubtful.append(name)
            continue
        missing.append(raw)
    names = b"".join(raw + b"\0" for raw in missing)
    if names:
        code, _ = run_until(
            deadline, path, "checkout-index", "-u", "-q", "-z", "--stdin", stdin=names
        )
        if code:
            return failed("checkout-index", code)
    # Only after the missing files are back: releasing the copy without them would commit them as
    # deleted. With no commit on either branch since the copy started, there is none to check or
    # take in.
    moved = tip(main_ws, branch) != base or tip(main_ws, x) != base
    changed, versions = [], []
    if moved:
        code, changed, versions = brought(path, x, base)
        if code:
            return failed("merge-base or diff", code)
    reasons = []
    if changed:
        reasons.append(
            f"Commits made there changed or deleted files that existed before: {some(changed)}. "
            f"Compare each with {' and '.join(f'`git show {v}:<file>`' for v in versions)}, "
            "restore what is missing and commit it."
        )
    if doubtful:
        reasons.append(
            f"These lack lines the committed file has: {some(doubtful)}. They may have "
            "been written while the committed file was missing. Compare each with "
            "`git show HEAD:<file>` and put back what is missing."
        )
    if reasons:
        os.utime(hold, (since, since))
        return (
            f"Every file the last commit has is back. {' '.join(reasons)} {later} To keep the files as they "
            f'are instead, release the copy: git -C "{path}" worktree unlock "{path}"; '
            f'rm "{hold}"'
        )
    if moved and not take_in(path, x, deadline, hold):
        return later  # out of time
    locked.unlink(missing_ok=True)
    hold.unlink()
    return ""


def brought(path, x, base):
    """(exit code, files, versions): the older files that merging this copy's branch would change
    or delete in <x> because of a commit made since base, and the commits to compare them with.
    Both sides count. Once <x> was merged in, its own edits differ from base alone, and a commit
    the branch had before the cut-off differs from <x> alone."""
    code, last = git(path, "merge-base", x, "HEAD")
    if code:
        return code, [], []
    both = list(dict.fromkeys((last, base)))  # mostly one and the same commit
    versions = both
    for older, newer in ((base, last), (last, base)) if len(both) > 1 else ():
        code, _ = git(path, "merge-base", "--is-ancestor", older, newer)
        if code > 1:
            return code, [], []
        if code == 0:
            versions = [newer]
            break
    found = []
    for version in both:
        code, out = git(
            path,
            *("diff", "--no-renames", "--name-only", "--diff-filter=DMT"),
            *(version, "HEAD"),
        )
        if code:
            return code, [], []
        found.append(out.splitlines())
    return 0, [name for name in found[0] if name in found[-1]], versions


def some(names):
    more = f" and {len(names) - 5} more" if len(names) > 5 else ""
    return ", ".join(names[:5]) + more


def prune(main_ws):
    """git worktree prune, which never clears a locked record: first unlock each cut-off one whose
    folder is gone, unless its branch holds commits not merged yet."""
    for branch, record in cut_off_branches(main_ws).items():
        try:
            pointer = record / (record / "gitdir").read_text(encoding="utf-8").strip()
        except OSError:
            continue
        if (
            not pointer.exists()
            and settled(record / "locked", record / "index.lock")
            and merged(main_ws, branch)
        ):
            (record / "locked").unlink(missing_ok=True)
    if any((git_folder(main_ws) / "worktrees").glob("*")):
        git(main_ws, "worktree", "prune")


def commit(top, branch, line):
    """Commit every change in <top>/.agents_workspace when it is on its ceh-ws/ branch."""
    path = top / WORKSPACE
    if not path.is_dir():
        return
    code, out = git(path, "status", "--porcelain", "--branch")
    lines = out.splitlines()
    if code or not lines or lines[0][3:].split("...")[0] != branch or len(lines) == 1:
        return
    git(path, "add", "-A")
    subject = f"chore(workspace): sync worktree {top.name}"[:72]
    git(path, "commit", "-q", "-m", subject, *signed(line))


def merging(repo):
    """True while a merge waits to be concluded, as `git rev-parse --verify MERGE_HEAD` tests it."""
    try:
        head = (head_folder(repo) / "MERGE_HEAD").read_text()
    except (OSError, ValueError):
        return False
    return bool(COMMIT.match(head))


def merge(main_ws, branch, tries=1):
    """Merge branch into the main workspace, uncommitted changes there included. False on failure,
    with any merge this started aborted. With tries > 1, a failure that started no merge, such as
    another process holding the index, is retried 0.5 s apart. A conflict never is."""
    for attempt in range(tries):
        if merging(main_ws):  # the user's own merge: never touch it
            return False
        code, _ = git(
            main_ws,
            "-c",
            f"core.attributesFile={UNION}",
            "merge",
            "--autostash",  # git refuses a merge over a dirty file, and the log usually is dirty
            "--no-edit",
            "-q",
            branch,
        )
        if code == 0:
            return True
        if merging(main_ws):
            git(main_ws, "merge", "--abort")  # also reapplies the autostash
            return False
        if attempt + 1 < tries:
            time.sleep(0.5)
    return False


def ahead(repo):
    """How many commits the checked-out branch is ahead of its upstream: 0 with no upstream, a
    detached HEAD, or on error."""
    code, out = git(repo, "rev-list", "--count", "@{u}..HEAD")
    return int(out) if code == 0 and out.isdigit() else 0


def remote_env():
    """No credential prompt from a hidden process: a missing credential fails at once."""
    env = {"GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never"}
    if "GIT_SSH_COMMAND" not in os.environ:
        env["GIT_SSH_COMMAND"] = "ssh -o BatchMode=yes"
    return env


def push(repo):
    """Push the checked-out branch to its upstream when it is ahead. A rejected push fetches only
    the upstream branch, merges it and pushes once more, but only on a clean working tree with no
    merge, autostash or index lock in progress, so it never stashes a file the session is
    editing. A conflict is aborted. True when the last push succeeded."""
    if not ahead(repo):
        return False
    if any(
        (head_folder(repo) / name).exists()
        for name in ("MERGE_HEAD", "MERGE_AUTOSTASH", "index.lock")
    ):
        return False
    env = remote_env()

    def send():
        return not git(
            repo, "-c", "push.default=upstream", "push", "-q", timeout=60, env=env
        )[0]

    if send():
        return True
    x = current_branch(repo)
    remote = git(repo, "config", f"branch.{x}.remote")[1]
    ref = git(repo, "config", f"branch.{x}.merge")[1]
    code, status = git(repo, "status", "--porcelain")
    if code or status or not remote or not ref:
        return False
    if git(repo, "fetch", "-q", remote, ref, timeout=60, env=env)[0]:
        return False
    return merge(repo, "FETCH_HEAD") and send()


def sync_remote(main_ws, inline):
    """Push the main workspace inline, or start push-worker detached when there is something to
    push, so a Stop with nothing to push starts no process."""
    if inline:
        push(main_ws)
    elif ahead(main_ws):
        detach(main_ws, "push-worker", str(main_ws))


def catch_up(main_ws, x):
    """Merge every ceh-ws/<x>/ branch not yet in <x>, delete merged ones no worktree holds, and
    return the branches whose merge failed and those held back because their copy is cut off: a
    commit made there can delete every file that was not checked out."""
    prune(main_ws)
    ref = f"refs/heads/{PREFIX}{x}/"
    fmt = "--format=%(refname:short)"
    _, pending = git(main_ws, "for-each-ref", fmt, "--no-merged=HEAD", ref)
    cut = cut_off_branches(main_ws)
    for b in pending.splitlines():
        if b in cut:
            try:
                adopt(cut[b], hold_file(main_ws, b))
            except (OSError, IndexError):
                pass  # held by its git folder alone
    held = [
        b for b in pending.splitlines() if b in cut or hold_file(main_ws, b).exists()
    ]
    failed = [
        b for b in pending.splitlines() if b not in held and not merge(main_ws, b)
    ]
    # A concurrent end-worker may have merged a branch whose merge lost the index lock here.
    if failed:
        _, still = git(main_ws, "for-each-ref", fmt, "--no-merged=HEAD", ref)
        failed = [b for b in failed if b in still.splitlines()]
    _, merged = git(main_ws, "for-each-ref", fmt, "--merged=HEAD", ref)
    for b in merged.splitlines():
        git(
            main_ws, "branch", "-q", "-d", b
        )  # git refuses while a worktree has it checked out
    return failed, held


def detach(run_in, *worker):
    """Start this script with the worker arguments in its own process group, so it outlives the
    hook. Returns the process."""
    args = [sys.executable, "-I", "-S", os.path.abspath(__file__), *worker]
    # The worker runs in the main checkout, so it never holds the worktree folder open.
    io = dict(
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        cwd=str(run_in),
    )
    if os.name != "nt":
        return subprocess.Popen(args, start_new_session=True, **io)
    # CREATE_NO_WINDOW, not DETACHED_PROCESS: its git.exe children share one hidden console
    # instead of flashing a window each.
    flags = subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP
    try:
        return subprocess.Popen(
            args, creationflags=flags | subprocess.CREATE_BREAKAWAY_FROM_JOB, **io
        )
    except OSError:  # the job forbids breakaway; a later event still merges or repairs
        return subprocess.Popen(args, creationflags=flags, **io)


def own_worktree(payload):
    """True when cwd is the subagent's own worktree. Claude Code names it agent-<agent_id>, and the
    hooks docs show agent_id both with and without that prefix."""
    agent = payload.get("agent_id") or ""
    return bool(agent) and Path(payload.get("cwd") or "").name in (
        agent,
        f"agent-{agent}",
    )


def start_context(notes, event):
    if notes:
        print(
            json.dumps(
                {
                    "hookSpecificOutput": {
                        "hookEventName": event or "SessionStart",
                        "additionalContext": " ".join(notes),
                    }
                }
            )
        )


def main():
    # Kill switch: CEH_DISABLED_HOOKS lists hook script names to skip.
    disabled = os.environ.get("CEH_DISABLED_HOOKS", "").replace(" ", "").split(",")
    if Path(__file__).stem in disabled:
        return

    deadline = time.monotonic() + HOOK_BUDGET
    event = sys.argv[1] if len(sys.argv) > 1 else ""
    if event == "push-worker":
        if len(sys.argv) > 2:
            push(Path(sys.argv[2]))
        return
    if event in ("end-worker", "copy-worker"):
        cwd = sys.argv[2] if len(sys.argv) > 2 else ""
        payload = {}
    else:
        payload = json.load(sys.stdin) or {}
        cwd = payload.get("cwd")
    command = payload.get("tool_input", {}).get("command", "")
    if event == "merge" and not re.search(r"\bgh\s+pr\s+merge\b", command):
        return  # Runs before every Bash call: no git process without a merge.
    hook = payload.get("hook_event_name")
    subagent = hook in ("SubagentStart", "SubagentStop")
    if subagent and not own_worktree(payload):
        return  # A subagent in the main checkout or in a session's worktree: no git call.
    if not cwd or not os.path.isdir(cwd):
        return
    found = checkouts(cwd)
    if found and found[0].name == WORKSPACE:  # cwd inside a checkout's own workspace
        found = checkouts(found[0].parent)
    if not found:
        return
    # The cwd follows `cd`, so a worktree session can report its own main checkout.
    # CLAUDE_PROJECT_DIR stays where the session started. less-code: a session that entered its
    # worktree mid-session keeps the main checkout there and is still missed.
    project = os.environ.get("CLAUDE_PROJECT_DIR")
    if not found[1] and project and os.path.isdir(project):
        started = checkouts(project)
        if started and started[1] and same(started[1], found[0]):
            found = started
    top, main_checkout = found
    if event == "end":
        detach(main_checkout or top, "end-worker", cwd)
        return
    pending = (main_checkout or top) / WORKSPACE / ".git" / "ceh-checkpoint-pending"
    main_ws, tracked = workspace_repo(main_checkout or top)
    x = current_branch(main_ws) if main_ws else ""
    if not x:  # no workspace repo, or detached: no branch to merge back into
        return

    if event == "merge":
        record_merge(top, main_ws, command)
        return

    line = attribution(top, main_checkout or top)
    # The EnterWorktree run of start prints nothing: the session already has the note.
    notes = [WORKSPACE_NOTE] if hook == "SessionStart" else []
    if not main_checkout:
        if event == "commit":
            session = str(payload.get("session_id") or os.getpid())
            if pending.is_dir() and any(pending.iterdir()):
                checkpoints(top, main_ws, x, pending, session, False, line)
            sync_main(main_ws, session, line)
        elif event == "end-worker":
            catch_up(
                main_ws, x
            )  # SessionEnd output is discarded: the next start reports failures
        elif event == "start":
            # Read before catch_up and this start's push, so it shows the last session's push.
            if tracked and hook == "SessionStart" and (unpushed := ahead(main_ws)):
                behind = git(main_ws, "rev-list", "--count", "HEAD..@{u}")[1] or "0"
                upstream = git(main_ws, "rev-parse", "--abbrev-ref", "@{u}")[1]
                notes.append(
                    f"The {WORKSPACE} branch {x} is {unpushed} ahead and {behind} behind "
                    f"{upstream}: the sync hook's last push did not go through (no "
                    "credentials, or a conflict with the remote). The hook is pushing again "
                    "now. If this note comes back next session, tell the user; do not push or "
                    "pull it yourself."
                )
            failed, held = catch_up(main_ws, x)
            if held:
                notes.append(
                    f"The {WORKSPACE} branches {', '.join(held)} were not merged into {x}: each "
                    "belongs to a copy whose checkout was cut off, so its commits may delete files "
                    "nobody deleted. Removing the copy does not change that. Do not merge one "
                    f"before `git -C {WORKSPACE} diff --stat {x}...<branch>` shows only wanted "
                    f"changes, then merge it by hand: git -C {WORKSPACE} merge <branch>. Tell the "
                    "user."
                )
            if failed:
                notes.append(
                    f"The {WORKSPACE} branches {', '.join(failed)} did not merge into {x} "
                    f"on their own (a conflict, or a merge git refused). Merge each by hand: "
                    f"git -C {WORKSPACE} merge <branch>."
                )
            start_context(notes, hook)
    else:
        branch = f"{PREFIX}{x}/{top.name}"
        if event == "copy-worker":
            limit = time.monotonic() + COPY_TIME
            create(top, main_ws, x, branch, line, limit, int(sys.argv[3]))
            if tracked:
                sync_remote(main_ws, inline=False)
            return
        tries = (
            10 if subagent else 1
        )  # 5 s inside the 30 s budget, for parallel subagents
        hold = hold_file(main_ws, branch)
        repaired, reason = False, ""
        if record := half_made(top, hold):
            try:
                reason = repair(main_ws, top / WORKSPACE, record, x, branch, deadline)
                repaired = not reason
            except (OSError, IndexError):
                reason = "The hook could not finish it, because a file there could not be read or written."
        elif hold.exists():
            reason = (
                f"Git does not know {top / WORKSPACE} as a copy of the workspace. Move that folder "
                "away if it exists, and keep the files in it: the next session start adds a new "
                "copy."
            )
        late = repaired and time.monotonic() > deadline - MERGE_TIME
        if event == "start":
            if not os.path.lexists(top / WORKSPACE):
                worker = detach(main_checkout, "copy-worker", str(top), str(tries))
                while worker.poll() is None:
                    if time.monotonic() > deadline:
                        note = copying_note(top / WORKSPACE, hold)
                        start_context([note, WORKSPACE_NOTE], hook)
                        return
                    time.sleep(0.1)
                tracked = False  # The worker pushes what it committed.
            if half_made(top, hold):
                reason = reason or (
                    "The hook at the end of a turn goes on with it, a minute after the cut-off at "
                    f"the earliest. It is whole once {hold} is gone."
                )
                notes = [CUT_OFF_NOTE, reason]
            # A failed add, or a plain folder.
            elif not workspace_repo(top)[0]:
                notes = [MISSING_NOTE, *([reason] if hold.exists() else [])]
            start_context(notes, hook)
        elif hold.exists() or half_made(top, hold):
            warn_once(
                str(payload.get("session_id") or os.getpid()),
                f"workspace copy cut off: {reason}",
                f"Nothing in {top.name}'s {WORKSPACE} copy was committed or merged: it is not "
                f"whole yet, so a commit there would delete files. {reason}",
            )
        elif late and event != "end-worker":
            # Claude Code's 30 s stop must not land inside a commit or a merge. A Stop leaves the
            # commit to the next Stop or to the session's end.
            if event == "subagent-end":
                detach(main_checkout, "end-worker", cwd)
        elif event in ("commit", "end-worker", "subagent-end"):
            if event != "end-worker" and pending.is_dir():
                checkpoints(
                    top,
                    main_ws,
                    x,
                    pending,
                    str(payload.get("session_id") or os.getpid()),
                    True,
                    line,
                )
            commit(top, branch, line)
            if event != "commit":
                merge(main_ws, branch, tries)
    # With no upstream there is nothing to push, so no count of unpushed commits either.
    if tracked and event in ("start", "commit", "end-worker", "subagent-end"):
        sync_remote(main_ws, inline=event == "end-worker")


if __name__ == "__main__":
    try:
        main()
    except Exception:  # fail open
        pass
    sys.exit(0)
