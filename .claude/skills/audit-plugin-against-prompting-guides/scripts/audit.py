#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["pydantic>=2,<3", "pyyaml>=6,<7"]
# ///
"""Audit stale ceh-* plugins with headless Claude Code runs and record the results.

Run from anywhere:
  uv run --script .claude/skills/audit-plugin-against-prompting-guides/scripts/audit.py
    [--plugins plugins/standalone/ceh-a ...] [--shared-files-model M --shared-files-effort E]
    [--pinned-files-model M --pinned-files-effort E] [--jobs N] [--apply]

Per plugin, at most `parallel-plugins` plugins at a time because every run shares one rate limit:
  1. `/doctor prompt-audit <plugin>`, saved raw to <out>/<plugin>.doctor.md, where <out> is
     .agents_workspace/product/audit/prompting-guide/<date>/.
  2. A shared-files pass that keeps general-guide fixes, defects, and model-guide changes that help
     at least one in-use model without hurting the others.
  3. A pinned-files pass for each stale pinned agent or skill, with the `pinned-files` pair.
After pass 2 and each run of pass 3 it writes <out>/<plugin>.md and the plugin's
prompting-guide-audit.yaml (never `edits-accepted-for`), so a later failure keeps them. Then it runs
`claude plugin validate <plugin> --strict` and writes <out>/SUMMARY.md. A second audit of a plugin
on the same day writes <plugin>-2.md and <plugin>-2.doctor.md.
Plugin files are edited only with --apply.

`--plugins .claude` audits the repo's own skills in `.claude/skills/` as one unit, `repo-skills`,
and so does a run without --plugins when they are stale. Their files are never edited, because
Claude Code protects `.claude/` from a headless run.
"""

from __future__ import annotations

import argparse
import datetime
import json
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from textwrap import indent
from typing import Annotated, Literal

import detect
import yaml
from pydantic import BaseModel, ConfigDict, StringConstraints, ValidationError

REPO = detect.REPO
CLAUDE = shutil.which("claude") or "claude"
CONFIG = detect.ASSETS / "config.yaml"
PROMPTS = detect.SKILL_DIR / "references"
READ_TOOLS = ["Read", "Glob", "Grep", "WebFetch(domain:platform.claude.com)"]
EFFORTS = detect.STATE.EFFORTS
PAIRS = ("shared-files", "pinned-files")


# Report headings whose bullets SUMMARY.md repeats as a table: its two column heads, and its intro.
# The first head must differ from every other table's, because earlier_rows finds a table by it.
OWNER, COPIES = "Items left to the owner", "Copies to update"
# The status of an item the shared-files run left open, whose line a pinned-file run then changed.
CHANGED = "changed by a later run"
LISTS = {
    OWNER: (
        "Audited plugin",
        "Status, item, and wording or reason",
        "What `/doctor` did not propose but left to you. An applied one is already in the plugin. "
        f"One {CHANGED} had its line edited by a pinned-file run after its reason was written: "
        "check in the plugin's diff whether that settles it.",
    ),
    COPIES: (
        "Edited plugin",
        "Where, and the wording it needs",
        "Files outside the edited plugin that still carry wording an edit replaced.",
    ),
}
RUNS: list[dict] = []  # cost rows for SUMMARY.md, one per headless run and model


