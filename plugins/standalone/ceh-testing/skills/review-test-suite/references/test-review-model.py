"""test-review/v1: the test suite review's model and its Markdown renderer.

The format in code, per test-review-schema.md beside this file: `artifact.py` validates a
`<YYYYMMDD-HHMMSS>-<target>.yaml` with `MODEL` and writes `render(doc, source)` beside it. One file
per suite holds every review round and every finding with its status.
"""

from __future__ import annotations

import datetime as dt
import json
from typing import Annotated, Literal, Optional

import yaml
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

NAME = "test-review"
VERSION = 1

Line = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, pattern=r"^[^\n]*$")
]
Commit = Annotated[str, StringConstraints(pattern=r"^[0-9a-f]{7,40}$")]
LABELS = ("blocking", "question", "advisory")


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Command(_Strict):
    command: Line
    verdict: Line


class Round(_Strict):
    date: dt.date
    commit: Commit
    mode: Literal["fix", "report-only"]
    verdict: Literal["Done", "Not yet", "Cannot judge"]
    verdict_detail: Line
    commands: list[Command] = Field(min_length=1)
    unverified: list[Line]


class Finding(_Strict):
    round: int = Field(ge=1)
    label: Literal[LABELS]
    # A path:line, or the module, for a mutation result.
    location: Annotated[str, StringConstraints(pattern=r"^\S+$")]
    finding: Line
    status: Literal["open", "fixed", "won't fix"]
    # The fixing commit, or why it will not be fixed.
    resolution: Optional[Line] = None

    @model_validator(mode="after")
    def _resolution(self) -> Finding:
        if (self.status == "open") != (self.resolution is None):
            raise ValueError(
                "resolution is required when status is not open, and only then"
            )
        return self


class Fix(_Strict):
    fix: Line
    closes: Line


class TestReview(_Strict):
    schema_: Literal["test-review/v1"] = Field(alias="schema")
    target: Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9][A-Za-z0-9_-]*$")]
    rounds: list[Round] = Field(min_length=1)
    findings: list[Finding]
    # Each fix made on the user's yes, with the finding it closes.
    fixed: list[Fix]

    @model_validator(mode="after")
    def _rounds(self) -> TestReview:
        for f in self.findings:
            if f.round > len(self.rounds):
                raise ValueError(f"findings: round {f.round} does not exist")
        for n, r in enumerate(self.rounds, 1):
            blocking = sum(
                f.round == n and f.label == "blocking" for f in self.findings
            )
            if r.verdict == "Done" and blocking:
                raise ValueError(
                    f"rounds.{n - 1}: verdict Done allows no blocking finding"
                )
            if r.verdict == "Not yet" and not blocking:
                raise ValueError(
                    f"rounds.{n - 1}: verdict Not yet needs a blocking finding"
                )
        return self


MODEL = TestReview


def _key(key: str, value: object) -> str:
    line = yaml.safe_dump(
        {key: value}, sort_keys=False, allow_unicode=True, width=10**6
    ).strip()
    if line.startswith(f"{key}: '"):
        line = f"{key}: {json.dumps(value, ensure_ascii=False)}"
    return line


def render(doc: TestReview, source: str) -> str:
    """The review: the latest verdict, every finding with its status, blocking first, the fixes,
    then each round. The same YAML always renders to the same text."""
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
        f"# Test suite review: {doc.target}",
        "",
        f"**Verdict:** {last.verdict} (round {len(doc.rounds)}) — {last.verdict_detail}",
        "",
        "## Findings",
        "",
    ]
    for f in sorted(doc.findings, key=lambda f: LABELS.index(f.label)):
        status = f"{f.status}: {f.resolution}" if f.resolution else f.status
        out.append(
            f"- `{f.location}` [{f.label}] {f.finding} (round {f.round}, {status})"
        )
    if not doc.findings:
        out.append("None")
    out += ["", "## Fixed", ""]
    out += [f"- {f.fix}: closes {f.closes}" for f in doc.fixed] or ["None"]
    for n, r in enumerate(doc.rounds, 1):
        out += [
            "",
            f"## Round {n}: {r.date.isoformat()} at `{r.commit}`, {r.verdict}, {r.mode}",
            "",
            f"**Verdict:** {r.verdict} — {r.verdict_detail}",
            "",
            "**Commands run:**",
            "",
            *(f"- `{c.command}`: {c.verdict}" for c in r.commands),
            "",
        ]
        if r.unverified:
            out += ["**Unverified:**", "", *(f"- {u}" for u in r.unverified)]
        else:
            out.append("**Unverified:** None")
    out += ["", "<!-- prettier-ignore-end -->"]
    return "\n".join(out) + "\n"
