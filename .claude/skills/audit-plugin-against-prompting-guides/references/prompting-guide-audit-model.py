"""prompting-guide-audit/v1: the model of the audit state of a plugin or the repo's own skills.

The format in code, per prompting-guide-audit-schema.md beside this file: `detect.py` checks every
`.claude-plugin/prompting-guide-audit.yaml` in a plugin, and `.claude/prompting-guide-audit.yaml`,
with `MODEL` when it reads one and when it writes one. Only those scripts read the file, so it has no Markdown renderer, per
`.claude/rules/decision-output-templates.md`.
"""

from __future__ import annotations

import datetime as dt
from typing import Annotated, Literal, get_args

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

NAME = "prompting-guide-audit"
VERSION = 1

Effort = Literal["low", "medium", "high", "xhigh", "max"]
EFFORTS: tuple[str, ...] = get_args(Effort)
# A guide's name on Anthropic's page, such as opus-5-6.
Guide = Annotated[str, StringConstraints(pattern=r"^[a-z]+(-\d+)+$")]
Line = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, pattern=r"^[^\n]*$")
]
# An agent or skill file, relative to the plugin.
PinnedPath = Annotated[
    str, StringConstraints(pattern=r"^(agents/[^/\s]+\.md|skills/[^/\s]+/SKILL\.md)$")
]


class _Strict(BaseModel):
    # The file's keys are the field names with hyphens: runs_on is `runs-on`, schema_ is `schema`.
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        alias_generator=lambda name: name.rstrip("_").replace("_", "-"),
    )


class PinnedFile(_Strict):
    file: PinnedPath
    runs_on: Line
    edits_accepted_for: Guide | None
    edits_proposed_for: Guide | None
    edits_proposed_by_model: Line | None
    edits_proposed_by_effort: Effort | None

    @model_validator(mode="after")
    def _whole_proposal(self) -> PinnedFile:
        proposal = (
            self.edits_proposed_for,
            self.edits_proposed_by_model,
            self.edits_proposed_by_effort,
        )
        if None in proposal and any(proposal):
            raise ValueError("set all three edits-proposed-* keys, or none")
        return self


class PromptingGuideAudit(_Strict):
    schema_: Literal["prompting-guide-audit/v1"]
    shared_files_checked_against: list[Guide] = Field(min_length=1)
    shared_files_last_audited: dt.date
    shared_files_model: Line
    shared_files_effort: Effort
    claude_code_version: Line
    pinned_files: list[PinnedFile]

    @model_validator(mode="after")
    def _files_once(self) -> PromptingGuideAudit:
        files = [p.file for p in self.pinned_files]
        twice = sorted({f for f in files if files.count(f) > 1})
        if twice:
            raise ValueError(f"pinned-files lists a file twice: {', '.join(twice)}")
        return self


MODEL = PromptingGuideAudit