def claude(
    prompt: str,
    model: str,
    effort: str,
    label: str,
    tools: list[str] = (),
    system: str = "",
) -> tuple[str, str, int]:
    """One headless run: (final text, slug of the model that actually ran, denied tool calls)."""
    cmd = [
        CLAUDE,
        "-p",
        prompt,
        "--model",
        model,
        "--effort",
        effort,
        "--output-format",
        "json",
        "--no-session-persistence",
    ]
    if tools:
        cmd += ["--allowedTools", *tools]
    if system:
        cmd += ["--append-system-prompt", system]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", cwd=REPO)
    try:
        out = json.loads(r.stdout)
    except json.JSONDecodeError:
        raise RuntimeError(
            f"claude exited {r.returncode}: {(r.stderr or r.stdout).strip()[:500]}"
        )
    usage = out.get("modelUsage") or {model: {}}
    # Helper calls and subagents are in modelUsage too, and can write more than the run's own model.
    # Only when no entry carries the name passed did the CLI fall back to another model.
    named = [m for m in usage if model in m] or list(usage)
    main_model = max(named, key=lambda m: usage[m].get("outputTokens", 0))
    slugs = {
        m: u.get("canonicalModel", m).removeprefix("claude-") for m, u in usage.items()
    }
    helpers = sum(u.get("costUSD", 0) for m, u in usage.items() if m != main_model)
    for m, u in usage.items():
        main = m == main_model
        RUNS.append(
            {
                "label": f"{label} ({slugs[m]})" if len(usage) > 1 else label,
                "turns": out.get("num_turns", 0) if main else 0,
                # The main row takes the rest, so the rows always add up to the reported total.
                "cost": out.get("total_cost_usd", 0) - helpers
                if main
                else u.get("costUSD", 0),
                **{
                    k: u.get(k, 0)
                    for k in (
                        "inputTokens",
                        "outputTokens",
                        "cacheReadInputTokens",
                        "cacheCreationInputTokens",
                    )
                },
            }
        )
    if out.get("is_error"):
        raise RuntimeError(
            f"claude run failed: {out.get('result') or out.get('subtype')}"
        )
    # `result` is the last turn only. When background work starts another turn, the answer before it
    # is in `earlier_results` (Claude Code v2.1.353+).
    answers = [*out.get("earlier_results", []), out.get("result", "")]
    text = "\n\n".join(a.strip() for a in answers)
    return text, slugs[main_model], len(out.get("permission_denials", []))


def render(template: str, **values: str) -> str:
    return (PROMPTS / template).read_text(encoding="utf-8").format(**values)


Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class _Strict(BaseModel):
    # The reply's keys are the field names with hyphens.
    model_config = ConfigDict(
        extra="forbid", alias_generator=lambda name: name.replace("_", "-")
    )


class Change(_Strict):
    where: Text
    why: Text
    before: str
    after: str


class KeptChange(Change):
    rule: Literal["1", "2", "3", "4"]


class OwnerItem(_Strict):
    status: Literal["applied", "not applied"]
    where: Text
    item: Text
    detail: Text


class Copy(_Strict):
    where: Text
    old: Text
    new: str


# The YAML block each edit prompt asks for. The example in that prompt is its other half.
class SharedReply(_Strict):
    """edit-shared-files.md"""

    kept_changes: list[KeptChange]
    items_left_to_the_owner: list[OwnerItem]
    copies_to_update: list[Copy]


class PinnedReply(_Strict):
    """edit-pinned-files.md"""

    proposed_edits: list[Change]
    copies_to_update: list[Copy]


Reply = SharedReply | PinnedReply


class ReplyLoader(yaml.BaseLoader):
    """Every value stays text, and a key given twice is an error, because YAML would drop one."""

    def construct_mapping(self, node, deep=False):
        keys = [str(k.value) for k, _ in node.value]
        if twice := {k for k in keys if keys.count(k) > 1}:
            raise yaml.YAMLError(f"{', '.join(sorted(twice))} is there twice")
        return super().construct_mapping(node, deep)


def read_reply(text: str, model: type[Reply]) -> tuple[Reply, str]:
    """The YAML block of a reply, and the text around it. ValueError when the reply has no block,
    more than one, or one that is cut off or malformed."""
    blocks = list(
        re.finditer(r"^(`{3,})ya?ml[ \t]*\n(.*?)^\1[ \t]*$", text, re.M | re.S)
    )
    if len(blocks) != 1:
        raise ValueError(f"it has {len(blocks)} closed `yaml` blocks, not one")
    if len(re.findall(r"^`{3,}ya?ml[ \t]*$", text, re.M)) > 1:
        raise ValueError("a second `yaml` block is not closed")
    try:
        reply = model.model_validate(yaml.load(blocks[0][2], ReplyLoader))
    except yaml.YAMLError as e:
        raise ValueError(f"not YAML: {e}") from e
    except ValidationError as e:
        raise ValueError(
            "; ".join(
                f"{'.'.join(map(str, err['loc'])) or '(top level)'}: {err['msg']}"
                for err in e.errors()
            )
        ) from e
    return reply, text[: blocks[0].start()] + text[blocks[0].end() :]


def one_line(text: str) -> str:
    return " ".join(text.split())


