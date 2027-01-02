# /// script
# requires-python = ">=3.10"
# dependencies = ["pydantic>=2,<3", "pyyaml>=6,<7"]
# ///
"""Print, as Markdown, whether a project's product documents are there, pass their format check and
agree with each other.

    uv run --script lifecycle-check.py [product folder] [--skip "<document>, ..."]

Run from the repository root. The folder defaults to .agents_workspace/product, which a new project
may not have yet: every document in it is then missing. The names `--skip` takes are those of DOCS.
It writes no file.

Exit codes: 0 printed, whatever the report says, 2 any other failure, such as a named folder that
does not exist, with one line on stderr.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import NamedTuple

# Only the standard library and artifact.py up here: the test that compares DOCS with
# docs/STRATEGY.md loads this file without pydantic and PyYAML.
import artifact


class Expected(NamedTuple):
    name: str
    stage: str
    # Under the product folder, but for the competitor reports.
    path: str
    # The `<name>` of its `schema: <name>/v<N>` line.
    format: str
    # The skill that leads to it, which the user can type.
    command: str
    # Listed in the table "The spine: handoff files" of docs/STRATEGY.md.
    handoff: bool = True


DIRECTION = "ceh-product-direction:"
DOCS = [
    Expected("competitor reports", "Shape", "<slug>.yaml", "competitor-report",
             "ceh-competitor-analysis:analyze-competitor", handoff=False),
    Expected("business plan", "Shape", "business/BUSINESS_PLAN.yaml", "business-plan",
             DIRECTION + "develop-business-plan"),
    Expected("investor deck", "Shape", "business/INVESTOR_DECK.yaml", "investor-deck",
             DIRECTION + "develop-business-plan", handoff=False),
    Expected("outreach notes", "Shape", "business/INVESTOR_OUTREACH.yaml", "investor-outreach",
             DIRECTION + "develop-business-plan", handoff=False),
    Expected("vision", "Shape", "VISION.yaml", "vision",
             DIRECTION + "write-vision-and-strategy"),
    Expected("strategy", "Shape", "STRATEGY.yaml", "strategy",
             DIRECTION + "write-vision-and-strategy"),
    Expected("prd", "Shape", "PRD.yaml", "prd",
             DIRECTION + "write-product-requirements"),
    Expected("functional architecture", "Shape", "FUNCTIONAL_ARCHITECTURE.yaml",
             "functional-architecture", DIRECTION + "write-functional-architecture"),
    Expected("build plans", "Build", "plan/<slug>.yaml", "plan",
             "ceh-build-plan:write-build-plan"),
    Expected("architecture", "Build", "ARCHITECTURE.yaml", "architecture",
             "ceh-build-plan:write-technical-design"),
    Expected("evidence", "Prove", "EVIDENCE.yaml", "evidence",
             "ceh-testing:write-evidence-report"),
]  # fmt: skip
PRODUCT = Path(".agents_workspace/product")
COMPETITORS = Path(".agents_workspace/competitor-analysis")
MAX_ERRORS = 3
MAX_FILES = 5


class Doc(NamedTuple):
    path: Path
    # ok, errors, stale, unknown version, markdown only, missing or skipped
    state: str
    errors: list[str] = []
    # The validated file, None unless it passed. A stale Markdown does not change it.
    data: dict | None = None


# The state as the reason a comparison was not run: "the PRD is invalid".
REASONS = {
    "errors": "invalid",
    "unknown version": "of an unknown version",
    "markdown only": "Markdown only",
    "missing": "missing",
    "skipped": "skipped",
}


def read(path: Path, format: str) -> Doc:
    """One YAML file, checked as `artifact.py check` does."""
    try:
        errors, mod, doc = artifact.validate(path)
        if mod and mod.NAME != format:
            found = f"{mod.NAME}/v{mod.VERSION}"
            return Doc(path, "errors", [f"its schema is {found}, not {format}"])
        if errors:
            # Each line opens with the path, which the report prints in its own form.
            lines = [" ".join(e.removeprefix(str(path)).split()) for e in errors]
            return Doc(path, "errors", [ln.lstrip(": ") for ln in lines])
        data = doc.model_dump(by_alias=True)
        md = path.with_suffix(".md")
        if md.exists() and md.read_text(encoding="utf-8") != mod.render(doc, path.name):
            return Doc(path, "stale", ["stale, its YAML changed after it"], data)
        return Doc(path, "ok", [], data)
    except artifact.NoModel as e:
        return Doc(path, "unknown version", [str(e)])
    except (OSError, UnicodeDecodeError) as e:
        return Doc(path, "errors", [f"cannot be read: {e}"])


def find(product: Path, d: Expected) -> Doc:
    """Where a document that is one file stands, not read yet: `ok` when its YAML is there."""
    name = Path(d.path)
    places = [product / name]
    if d.name in ("vision", "strategy"):
        # write-vision-and-strategy leaves a doc it finds here where it is.
        places += [Path("docs") / name, name]
    for state, suffix in (("ok", ".yaml"), ("markdown only", ".md")):
        for p in places:
            if p.with_suffix(suffix).is_file():
                return Doc(p.with_suffix(suffix), state)
    return Doc(places[0], "missing")


def newest_first(path: Path) -> tuple:
    return bool(artifact.PLAN_TIME.match(path.name)), path.name


def holds(path: Path, line: str) -> bool:
    """Whether a file is a YAML, or a Markdown with no YAML beside it and this frontmatter line."""
    if path.suffix != ".md" or path.with_suffix(".yaml").exists():
        return path.suffix == ".yaml"
    # Any Markdown may sit in these folders, in any encoding, and must not stop the check.
    text = path.read_text(encoding="utf-8", errors="replace")
    front = artifact.FRONTMATTER.match(text)
    return bool(front and re.search(line, front[1], re.M))


def plan_files(product: Path) -> list[Path]:
    """Every plan, newest first: each YAML, and each Markdown plan with no YAML beside it."""
    files = [p for f in ("plan", "plans") for p in (product / f).glob("*.*")]
    found = [p for p in files if holds(p, r"^status: *\S")]
    return sorted(found, key=newest_first, reverse=True)


def report_files() -> list[Path]:
    """Every competitor report, the older Markdown ones that have no YAML included."""
    line = r"^schema: competitor-report/v1\b"
    return sorted(p for p in COMPETITORS.glob("*.*") if holds(p, line))


def group(files: list[Doc], folder: Path) -> Doc:
    """The state of a document that is many files. It can be compared when one of them can."""
    if not files:
        return Doc(folder, "missing")
    if all(f.state == "markdown only" for f in files):
        # An older project keeps its plans in `plans/`.
        return Doc(files[0].path.parent, "markdown only")
    return Doc(folder, "ok", data={})


def parse_skip(text: str) -> tuple[set[str], list[str]]:
    """The names of DOCS in the text, and the others as typed."""
    typed = [" ".join(t.split()) for t in text.split(",") if t.strip()]
    plain = {t: " ".join(t.lower().replace("-", " ").split()) for t in typed}
    known = {d.name for d in DOCS}
    return set(plain.values()) & known, [t for t in typed if plain[t] not in known]


def the(name: str) -> str:
    return "the " + name.replace("prd", "PRD")


def title(name: str) -> str:
    return "PRD" if name == "prd" else name.capitalize()


def listed(words: list[str]) -> str:
    return " and ".join(filter(None, [", ".join(words[:-1]), words[-1]]))


def count(n: int, noun: str) -> str:
    return f"{n} {noun}" if n == 1 else f"{n} {noun}s"


def names(paths: list[Path]) -> str:
    """`: <file>, ...`, the end of a line that counts files, cut to the first ones. Plans come newest
    first, and a file with no time in its name has no known age."""
    cut = paths[:MAX_FILES]
    shown = ", ".join(f"`{p.name}`" for p in cut)
    if len(paths) <= MAX_FILES:
        return f": {shown}"
    dated = all(artifact.PLAN_TIME.match(p.name) for p in cut)
    return f", {'the five newest' if dated else 'five of them'}: {shown}"


def unread(docs: dict[str, Doc], *needed: str) -> str:
    """Why these documents cannot be compared, or '' when they all can."""
    by_reason: dict[str, list[str]] = {}
    for name in needed:
        if docs[name].data is None:
            by_reason.setdefault(REASONS[docs[name].state], []).append(name)
    return ", ".join(
        f"{listed([the(n) for n in group_])} "
        f"{'are' if len(group_) > 1 or group_[0].endswith('s') else 'is'} {reason}"
        for reason, group_ in by_reason.items()
    )


def one_bullet(lines: list[str]) -> list[str]:
    """The findings of a rule about features, as one line when there are more than five. The PRD
    lists its features in build order, so its last ones are the newest."""
    if len(lines) <= MAX_FILES:
        return lines
    newest = " ".join(lines[: -MAX_FILES - 1 : -1])
    return [f"{len(lines)} features do not match, the five newest: {newest}"]


def compare_plans(docs: dict, plans: dict[Path, Doc]) -> tuple[list[str], list[str]]:
    """Rules 1 and 2: each feature of the PRD against the plans it lists."""
    found, gaps = [], []
    if why := unread(docs, "prd"):
        return [], [f"PRD against the build plans: {why}."]
    features = docs["prd"].data["features"]
    for f in features:
        if f["status"] == "built" and not f["plans"]:
            found.append(
                f"{f['id']} {f['name']} is built in the PRD and lists no plan."
            )
    if why := unread(docs, "build plans"):
        return one_bullet(found), [f"PRD against the build plans: {why}."]
    for f in features:
        if f["status"] == "todo":
            continue
        head = f"{f['id']} {f['name']} is {f['status']} in the PRD, but"
        statuses = []
        for entry in f["plans"]:
            path = Path(entry)
            plan = plans.get(path.resolve())
            status = plan.data["status"] if plan and plan.data else None
            statuses.append(status)
            if plan is None and not (path.exists() or path.with_suffix(".md").exists()):
                found.append(f"{head} its plan `{path.name}` does not exist.")
            elif status is None:
                why = REASONS[plan.state] if plan else "outside the plan folders"
                gaps.append(
                    f"{f['id']} against its plan `{path.name}`: the plan is {why}."
                )
            elif f["status"] == "built" and status != "built":
                found.append(f"{head} its plan `{path.name}` is `{status}`.")
        if f["status"] == "planned" and set(statuses) == {"built"}:
            found.append(f"{head} all its plans are `built`.")
    return one_bullet(found), gaps


def compare_features(docs: dict) -> tuple[list[str], list[str]]:
    """Rule 3: the live features of the PRD and those of the functional architecture."""
    if why := unread(docs, "prd", "functional architecture"):
        return [], [f"PRD against the functional architecture: {why}."]
    live = {f["id"]: f["name"] for f in docs["prd"].data["features"]}
    described = {
        f["id"]: f["name"] for f in docs["functional architecture"].data["features"]
    }
    found = [
        f"{i} {name} is in the PRD and has no entry in the functional architecture."
        for i, name in live.items()
        if i not in described
    ]
    found += [
        f"{i} {name} is in the functional architecture and is no live feature of the PRD."
        for i, name in described.items()
        if i not in live
    ]
    return one_bullet(found), []


def compare_proof(docs: dict, plans: dict[Path, Doc]) -> tuple[list[str], list[str]]:
    """Rule 4: a built plan with no build check or no evidence, and an area not passed."""
    found, gaps = [], []
    if why := unread(docs, "build plans"):
        gaps.append(f"Build check and evidence of each built plan: {why}.")
    else:
        built = [p for p in plans.values() if p.data and p.data["status"] == "built"]
        for event, what in (("Checked", "build check"), ("Evidence", "evidence entry")):
            bare = [
                p.path
                for p in built
                if event not in {e["event"] for e in p.data["record"]}
            ]
            if bare:
                verb = "has" if len(bare) == 1 else "have"
                found.append(
                    f"{count(len(bare), 'built plan')} {verb} no {what}{names(bare)}."
                )
        if closed := [p.path for p in plans.values() if p.data is None]:
            gaps.append(
                f"Build check and evidence of {count(len(closed), 'plan')} that could not be"
                f" read{names(closed)}."
            )
    if why := unread(docs, "evidence"):
        gaps.append(f"Areas of the newest evidence run: {why}.")
    else:
        newest = docs["evidence"].data["runs"][0]
        found += [
            f"Evidence, run of {newest['date']}: {area} is `{a['status']}`."
            for area, a in newest["areas"].items()
            if a["status"] != "passed"
        ]
    return found, gaps


def compare_investor(docs: dict) -> tuple[list[str], list[str]]:
    """Rule 5: the investor files against the business plan as it is now."""
    files = ["investor deck", "outreach notes"]
    no_plan = docs["business plan"].data is None
    blocked = [n for n in files if no_plan or docs[n].data is None]
    gaps = []
    if blocked:
        what = listed(blocked).capitalize()
        why = unread(docs, *blocked, "business plan")
        gaps.append(f"{what} against the business plan: {why}.")
    found = []
    for name in files:
        if name in blocked:
            continue
        theirs, ours = docs[name].data, docs["business plan"].data
        # Only the deck keeps the date of the plan it was written from.
        if theirs.get("plan_updated", ours["updated"]) != ours["updated"]:
            found.append(
                f"{title(name)}: written from the business plan of {theirs['plan_updated']},"
                f" which changed on {ours['updated']}."
            )
        if theirs["pmf_gate"] != ours["pmf_gate"]:
            found.append(
                f"{title(name)}: says gate {theirs['pmf_gate']} of 8, the business plan"
                f" {ours['pmf_gate']} of 8."
            )
    return found, gaps


def disagreements(docs: dict, plans: dict[Path, Doc]) -> tuple[list[str], list[str]]:
    """Every finding, and every comparison not run with the reason."""
    parts = [
        compare_plans(docs, plans),
        compare_features(docs),
        compare_proof(docs, plans),
        compare_investor(docs),
    ]
    return [f for p in parts for f in p[0]], [g for p in parts for g in p[1]]


def cell(d: Expected, doc: Doc, files: list[Doc]) -> str:
    """The State cell of one document. `files` holds the plans or the competitor reports."""
    if doc.state in ("missing", "skipped"):
        return "**missing**" if doc.state == "missing" else "skipped"
    if doc.state == "markdown only":
        return f"Markdown only, `{doc.path.as_posix()}`"
    said = []
    if d.name == "build plans":
        statuses = Counter(f.data["status"] for f in files if f.data)
        said = [
            f"{statuses[s]} {s}"
            for s in reversed(artifact.PLAN_STATUSES)
            if statuses[s]
        ]
    elif d.name == "competitor reports":
        said = [count(len(files), "report")]
    elif d.name == "evidence" and doc.data:
        said = [f"run of {doc.data['runs'][0]['date']}"]
    elif doc.data and "status" in doc.data:
        said = [doc.data["status"]]
    if files:
        states = Counter(f.state for f in files)
        for state, word in (
            ("errors", "invalid"),
            ("stale", "with a stale Markdown"),
            ("unknown version", "of an unknown version"),
            ("markdown only", "as Markdown only"),
        ):
            if states[state]:
                said.append(f"{states[state]} {word}")
    elif doc.state == "errors":
        said.append("fails its check")
    elif doc.state == "stale":
        said.append("its Markdown is stale")
    elif doc.state == "unknown version":
        said.append("of an unknown version")
    return ", ".join(["there", *said])


def error_lines(doc: Doc) -> list[str]:
    path = doc.path.with_suffix(".md") if doc.state == "stale" else doc.path
    lines = []
    for e in doc.errors[:MAX_ERRORS]:
        where, sep, what = e.partition(": ")
        # `parts.rows.2: <error>`, but not a sentence that holds a colon.
        text = f"`{where}`: {what}" if sep and " " not in where else e
        lines.append(f"`{path.name}`: {text}")
    if (left := len(doc.errors) - MAX_ERRORS) > 0:
        lines.append(f"`{path.name}`: {left} more.")
    return lines


def not_checked(docs: dict, plans: list[Doc], reports: list[Doc]) -> list[str]:
    """The files whose format no model here could check."""
    lines = []
    for name, doc in docs.items():
        if name in ("build plans", "competitor reports"):
            continue
        if doc.state == "markdown only":
            lines.append(
                f"{title(name)}: Markdown only, so its format was not checked."
            )
        elif doc.state == "unknown version":
            lines.append(f"{title(name)}: {doc.errors[0]}.")
    for noun, files in (("build plan", plans), ("competitor report", reports)):
        if old := [f.path for f in files if f.state == "markdown only"]:
            lines.append(
                f"Format of {count(len(old), noun)} as Markdown only{names(old)}."
            )
        if odd := [f.path for f in files if f.state == "unknown version"]:
            lines.append(
                f"Format of {count(len(odd), noun)} of an unknown version{names(odd)}."
            )
    return lines


def report(
    docs: dict[str, Doc], plans: dict[Path, Doc], reports: list[Doc], unknown: list[str]
) -> str:
    """The report. Every name in `docs` is one of DOCS, in that order."""
    many = {"build plans": list(plans.values()), "competitor reports": reports}
    single = [d for name, d in docs.items() if name not in many]
    files = [*single, *plans.values(), *reports]
    failing = [f for f in files if f.state in ("errors", "stale")]
    found, gaps = disagreements(docs, plans)

    states = Counter(d.state for d in docs.values())
    total = len(docs) - states["skipped"]
    missing = states["missing"]
    unchecked = {"markdown only", "unknown version"} & {f.state for f in files}
    if missing or failing or found or unchecked:
        as_md = states["markdown only"]
        line = f"{total - missing} of {total} documents are there"
        line += f", {as_md} of them as Markdown only. " if as_md else ". "
        fail = "fails its" if len(failing) == 1 else "fail their"
        line += (
            f"{missing} missing, {count(len(failing), 'file')} {fail} format check, "
        )
        line += f"{count(len(found), 'disagreement')}."
    else:
        checked = " checked" if states["skipped"] else ""
        line = f"All {total} documents{checked} are there, pass their checks and agree."

    out = ["## Product lifecycle check", "", line, ""]
    if states["skipped"]:
        skipped = [name for name, d in docs.items() if d.state == "skipped"]
        out += [f"Skipped in this run: {', '.join(skipped)}.", ""]
    if unknown:
        what = "name, nothing skipped for it" if len(unknown) == 1 else "names, nothing skipped for them"  # fmt: skip
        typed = ", ".join(f"`{u}`" for u in unknown)
        out += [f"Unknown {what}: {typed}. Known names: {', '.join(docs)}.", ""]

    out += [
        "### 1. Is each document there?",
        "",
        "| Stage | Document | State | Command |",
    ]
    out += ["| --- | --- | --- | --- |"]
    for d in DOCS:
        doc = docs[d.name]
        command = f"`/{d.command}`" if doc.state == "missing" else ""
        state = cell(d, doc, many.get(d.name, []))
        out.append(f"| {d.stage} | {title(d.name)} | {state} | {command} |")
    if docs["prd"].data:
        prd = docs["prd"].data
        named = {Path(p).resolve() for f in [*prd["features"], *prd["replaced"]] for p in f["plans"]}  # fmt: skip
        if loose := [doc.path for key, doc in plans.items() if key not in named]:
            verb = "is" if len(loose) == 1 else "are"
            out += ["", f"{count(len(loose), 'build plan')} {verb} named by no PRD feature, which is allowed{names(loose)}."]  # fmt: skip

    errors = [ln for f in failing for ln in error_lines(f)]
    gaps += not_checked(docs, many["build plans"], reports)
    gaps.append("Posts, listings and SEO pages: they have no fixed place.")
    for heading, lines in (
        ("2. Does each pass its format check?", errors),
        ("3. Do they agree?", found),
        ("Not checked", gaps),
    ):
        out += ["", f"### {heading}", ""]
        out += [f"- {ln}" for ln in lines] or ["Nothing found."]
    return "\n".join(out)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="lifecycle-check.py")
    parser.add_argument("folder", nargs="?", type=Path)
    parser.add_argument("--skip", default="")
    args = parser.parse_args(argv)
    if args.folder and not args.folder.is_dir():
        print(f"no such folder: {args.folder}", file=sys.stderr)
        return 2
    product = args.folder or PRODUCT
    skip, unknown = parse_skip(args.skip)

    docs = {}
    for d in DOCS:
        if d.name in skip:
            docs[d.name] = Doc(product / d.path, "skipped")
        elif "<slug>" not in d.path:
            docs[d.name] = find(product, d)
        else:
            docs[d.name] = Doc(product, "missing")
    plan_paths = [] if "build plans" in skip else plan_files(product)
    report_paths = [] if "competitor reports" in skip else report_files()

    jobs = [(d.path, e.format) for e, d in zip(DOCS, docs.values()) if d.state == "ok"]
    jobs += [(p, "competitor-report") for p in report_paths if p.suffix == ".yaml"]
    results = [read(*job) for job in jobs]
    yaml_plans = [p for p in plan_paths if p.suffix == ".yaml"]
    if len(yaml_plans) > MAX_FILES:
        # A repo may keep hundreds of plans, and each takes a noticeable part of a second.
        with ProcessPoolExecutor(4) as pool:
            results += pool.map(read, yaml_plans, ["plan"] * len(yaml_plans))
    else:
        results += [read(p, "plan") for p in yaml_plans]
    checked = {d.path: d for d in results}

    docs = {name: checked.get(d.path, d) for name, d in docs.items()}
    # Keyed by the path a PRD gives for it, which is the YAML's. Still newest first.
    plans = {
        p.with_suffix(".yaml").resolve(): checked.get(p, Doc(p, "markdown only"))
        for p in plan_paths
    }
    reports = [checked.get(p, Doc(p, "markdown only")) for p in report_paths]
    if "build plans" not in skip:
        docs["build plans"] = group(list(plans.values()), product / "plan")
    if "competitor reports" not in skip:
        docs["competitor reports"] = group(reports, COMPETITORS)
    print(report(docs, plans, reports, unknown))
    return 0


if __name__ == "__main__":
    # A Windows console or pipe defaults to cp1252, which cannot print every character.
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main(sys.argv[1:]))
    except Exception as e:
        print(f"lifecycle-check.py failed: {type(e).__name__}: {e}", file=sys.stderr)
        sys.exit(2)
