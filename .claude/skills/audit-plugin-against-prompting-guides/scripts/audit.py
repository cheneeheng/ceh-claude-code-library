#!/usr/bin/env python3
"""Audit stale ceh-* plugins with headless Claude Code runs and record the results.

Run from anywhere:
  python .claude/skills/audit-plugin-against-prompting-guides/scripts/audit.py [--plugins plugins/standalone/ceh-a ...] [--model M --effort E] [--apply]

Per plugin, at most `parallel-plugins` plugins at a time because every run shares one rate limit:
  1. `/doctor prompt-audit <plugin>`, saved raw to <out>/<plugin>.doctor.md, where <out> is
     .agents_workspace/product/audit/model/<date>/.
  2. A filter pass that keeps general-guide fixes, defects, and model-guide changes that help
     at least one in-use model without hurting the others.
  3. A tuning pass for each stale pinned agent or skill, with the tuning model.
Then it writes <out>/<plugin>.md, updates tuning.json (never `tuned-for`), runs
`claude plugin validate <plugin> --strict`, and writes <out>/SUMMARY.md.
Plugin files are edited only with --apply.
"""

from __future__ import annotations

import argparse
import datetime
import json
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import detect

REPO = detect.REPO
CLAUDE = shutil.which("claude") or "claude"
CONFIG = detect.ASSETS / "config.json"
PROMPTS = detect.SKILL_DIR / "references"
READ_TOOLS = ["Read", "Glob", "Grep", "WebFetch(domain:platform.claude.com)"]
TUNING_KEYS = [
    "targets",
    "checked-against",
    "pinned",
    "last-audited",
    "audited-with",
    "audit-model",
    "audit-model-effort",
]