def changed_since(where: str, before: dict[str, tuple[Path, str]]) -> bool:
    """Whether a line `where` names, as `<file>:<line>` or `<file>:<first>-<last>`, is gone from its
    file. `before` holds each file's path and earlier text by the names `where` can use. A line that
    only moved is not gone."""
    # less-code: text added beside an unchanged line is not seen; diff the file if that matters
    for name, first, last in re.findall(r"([^\s`:]+):(\d+)(?:-(\d+))?", where):
        if name in before:
            path, text = before[name]
            old, new = text.splitlines(), path.read_text(encoding="utf-8").splitlines()
            named = old[max(int(first) - 1, 0) : int(last or first)]
            if any(s.strip() and new.count(s) < old.count(s) for s in named):
                return True
    return False


def reply_markdown(
    text: str,
    stem: str,
    applied: bool,
    pinned_file: str = "",
    before: dict[str, tuple[Path, str]] = {},
) -> str:
    """The reply of a shared-files run, or of the run on `pinned_file`, as the report shows it,
    under the headings `listed` reads. One that cannot be read is kept as received, after a warning
    row for each list it should hold. An open item left to the owner whose line changed since
    `before` gets the status CHANGED."""
    # A pinned file's reply stands under that file's own `##` heading.
    level = "###" if pinned_file else "##"
    try:
        reply, around = read_reply(text, PinnedReply if pinned_file else SharedReply)
    except ValueError as e:
        source = f"reply for `{pinned_file}`" if pinned_file else "shared-files reply"
        warning = (
            f"- **WARNING:** the {source} in {stem}.md could not be read "
            f"({one_line(str(e))[:300]}). Read that report."
        )
        owner = (
            " An item left to you may have been applied: look through this plugin's diff."
            if applied
            else ""
        )
        sections = [] if pinned_file else [(OWNER, warning + owner)]
        sections += [(COPIES, warning), ("Reply as received", text)]
        return "\n\n".join(f"{level} {heading}\n\n{body}" for heading, body in sections)
    shared = isinstance(reply, SharedReply)
    changes = [
        # The wording is indented, because at column 0 a line of it could read as a heading.
        f"{level}# {one_line(c.where)}\n\n"
        f"{f'Rule {c.rule}. ' if shared else ''}{one_line(c.why)}\n\n"
        f"Before:\n\n{indent(c.before.rstrip() or '(nothing)', '    ')}\n\n"
        f"After:\n\n{indent(c.after.rstrip() or '(nothing)', '    ')}"
        for c in (reply.kept_changes if shared else reply.proposed_edits)
    ]
    copies = [
        f"- `{one_line(c.where)}`. Old: {one_line(c.old)}. New: {one_line(c.new) or '(nothing)'}"
        for c in reply.copies_to_update
    ]
    sections = [
        (
            "Kept changes" if shared else "Proposed edits",
            "\n\n".join(changes) or "None.",
        )
    ]
    if shared:
        items = [
            f"- {CHANGED if i.status == 'not applied' and changed_since(i.where, before) else i.status}"
            f": `{one_line(i.where)}`, {one_line(i.item)}. {one_line(i.detail)}"
            for i in reply.items_left_to_the_owner
        ]
        sections.append((OWNER, "\n".join(items) or "None."))
    sections.append((COPIES, "\n".join(copies) or "None."))
    if around.strip():
        sections.append(("Text around the YAML block", around.strip()))
    return "\n\n".join(f"{level} {heading}\n\n{body}" for heading, body in sections)


def require_list(text: str, start: str, applied: bool) -> None:
    """Applied edits whose reply does not list them would land with nothing to review them by.
    `start` opens the line the list begins with."""
    if applied and not any(line.startswith(start) for line in text.splitlines()):
        raise RuntimeError(
            f"edits may be applied, but the reply has no list of them (`{start}`): "
            "check the plugin's diff, or revert it and audit the plugin again with --plugins"
        )


