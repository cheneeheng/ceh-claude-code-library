# /// script
# requires-python = ">=3.10"
# dependencies = ["pydantic>=2,<3", "pyyaml>=6,<7"]
# ///
"""Print the facts of the newest saved report per area, as YAML, for write-evidence-report.

    uv run --script collect.py [product folder]

Run from the repo. The folder defaults to .agents_workspace/product. Prints `commit`, `tree`, then
the lists `suite_review`, `qa`, `performance`, `security`, `usability` and `plan`, each empty when
nothing was found. A report has `file` and `check`: `ok` with `commit`, `behind` (commits since, null when git does not
know the commit), `figures` and `open_issues`, `errors` with `errors`, or `no model`, a file to read
by hand. It writes no file and sets no status: what the facts allow to be said is the skill's step.

Exit codes: 0 printed, also when a report has errors, 2 any other failure.
"""

from __future__ import annotations

import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

import yaml
from pydantic import ValidationError

import artifact

UX_DIR = re.compile(r"^\d{8}-\d{6}-(.+)-(first-run|interface|error-messages)$")
# The lookup of test-review-schema.md: a time, an older name's session id, then the target.
SUITE = re.compile(
    r"^\d{8}-\d{6}-(?:[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}-)?(.+)$"
)
FRONT_STATUS = re.compile(r"^status:\s*[\"']?(\w+)", re.M)
# The C parser where PyYAML has it: a repo may keep hundreds of built plans.
LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *args], capture_output=True, text=True, encoding="utf-8"
    )


def behind(commit: str) -> int | None:
    r = git("rev-list", "--count", f"{commit}..HEAD")
    return int(r.stdout) if r.returncode == 0 else None


def qa_behind(doc) -> int | None:
    # The run made its fix commits and re-ran each bug after them, so they are not code that moved.
    fixes = [behind(b.fix.commit) for b in doc.bugs if b.fix]
    known = [n for n in fixes if n is not None]
    return min(known) if known else behind(doc.commit)


def suite_facts(doc):
    open_ = [f for f in doc.findings if f.status == "open"]
    figures = {"target": doc.target, "verdict": doc.rounds[-1].verdict}
    figures["open"] = dict(Counter(f.label for f in open_))
    return figures, [
        f"blocking: {f.finding}, {f.location}" for f in open_ if f.label == "blocking"
    ]


def qa_facts(doc):
    open_ = [b for b in doc.bugs if b.status == "confirmed" and not b.fix]
    figures = {
        "confirmed": sum(b.status == "confirmed" for b in doc.bugs),
        "unconfirmed": sum(b.status == "unconfirmed" for b in doc.bugs),
        "fixed": sum(b.fix is not None for b in doc.bugs),
    }
    return figures, [f"{b.id} ({b.severity}): {b.title}" for b in open_]


def perf_facts(doc):
    a = next((a for a in reversed(doc.attempts) if a.kept), doc.attempts[0])
    figures = {"metric": doc.metric, "median": a.median, "low": a.low, "high": a.high}
    return figures | {"unit": doc.unit, "machine": doc.machine}, []


def security_facts(doc):
    open_ = [f for f in doc.findings if f.severity in ("critical", "high")]
    return dict(Counter(f.severity for f in doc.findings)), [
        f"{f.severity}: {f.category} at {f.location}" for f in open_
    ]


def ux_facts(doc):
    figures = {"target": doc.target, "verdict": doc.verdict, "gate": doc.gate.text()}
    figures["findings"] = dict(Counter(f.severity for f in doc.findings))
    blockers = [f for f in doc.findings if f.severity == "Blocker"]
    return figures, [f"{f.id} (Blocker): {f.title}, {f.where}" for f in blockers]


def error_messages_facts(doc):
    figures = {"target": doc.target, "verdict": doc.verdict}
    figures |= {"harvested": doc.harvested, "already_complete": doc.already_complete}
    figures["rows"] = dict(Counter(r.severity for r in doc.rows))
    figures["applied"] = sum(r.applied for r in doc.rows)
    open_ = [r for r in doc.rows if r.severity == "Blocker" and not r.applied]
    return figures, [f"Blocker: {r.current}, {r.location}" for r in open_]


FACTS = {
    "test-review": suite_facts,
    "qa-report": qa_facts,
    "perf-report": perf_facts,
    "security-audit": security_facts,
    "first-run-review": ux_facts,
    "interface-review": ux_facts,
    "error-messages-review": error_messages_facts,
}


def report(stem: Path) -> dict | None:
    """The entry of a report given by its path without suffix, or None when there is no file."""
    path, md = stem.with_name(stem.name + ".yaml"), stem.with_name(stem.name + ".md")
    if not path.exists():
        return {"file": md.as_posix(), "check": "no model"} if md.exists() else None
    try:
        errors, mod, doc = artifact.validate(path)
    except artifact.NoModel:
        readable = md if md.exists() else path
        return {"file": readable.as_posix(), "check": "no model"}
    if errors:
        return {"file": path.as_posix(), "check": "errors", "errors": errors}
    figures, open_issues = FACTS[mod.NAME](doc)
    commit = doc.rounds[-1].commit if mod.NAME == "test-review" else doc.commit
    return {
        "file": path.as_posix(),
        "check": "ok",
        "commit": commit,
        "behind": qa_behind(doc) if mod.NAME == "qa-report" else behind(commit),
        "figures": figures,
        "open_issues": open_issues,
    }


def stems(folder: Path, pattern: str) -> list[Path]:
    """Each report matching the pattern once, whether it has a .yaml, a .md or both."""
    files = [p for p in folder.glob(pattern) if p.suffix in (".yaml", ".md")]
    return sorted({p.with_suffix("") for p in files}, key=lambda p: p.name)


