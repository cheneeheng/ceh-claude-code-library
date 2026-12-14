"""functional-architecture/v1: the functional architecture's model and its Markdown renderer.

The format in code, per functional-architecture-schema.md beside this file: `artifact.py`
validates a `FUNCTIONAL_ARCHITECTURE.yaml` with `MODEL` and writes `render(doc, source)` beside
it. Copied word for word into every skill that holds functional-architecture-schema.md.
"""

from __future__ import annotations

import datetime as dt
import json
import re
from typing import Annotated, Literal, Optional

import yaml
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

NAME = "functional-architecture"
VERSION = 1

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Line = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, pattern=r"^[^\n]*$")
]
# A heading the renderer numbers: no em dash, which leaves a double hyphen in the anchor.
Heading = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, pattern=r"^[^\n—]*$")
]
FeatureId = Annotated[str, StringConstraints(pattern=r"^F\d{2,}$")]
ID_IN_TEXT = re.compile(r"\bF\d{2,}\b")
# The four bullets every feature has, unless it mirrors another and lists only what differs.
BULLETS = (
    ("takes_in", "Takes in"),
    ("does", "Does"),
    ("passes_on", "Passes on"),
    ("user_steps_in", "Where the user steps in"),
)


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


def _strings(value: object):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from _strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from _strings(v)


class NotDrawn(_Strict):
    id: FeatureId
    reason: Line


class System(_Strict):
    how_to_read: Text
    # Mermaid flowchart source with no code fence: the renderer adds the fence.
    diagram: Text
    not_drawn: list[NotDrawn]


class Case(_Strict):
    # The bullet's label, such as "When the file is missing" or "On a no".
    when: Line
    then: Text


class Feature(_Strict):
    id: FeatureId
    name: Heading
    summary: Text
    # The feature this one mirrors: the bullets below then hold only what differs.
    mirrors: Optional[FeatureId] = None
    takes_in: Optional[Text] = None
    does: Optional[Text] = None
    passes_on: Optional[Text] = None
    user_steps_in: Optional[Text] = None
    cases: list[Case]


class Row(_Strict):
    state: Line
    how: Text
    next: Text


class Item(_Strict):
    item: Heading
    note: Optional[Text] = None
    rows: list[Row] = Field(min_length=1)


class Question(_Strict):
    kind: Line
    asks: Text
    no_answer: Text
    features: list[FeatureId] = Field(min_length=1)


class FunctionalArchitecture(_Strict):
    schema_: Literal["functional-architecture/v1"] = Field(alias="schema")
    status: Literal["draft", "adopted"]
    updated: dt.date
    summary: Text
    system: System
    features: list[Feature] = Field(min_length=1)
    states: list[Item]
    questions: list[Question]

    @model_validator(mode="after")
    def _rules(self) -> FunctionalArchitecture:
        # In this order, so a bad `mirrors` or `not_drawn` id gets its own message and not the
        # text scan's.
        ids = [f.id for f in self.features]
        for i in ids:
            if ids.count(i) > 1:
                raise ValueError(f"{i}: id is used twice")
        items = [s.item for s in self.states]
        for i in items:
            if items.count(i) > 1:
                raise ValueError(f"{i}: item is used twice")
        for f in self.features:
            if f.mirrors == f.id:
                raise ValueError(f"{f.id}: mirrors names itself")
            if f.mirrors and f.mirrors not in ids:
                raise ValueError(
                    f"{f.id}: mirrors names {f.mirrors}, which has no section"
                )
            for key, _ in BULLETS:
                if not f.mirrors and getattr(f, key) is None:
                    raise ValueError(f"{f.id}: {key} is required unless mirrors is set")
        hidden = [n.id for n in self.system.not_drawn]
        for i in hidden:
            if i not in ids:
                raise ValueError(f"not_drawn names {i}, which has no section")
        strings = list(_strings(self.model_dump()))
        for s in strings:
            for i in ID_IN_TEXT.findall(s):
                if i not in ids:
                    raise ValueError(
                        f"the text names {i}, which has no section: name a feature the"
                        " PRD retired by its name"
                    )
        diagram = self.system.diagram
        drawn = set(ID_IN_TEXT.findall(diagram))
        for i in ids:
            if i not in drawn and i not in hidden:
                raise ValueError(f"{i}: neither in the diagram nor in not_drawn")
        if "```" in diagram:
            raise ValueError("diagram: holds a code fence, the renderer adds it")
        if not any(ln.strip().startswith("flowchart") for ln in diagram.split("\n")):
            raise ValueError("diagram: no line starts with flowchart")
        if any(re.search(r"§\s*\d", s) for s in strings):
            raise ValueError(
                "the text names a section by number, which moves: name the feature by its"
                " id or the item by its name"
            )
        if self.status == "adopted" and any("[assumed]" in s for s in strings):
            raise ValueError("status adopted allows no [assumed], set draft")
        return self