def listed(report: Path, heading: str) -> list[str]:
    """The bullets under every `heading` of a report, one line each, after any text before them.
    A warning is added for a section that has no bullet and says more than `None.`, or that also
    holds a numbered list, another bullet mark or a table, which are not read."""
    text = report.read_text(encoding="utf-8")
    # A section ends at the other list's heading, or at one of its own level or a higher one.
    sections = re.findall(
        rf"^(#{{2,3}}) {heading}[ \t]*\n(.*?)"
        rf"(?=^(?!\1#)#{{1,6}} |^#{{2,3}} (?:{OWNER}|{COPIES})[ \t]*$|\Z)",
        text,
        re.M | re.S,
    )
    bullet = r"^- (.*\n?(?:[ \t]+\S.*\n?|[ \t]*\n)*)"
    found = []
    for _, section in sections:
        bullets = re.findall(bullet, section, re.M)
        unread = re.search(
            r"^[ \t]*(\d+[.)] |[*+] |\|)", re.sub(bullet, "", section, flags=re.M), re.M
        )
        if unread or not (bullets or re.fullmatch(r"\s*None\.?\s*", section)):
            bullets.append(
                f"**WARNING:** the list under this heading in {report.name} could not be "
                "read in full. Read the report."
            )
        found += bullets
    return list(dict.fromkeys(" ".join(b.split()) for b in found))


def guide_list(slugs: list[str]) -> str:
    return "\n".join(f"- {detect.guide_url(s)}" for s in slugs)


def load_config() -> dict:
    """config.yaml. A value a later run would fail on ends the run here, before any billed call."""
    cfg = detect.load_yaml(CONFIG, CONFIG.name)
    cfg = cfg if isinstance(cfg, dict) else {}
    for pair in PAIRS:
        values = cfg.get(pair)
        values = values if isinstance(values, dict) else {}
        model, effort = values.get("model"), values.get("effort")
        if not (isinstance(model, str) and model.strip()):
            sys.exit(
                f"FAIL: {CONFIG.name}: {pair}.model: {model!r} is not a model name"
            )
        if effort not in EFFORTS:
            sys.exit(
                f"FAIL: {CONFIG.name}: {pair}.effort: {effort!r} is not one of "
                f"{', '.join(EFFORTS)}"
            )
    jobs = cfg.setdefault("parallel-plugins", 3)
    if type(jobs) is not int or jobs < 1:
        sys.exit(
            f"FAIL: {CONFIG.name}: parallel-plugins: {jobs!r} is not a whole number above 0"
        )
    return cfg


def free_stem(out_dir: Path, name: str) -> str:
    """The plugin's report name, numbered when an earlier audit of the day already used it."""
    stem, n = name, 1
    while (out_dir / f"{stem}.md").exists() or (out_dir / f"{stem}.doctor.md").exists():
        n += 1
        stem = f"{name}-{n}"
    return stem


