# /// script
# requires-python = ">=3.10"
# dependencies = ["pydantic>=2,<3", "pyyaml>=6,<7"]
# ///
"""Check a YAML artifact against its model, render its Markdown, convert an older one, start a new
one, or list the build plans.

    uv run --script artifact.py check <file.yaml>
    uv run --script artifact.py render <file.yaml>
    uv run --script artifact.py convert <file.yaml>
    uv run --script artifact.py new <template> <path with STAMP>
    uv run --script artifact.py list [folder ...] [--status <status>]...

The model is `<name>-model.py` in a `references/` folder of this plugin, matched on the file's
`schema: <name>/v<N>` key. `check` also reports a `.md` beside the YAML that differs from its
rendering. `render` checks, then writes that `.md`. `convert` checks a file of an older version whose
model is still kept, rewrites it in the newest version with nothing dropped, and renders it. A file
already of that version is left alone. `new` prints the path with the current `YYYYMMDD-HHMMSS` in
place of STAMP, then the template's text, and creates nothing. `list` prints one tab-separated line
per plan, newest first: file, status, creation time, title. The folders default to `plan/` and the
older `plans/` in `.agents_workspace/product/`. A plan whose status is no known one is `invalid`, and
is listed whatever `--status` asks for. It checks nothing else.

Exit codes: 0 valid (and rendered or converted), printed or listed, 1 errors as
`<path>: <where>: <error>` lines, 2 any other failure, 3 no model for the file's `<name>/v<N>`.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import sys
import tempfile
import time
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
SCHEMA = re.compile(
    r"""^schema:\s*["']?([a-z0-9]+(?:-[a-z0-9]+)*)/v(\d+)["']?\s*$""", re.M
)
# A plain YAML scalar ends at ` #`, so the rest of the line is silently dropped as a comment.
COMMENT = re.compile(r"\s+#")
PLAN_STATUSES = ("draft", "ready", "building", "built")
PLAN_TIME = re.compile(r"^(\d{4})(\d\d)(\d\d)-(\d\d)(\d\d)(\d\d)-")
FRONTMATTER = re.compile(r"\A---\n(.*?)^---$", re.M | re.S)


class NoModel(Exception):
    pass


def load_model(name: str, version: int):
    for path in sorted(PLUGIN_ROOT.glob(f"**/references/{name}-model.py")):
        spec = importlib.util.spec_from_file_location(f"{name}_model", path)
        mod = importlib.util.module_from_spec(spec)
        # Registered first, so pydantic can resolve the model's string annotations.
        sys.modules[spec.name] = mod
        spec.loader.exec_module(mod)
        if model_of(mod, version):
            return mod
        raise NoModel(
            f"{name}/v{version} not checked, this plugin knows {name}/v{mod.VERSION}"
        )
    raise NoModel(f"{name}/v{version} not checked, this plugin has no {name} model")


def model_of(mod, version: int):
    """The model of one version: MODEL, one the module keeps for older files, or None."""
    if version == mod.VERSION:
        return mod.MODEL
    return getattr(mod, "OLD_MODELS", {}).get(version)


def cut_comments(text: str, node, yaml) -> list[str]:
    """Each plain scalar followed by a comment on its line: the value YAML kept is cut short."""
    lines, found, stack = text.splitlines(), [], [node]
    while stack:
        n = stack.pop()
        if isinstance(n, yaml.ScalarNode):
            rest = (
                lines[n.end_mark.line][n.end_mark.column :] if n.style is None else ""
            )
            if COMMENT.match(rest):
                found.append(
                    f"{n.end_mark.line + 1}:{n.end_mark.column + 1}: value cut at ' #', "
                    "quote it or write it as a | block"
                )
        elif isinstance(n, yaml.SequenceNode):
            stack.extend(n.value)
        elif isinstance(n, yaml.MappingNode):
            stack.extend(v for pair in n.value for v in pair)
    return sorted(found, key=lambda s: tuple(int(x) for x in s.split(":")[:2]))


def validate(path: Path):
    """Return (errors, model module, parsed artifact). Raises NoModel for an unknown version."""
    import yaml
    from pydantic import ValidationError

    text = path.read_text(encoding="utf-8")
    m = SCHEMA.search(text)
    if not m:
        return [f"{path}: no 'schema: <name>/v<N>' key"], None, None
    mod = load_model(m.group(1), int(m.group(2)))
    try:
        node = yaml.compose(text)
        data = yaml.safe_load(text)
    except yaml.YAMLError as e:
        mark = getattr(e, "problem_mark", None)
        where = f"{mark.line + 1}:{mark.column + 1}" if mark else "?"
        return [f"{path}:{where}: {getattr(e, 'problem', None) or e}"], mod, None
    errors = [f"{path}:{c}" for c in cut_comments(text, node, yaml)]
    try:
        doc = model_of(mod, int(m.group(2))).model_validate(data)
    except ValidationError as e:
        for err in e.errors():
            loc = ".".join(str(x) for x in err["loc"]) or "(top level)"
            errors.append(f"{path}: {loc}: {err['msg']}")
        doc = None
    return errors, mod, (doc if not errors else None)


