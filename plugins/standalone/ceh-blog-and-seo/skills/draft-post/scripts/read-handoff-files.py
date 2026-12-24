# /// script
# requires-python = ">=3.10"
# dependencies = ["pydantic>=2,<3", "pyyaml>=6,<7"]
# ///
"""Check the product handoff files and print only the fields a post or a listing needs.

    uv run --script read-handoff-files.py [<product folder>]

The folder defaults to `.agents_workspace/product`. Each file is checked by the `artifact.py`
beside this script, and nothing is written. Left out on purpose: the rest of the business plan,
whose prices, targets and test results stay out of public text, and every evidence claim whose
area did not pass. A stale `.md` is no error, because the YAML is the source.

Exit codes: 0 printed, also when a file is missing or its version has no model here, which its
block says. 1 errors as `<path>: <where>: <error>` lines, and no field of any file. 2 any other
failure.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import yaml

PLAN_SECTIONS = ("target_customer", "problem", "value_proposition", "go_to_market")


class Dumper(yaml.SafeDumper):
    """Text of several lines as a `|` block, not a quoted string with escapes."""


Dumper.add_representer(
    str,
    lambda dumper, text: dumper.represent_scalar(
        "tag:yaml.org,2002:str", text, style="|" if "\n" in text else None
    ),
)


def load_artifact():
    path = Path(__file__).resolve().parent / "artifact.py"
    spec = importlib.util.spec_from_file_location("artifact", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def vision(doc: dict) -> dict:
    return {key: doc[key] for key in ("status", "identity", "vision")}


def prd(doc: dict) -> dict:
    features = [{k: f[k] for k in ("name", "user", "status")} for f in doc["features"]]
    return {"status": doc["status"], "features": features}


def business_plan(doc: dict) -> dict:
    bodies = {key: doc["sections"][key]["body"] for key in PLAN_SECTIONS}
    return {"status": doc["status"], **bodies}


def evidence(doc: dict) -> dict:
    run = doc["runs"][0]
    status = {area: found["status"] for area, found in run["areas"].items()}
    return {
        "product": doc["product"],
        **{key: run[key] for key in ("date", "sha", "tree")},
        "claims": [c for c in run["claims"] if status[c["area"]] == "passed"],
        "say_nothing_about": {a: s for a, s in status.items() if s != "passed"},
    }


FILES = {
    "VISION.yaml": vision,
    "PRD.yaml": prd,
    "business/BUSINESS_PLAN.yaml": business_plan,
    "EVIDENCE.yaml": evidence,
}


def main(argv: list[str]) -> int:
    if len(argv) > 1:
        print("usage: read-handoff-files.py [<product folder>]")
        return 2
    folder = Path(argv[0] if argv else ".agents_workspace/product")
    if not folder.is_dir():
        print(f"{folder}: no such folder")
        return 2
    artifact = load_artifact()
    errors, blocks = [], []
    for name, pick in FILES.items():
        path = folder / name
        markdown = path.with_suffix(".md")
        if not path.is_file():
            text = "not found" + (f", read {markdown}" if markdown.is_file() else "")
        else:
            try:
                found, _, doc = artifact.validate(path)
            except artifact.NoModel as e:
                found, text = [], f"{e}, read {path}"
            else:
                if not found:
                    fields = pick(doc.model_dump(mode="json", by_alias=True))
                    text = yaml.dump(
                        fields,
                        Dumper=Dumper,
                        sort_keys=False,
                        allow_unicode=True,
                        width=10**6,
                    ).rstrip()
            errors += found
        if not errors:
            blocks.append(f"## {name}\n\n{text}\n")
    print("\n".join(errors or blocks))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main(sys.argv[1:]))
    except Exception as e:  # anything unexpected is exit 2, never an empty exit 1
        print(f"read-handoff-files.py failed: {type(e).__name__}: {e}")
        sys.exit(2)