def audit_plugin(state: dict, run: dict, stem: str) -> dict:
    name = state["plugin"]
    rel = state["path"]
    audited = state["audited"]
    pdir = REPO / rel
    audit = detect.load_audit(pdir)
    local = detect.is_repo_skills(pdir)
    apply = run["apply"] and not local
    applied = "yes" if apply else "no"
    if local:
        applied += ", edits to the local skills are always made by hand"
    if apply:
        apply_note = f"Apply each kept edit with the Edit tool, editing only files under `{rel}`."
        tools = READ_TOOLS + [f"Edit(./{rel}/**)"]
    else:
        apply_note, tools = "Do not edit any file.", READ_TOOLS
    parts = [
        f"# Prompting-guide audit: {name}",
        "",
        f"- Date: {run['date']}",
        f"- claude-code {run['cc_version']}",
        f"- Edits applied: {applied}",
    ]
    denied = 0
    edited = []
    before = {}  # the pinned files as the shared-files run left them, see changed_since

    def save() -> None:
        """Report and state so far, so a later failure keeps every finished pass."""
        if before:
            # Again, because a pinned-file run may have changed a line left to the owner.
            parts[shared_at] = reply_markdown(shared_text, stem, apply, before=before)
        warning = f"- WARNING: {denied} tool call(s) were denied, so the report may be incomplete."
        lines = parts[:5] + ([warning] if denied else []) + parts[5:]
        (run["out_dir"] / f"{stem}.md").write_text(
            "\n".join(lines) + "\n", encoding="utf-8"
        )
        detect.save_audit(pdir, audit)

    # Every pinned file as it stands before its run, so a save between two runs is a whole state.
    old = {p["file"]: p for p in audit["pinned-files"]}
    audit["pinned-files"] = [
        {
            "file": p["file"],
            "runs-on": p["target"] or p["frontmatter-model"],
            **{
                k: old.get(p["file"], {}).get(k)
                for k in (
                    "edits-accepted-for",
                    "edits-proposed-for",
                    "edits-proposed-by-model",
                    "edits-proposed-by-effort",
                )
            },
        }
        for p in state["pinned"]
    ]

    guides = state["guides"]
    if guides:
        # A new model generation (a slug with no minor version, e.g. opus-6) gets the stronger
        # pair. Only the triggering slugs count, not the predecessors pulled in with them.
        new_gen = any(len(detect.version(s)[1]) == 1 for s in state["missing"])
        stronger = new_gen and not run["forced"]
        model, effort = run["pinned-files"] if stronger else run["shared-files"]
        print(f"[{name}] /doctor prompt-audit with {model}/{effort}", file=sys.stderr)
        # A global CLAUDE.md that asks for findings to be saved made /doctor write stray copies to
        # .agents_workspace/prompt-audit/. audit.py saves the reply itself.
        raw, _, _ = claude(
            f"/doctor prompt-audit {audited}",
            model,
            effort,
            f"{name} /doctor",
            system="Do not save the audit to a file. Reply with it only: the caller saves it.",
        )
        raw_path = run["out_dir"] / f"{stem}.doctor.md"
        raw_path.write_text(raw + "\n", encoding="utf-8")
        pinned = ", ".join(f"`{p['file']}`" for p in state["pinned"]) or "none"
        text, used, n = claude(
            render(
                "edit-shared-files.md",
                raw_report=raw_path.relative_to(REPO).as_posix(),
                plugin_dir=audited,
                general_page=detect.GUIDES_PAGE,
                guide_urls=guide_list(guides),
                other_guide_urls=guide_list(state["other-guides"]) or "- none",
                pinned_files=pinned,
                apply_instruction=apply_note,
            ),
            model,
            effort,
            f"{name} shared files",
            tools,
        )
        denied += n
        parts += [
            "",
            f"## Shared files checked against {', '.join(guides)}",
            "",
            f"Model: {used}, effort: {effort}. Raw output: [{raw_path.name}]({raw_path.name}).",
            "",
            reply_markdown(text, stem, apply),
        ]
        shared_text, shared_at = text, len(parts) - 1
        if apply:
            for p in state["pinned"]:
                path = pdir / p["file"]
                before[p["file"]] = before[f"{rel}/{p['file']}"] = (
                    path,
                    path.read_text(encoding="utf-8"),
                )
        checked = set(audit["shared-files-checked-against"]) | set(guides)
        audit = {
            "schema": f"{detect.STATE.NAME}/v{detect.STATE.VERSION}",
            "shared-files-checked-against": sorted(checked, key=detect.version),
            "shared-files-last-audited": run["date"],
            "shared-files-model": used,
            "shared-files-effort": effort,
            "claude-code-version": run["cc_version"],
            "pinned-files": audit["pinned-files"],
        }
        save()
        require_list(text, "kept-changes:", apply)

    for p, entry in zip(state["pinned"], audit["pinned-files"]):
        if p["stale"]:
            model, effort = run["pinned-files"]
            print(
                f"[{name}] editing {p['file']} with {model}/{effort}", file=sys.stderr
            )
            try:
                text, used, n = claude(
                    render(
                        "edit-pinned-files.md",
                        file=f"{rel}/{p['file']}",
                        target=p["target"],
                        frontmatter_model=p["frontmatter-model"],
                        edits_accepted_for=p["edits-accepted-for"] or "never",
                        guide_urls=f"- {detect.GUIDES_PAGE}\n" + guide_list(p["chain"]),
                        apply_instruction=apply_note,
                    ),
                    model,
                    effort,
                    f"{name} pinned file {p['file']}",
                    tools,
                )
            except Exception:
                save()  # the run may have edited the file before it failed
                raise
            denied += n
            entry.update(
                {
                    "edits-proposed-for": p["target"],
                    "edits-proposed-by-model": used,
                    "edits-proposed-by-effort": effort,
                }
            )
            edited.append(p["file"])
            parts += [
                "",
                f"## Pinned file: `{p['file']}` for {p['target']}",
                "",
                f"Model: {used}, effort: {effort}. Edits last accepted for: {p['edits-accepted-for'] or 'never'}.",
                "",
                reply_markdown(text, stem, apply, p["file"]),
            ]
            save()
            require_list(text, "proposed-edits:", apply)
        elif p["target"] is None:
            parts += [
                "",
                f"## Pinned file: `{p['file']}`",
                "",
                f"No prompting guide exists for `{p['frontmatter-model']}`, so no edits were proposed.",
            ]

    save()  # again, for the notes on pinned files with no guide
    v = subprocess.run(
        [CLAUDE, "plugin", "validate", audited, "--strict"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=REPO,
    )
    return {
        "plugin": name,
        "report": f"{stem}.md",
        "guides": guides,
        "edited": edited,
        "valid": v.returncode == 0,
        "validate-output": (v.stdout + v.stderr).strip(),
    }


def safe_audit(state: dict, run: dict) -> dict:
    stem = free_stem(run["out_dir"], state["plugin"])
    try:
        return audit_plugin(state, run, stem)
    # One failed plugin must not sink the others. load_audit exits on a file broken mid-run.
    except (Exception, SystemExit) as e:
        report = f"{stem}.md" if (run["out_dir"] / f"{stem}.md").exists() else None
        return {"plugin": state["plugin"], "report": report, "error": str(e)}


def earlier_rows(
    lines: list[str], first_cell: str, skip: set[str] = frozenset()
) -> list[list[str]]:
    """Body rows of the table headed by `first_cell` in an earlier same-day SUMMARY.md, minus the
    rows whose plugin (the first word of the first cell) is in `skip` and the total row."""
    rows, inside = [], False
    for line in lines:
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not line.startswith("|"):
            inside = False
        elif cells[0] == first_cell:
            inside = True
        elif inside and not cells[0].startswith("-") and cells[0] != "**all**":
            if cells[0].split()[0] not in skip:
                rows.append(cells)
    return rows


def write_summary(results: list[dict], run: dict, repo_valid: bool) -> Path:
    # A second run on the same day keeps the earlier run's rows for plugins it did not re-audit, and
    # every earlier cost row, because those runs were billed too.
    path = run["out_dir"] / "SUMMARY.md"
    earlier = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    audited = {r["plugin"] for r in results}
    applied = "yes" if run["apply"] and audited != {"repo-skills"} else "no"
    if applied == "yes" and "repo-skills" in audited:
        applied = "yes, except repo-skills"
    lines = [
        f"# Prompting-guide audit {run['date']}",
        "",
        f"claude-code {run['cc_version']}. Edits applied: {applied}.",
        "",
        "| Plugin | Report | Shared files checked against | Pinned files with proposed edits | Strict validate |",
        "| --- | --- | --- | --- | --- |",
    ]
    rows = earlier_rows(earlier, "Plugin", audited)
    for r in results:
        report = f"[{r['report']}]({r['report']})" if r["report"] else "-"
        if "error" in r:
            # One line, because a table row cannot hold a line break.
            error = " ".join(r["error"].split())[:200]
            rows.append([r["plugin"], report, "-", "-", f"ERROR: {error}"])
            continue
        rows.append(
            [
                r["plugin"],
                report,
                ", ".join(r["guides"]) or "-",
                ", ".join(r["edited"]) or "-",
                "pass" if r["valid"] else "FAIL",
            ]
        )
    lines += [f"| {' | '.join(c)} |" for c in sorted(rows)]
    lines += [
        "",
        f"`validate.py`: {'pass' if repo_valid else 'FAIL'}.",
        "",
        "## Run cost",
        "",
        "| Run | Turns | Input | Output | Cache read | Cache write | Cost (USD) |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    keys = [
        "turns",
        "inputTokens",
        "outputTokens",
        "cacheReadInputTokens",
        "cacheCreationInputTokens",
    ]
    runs = RUNS + [
        {
            "label": c[0],
            "cost": float(c[-1]),
            **{k: int(v.replace(",", "")) for k, v in zip(keys, c[1:-1])},
        }
        for c in earlier_rows(earlier, "Run")
    ]
    total = {"label": "**all**", "cost": sum(r["cost"] for r in runs)}
    total |= {k: sum(r[k] for r in runs) for k in keys}
    for r in sorted(runs, key=lambda r: r["label"]) + [total]:
        cells = [r["label"], *(f"{r[k]:,}" for k in keys), f"{r['cost']:.2f}"]
        lines.append(f"| {' | '.join(cells)} |")
    # Read from the reports, so a plugin that failed after its first run still shows its lists.
    for heading, (first, second, intro) in LISTS.items():
        rows = [
            # earlier_rows splits a `\|` in the text as a cell border: put it back.
            [c[0], " | ".join(c[1:]).replace("\\ |", "\\|")]
            for c in earlier_rows(earlier, first, audited)
        ] + [
            [r["plugin"], text.replace("|", "\\|")]
            for r in results
            if r["report"]
            for text in listed(run["out_dir"] / r["report"], heading)
        ]
        if rows:
            lines += ["", f"## {heading}", "", intro, ""]
            lines += [f"| {first} | {second} |", "| --- | --- |"]
            lines += [f"| {' | '.join(c)} |" for c in sorted(rows)]
    checklist = [
        "Keep or drop each proposed edit. Without `--apply`, apply the kept ones from the reports.",
        "For each plugin whose edits you keep: PATCH-bump `plugin.json` and `marketplace.json`, "
        "and update its `docs/PLUGIN_VERSIONS.md` row. `repo-skills` has no version.",
        "Before merging, add this PR's `CHANGELOG.md` entry under the date it was opened.",
        "For each pinned file whose edits you accept: set its `edits-accepted-for` to its "
        "`runs-on` in the plugin's `prompting-guide-audit.yaml`, then run `detect.py`, which "
        "refuses a malformed file.",
        "Optional: run `claude plugin eval` from a plugin root before merging.",
    ]
    if f"## {COPIES}" in lines:
        checklist.insert(
            1,
            "In this PR, make each change under Copies to update whose edit you keep.",
        )
    lines += ["", "## Reviewer checklist", "", *(f"- [ ] {c}" for c in checklist)]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument(
        "--plugins",
        nargs="+",
        help="audit these plugins even if not stale, as paths from the repo root, or .claude for "
        "the repo's own skills",
    )
    for pair in PAIRS:
        ap.add_argument(
            f"--{pair}-model",
            help=f"model for the {pair} runs (default: {pair} in config.yaml)",
        )
        ap.add_argument(
            f"--{pair}-effort",
            choices=EFFORTS,
            help=f"effort for the same runs (default: {pair} in config.yaml)",
        )
    ap.add_argument("--jobs", type=int, help="plugins audited in parallel")
    ap.add_argument(
        "--apply",
        action="store_true",
        help="apply proposed edits to plugin files, never to the repo's own skills",
    )
    args = ap.parse_args()

    cfg = load_config()
    known = detect.load_known()
    if not known:
        sys.exit("FAIL: known-model-guides.yaml is empty - run detect.py --write first")
    using = detect.in_use(known)
    if args.plugins:
        states = {}  # by folder, so a plugin named twice is billed once
        for path in args.plugins:
            pdir = (REPO / path.replace("\\", "/")).resolve()
            manifest = pdir / ".claude-plugin/plugin.json"
            if not (manifest.is_file() or detect.is_repo_skills(pdir)):
                sys.exit(
                    f"FAIL: no plugin at {path} (give its path from the repo root, or `.claude` "
                    "for the repo's own skills)"
                )
            # A named plugin is always re-audited against every in-use generation.
            states[pdir] = detect.plugin_state(pdir, known, using, force=True)
        states = list(states.values())
    else:
        states = detect.stale_plugins(known)
    if not states:
        print("Nothing stale.")
        return 0

    version = subprocess.run(
        [CLAUDE, "--version"], capture_output=True, text=True
    ).stdout.split()
    today = datetime.date.today()
    run = {
        "date": today,
        "cc_version": version[0] if version else "unknown",
        "apply": args.apply,
        "forced": bool(args.shared_files_model or args.shared_files_effort),
        "shared-files": (
            args.shared_files_model or cfg["shared-files"]["model"],
            args.shared_files_effort or cfg["shared-files"]["effort"],
        ),
        "pinned-files": (
            args.pinned_files_model or cfg["pinned-files"]["model"],
            args.pinned_files_effort or cfg["pinned-files"]["effort"],
        ),
        "out_dir": REPO
        / ".agents_workspace"
        / "product"
        / "audit"
        / "prompting-guide"
        / today.isoformat(),
    }
    run["out_dir"].mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(args.jobs or cfg["parallel-plugins"]) as pool:
        results = list(pool.map(lambda s: safe_audit(s, run), states))
    repo_valid = (
        subprocess.run(
            [sys.executable, "tools/validate-plugins/validate.py"], cwd=REPO
        ).returncode
        == 0
    )
    print(
        f"Summary: {write_summary(results, run, repo_valid).relative_to(REPO).as_posix()}"
    )
    ok = repo_valid and all(r.get("valid") for r in results)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