def is_backup(stem: Path) -> bool:
    """True for `<metric>.v<N>.md`, kept when that report moved to `<metric>.yaml`."""
    base = re.sub(r"\.v\d+$", "", stem.name)
    if base == stem.name or stem.with_name(stem.name + ".yaml").exists():
        return False
    return stem.with_name(base + ".yaml").exists()


def newest(candidates: list[Path]) -> list[dict]:
    """The last candidate that has a report file, as a list of at most one entry."""
    return next(([e] for s in reversed(candidates) if (e := report(s))), [])


def suite_reviews(product: Path) -> list[dict]:
    groups = {}
    for stem in stems(product / "review/test", "*"):
        if m := SUITE.match(stem.name):
            groups.setdefault(m[1], []).append(stem)
    return [entry for found in groups.values() for entry in newest(found)]


def usability(product: Path) -> list[dict]:
    found, seen, groups = [], set(), {}
    for d in sorted((product / "review/ux").glob("*")):
        if m := UX_DIR.match(d.name):
            groups.setdefault(m.groups(), []).append(d)
    for (target, kind), dirs in groups.items():
        name = "ERROR_MESSAGES" if kind == "error-messages" else "UX_REVIEW"
        if entry := newest([d / name for d in dirs]):
            found += entry
            seen.add((target, name))
    # The older layout, only for a target no newer report of that file kind covers.
    for old, new in (("UX_AUDIT", "UX_REVIEW"), ("ERROR_MESSAGES", "ERROR_MESSAGES")):
        for root in ("audit/ux", "ux-audits"):
            for target in sorted((product / root).glob("*")):
                if (target.name, new) not in seen:
                    if entry := newest([r / old for r in sorted(target.glob("run-*"))]):
                        found += entry
                        seen.add((target.name, new))
    return found


def plans(product: Path) -> list[dict]:
    """Each plan `building`, and each `built` one whose Record has no Evidence entry."""
    found, model = [], artifact.load_model("plan", 2).MODEL
    for stem in stems(product / "plan", "*") + stems(product / "plans", "*"):
        path, doc = stem.with_name(stem.name + ".yaml"), None
        if path.exists():
            try:
                doc = yaml.load(path.read_text(encoding="utf-8"), Loader=LOADER)
                status, record, phases = doc["status"], doc["record"], doc["phases"]
                events = {e["event"]: e["details"] for e in record}
                done = sum(p["status"] == "done" for p in phases)
            except (yaml.YAMLError, KeyError, TypeError) as e:
                error = f"{type(e).__name__}: {e}"
                found.append(
                    {"file": path.as_posix(), "check": "errors", "errors": [error]}
                )
                continue
            entry = {"done": f"{done}/{len(phases)}", "checked": events.get("Checked")}
            evidence = "Evidence" in events
        else:
            path = stem.with_name(stem.name + ".md")
            text = path.read_text(encoding="utf-8")
            m = FRONT_STATUS.search(text)
            status, entry = m[1] if m else None, {}
            evidence = re.search(r"^- \S+ Evidence:", text, re.M)
        if status == "building" or (status == "built" and not evidence):
            found.append(
                {"file": path.as_posix()}
                | checked(doc, model)
                | {"status": status}
                | entry
            )
    return found


def checked(doc: dict | None, model) -> dict:
    """A plan's `check`, with `errors` when the model rejects it. A Markdown plan has no doc."""
    if doc is None or doc.get("schema") != "plan/v2":
        return {"check": "no model"}
    # less-code: the parsed plan against the model, without artifact.validate's search for values cut
    # at ` #`: its second and third parse took 33 s for 127 plans. The skill runs the full
    # `artifact.py check` before it edits a plan.
    try:
        model.model_validate(doc)
    except ValidationError as e:
        errors = [f"{'.'.join(map(str, x['loc']))}: {x['msg']}" for x in e.errors()]
        return {"check": "errors", "errors": errors}
    return {"check": "ok"}


def main(argv: list[str]) -> int:
    if len(argv) > 1 or argv[:1] in (["-h"], ["--help"]):
        print(__doc__)
        return 2
    product = Path(argv[0] if argv else ".agents_workspace/product")
    head, tree = git("rev-parse", "--short", "HEAD"), git("status", "--porcelain")
    if head.returncode or tree.returncode:
        print(f"collect.py failed: {(head.stderr or tree.stderr).strip()}")
        return 2
    changed = len(tree.stdout.splitlines())
    # A *-security-audit name is newer than every SECURITY_AUDIT-* name, so those go last.
    security = [
        stem
        for pattern in ("SECURITY_AUDIT-*", "*-security-audit.*")
        for stem in sorted(
            stems(product / "audit/security", pattern)
            + stems(product / "security-audit", pattern),
            key=lambda p: p.name,
        )
    ]
    perf = [s for s in stems(product / "perf", "*") if not is_backup(s)]
    out = {
        "commit": head.stdout.strip(),
        "tree": f"dirty ({changed} files)" if changed else "clean",
        "suite_review": suite_reviews(product),
        "qa": newest([d / "QA_REPORT" for d in sorted((product / "qa").glob("*"))]),
        "performance": [report(s) for s in perf],
        "security": newest(security),
        "usability": usability(product),
        "plan": plans(product),
    }
    print(yaml.safe_dump(out, sort_keys=False, allow_unicode=True, width=10**6), end="")
    return 0


if __name__ == "__main__":
    # A Windows console or pipe defaults to cp1252, which cannot print every character a report holds.
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main(sys.argv[1:]))
    except Exception as e:  # anything unexpected is exit 2, never a half-read report
        print(f"collect.py failed: {type(e).__name__}: {e}")
        sys.exit(2)