MODEL = FunctionalArchitecture


def _key(key: str, value: object) -> str:
    line = yaml.safe_dump(
        {key: value}, sort_keys=False, allow_unicode=True, width=10**6
    ).strip()
    if line.startswith(f"{key}: '"):
        line = f"{key}: {json.dumps(value, ensure_ascii=False)}"
    return line


def anchor(heading: str) -> str:
    """GitHub's heading anchor: lowercase, keep letters, digits, spaces, - and _, spaces to -."""
    return re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-")


def _item(prefix: str, text: str) -> str:
    """A list item: continuation lines indented under its text, blank lines kept blank."""
    lines = text.split("\n")
    pad = " " * len(prefix)
    return prefix + "\n".join([lines[0]] + [pad + ln if ln else "" for ln in lines[1:]])


def _cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", "<br>")


def render(doc: FunctionalArchitecture, source: str) -> str:
    """The functional architecture as Markdown. The same YAML always renders to the same text."""
    note = f"Do not edit. artifact.py renders this file from {source}: edit the YAML, then run artifact.py render."
    feature_heads = [
        f"02.{n:02d} {f.id}: {f.name}" for n, f in enumerate(doc.features, 1)
    ]
    state_heads = [f"03.{n:02d} {s.item}" for n, s in enumerate(doc.states, 1)]
    sections = [
        ("01. The whole system", []),
        ("02. The features", feature_heads),
        ("03. The states", state_heads),
        ("04. Questions to the user", []),
    ]
    contents = []
    for head, subs in sections:
        contents.append(f"- [{head}](#{anchor(head)})")
        contents += [f"  - [{s}](#{anchor(s)})" for s in subs]
    out = [
        "---",
        _key("schema", doc.schema_),
        _key("generated_from", source),
        _key("generated_note", note),
        _key("status", doc.status),
        _key("updated", doc.updated),
        "---",
        "",
        "<!-- prettier-ignore-start -->",
        "",
        "# Functional architecture",
        "",
        f"**Status:** {doc.status}, updated {doc.updated.isoformat()}",
        "",
        doc.summary,
        "",
        "## Contents",
        "",
        *contents,
        "",
        "## 01. The whole system",
        "",
        doc.system.how_to_read,
        "",
        "```mermaid",
        doc.system.diagram,
        "```",
    ]
    if doc.system.not_drawn:
        out += ["", "Not drawn:", ""]
        out += [f"- {n.id}: {n.reason}" for n in doc.system.not_drawn]
    out += ["", "## 02. The features"]
    for head, f in zip(feature_heads, doc.features):
        out += ["", f"### {head}", "", f.summary, ""]
        if f.mirrors:
            out += [f"Mirrors {f.mirrors}, only the differences are listed.", ""]
        for key, label in BULLETS:
            if getattr(f, key) is not None:
                out.append(_item("- ", f"**{label}:** {getattr(f, key)}"))
        out += [_item("- ", f"**{c.when}:** {c.then}") for c in f.cases]
    out += ["", "## 03. The states"]
    if not doc.states:
        out += ["", "None"]
    for head, s in zip(state_heads, doc.states):
        out += ["", f"### {head}", ""]
        if s.note:
            out += [s.note, ""]
        out += [
            "| State | How it gets there | What happens next |",
            "| --- | --- | --- |",
            *[
                f"| {_cell(r.state)} | {_cell(r.how)} | {_cell(r.next)} |"
                for r in s.rows
            ],
        ]
    out += ["", "## 04. Questions to the user", ""]
    if doc.questions:
        out += [
            "| Kind | What it asks | What no answer means | Feature |",
            "| --- | --- | --- | --- |",
            *[
                f"| {_cell(q.kind)} | {_cell(q.asks)} | {_cell(q.no_answer)} |"
                f" {', '.join(q.features)} |"
                for q in doc.questions
            ],
        ]
    else:
        out.append("None")
    out += ["", "<!-- prettier-ignore-end -->"]
    return "\n".join(out) + "\n"
