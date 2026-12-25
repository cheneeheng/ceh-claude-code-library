"""plan-review/v4: the plan review's model and its Markdown renderer.

The format in code, per plan-review-schema.md beside this file: `artifact.py` validates a
`<YYYYMMDD-HHMMSS>-<plan-slug>.yaml` with `MODEL`, or with `OLD_MODELS` when it is of an older
version, and writes `render(doc, source)` beside it. One file per plan holds every review round and
every finding with its status.
"""

from __future__ import annotations

import datetime as dt
from itertools import zip_longest
import json
from typing import Annotated, Literal, Optional

import yaml
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

NAME = "plan-review"
VERSION = 4

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Line = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, pattern=r"^[^\n]*$")
]


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Skipped(_Strict):
    lens: Line
    reason: Line


class Question(_Strict):
    question: Line
    recommended: Line


class Unverified(_Strict):
    finding: Line
    why: Line


class Round(_Strict):
    date: dt.date
    verdict: Literal["Ready to build", "Revise first", "Rethink"]
    lenses: list[Line] = Field(min_length=1)
    skipped: list[Skipped]
    questions: list[Question]
    unverified: list[Unverified]
    # Fix mode only: null outside it, and the section is left out.
    fixes_made: Optional[list[Line]] = None


class _Finding(_Strict):
    round: int = Field(ge=1)
    lens: Line
    severity: Literal["blocking", "advisory"]
    plan_line: Line
    finding: Line
    fix: Line
    status: Literal["open", "fixed", "won't fix"]


class Finding(_Finding):
    # One note per time it was fixed (the edit, commit or PR) or declined (why), oldest first.
    resolution: list[Line] = []
    # One note per time it was reopened after that, oldest first.
    reopened: list[Line] = []

    @model_validator(mode="after")
    def _notes(self) -> Finding:
        extra = len(self.resolution) - len(self.reopened)
        if self.status == "open" and extra != 0:
            raise ValueError(
                "an open finding has as many resolution notes as reopened notes"
            )
        if self.status != "open" and extra != 1:
            raise ValueError(
                f"a finding with status {self.status} has one resolution note more than "
                "reopened notes"
            )
        return self

    def shown(self) -> str:
        """The status with its notes, in time order once the finding was reopened."""
        if not self.reopened:
            return ": ".join([self.status, *self.resolution])
        notes = zip_longest(self.resolution, self.reopened)
        return self.status + "".join(
            f"; resolved: {r}" + (f"; reopened: {o}" if o else "") for r, o in notes
        )


class FindingV3(_Finding):
    resolution: Optional[Line] = None

    @model_validator(mode="after")
    def _resolution(self) -> FindingV3:
        if (self.status == "open") != (self.resolution is None):
            raise ValueError(
                "resolution is required when status is not open, and only then"
            )
        return self

    def shown(self) -> str:
        return f"{self.status}: {self.resolution}" if self.resolution else self.status


class _Review(_Strict):
    plan: Line
    rounds: list[Round] = Field(min_length=1)
    findings: list[_Finding]

    @model_validator(mode="after")
    def _rounds(self) -> _Review:
        for f in self.findings:
            if f.round > len(self.rounds):
                raise ValueError(f"findings: round {f.round} does not exist")
        for n, r in enumerate(self.rounds, 1):
            blocking = any(
                f.round == n and f.severity == "blocking" for f in self.findings
            )
            if r.verdict == "Ready to build" and blocking:
                raise ValueError(
                    f"rounds.{n - 1}: verdict Ready to build allows no blocking finding"
                )
            if r.verdict == "Revise first" and not blocking:
                raise ValueError(
                    f"rounds.{n - 1}: verdict Revise first needs a blocking finding"
                )
        return self


class PlanReview(_Review):
    schema_: Literal["plan-review/v4"] = Field(alias="schema")
    findings: list[Finding]


class PlanReviewV3(_Review):
    schema_: Literal["plan-review/v3"] = Field(alias="schema")
    findings: list[FindingV3]


MODEL = PlanReview
# Reviews saved in an older version are still checked and rendered, each by its own rules.
OLD_MODELS = {3: PlanReviewV3}
# The list and the key in it that held one value there, which `artifact.py convert` turns into a list.
NOW_LIST = ("findings", "resolution")


def _key(key: str, value: object) -> str:
    line = yaml.safe_dump(
        {key: value}, sort_keys=False, allow_unicode=True, width=10**6
    ).strip()
    if line.startswith(f"{key}: '"):
        line = f"{key}: {json.dumps(value, ensure_ascii=False)}"
    return line


def _cell(text: str) -> str:
    return text.replace("\\|", "&#92;|").replace("|", "\\|")


def _stop(text: str) -> str:
    return text if text[-1] in ".!?" else text + "."


def render(doc: PlanReview | PlanReviewV3, source: str) -> str:
    """The review: the latest verdict, every finding with its status, then each round. The same
    YAML always renders to the same text."""
    note = f"Do not edit. artifact.py renders this file from {source}: edit the YAML, then run artifact.py render."
    last = doc.rounds[-1]
    out = [
        "---",
        _key("schema", doc.schema_),
        _key("generated_from", source),
        _key("generated_note", note),
        _key("plan", doc.plan),
        f"date: {last.date.isoformat()}",
        _key("verdict", last.verdict),
        "---",
        "",
        "<!-- prettier-ignore-start -->",
        "",
        f"## Plan review: {doc.plan}",
        "",
        f"**Verdict:** {last.verdict} (round {len(doc.rounds)})",
        "",
    ]
    if doc.findings:
        out += [
            "| # | Round | Lens | Severity | Plan line | Finding | Fix | Status |",
            "| --- | --- | --- | --- | --- | --- | --- | --- |",
            *(
                f"| {n} | {f.round} | {_cell(f.lens)} | {f.severity} | {_cell(f.plan_line)} | "
                f"{_cell(f.finding)} | {_cell(f.fix)} | {_cell(f.shown())} |"
                for n, f in enumerate(doc.findings, 1)
            ),
        ]
    else:
        out.append("No findings.")
    for n, r in enumerate(doc.rounds, 1):
        lenses = _stop(", ".join(r.lenses)) + "".join(
            f" Skipped {s.lens}: {_stop(s.reason)}" for s in r.skipped
        )
        out += ["", f"## Round {n}: {r.date.isoformat()}, {r.verdict}", ""]
        out += [f"**Lenses:** {lenses}", "", "### Questions for the owner", ""]
        out += [
            f"- {q.question} Recommended: {q.recommended}" for q in r.questions
        ] or ["None"]
        out += ["", "### Unverified", ""]
        out += [f"- {u.finding}: {u.why}" for u in r.unverified] or ["None"]
        if r.fixes_made is not None:
            out += ["", "### Fixes made", ""]
            out += [f"- {f}" for f in r.fixes_made] or ["None"]
    out += ["", "<!-- prettier-ignore-end -->"]
    return "\n".join(out) + "\n"
