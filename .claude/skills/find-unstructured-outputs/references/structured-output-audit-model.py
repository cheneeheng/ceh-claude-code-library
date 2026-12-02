"""structured-output-audit/v1: the structured-output audit's model and its Markdown renderer.

The format in code, per structured-output-audit-schema.md beside this file: `artifact.py`
validates a `<YYYYMMDD-HHMMSS>-<session-id>-<target>.yaml` with `MODEL` and writes
`render(doc, source)` beside it. Each run writes a new file, never edited after. A later agent
reads the `should` rows by key to implement the fix, so each one carries the writer, the reader,
the fields the reader uses and where it interprets prose.
"""

from __future__ import annotations

import datetime as dt
import json
from typing import Annotated, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

NAME = "structured-output-audit"
VERSION = 1

Line = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, pattern=r"^[^\n]*$")
]
Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
# A repo-relative path, optionally followed by :<line> or :<start>-<end>.
Location = Annotated[str, StringConstraints(pattern=r"^\S+?(:\d+(-\d+)?)?$")]
VERDICTS = ("already", "should", "prose", "unclear")
SHOULD_KEYS = ("fields", "interpreted_at", "shape", "evidence", "verified")


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Output(_Strict):
    id: int = Field(ge=1)
    component: Line
    output: Line
    written_at: Location
    reader: Line
    read_at: Location | None
    verdict: Literal["already", "should", "prose", "unclear"]
    note: Line | None = None
    # Only on a `should` row: what a fixing agent needs.
    fields: list[Line] | None = None
    interpreted_at: Location | None = None
    shape: Literal["none", "grammar"] | None = None
    evidence: list[Line] | None = None
    verified: bool | None = None
    # Only on an `unclear` row.
    settle: Line | None = None

    @model_validator(mode="after")
    def _keys_by_verdict(self) -> Output:
        should = self.verdict == "should"
        for key in SHOULD_KEYS:
            present = getattr(self, key) is not None
            if should and not present:
                raise ValueError(f"a should row needs {key}")
            if not should and present:
                raise ValueError(f"{key} belongs only on a should row")
        if should and not self.fields:
            raise ValueError("fields: name at least one field the reader uses")
        unclear = self.verdict == "unclear"
        if unclear != (self.settle is not None):
            raise ValueError(
                "an unclear row needs settle"
                if unclear
                else "settle belongs only on an unclear row"
            )
        if should and self.read_at is None:
            raise ValueError("a should row needs read_at, the reader's location")
        return self


class StructuredOutputAudit(_Strict):
    schema_: Literal["structured-output-audit/v1"] = Field(alias="schema")
    date: dt.date
    target: Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9][A-Za-z0-9_-]*$")]
    code_ref: Annotated[str, StringConstraints(pattern=r"^[0-9a-f]{7,40}$")]
    subject: list[Line] = Field(min_length=1)
    summary: Text
    outputs: list[Output] = Field(min_length=1)
    notes: list[Line]
    not_covered: list[Line]

    @model_validator(mode="after")
    def _ids_in_order(self) -> StructuredOutputAudit:
        ids = [o.id for o in self.outputs]
        if ids != list(range(1, len(ids) + 1)):
            raise ValueError("outputs: number the ids 1, 2, 3 in order")
        return self


MODEL = StructuredOutputAudit


def _key(key: str, value: object) -> str:
    line = yaml.safe_dump(
        {key: value}, sort_keys=False, allow_unicode=True, width=10**6
    ).strip()
    if line.startswith(f"{key}: '"):
        line = f"{key}: {json.dumps(value, ensure_ascii=False)}"
    return line


def _cell(text: str | None) -> str:
    return "-" if text is None else text.replace("|", "\\|")


def _strength(o: Output) -> tuple[int, int, int]:
    # Strongest first: recorded evidence before none, then no shape before a line grammar.
    return (0 if o.evidence else 1, 0 if o.shape == "none" else 1, o.id)


def render(doc: StructuredOutputAudit, source: str) -> str:
    """The audit: counts per verdict, the should rows strongest first, the unclear rows, the full
    inventory, notes and what was not covered. The same YAML always renders to the same text."""
    note = f"Do not edit. artifact.py renders this file from {source}: edit the YAML, then run artifact.py render."
    counts = {v: sum(o.verdict == v for o in doc.outputs) for v in VERDICTS}
    should = sorted((o for o in doc.outputs if o.verdict == "should"), key=_strength)
    unclear = [o for o in doc.outputs if o.verdict == "unclear"]
    out = [
        "---",
        _key("schema", doc.schema_),
        _key("generated_from", source),
        _key("generated_note", note),
        _key("target", doc.target),
        f"date: {doc.date.isoformat()}",
        _key("code_ref", doc.code_ref),
        "---",
        "",
        "<!-- prettier-ignore-start -->",
        "",
        f"# Structured-output audit: {doc.target}",
        "",
        "## Subject",
        "",
        *(f"- `{s}`" for s in doc.subject),
        "",
        "## Summary",
        "",
        doc.summary,
        "",
        "## Counts",
        "",
        "| Verdict | Outputs |",
        "| --- | --- |",
        *(f"| {v} | {counts[v]} |" for v in VERDICTS),
        f"| total | {len(doc.outputs)} |",
        "",
        "## Should be structured, strongest first",
        "",
    ]
    for o in should:
        out += [
            f"### {o.id}. {o.component}: {o.output}",
            "",
            f"- Written at: `{o.written_at}`",
            f"- Reader: {o.reader}, at `{o.read_at}`"
            + ("" if o.verified else " (not opened, unverified)"),
            f"- Fields the reader uses: {', '.join(o.fields)}",
            f"- Interprets prose at: `{o.interpreted_at}`",
            f"- Shape today: {'none defined' if o.shape == 'none' else 'a line grammar'}",
            *(f"- Evidence: {e}" for e in o.evidence),
            *([] if o.evidence else ["- Evidence: none found"]),
            *([f"- Note: {o.note}"] if o.note else []),
            "",
        ]
    if not should:
        out += ["None", ""]
    out += ["## Unclear", ""]
    out += [
        f"- {o.id}. {o.component}: {o.output}. Settle by: {o.settle}" for o in unclear
    ]
    out += [] if unclear else ["None"]
    out += [
        "",
        "## Inventory",
        "",
        "| Id | Component | Output | Written at | Reader | Read at | Verdict |",
        "| --- | --- | --- | --- | --- | --- | --- |",
        *(
            f"| {o.id} | {_cell(o.component)} | {_cell(o.output)} | `{o.written_at}` | "
            f"{_cell(o.reader)} | {'-' if o.read_at is None else f'`{o.read_at}`'} | {o.verdict} |"
            for o in doc.outputs
        ),
        "",
        "## Notes",
        "",
        *(f"- {x}" for x in doc.notes),
        *([] if doc.notes else ["None"]),
        "",
        "## Not covered",
        "",
        *(f"- {x}" for x in doc.not_covered),
        *([] if doc.not_covered else ["None"]),
        "",
        "<!-- prettier-ignore-end -->",
    ]
    return "\n".join(out) + "\n"