RUNS: list[dict] = []  # one cost row per headless run, for SUMMARY.md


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
    usage = out.get("modelUsage") or {}
    RUNS.append(
        {
            "label": label,
            "turns": out.get("num_turns", 0),
            "cost": out.get("total_cost_usd", 0),
            **{
                k: sum(u.get(k, 0) for u in usage.values())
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
    usage = usage or {model: {}}
    main_model = max(usage, key=lambda m: usage[m].get("outputTokens", 0))
    used = usage[main_model].get("canonicalModel", main_model).removeprefix("claude-")
    return out.get("result", "").strip(), used, len(out.get("permission_denials", []))


def render(template: str, **values: str) -> str:
    return (PROMPTS / template).read_text(encoding="utf-8").format(**values)


def guide_list(slugs: list[str]) -> str:
    return "\n".join(f"- {detect.guide_url(s)}" for s in slugs)


def audit_plugin(state: dict, run: dict) -> dict:
    name = state["plugin"]
    rel = state["path"]
    pdir = REPO / rel
    tuning = detect.load_tuning(pdir)
    if run["apply"]:
        apply_note = f"Apply each kept edit with the Edit tool, editing only files under `{rel}`."
        tools = READ_TOOLS + [f"Edit(./{rel}/**)"]
    else:
        apply_note, tools = "Do not edit any file.", READ_TOOLS
    parts = [
        f"# Model audit: {name}",
        "",
        f"- Date: {run['date']}",
        f"- {run['cc_version']}",
        f"- Edits applied: {'yes' if run['apply'] else 'no'}",
    ]
    denied = 0
    tuned = []

    guides = state["guides"]
    if guides:
        # A new model generation (a slug with no minor version, e.g. opus-6) gets the stronger
        # pair. Only the triggering slugs count, not the predecessors pulled in with them.
        new_gen = any(len(detect.version(s)[1]) == 1 for s in state["missing"])
        model, effort = run["tuning"] if new_gen and not run["forced"] else run["audit"]
        print(f"[{name}] /doctor prompt-audit with {model}/{effort}", file=sys.stderr)
        # A global CLAUDE.md that asks for findings to be saved made /doctor write stray copies to
        # .agents_workspace/prompt-audit/. audit.py saves the reply itself.
        raw, _, _ = claude(
            f"/doctor prompt-audit {rel}",
            model,
            effort,
            f"{name} /doctor",
            system="Do not save the audit to a file. Reply with it only: the caller saves it.",
        )
        raw_path = run["out_dir"] / f"{name}.doctor.md"
        raw_path.write_text(raw + "\n", encoding="utf-8")
        pinned = ", ".join(f"`{p['file']}`" for p in state["pinned"]) or "none"
        text, used, n = claude(
            render(
                "filter.md",
                raw_report=raw_path.relative_to(REPO).as_posix(),
                plugin_dir=rel,
                general_page=detect.GUIDES_PAGE,
                guide_urls=guide_list(guides),
                other_guide_urls=guide_list(state["other-guides"]) or "- none",
                pinned_files=pinned,
                apply_instruction=apply_note,
            ),
            model,
            effort,
            f"{name} filter",
            tools,
        )
        denied += n
        parts += [
            "",
            f"## Unpinned audit against {', '.join(guides)}",
            "",
            f"Audit model: {used}, effort: {effort}. Raw output: [{raw_path.name}]({raw_path.name}).",
            "",
            text,
        ]
        tuning["checked-against"] = sorted(
            set(tuning["checked-against"]) | set(guides), key=detect.version
        )
        tuning.update(
            {
                "last-audited": run["date"],
                "audited-with": run["cc_version"],
                "audit-model": used,
                "audit-model-effort": effort,
            }
        )

    old = tuning.get("pinned", {})
    tuning["pinned"] = {}
    for p in state["pinned"]:
        prev = old.get(p["file"], {})
        entry = {
            "model": p["target"] or p["frontmatter-model"],
            "tuned-for": prev.get("tuned-for"),
        }
        entry |= {
            k: prev[k]
            for k in ("proposed-for", "tuned-by-model", "tuned-by-model-effort")
            if k in prev
        }
        if p["stale"]:
            model, effort = run["tuning"]
            print(f"[{name}] tuning {p['file']} with {model}/{effort}", file=sys.stderr)
            text, used, n = claude(
                render(
                    "tune.md",
                    file=f"{rel}/{p['file']}",
                    target=p["target"],
                    frontmatter_model=p["frontmatter-model"],
                    tuned_for=p["tuned-for"] or "never",
                    guide_urls=f"- {detect.GUIDES_PAGE}\n" + guide_list(p["chain"]),
                    apply_instruction=apply_note,
                ),
                model,
                effort,
                f"{name} tune {p['file']}",
                tools,
            )
            denied += n
            entry |= {
                "proposed-for": p["target"],
                "tuned-by-model": used,
                "tuned-by-model-effort": effort,
            }
            tuned.append(p["file"])
            parts += [
                "",
                f"## Pinned tuning: `{p['file']}` for {p['target']}",
                "",
                f"Tuning model: {used}, effort: {effort}. Last tuned for: {p['tuned-for'] or 'never'}.",
                "",
                text,
            ]
        elif p["target"] is None:
            parts += [
                "",
                f"## Pinned: `{p['file']}`",
                "",
                f"No prompting guide exists for `{p['frontmatter-model']}`, so it was not tuned.",
            ]
        tuning["pinned"][p["file"]] = entry

    if denied:
        parts.insert(
            5,
            f"- WARNING: {denied} tool call(s) were denied, so the report may be incomplete.",
        )
    (run["out_dir"] / f"{name}.md").write_text(
        "\n".join(parts) + "\n", encoding="utf-8"
    )
    ordered = {k: tuning[k] for k in TUNING_KEYS if k in tuning}
    (pdir / ".claude-plugin/tuning.json").write_text(
        json.dumps(ordered, indent=2) + "\n", encoding="utf-8"
    )
    v = subprocess.run(
        [CLAUDE, "plugin", "validate", rel, "--strict"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=REPO,
    )
    return {
        "plugin": name,
        "guides": guides,
        "tuned": tuned,
        "valid": v.returncode == 0,
        "validate-output": (v.stdout + v.stderr).strip(),
    }


def safe_audit(state: dict, run: dict) -> dict:
    try:
        return audit_plugin(state, run)
    except Exception as e:  # one failed plugin must not sink the others
        return {"plugin": state["plugin"], "error": str(e)}


def earlier_rows(lines: list[str], first_cell: str, skip: set[str]) -> list[list[str]]:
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
    # A second run on the same day keeps the earlier run's rows for plugins it did not re-audit.
    path = run["out_dir"] / "SUMMARY.md"
    earlier = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    audited = {r["plugin"] for r in results}
    lines = [
        f"# Model audit {run['date']}",
        "",
        f"{run['cc_version']}. Edits applied: {'yes' if run['apply'] else 'no'}.",
        "",
        "| Plugin | Report | Guides audited | Pinned files tuned | Strict validate |",
        "| --- | --- | --- | --- | --- |",
    ]
    rows = earlier_rows(earlier, "Plugin", audited)
    for r in results:
        if "error" in r:
            rows.append([r["plugin"], "-", "-", "-", f"ERROR: {r['error'][:200]}"])
            continue
        rows.append(
            [
                r["plugin"],
                f"[{r['plugin']}.md]({r['plugin']}.md)",
                ", ".join(r["guides"]) or "-",
                ", ".join(r["tuned"]) or "-",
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
        for c in earlier_rows(earlier, "Run", audited)
    ]
    total = {"label": "**all**", "cost": sum(r["cost"] for r in runs)}
    total |= {k: sum(r[k] for r in runs) for k in keys}
    for r in sorted(runs, key=lambda r: r["label"]) + [total]:
        cells = [r["label"], *(f"{r[k]:,}" for k in keys), f"{r['cost']:.2f}"]
        lines.append(f"| {' | '.join(cells)} |")
    lines += [
        "",
        "## Reviewer checklist",
        "",
        "- Keep or drop each proposed edit. Without `--apply`, apply the kept ones from the reports.",
        "- For each plugin whose edits you keep: PATCH-bump `plugin.json` and `marketplace.json`, "
        "and update its `docs/PLUGIN_VERSIONS.md` row.",
        "- Before merging, add this PR's `CHANGELOG.md` entry under the date it was opened.",
        "- For each pinned file whose tuning you accept: set its `tuned-for` to its `model` in "
        "`tuning.json`.",
        "- Optional: run `claude plugin eval` from a plugin root before merging.",
    ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument(
        "--plugins",
        nargs="+",
        help="audit these plugins even if not stale, as paths from the repo root",
    )
    ap.add_argument("--model", help="unpinned-audit model (default from config.json)")
    ap.add_argument("--effort", help="unpinned-audit effort")
    ap.add_argument(
        "--tune-model", help="pinned-tuning model (tuning pair in config.json)"
    )
    ap.add_argument("--tune-effort", help="pinned-tuning effort")
    ap.add_argument("--jobs", type=int, help="plugins audited in parallel")
    ap.add_argument(
        "--apply", action="store_true", help="apply proposed edits to plugin files"
    )
    args = ap.parse_args()

    cfg = detect.load_json(CONFIG, {})
    known = detect.load_json(detect.KNOWN, [])
    if not known:
        sys.exit("FAIL: known-model-guides.json is empty - run detect.py --write first")
    using = detect.in_use(known)
    if args.plugins:
        states = []
        for path in args.plugins:
            pdir = (REPO / path.replace("\\", "/")).resolve()
            if not (pdir / ".claude-plugin/plugin.json").is_file():
                sys.exit(
                    f"FAIL: no plugin at {path} (give its path from the repo root)"
                )
            # A named plugin is always re-audited against every in-use generation.
            states.append(detect.plugin_state(pdir, known, using, force=True))
    else:
        states = detect.stale_plugins(known)
    if not states:
        print("Nothing stale.")
        return 0

    version = subprocess.run(
        [CLAUDE, "--version"], capture_output=True, text=True
    ).stdout.split()
    run = {
        "date": datetime.date.today().isoformat(),
        "cc_version": f"claude-code {version[0] if version else 'unknown'}",
        "apply": args.apply,
        "forced": bool(args.model or args.effort),
        "audit": (
            args.model or cfg["audit"]["model"],
            args.effort or cfg["audit"]["effort"],
        ),
        "tuning": (
            args.tune_model or cfg["tuning"]["model"],
            args.tune_effort or cfg["tuning"]["effort"],
        ),
        "out_dir": REPO
        / ".agents_workspace"
        / "product"
        / "audit"
        / "model"
        / datetime.date.today().isoformat(),
    }
    run["out_dir"].mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(args.jobs or cfg.get("parallel-plugins", 3)) as pool:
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
