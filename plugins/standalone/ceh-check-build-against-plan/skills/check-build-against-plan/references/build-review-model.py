"""build-review/v1: the build check's model and its Markdown renderer.

The format in code, per build-review-schema.md beside this file: `artifact.py` validates a
`<YYYYMMDD-HHMMSS>-<plan-slug>.yaml` with `MODEL` and writes `render(doc, source)` beside it. One
file per plan holds every check of its build as a round.
"""

from __future__ import annotations

import datetime as dt
import json
from typing import Annotated, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

NAME = "build-review"
VERSION = 1

Line = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, pattern=r"^[^\n]*$")
]
STATUSES = ("Built", "Gap", "Deviation", "Extra", "Failing", "Cannot verify")
OPEN = {"Gap", "Deviation", "Extra", "Failing"}


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Item(_Strict):
    item: Line
    status: Literal["Built", "Gap", "Deviation", "Extra", "Failing", "Cannot verify"]
    evidence: Line


class Gate(_Strict):
    # One gate round. Each list holds the items that reviewer reported Gap, Deviation or
    # Failing among the items the fix touched, [] when it passed.
    reviewer_1: list[Line]
    reviewer_2: list[Line]


class Round(_Strict):
    date: dt.date
    commit: Annotated[str, StringConstraints(pattern=r"^[0-9a-f]{7,40}$")]
    verdict: Literal["Done", "Not yet", "Cannot judge"]
    verdict_detail: Line
    items: list[Item]
    unverified: list[Line]
    # What a fix run fixed and what it left, [] when the run fixed nothing.
    fixed: list[Line]
    # One entry per gate round of a gated fix, at most three; absent outside a gated fix.
    gate: list[Gate] = Field(default=[], max_length=3)

    @model_validator(mode="after")
    def _verdict(self) -> Round:
        statuses = {i.status for i in self.items}
        if statuses & OPEN:
            want = "Not yet"
        elif statuses <= {"Cannot verify"}:
            want = "Cannot judge"
        else:
            want = "Done"
        if self.verdict != want:
            raise ValueError(
                f"verdict must be {want}: Done when no item is Gap, Deviation, Extra or "
                "Failing, Not yet when one is, Cannot judge when no item could be checked"
            )
        return self


class BuildReview(_Strict):
    schema_: Literal["build-review/v1"] = Field(alias="schema")
    target: Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9][A-Za-z0-9_-]*$")]
    plan: Line
    rounds: list[Round] = Field(min_length=1)


MODEL = BuildReview


def _key(key: str, value: object) -> str:
    line = yaml.safe_dump(
        {key: value}, sort_keys=False, allow_unicode=True, width=10**6
    ).strip()
    if line.startswith(f"{key}: '"):
        line = f"{key}: {json.dumps(value, ensure_ascii=False)}"
    return line


def _cell(text: str) -> str:
    return text.replace("|", "\\|")


def _flags(lines: list[str]) -> str:
    return f"flagged: {'; '.join(lines)}" if lines else "passed"


def render(doc: BuildReview, source: str) -> str:
    """The latest verdict, then each round with its item table and counts. The same YAML always
    renders to the same text."""
    note = f"Do not edit. artifact.py renders this file from {source}: edit the YAML, then run artifact.py render."
    last = doc.rounds[-1]
    out = [
        "---",
        _key("schema", doc.schema_),
        _key("generated_from", source),
        _key("generated_note", note),
        _key("target", doc.target),
        f"date: {last.date.isoformat()}",
        _key("commit", last.commit),
        _key("verdict", last.verdict),
        "---",
        "",
        "<!-- prettier-ignore-start -->",
        "",
        f"# Build vs plan: {doc.target}",
        "",
        f"**Plan:** `{doc.plan}`",
        "",
        f"**Verdict:** {last.verdict} (round {len(doc.rounds)}) — {last.verdict_detail}",
    ]
    for n, r in enumerate(doc.rounds, 1):
        out += [
            "",
            f"## Round {n}: {r.date.isoformat()} at `{r.commit}`, {r.verdict}",
            "",
            f"**Verdict:** {r.verdict} — {r.verdict_detail}",
            "",
            "| Plan item | Status | Evidence |",
            "| --- | --- | --- |",
            *(
                f"| {_cell(i.item)} | {i.status} | {_cell(i.evidence)} |"
                for i in r.items
            ),
            "",
        ]
        counts = [
            f"{s} {n_}" for s in STATUSES if (n_ := sum(i.status == s for i in r.items))
        ]
        out.append(f"**Counts:** {', '.join(counts) if counts else 'no items'}")
        for title, lines in (("Unverified", r.unverified), ("Fixed", r.fixed)):
            out.append("")
            if lines:
                out += [f"**{title}:**", "", *(f"- {x}" for x in lines)]
            else:
                out.append(f"**{title}:** None")
        if r.gate:
            out += ["", "**Gate:**", ""]
            out += [
                f"- Round {g}: reviewer 1 {_flags(e.reviewer_1)}, reviewer 2 {_flags(e.reviewer_2)}"
                for g, e in enumerate(r.gate, 1)
            ]
    out += ["", "<!-- prettier-ignore-end -->"]
    return "\n".join(out) + "\n"
