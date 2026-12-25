"""code-review/v4: the code review's model and its Markdown renderer.

The format in code, per code-review-schema.md beside this file: `artifact.py` validates a
`<YYYYMMDD-HHMMSS>-<branch>.yaml` with `MODEL`, or with `OLD_MODELS` when it is of an older
version, and writes `render(doc, source)` beside it. One file per branch holds every review round
and every finding with its status.
"""

from __future__ import annotations

import datetime as dt
from itertools import zip_longest
import json
from typing import Annotated, Literal, Optional

import yaml
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

NAME = "code-review"
VERSION = 4

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Line = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, pattern=r"^[^\n]*$")
]


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Round(_Strict):
    date: dt.date
    verdict: Literal["Approve", "Request changes", "Comment", "Cannot verify"]
    verdict_detail: Line
    summary: Text


class _Finding(_Strict):
    round: int = Field(ge=1)
    location: Annotated[str, StringConstraints(pattern=r"^\S+:\d+$")]
    label: Literal["blocking", "advisory", "question"]
    comment: Line
    status: Literal["open", "fixed", "won't fix"]


class Finding(_Finding):
    # One note per time it was fixed (the commit) or declined (the reply), oldest first.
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
    branch: Line
    rounds: list[Round] = Field(min_length=1)
    findings: list[_Finding]

    @model_validator(mode="after")
    def _rounds(self) -> _Review:
        for f in self.findings:
            if f.round > len(self.rounds):
                raise ValueError(f"findings: round {f.round} does not exist")
        for n, r in enumerate(self.rounds, 1):
            blocking = sum(
                f.round == n and f.label == "blocking" for f in self.findings
            )
            if r.verdict == "Approve" and blocking:
                raise ValueError(
                    f"rounds.{n - 1}: verdict Approve allows no blocking comment"
                )
            if r.verdict == "Request changes" and not blocking:
                raise ValueError(
                    f"rounds.{n - 1}: verdict Request changes needs a blocking comment"
                )
            if blocking > 5:
                raise ValueError(
                    f"rounds.{n - 1}: {blocking} blocking comments, at most 5"
                )
        return self


class CodeReview(_Review):
    schema_: Literal["code-review/v4"] = Field(alias="schema")
    findings: list[Finding]


class CodeReviewV3(_Review):
    schema_: Literal["code-review/v3"] = Field(alias="schema")
    findings: list[FindingV3]


MODEL = CodeReview
# Reviews saved in an older version are still checked and rendered, each by its own rules.
OLD_MODELS = {3: CodeReviewV3}
# The list and the key in it that held one value there, which `artifact.py convert` turns into a list.
NOW_LIST = ("findings", "resolution")


def _key(key: str, value: object) -> str:
    line = yaml.safe_dump(
        {key: value}, sort_keys=False, allow_unicode=True, width=10**6
    ).strip()
    if line.startswith(f"{key}: '"):
        line = f"{key}: {json.dumps(value, ensure_ascii=False)}"
    return line


def render(doc: CodeReview | CodeReviewV3, source: str) -> str:
    """The review: the latest verdict, every finding with its status, then each round. The same
    YAML always renders to the same text."""
    note = f"Do not edit. artifact.py renders this file from {source}: edit the YAML, then run artifact.py render."
    last = doc.rounds[-1]
    out = [
        "---",
        _key("schema", doc.schema_),
        _key("generated_from", source),
        _key("generated_note", note),
        _key("branch", doc.branch),
        f"date: {last.date.isoformat()}",
        _key("verdict", last.verdict),
        "---",
        "",
        "<!-- prettier-ignore-start -->",
        "",
        f"# Code review: {doc.branch}",
        "",
        f"**Verdict:** {last.verdict} (round {len(doc.rounds)}) — {last.verdict_detail}",
        "",
        "## Line comments",
        "",
    ]
    for f in doc.findings:
        out.append(
            f"- `{f.location}` [{f.label}] {f.comment} (round {f.round}, {f.shown()})"
        )
    if not doc.findings:
        out.append("None")
    for n, r in enumerate(doc.rounds, 1):
        out += ["", f"## Round {n}: {r.date.isoformat()}, {r.verdict}", ""]
        out += [f"**Verdict:** {r.verdict} — {r.verdict_detail}", "", r.summary]
    out += ["", "<!-- prettier-ignore-end -->"]
    return "\n".join(out) + "\n"
