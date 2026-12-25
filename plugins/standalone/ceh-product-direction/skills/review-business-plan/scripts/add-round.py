# /// script
# requires-python = ">=3.10"
# dependencies = ["pydantic>=2,<3", "pyyaml>=6,<7"]
# ///
"""Add one round to the saved business plan review, from the seven lens scores.

    uv run --script add-round.py <rows>.yaml [<folder>]

The rows file is the example in the skill's Output. The folder defaults to
`.agents_workspace/product/review/business-plan`. The newest review there gets the round, or a new
one is started. The script works out the total, the verdict, the next skills and the status of each
finding, checks the whole file before it writes, and renders the Markdown. A review of an older
version is converted by the round it gets. A round equal to the last one is not added again.

Exit codes: 0 saved and rendered, 1 errors as `<path>: <where>: <error>` lines with nothing
written, 2 any other failure.
"""

from __future__ import annotations

import datetime as dt
import importlib.util
import re
import sys
from pathlib import Path

import yaml
from pydantic import ValidationError

FOLDER = ".agents_workspace/product/review/business-plan"
# The Lookup rule of business-plan-review-schema.md.
NAME = re.compile(
    r"^(\d{8}-\d{6})-([0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}-)?business-plan-review\.yaml$"
)
SKILLS = {
    "Customer": "find-product-market-fit",
    "Edge": "sharpen-strategy",
    "Focus": "sharpen-strategy",
    "Money": "stress-test-unit-economics",
    "Reach": "plan-go-to-market",
    "Survival": "run-premortem",
    "Execution": "set-operating-plan",
}


def load_artifact():
    path = Path(__file__).resolve().parent / "artifact.py"
    spec = importlib.util.spec_from_file_location("artifact", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


artifact = load_artifact()
model = artifact.load_model("business-plan-review", 4)


class Rows(model._Strict):
    plan: model.Line
    product: model.Line
    path_to_test: bool
    verdict_reason: model.Line
    headline_finding: model.Line
    lenses: list[model.Lens]
    fresh_owner: model.FreshOwner
    strongest_part: model.Strongest


def problems(e: ValidationError) -> list[str]:
    return [
        f"{'.'.join(map(str, err['loc'])) or '(top level)'}: {err['msg']}"
        for err in e.errors()
    ]


def load_rows(path: Path) -> tuple[list[str], Rows | None]:
    text = path.read_text(encoding="utf-8")
    try:
        node, data = yaml.compose(text), yaml.safe_load(text)
    except yaml.YAMLError as e:
        return [f"not valid YAML: {e}"], None
    try:
        rows = Rows.model_validate(data)
    except ValidationError as e:
        return problems(e), None
    return artifact.cut_comments(text, node, yaml), rows


def make_round(rows: Rows) -> dict:
    scores = {x.lens: x.score for x in rows.lenses}
    total = sum(x.score for x in rows.lenses)
    if scores.get("Customer") == 0 and not rows.path_to_test:
        verdict = "do not build"
    elif 0 not in scores.values() and total >= 10:
        verdict = "build"
    else:
        verdict = "fix first"
    given = rows.model_dump()
    return {
        "date": dt.date.today(),
        "verdict": verdict,
        "verdict_reason": given["verdict_reason"],
        "score": total,
        "headline_finding": given["headline_finding"],
        "lenses": given["lenses"],
        "fresh_owner": given["fresh_owner"],
        "strongest_part": given["strongest_part"],
        "run_next": [
            {"skill": f"ceh-product-direction:{SKILLS[x.lens]}", "lens": x.lens}
            for x in rows.lenses
            if x.score < 2
        ],
    }


def add(doc: dict, new: dict) -> None:
    doc["rounds"].append(new)
    n = len(doc["rounds"])
    low = {x["lens"]: x["gap"] for x in new["lenses"] if x["score"] < 2}
    still_open = [f for f in doc["findings"] if f["status"] == "open"]
    for f in still_open:
        if f["lens"] not in low:
            notes = [*f.get("resolution", []), f"found fixed in round {n}"]
            f |= {"status": "fixed", "resolution": notes}
    known = {f["lens"] for f in still_open}
    # The Merge rule of the schema: a lens is one gap, so its newest fixed finding is reopened.
    fixed = {f["lens"]: f for f in doc["findings"] if f["status"] == "fixed"}
    for lens, gap in low.items():
        if lens in known:
            continue
        if f := fixed.get(lens):
            notes = [*f.get("reopened", []), f"found again in round {n}: {gap}"]
            f |= {"status": "open", "reopened": notes}
        else:
            doc["findings"].append(
                {"round": n, "lens": lens, "gap": gap, "status": "open"}
            )


def main(argv: list[str]) -> int:
    if len(argv) not in (1, 2):
        print("usage: add-round.py <rows>.yaml [<folder>]")
        return 2
    source, folder = Path(argv[0]), Path(argv[1] if len(argv) == 2 else FOLDER)
    errors, rows = load_rows(source)
    if errors:
        print("\n".join(f"{source}: {e}" for e in errors))
        return 1

    found = [p for p in folder.glob("*.yaml") if NAME.match(p.name)]
    if found:
        file = max(found, key=lambda p: NAME.match(p.name)[1])
        try:
            errors, mod, saved = artifact.validate(file)
        except artifact.NoModel as e:
            print(f"{file}: {e}: convert it as the schema's Review lifecycle says")
            return 1
        if errors:
            print("\n".join(errors))
            return 1
        text = file.read_text(encoding="utf-8")
        if not isinstance(saved, mod.MODEL):
            text = artifact.converted(file, mod)
        doc = yaml.safe_load(text)
    else:
        file = folder / f"{dt.datetime.now():%Y%m%d-%H%M%S}-business-plan-review.yaml"
        doc = {"schema": "business-plan-review/v4", "rounds": [], "findings": []}

    new = make_round(rows)
    if not doc["rounds"] or doc["rounds"][-1] != new:
        add(doc, new)
        # The header names the plan the latest round read.
        head = {"schema": doc["schema"], "plan": rows.plan, "product": rows.product}
        doc = head | {"rounds": doc["rounds"], "findings": doc["findings"]}
        try:
            model.MODEL.model_validate(doc)
        except ValidationError as e:
            print("\n".join(f"{source}: {p}" for p in problems(e)))
            return 1
        folder.mkdir(parents=True, exist_ok=True)
        text = yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=10**6)
        artifact.write_atomic(file, text)
    # The plugin's hook sees only the Edit and Write tools, so this file is rendered here.
    code = artifact.main(["render", str(file)])
    if code:
        return code
    print(f"saved: {file.as_posix()}, round {len(doc['rounds'])}")
    print(f"verdict: {new['verdict']}, {new['score']}/14")
    for x in new["run_next"]:
        print(f"next for {x['lens']}: {x['skill']}")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main(sys.argv[1:]))
    except Exception as e:  # anything unexpected is exit 2, never an empty exit 1
        print(f"add-round.py failed: {type(e).__name__}: {e}")
        sys.exit(2)