def converted(path: Path, mod) -> str:
    """The text of a valid file of an older version, in the newest one: its schema line changes, and
    each value under the module's NOW_LIST key becomes a list of one. All other text stays."""
    import yaml

    text = path.read_bytes().decode("utf-8")
    rows, key = mod.NOW_LIST
    root = {k.value: v for k, v in yaml.compose(text).value}
    edits = [(root["schema"], f"{mod.NAME}/v{mod.VERSION}")]
    for row in root[rows].value:
        for k, v in row.value:
            if k.value == key:
                notes = [] if v.tag.endswith(":null") else [v.value]
                edits.append((v, json.dumps(notes, ensure_ascii=False)))
    # From the end, so an edit never moves the place of the next one.
    for node, new in sorted(edits, key=lambda e: e[0].start_mark.index, reverse=True):
        start, end = node.start_mark.index, node.end_mark.index
        old = text[start:end]
        # A block value ends after its line break, and a key with no value has no space after it.
        new = new + old[len(old.rstrip()) :] if old else f" {new}"
        text = text[:start] + new + text[end:]
    # A result the model refuses raises here, before anything is written.
    mod.MODEL.model_validate(yaml.safe_load(text))
    return text


def write_atomic(path: Path, text: str) -> None:
    # The hook and the skill both render after a write, often at once. An unchanged file is left
    # alone, so the second render touches nothing. On Windows the read is refused while another
    # render renames over the file, and a missing file cannot be read: both go on to the write.
    try:
        if path.read_text(encoding="utf-8") == text:
            return
    except OSError:
        pass
    # A temp file in the same folder, then a rename: a parallel render never leaves half a file.
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        # Windows refuses the rename while another process has the target open: retry briefly.
        for attempt in range(10):
            try:
                os.replace(tmp, path)
                return
            except PermissionError:
                if attempt == 9:
                    raise
                time.sleep(0.1)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def plan_row(path: Path) -> tuple[str, str, str, str] | None:
    """A plan's file, status, creation time and title, or None when the file is no plan."""
    import yaml

    text = path.read_text(encoding="utf-8")
    if path.suffix == ".md":
        front = FRONTMATTER.match(text)
        if path.with_suffix(".yaml").exists() or not front:
            return None
        text = front[1]
    elif not (m := SCHEMA.search(text)) or m[1] != "plan":
        return None

    # less-code: a key is read from its own line, unparsed file and all, because parsing 100 plans
    # takes seconds. A title folded over two lines would show its first one only.
    def value(key: str) -> str:
        line = re.search(rf"^{key}:.*$", text, re.M)
        try:
            return str(yaml.load(line[0], yaml.BaseLoader)[key]) if line else ""
        except yaml.YAMLError:
            return line[0].partition(":")[2].strip()

    status = value("status")
    if path.suffix == ".md" and not status:
        return None
    t = PLAN_TIME.match(path.name)
    created = "{}-{}-{} {}:{}:{}".format(*t.groups()) if t else value("created")
    known = status if status in PLAN_STATUSES else "invalid"
    return path.as_posix(), known, created, value("title")


def list_plans(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="artifact.py list")
    parser.add_argument("folder", nargs="*", type=Path)
    parser.add_argument("--status", action="append", choices=PLAN_STATUSES)
    args = parser.parse_args(argv)
    product = Path(".agents_workspace/product")
    folders = args.folder or [
        d for d in (product / "plan", product / "plans") if d.is_dir()
    ]
    # iterdir, not glob, so a named folder that does not exist is an error.
    files = [p for d in folders for p in d.iterdir() if p.suffix in (".yaml", ".md")]
    rows = [r for p in files if (r := plan_row(p))]
    # A name with no time counts as older than any that has one.
    rows.sort(
        key=lambda r: (bool(PLAN_TIME.match(Path(r[0]).name)), r[2]), reverse=True
    )
    for row in rows:
        if not args.status or row[1] in (*args.status, "invalid"):
            print("\t".join(row))
    return 0


def new_file(argv: list[str]) -> int:
    if len(argv) != 2 or argv[1].count("STAMP") != 1:
        print("usage: artifact.py new <template> <path with STAMP once>")
        return 2
    # Read first, so a missing template prints no path to save to. Nothing is created: the Write
    # tool refuses to overwrite a file the agent has not read.
    text = Path(argv[0]).read_text(encoding="utf-8")
    print(argv[1].replace("STAMP", time.strftime("%Y%m%d-%H%M%S")))
    print(text, end="")
    return 0


def main(argv: list[str]) -> int:
    if argv[:1] == ["list"]:
        return list_plans(argv[1:])
    if argv[:1] == ["new"]:
        return new_file(argv[1:])
    if len(argv) != 2 or argv[0] not in ("check", "render", "convert"):
        print(
            "usage: artifact.py check|render|convert <file.yaml>, new <template> <path>, "
            "or list [folder ...]"
        )
        return 2
    command, path = argv[0], Path(argv[1])
    try:
        errors, mod, doc = validate(path)
    except NoModel as e:
        print(f"{path}: {e}")
        return 3
    if errors:
        print("\n".join(errors))
        return 1
    if command == "convert":
        version = f"{mod.NAME}/v{mod.VERSION}"
        if isinstance(doc, mod.MODEL):
            print(f"{path}: already {version}")
            return 0
        write_atomic(path, converted(path, mod))
        print(f"{path}: converted to {version}")
        return main(["render", str(path)])
    md = path.with_suffix(".md")
    text = mod.render(doc, path.name)
    if command == "render":
        write_atomic(md, text)
    elif md.exists() and md.read_text(encoding="utf-8") != text:
        print(f"{md}: stale, run: artifact.py render {path}")
        return 1
    return 0


if __name__ == "__main__":
    # A Windows console or pipe defaults to cp1252, which cannot print every character a plan holds.
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main(sys.argv[1:]))
    except Exception as e:  # anything unexpected is exit 2, never an empty exit 1
        print(f"artifact.py failed: {type(e).__name__}: {e}")
        sys.exit(2)
