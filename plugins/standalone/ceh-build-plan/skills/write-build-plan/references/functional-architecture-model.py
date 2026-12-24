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
# `§[A saved count]` names an item by its name, and the renderer writes its section number.
ITEM_REF = re.compile(r"§\[([^\]]+)\]")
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
    # The bullet it is written under.
    after: Literal["takes_in", "does", "passes_on", "user_steps_in"] = "passes_on"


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


class Question(_Strict):
    kind: Line
    asks: Text
    no_answer: Text
    features: list[FeatureId] = Field(min_length=1)


class Answer(_Strict):
    answer: Line
    taken_as: Text


class Answers(_Strict):
    note: Text
    rows: list[Answer] = Field(min_length=1)


class Item(_Strict):
    item: Heading
    note: Optional[Text] = None
    # Only for the item that is a question to the user: its kinds, and how it can be answered.
    kinds: Optional[list[Question]] = None
    answers: Optional[Answers] = None
    rows_note: Optional[Text] = None
    rows: list[Row] = Field(min_length=1)

    @model_validator(mode="after")
    def _question(self) -> Item:
        if bool(self.kinds) != bool(self.answers):
            raise ValueError(f"{self.item}: kinds and answers go together")
        return self


class FunctionalArchitecture(_Strict):
    schema_: Literal["functional-architecture/v1"] = Field(alias="schema")
    status: Literal["draft", "adopted"]
    updated: dt.date
    # Its name, for the sentences and headings the renderer writes.
    product: Line
    summary: Text
    system: System
    features: list[Feature] = Field(min_length=1)
    states: list[Item]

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
            if f.user_steps_in == "Nothing.":
                raise ValueError(
                    f"{f.id}: user_steps_in is never Nothing., write nowhere."
                )
            if f.mirrors and f.does is None:
                raise ValueError(f"{f.id}: does is required, it says what differs")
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
                " id, or the item as §[its name]"
            )
        for s in strings:
            for m in ITEM_REF.findall(s):
                if " ".join(m.split()) not in items:
                    raise ValueError(f"§[{m}] names no item in states")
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


def _item(prefix: str, text: str) -> str:
    """A list item: continuation lines indented under its text, blank lines kept blank."""
    lines = text.split("\n")
    pad = " " * len(prefix)
    return prefix + "\n".join([lines[0]] + [pad + ln if ln else "" for ln in lines[1:]])


def _cell(text: str) -> str:
    # A wrapped line is one line of the cell, and a blank line a break in it.
    paragraphs = re.split(r"\n\s*\n", text)
    return "<br>".join(" ".join(p.split()) for p in paragraphs).replace("|", "\\|")


def _numbered(doc: FunctionalArchitecture, text: str) -> str:
    """`§[A saved count]` becomes the number of that item's section, such as §03.01."""
    at = {s.item: f"§03.{n:02d}" for n, s in enumerate(doc.states, 1)}
    return ITEM_REF.sub(lambda m: at[" ".join(m[1].split())], text)


def _table(heads: tuple[str, ...], rows: list[tuple[str, ...]]) -> list[str]:
    return [
        f"| {' | '.join(heads)} |",
        f"|{' --- |' * len(heads)}",
        *[f"| {' | '.join(_cell(c) for c in r)} |" for r in rows],
    ]


def _bullets(f: Feature) -> list[str]:
    """The feature's bullets in the fixed order, each case after the bullet it names. A bullet
    that says only `Nothing.` is left out: the YAML tells it from a gap."""
    out: list[str] = []
    # A twin opens with what differs. The sort is stable, so the rest keeps its order.
    for key, label in sorted(BULLETS, key=lambda b: bool(f.mirrors) and b[0] != "does"):
        text = getattr(f, key)
        if text and text != "Nothing.":
            if key == "does" and f.mirrors:
                label = f"Differs from {f.mirrors} in"
            out.append(_item("- ", f"**{label}:** {text}"))
        out += [
            _item("- ", f"**{c.when}:** {c.then}") for c in f.cases if c.after == key
        ]
    return out


def render(doc: FunctionalArchitecture, source: str) -> str:
    """The functional architecture as Markdown. The same YAML always renders to the same text."""
    note = f"Do not edit. artifact.py renders this file from {source}: edit the YAML, then run artifact.py render."
    confirmed = (
        "each confirmed by the user"
        if doc.status == "adopted"
        else "as a draft the user has not confirmed yet"
    )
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
        doc.summary,
        "",
        f"§02 describes every feature in the PRD, {confirmed}.",
        f"§03 lists the states of everything {doc.product} keeps.",
        "",
        "## 01. The whole system",
        "",
        doc.system.how_to_read,
        "",
    ]
    if doc.system.not_drawn:
        out += [
            f"{n.id} is not drawn, because {n.reason}" for n in doc.system.not_drawn
        ]
        out.append("")
    out += ["```mermaid", doc.system.diagram, "```", "", "## 02. The features"]
    for n, f in enumerate(doc.features, 1):
        out += [
            "",
            f"### 02.{n:02d}. {f.id}: {f.name}",
            "",
            f.summary,
            "",
            *_bullets(f),
        ]
    out += [
        "",
        "## 03. The states",
        "",
        "What each item can be, what brings it there, and what happens next. A value in code style is",
        "the one saved in the file.",
    ]
    if not doc.states:
        out += ["", f"{doc.product} keeps nothing."]
    for n, s in enumerate(doc.states, 1):
        out += ["", f"### 03.{n:02d}. {s.item}"]
        if s.note:
            out += ["", s.note]
        if s.kinds:
            out += [
                "",
                *_table(
                    ("Kind", "What it asks", 'What its "no" does', "Feature"),
                    [
                        (k.kind, k.asks, k.no_answer, ", ".join(k.features))
                        for k in s.kinds
                    ],
                ),
            ]
        if s.answers:
            out += [
                "",
                s.answers.note,
                "",
                *_table(
                    ("The user answers with", f"What {doc.product} takes"),
                    [(a.answer, a.taken_as) for a in s.answers.rows],
                ),
            ]
        if s.rows_note:
            out += ["", s.rows_note]
        out += [
            "",
            *_table(
                ("State", "How it gets there", "What happens next"),
                [(r.state, r.how, r.next) for r in s.rows],
            ),
        ]
    out += ["", "<!-- prettier-ignore-end -->"]
    return _numbered(doc, "\n".join(out)) + "\n"
