"""orchestration-instance/v2: the orchestration file's model and its Markdown renderer.

The format in code, per orchestration-instance-schema.md beside this file: `artifact.py`
validates a `.agents_workspace/orchestration/<machine>.yaml` with `MODEL` and writes
`render(doc, source)` beside it.
"""

from __future__ import annotations

import json
from typing import Annotated, Literal, Optional, Union

import yaml
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
    model_validator,
)

NAME = "orchestration-instance"
VERSION = 2

Line = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, pattern=r"^[^\n]*$")
]
WorkerName = Annotated[
    str, StringConstraints(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*-w[1-9]\d*$")
]
Time = Annotated[str, StringConstraints(pattern=r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$")]
TaskId = Annotated[str, StringConstraints(pattern=r"^t[1-9]\d*$")]
# The worker's short name, a dot, and a number inside that worker.
Handle = Annotated[str, StringConstraints(pattern=r"^w[1-9]\d*\.[1-9]\d*$")]
# "." or /-joined segments inside the hub: no leading /, drive letter, backslash, or segment
# starting with "." (so no "..", and no .claude/worktrees).
RepoPath = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        pattern=r"^(\.|[^/\\:.\n][^/\\:\n]*(/[^/\\:.\n][^/\\:\n]*)*)$",
    ),
]


Effort = Literal["low", "medium", "high", "xhigh", "max"]


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Check(_Strict):
    command: Line
    result: Line


class Ask(_Strict):
    """One question of a report, with the answers it allows. The limits are a card's."""

    question: Line
    options: list[Line] = Field(min_length=2, max_length=4)


class Report(_Strict):
    received: Time
    status: Literal["done", "blocked", "failed"]
    summary: Line
    files: list[Line]
    checks: list[Check]
    # The text `none`, or the questions. Any other text, alone or in the list, is from a worker
    # started before the list form.
    needs_user: Union[list[Union[Ask, Line]], Line]

    @field_validator("needs_user", mode="before")
    @classmethod
    def _nothing_asked(cls, value):
        """`[]` and `[none]` read as `none`, so there is one value for no question."""
        if isinstance(value, list):
            return [item for item in value if item != "none"] or "none"
        return value


class Task(_Strict):
    id: TaskId
    goal: Line
    scope: Line
    inputs: list[Line]
    done_when: Line
    commit: bool
    sent: Time
    # The session that received the task. Absent on older tasks and until step 4.6 learns the id.
    session_id: Optional[Line] = None
    # accepted, rejected and kept: written up to plugin version 1.0.37, still read, never written.
    status: Literal["sent", "reported", "answered", "accepted", "rejected"]
    kept: Optional[Literal[True]] = None
    report: Optional[Report] = None


class Decision(_Strict):
    """A question put to the user as a card, kept so it can be shown again word for word."""

    id: Handle
    asked: Time
    state: Literal["open", "answered"]
    question: Line
    # Absent on a land or close question that needs no explanation.
    about: Optional[Line] = None
    example: Optional[Line] = None
    waits_on: Optional[Line] = None
    options: list[Line] = Field(min_length=2, max_length=4)
    # The user's answer to a report's own question, which waits here for the report's other ones.
    answer: Optional[Line] = None


class Worker(_Strict):
    name: WorkerName
    # A few plain words on what the worker does. Absent on a worker added before labels.
    label: Optional[Line] = None
    # The worker's newest session. Absent until the start command has printed the worker's id.
    session_id: Optional[Line] = None
    reports_to: Line
    model: Line
    # The --effort passed. Absent on a worker started before effort was recorded.
    effort: Optional[Effort] = None
    # The worker's repository, relative to the hub. Absent reads as ".".
    repo: Optional[RepoPath] = None
    worktree: Line
    branch: Line
    status: Literal["starting", "busy", "idle", "closed", "lost"]
    started: Time
    last_active: Time
    # Absent on a worker that was never asked about, and in a file written before cards.
    decisions: list[Decision] = []
    tasks: list[Task]


class Held(_Strict):
    goal: Line
    scope: Line
    inputs: list[Line]
    done_when: Line
    commit: bool
    held: Time
    model: Optional[Line] = None
    effort: Optional[Effort] = None
    # Queued for this worker: a land, or the next task of its chain.
    worker: Optional[WorkerName] = None
    # Goes to the same worker as the entry before it.
    follows: Optional[Literal[True]] = None
    # A fresh or waiting entry's repository, relative to the hub. Absent reads as ".".
    repo: Optional[RepoPath] = None
    # Waits for this worker to land, or with true for the worker the nearest fresh entry before
    # it will start.
    after: Optional[Union[WorkerName, Literal[True]]] = None


class Instance(_Strict):
    schema_: Literal["orchestration-instance/v2"] = Field(alias="schema")
    workers_started: int = Field(ge=0)
    # The orchestrator session that last took the file over; not rendered, only step 2 reads it.
    orchestrator_session_id: Optional[Line] = None
    workers: list[Worker]
    held: list[Held] = []

    @model_validator(mode="after")
    def _agree(self):
        # The seven cross-key rules of orchestration-instance-schema.md, and the only ones.
        for w in self.workers:
            if (w.repo or ".") != "." and w.worktree == "none":
                raise ValueError(f"{w.name} has repo {w.repo} with worktree none")
            for t in w.tasks:
                if t.status == "sent" and t.report is not None:
                    raise ValueError(f"{t.id} has a report while sent")
                if t.status != "sent" and t.report is None:
                    raise ValueError(f"{t.id} is {t.status} with no report")
            ids = [t.id for t in w.tasks]
            dupes = sorted({i for i in ids if ids.count(i) > 1})
            if dupes:
                raise ValueError(f"{w.name} uses task id {', '.join(dupes)} twice")
            number = w.name.rsplit("-w", 1)[1]
            handles = [d.id for d in w.decisions]
            for handle in handles:
                if handle.split(".")[0] != f"w{number}":
                    raise ValueError(f"{handle} is not a decision of {w.name}")
            dupes = sorted({h for h in handles if handles.count(h) > 1})
            if dupes:
                raise ValueError(f"{w.name} uses decision id {', '.join(dupes)} twice")
            if int(number) > self.workers_started:
                raise ValueError(
                    f"{w.name} is numbered above workers_started {self.workers_started}"
                )
        names = [w.name for w in self.workers]
        dupes = sorted({n for n in names if names.count(n) > 1})
        if dupes:
            raise ValueError(f"worker name {', '.join(dupes)} is used twice")
        for i, h in enumerate(self.held):
            if h.worker and h.follows:
                raise ValueError(f"held.{i} has both worker and follows")
            if h.follows and i == 0:
                raise ValueError(f"held.{i} has follows with no entry before it")
            if h.worker and h.worker not in names:
                raise ValueError(
                    f"held.{i} names worker {h.worker}, which is not in the file"
                )
            if h.repo and (h.worker or h.follows):
                raise ValueError(f"held.{i} has repo with worker or follows")
            if h.after is None:
                continue
            if h.worker or h.follows:
                raise ValueError(f"held.{i} has after with worker or follows")
            if h.after is True:
                # The nearest entry before it that is no follows entry must be fresh.
                j = i - 1
                while j >= 0 and self.held[j].follows:
                    j -= 1
                if j < 0 or self.held[j].worker or self.held[j].after is not None:
                    raise ValueError(
                        f"held.{i} has after true with no fresh entry before it"
                    )
            elif h.after not in names:
                raise ValueError(
                    f"held.{i} waits for worker {h.after}, which is not in the file"
                )
        return self


MODEL = Instance


def _key(key: str, value: object) -> str:
    line = yaml.safe_dump(
        {key: value}, sort_keys=False, allow_unicode=True, width=10**6
    ).strip()
    if line.startswith(f"{key}: '"):
        line = f"{key}: {json.dumps(value, ensure_ascii=False)}"
    return line


def _cell(text: str) -> str:
    return text.replace("|", "\\|")


def _model(model: str, effort: Optional[str]) -> str:
    """The Model cell. With no effort it is the model alone, so an older file's .md stays fresh."""
    return f"{_cell(model)} ({effort})" if effort else _cell(model)


def _waits(h: Held) -> str:
    """The held table's Worker cell: whom the entry goes to, or waits for."""
    if h.after is not None:
        return f"after {'previous' if h.after is True else h.after}"
    return h.worker or ("follows" if h.follows else "fresh")


PREPARE = "Prepare branch "


def _is_step(t: Task) -> bool:
    """A prepare or record task, whose goals step 7 of the skill fixes word for word."""
    return t.goal.startswith((PREPARE, "Record the landing of branch "))


def _landing(t: Task) -> bool:
    """A landing that needs no answer: its step is out, or came back done with no question."""
    if not _is_step(t):
        return False
    r = t.report
    return t.status == "sent" or (
        t.status == "reported" and r.status == "done" and r.needs_user == "none"
    )


def _status(w: Worker, held: list[Held]) -> str:
    """The worker's state in plain words, per the plugin's docs/WORKER_STATES.md."""
    task = w.tasks[-1] if w.tasks else None
    if w.status == "lost":
        return "lost: its session is gone"
    if w.status == "closed":
        land = "landed, " if w.branch != "none" else ""
        return f"closed: stopped, can be {land}removed or given a task"
    if task and _landing(task):
        return "landing, no answer needed while the orchestrator runs"
    if w.status in ("starting", "busy"):
        return f"working on {task.id}" if task else "working"
    # A landing that stopped has its prepare task answered, so the answer is about the work task.
    asks = next(
        (t for t in reversed(w.tasks) if not _is_step(t) or t.status == "reported"),
        None,
    )
    # A step's own question comes before the worker's other landings that wait in held.
    queued = any(h.worker == w.name and h.goal.startswith(PREPARE) for h in held)
    if queued and not (asks and _is_step(asks)):
        return "landing queued, no answer needed"
    return f"waiting for you: answer on {asks.id}" if asks else "idle"


def render(doc: Instance, source: str) -> str:
    """The file header and one block per worker. The same YAML always renders to the same text."""
    note = f"Do not edit. artifact.py renders this file from {source}: edit the YAML, then run artifact.py render."
    blocks = []
    for w in doc.workers:
        task = w.tasks[-1] if w.tasks else None
        blocks += [
            f"### {w.name}{f' ({w.label})' if w.label else ''}",
            "",
            f"- Job: {f'{task.id}: {task.goal}' if task else 'no task yet'}",
            f"- Status: {_status(w, doc.held)}",
            *(
                f"- Decision {d.id}: {d.question}"
                for d in w.decisions
                if d.state == "open"
            ),
            f"- Model: {_model(w.model, w.effort)}",
            f"- Branch: {w.branch}",
            *([f"- Repo: {w.repo}"] if (w.repo or ".") != "." else []),
            "",
        ]
    out = [
        "---",
        _key("schema", doc.schema_),
        _key("generated_from", source),
        _key("generated_note", note),
        "---",
        "",
        "<!-- prettier-ignore-start -->",
        "",
        f"# Orchestration: {source.rsplit('.', 1)[0]}",
        "",
        f"**Workers started:** {doc.workers_started}",
        "",
        "## Workers",
        "",
    ]
    out += blocks[:-1] if blocks else ["No workers."]
    if doc.held:
        out += [
            "",
            "## Held tasks",
            "",
            "| Held | Goal | Model | Worker | Repo |",
            "| --- | --- | --- | --- | --- |",
            *(
                f"| {h.held} | {_cell(h.goal)} | {_model(h.model or 'by task', h.effort)} | {_waits(h)} | "
                f"{'-' if h.worker or h.follows else _cell(h.repo or '.')} |"
                for h in doc.held
            ),
        ]
    out += ["", "<!-- prettier-ignore-end -->"]
    return "\n".join(out) + "\n"
