# /// script
# requires-python = ">=3.10"
# dependencies = ["pydantic>=2,<3", "pyyaml>=6,<7"]
# ///
"""Render the HTML page of a competitor-report/v2 YAML or a competitor-comparison/v1 Markdown file.

    uv run --script render-page.py <slug>.yaml [--theme <name>]
    uv run --script render-page.py comparison.md [--theme <name>]

Writes the `.html` beside the file. The `<head>` and its CSS come from
`../assets/report-page.html`, and the body follows that template's COMPETITOR-ONLY blocks for a
report and its COMPARISON-ONLY blocks for a comparison, whose tables are checked first.
`--theme` defaults to the one `.css` in the file's `themes/` folder, else `meridian`.

Then it rebuilds every other page of the folder from its own source, in the theme the page has, so
all of them link the new one. A page it cannot rebuild stays as it was, named in a line on stdout,
and the exit code stays 0.

Exit codes, as artifact.py: 0 written, 1 errors as `<path>: <where>: <error>` lines, 2 any other
failure, 3 no model for the file's `<name>/v<N>`.
"""

from __future__ import annotations

import html
import importlib.util
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE.parent / "assets" / "report-page.html"
# The word carries Covered and Partial, so neither takes a colour of its own.
BADGE = {
    "Covered": "badge",
    "Partial": "badge badge-outline",
    "Gap": "badge badge-destructive",
    "N/A": "muted",
}
TITLE = re.compile(r"<title>(.*?)</title>", re.S)
THEME = re.compile(r'href="themes/([^"]+)\.css"')
SENTENCE = re.compile(r"\. (?=[A-Z])")

# The fixed parts of competitor-comparison/v1.
GLANCE, INVENTORY, SCORES = "At a glance", "Inventory by capability", "Scores"
COMPARE = (GLANCE, INVENTORY, SCORES)
STRONGEST = "Where each one is strongest"
GLANCE_ROWS = (
    "One-line pitch",
    "Organizing principle",
    "Unit of install",
    "Components (counts)",
    "Invocation / trigger",
    "Quality gate",
    "Versioning",
)
PANEL_COLUMNS = 6  # competitors per panel, the most that fits the page beside ours
SCORE = re.compile(r"\?$|[1-5] — \S")
RULE = re.compile(r":?-+:?$")
LIST_ITEM = re.compile(r"\s*([-*]|\d+\.)\s+(.*)")
COMMENT_LINE = re.compile(r"<!--.*-->$")
MD_TOKEN = re.compile(
    r"(`+)(?P<code>.+?)\1(?!`)"
    r"|\\(?P<char>[!-/:-@\[-`{-~])"
    r"|\[(?P<label>[^\]]+)\]\((?P<url>(?:[^()\s]|\([^()\s]*\))+)\)"
)
# Competitor text reaches the page, so a link is relative or http(s), never another scheme.
SAFE_URL = re.compile(r"https?://|[\w.#][\w./#-]*$")


def load_artifact():
    spec = importlib.util.spec_from_file_location("artifact", HERE / "artifact.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def inline(text: str) -> str:
    """Escape a value, then turn its Markdown code spans and bold into HTML."""
    out = html.escape(text, quote=False)
    out = re.sub(
        r"``\s?(.+?)\s?``|`([^`]+)`", lambda m: f"<code>{m[1] or m[2]}</code>", out
    )
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)


def paras(block: str | None) -> str:
    if not block:
        return ""
    return "".join(
        f"<p>{inline(p.strip())}</p>" for p in re.split(r"\n\s*\n", block.strip())
    )


def covers(text: str, names: list[str]) -> str:
    if not names:
        return inline(text)
    codes = [f"<code>{html.escape(n, quote=False)}</code>" for n in names]
    joined = (
        codes[0] if len(codes) == 1 else ", ".join(codes[:-1]) + " and " + codes[-1]
    )
    return f"{inline(text)} Covers {joined}."


def card(strong: str, span: str, detail: str) -> str:
    return (
        f'<details class="x"><summary><strong>{inline(strong)}</strong><span>{inline(span)}</span>'
        f'</summary><div class="more"><p>{detail}</p></div></details>'
    )


def column(cls: str, title: str, hint: str, cards: list[str]) -> str:
    items = "\n          ".join(cards) or '<p class="muted">None</p>'
    return (
        f'      <div class="col {cls}">\n        <h3>{title}</h3><p class="muted">{hint}</p>\n'
        f'        <div class="items">\n          {items}\n        </div>\n      </div>'
    )


def label(page: Path) -> str:
    if page.name == "comparison.html":
        return "Comparison"
    m = TITLE.search(page.read_text(encoding="utf-8", errors="replace"))
    if not m:
        return page.stem
    title = html.unescape(m[1]).strip()
    if " · " in title:
        return title.split(" · ", 1)[0]
    return title.removeprefix("Competitor analysis: ")


def nav(folder: Path, own: Path, name: str) -> str:
    pages = {p.name: label(p) for p in folder.glob("*.html") if p.name != own.name}
    pages[own.name] = name
    first = ["comparison.html"] if "comparison.html" in pages else []
    rest = sorted((n for n in pages if n not in first), key=lambda n: pages[n].lower())
    links = []
    for n in first + rest:
        cur = ' aria-current="page"' if n == own.name else ""
        links.append(
            f'<a href="{html.escape(n)}"{cur}>{html.escape(pages[n], quote=False)}</a>'
        )
    return "\n    ".join(links)


def body(doc, legend: str, navlinks: str) -> str:
    t, f = doc.take, doc.fields
    rows = [r for g in doc.coverage for r in g.rows]
    tally = {k: sum(r.rating == k for r in rows) for k in BADGE}
    groups = doc.inventory.groups
    top = [g for g in groups if g.count > 0][:2]
    facts = [(str(g.count), g.group.lower()) for g in top]
    facts.append((str(tally["Partial"] + tally["Gap"]), "partial or gap"))
    facts_html = "\n      ".join(
        f'<div><span class="numeric">{v}</span><span class="muted">{html.escape(k)}</span></div>'
        for v, k in facts
    )

    adopt = [card(r.idea, r.lands_in, covers(r.why, r.covers)) for r in t.adopt_now]
    build = [
        card(r.idea, r.lands_in, covers(f"{r.why} Effort {r.effort}.", r.covers))
        for r in t.build
    ]
    skip = [
        card(
            r.idea,
            SENTENCE.split(r.why_not, 1)[0].rstrip("."),
            covers(r.why_not, r.covers),
        )
        for r in t.skip
    ]
    steps = "\n      ".join(f"<div>{inline(s)}</div>" for s in doc.how_it_works)
    wows = (
        "\n      ".join(
            f'<details class="x"><summary><span class="n">{n:02d}</span><h3>{inline(o.what)}</h3>'
            f'<p>{inline(o.one_line)}</p></summary><div class="more"><p>{inline(o.how)}</p>'
            f"<p><code>{html.escape(o.evidence, quote=False)}</code></p></div></details>"
            for n, o in enumerate(doc.oh_wow, 1)
        )
        or '<p class="muted">None found.</p>'
    )

    largest = groups[0].count or 1
    bars = []
    for i, g in enumerate(groups):
        if g.count == 0:
            bars.append(
                f'<div class="inv-row"><span class="muted">{inline(g.group)}</span>'
                '<div class="bar-track"></div><span class="numeric muted">—</span></div>'
            )
            continue
        pct = max(1, round(g.count / largest * 100))
        bars.append(
            f'<div class="inv-row"><span>{inline(g.group)}</span><div class="bar-track">'
            f'<div class="bar-fill is-{i % 4 + 1}" style="width:{pct}%"></div></div>'
            f'<span class="numeric">{g.count}</span></div>'
        )
    inv_note = paras(doc.inventory.notes).replace("<p>", '<p class="muted">')

    cov_caption = (
        f"{tally['Covered']} covered, {tally['Partial']} partial, {tally['Gap']} gaps, "
        f"{tally['N/A']} N/A. {inline(legend)}"
    )
    cov_notes = paras(doc.coverage_notes).replace("<p>", '<p class="muted">')
    tables = []
    for g in doc.coverage:
        trs = "\n      ".join(
            f"<tr><td>{inline(r.component)}</td><td>{inline(r.what)}</td>"
            f'<td><span class="{BADGE[r.rating]}">{r.rating}</span></td>'
            f"<td>{inline(r.ours) if r.ours else '—'}</td></tr>"
            for r in g.rows
        )
        tables.append(
            f'    <h3 class="cov-group">{inline(g.group)} · {len(g.rows)}</h3>\n'
            '    <div class="panel"><table class="table">\n'
            f"      <tr><th>{html.escape(doc.competitor)} component</th><th>What it does</th>"
            f"<th>Ours</th><th>Our component</th></tr>\n      {trs}\n    </table></div>"
        )
    footer = " · ".join(
        inline(s)
        for s in (
            doc.source,
            f"{f.version}, {f.version_from}",
            f.license,
            f.author,
            f"{f.read}, analysed {doc.analysed.isoformat()}",
        )
    )
    total = sum(g.count for g in groups)
    bars_html = "\n      ".join(bars)
    tables_html = "\n\n".join(tables)
    return f"""<body>
<header class="topbar"><div class="topbar-in">
  <span class="eyebrow">Competitor analysis</span>
  <nav aria-label="Reports">
    {navlinks}
  </nav>
</div></header>

<main>
  <div class="hero">
    <div>
      <span class="eyebrow">Competitor</span>
      <h1>{html.escape(doc.competitor)}</h1>
      <p class="lead">{inline(doc.summary)} <strong>{inline(doc.verdict)}</strong></p>
    </div>
    <div class="facts">
      {facts_html}
    </div>
  </div>

  <section>
    <div class="sec-head"><span class="eyebrow">Decision</span><h2>What we take</h2><p class="muted">Open a card for where it lands and why.</p></div>
    <div class="board">
{column("now", "Adopt now", "Effort S.", adopt)}
{column("later", "Build", "Effort M or L.", build)}
{column("skip", "Skip", "Not for us, with the reason.", skip)}
    </div>
  </section>

  <section>
    <div class="sec-head"><span class="eyebrow">How it works</span><h2>From first step to result</h2></div>
    <div class="steps">
      {steps}
    </div>
  </section>

  <section>
    <div class="sec-head"><span class="eyebrow">Oh wow · {len(doc.oh_wow)}</span><h2>Mechanisms worth knowing</h2><p class="muted">Open a card for how it works and where it lives.</p></div>
    <div class="cards">
      {wows}
    </div>
  </section>

  <section>
    <div class="sec-head"><span class="eyebrow">Inventory · {total:,} components</span><h2>What it ships</h2>{inv_note}</div>
    <div class="inv">
      {bars_html}
    </div>
  </section>

  <section>
    <div class="sec-head"><span class="eyebrow">Coverage · {len(rows)} components</span><h2>What they ship against what we ship</h2><p class="muted">{cov_caption}</p>{cov_notes}</div>

{tables_html}
  </section>

  <p class="muted source">{footer}</p>
</main>
</body>
</html>
"""


def md(text: str) -> str:
    """Escape one Markdown paragraph or cell, then turn its inline syntax into HTML."""
    kept: list[str] = []

    def keep(m: re.Match) -> str:
        if m["code"]:
            piece = f"<code>{html.escape(m['code'].strip(), quote=False)}</code>"
        elif m["char"]:
            piece = html.escape(m["char"], quote=False)
        elif SAFE_URL.match(m["url"]):
            piece = f'<a href="{html.escape(m["url"])}">{md(m["label"])}</a>'
        else:
            piece = md(m["label"])
        kept.append(piece)
        return f"\0{len(kept) - 1}\0"

    out = html.escape(MD_TOKEN.sub(keep, text.replace("\0", "")), quote=False)
    out = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"\*(\S(?:[^*]*[^\s*])?)\*", r"<em>\1</em>", out)
    return re.sub(r"\0(\d+)\0", lambda m: kept[int(m[1])], out)


def cells(line: str) -> list[str]:
    inner = line.strip().removeprefix("|").removesuffix("|")
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", inner)]


def blocks(lines: list[str]) -> list[tuple[str, list]]:
    """Split a section into ("p" | "h3" | "ul" | "ol" | "table", its lines, items or rows)."""
    found: list[tuple[str, list]] = []
    open_block = False  # whether the next plain line continues the last block
    for line in lines:
        text = line.strip()
        item = LIST_ITEM.match(line)
        if not text or COMMENT_LINE.match(text):
            open_block = False
        elif text.startswith(("```", "~~~")):
            raise ValueError("a code block cannot be rendered, use tables and text")
        elif text.startswith("|"):
            if not (open_block and found[-1][0] == "table"):
                found.append(("table", []))
            found[-1][1].append(cells(text))
            open_block = True
        elif text.startswith("###"):
            found.append(("h3", [text.lstrip("#").strip()]))
            open_block = False
        elif item:
            kind = "ol" if item[1][0].isdigit() else "ul"
            if not (found and found[-1][0] == kind):
                found.append((kind, []))
            found[-1][1].append(item[2])
            open_block = True
        elif open_block and found[-1][0] in ("p", "ul", "ol"):
            found[-1][1][-1] += " " + text
        else:
            found.append(("p", [text]))
            open_block = True
    return found


def panel(rows: list[list[str]]) -> str:
    lines = [
        "<tr>" + "".join(f"<{tag}>{md(c)}</{tag}>" for c in r) + "</tr>"
        for tag, r in zip(["th"] + ["td"] * len(rows), rows)
    ]
    body = "\n      ".join(lines)
    return f'    <div class="panel"><table class="table">\n      {body}\n    </table></div>'


def panels(rows: list[list[str]]) -> str:
    """One panel, or several with our column (the last) in each, so a wide table fits the page."""
    theirs = len(rows[0]) - 2
    count = max(1, math.ceil(theirs / PANEL_COLUMNS))
    if count == 1:
        return panel(rows)
    size = math.ceil(theirs / count)
    out = []
    for at in range(1, theirs + 1, size):
        end = min(at + size, theirs + 1)
        first, last = (md(rows[0][i].strip("*")) for i in (at, end - 1))
        out.append(f'    <h3 class="cov-group">{first} to {last}</h3>')
        out.append(panel([[r[0], *r[at:end], r[-1]] for r in rows]))
    return "\n".join(out)


def plain(block: tuple[str, list]) -> str:
    kind, parts = block
    if kind == "table":
        return panel(parts)
    if kind in ("ul", "ol"):
        return (
            f"    <{kind}>" + "".join(f"<li>{md(p)}</li>" for p in parts) + f"</{kind}>"
        )
    css = ' class="cov-group"' if kind == "h3" else ' class="muted"'
    return f"    <{kind}{css}>{md(parts[0])}</{kind}>"


def read_comparison(meta: dict, text: str) -> tuple[list[str], dict]:
    """Return (errors, {title, detail, snapshot, theirs, sections}) of a comparison's Markdown."""
    errors: list[str] = []
    names = meta.get("competitors")
    if not isinstance(names, list) or not names:
        errors.append("competitors: list at least one report slug")
        names = []
    if not meta.get("snapshot"):
        errors.append("snapshot: missing")
    title, *rest = re.split(r"^## +", text, flags=re.M)
    head = title.strip().split("\n", 1)
    if not head[0].startswith("# Comparison: "):
        errors.append("the body must open with '# Comparison: <A> vs <ours>'")
    raw = [("detail", head[1] if len(head) > 1 else "")]
    raw += [(s.split("\n", 1)[0].strip(), s.partition("\n")[2]) for s in rest]
    sections: dict[str, list[tuple[str, list]]] = {}
    for name, part in raw:
        if name in sections:
            errors.append(f"{name}: the section is there twice")
        try:
            sections[name] = blocks(part.splitlines())
        except ValueError as e:
            errors.append(f"{name}: {e}")
            sections[name] = []

    tables = {}
    for name, width in (*((n, len(names) + 2) for n in COMPARE), (STRONGEST, 3)):
        if name not in sections:
            errors.append(f"{name}: the section is missing")
            continue
        found = [rows for kind, rows in sections[name] if kind == "table"]
        if len(found) != 1 or len(found[0]) < 3:
            errors.append(f"{name}: needs one table with a header and at least one row")
            continue
        rows = found[0]
        if not all(RULE.match(c) for c in rows[1]):
            errors.append(f"{name}: no | --- | line under the table header")
            continue
        del rows[1]
        for r in rows if names else ():
            if len(r) != width:
                errors.append(f"{name}: row '{r[0]}' has {len(r)} cells, not {width}")
        tables[name] = rows
    if "Positioning in one line" not in sections:
        errors.append("Positioning in one line: the section is missing")

    first = {name: [r[0] for r in rows[1:]] for name, rows in tables.items()}
    if GLANCE in first:
        missing = [g for g in GLANCE_ROWS if g not in first[GLANCE]]
        errors += [f"{GLANCE}: the row '{g}' is missing" for g in missing]
    if SCORES in first and INVENTORY in first and first[SCORES] != first[INVENTORY]:
        errors.append(f"{SCORES}: its rows are not the rows of '{INVENTORY}'")
    for r in tables.get(SCORES, [])[1:]:
        for c in r[1:]:
            if not SCORE.match(c):
                errors.append(
                    f"{SCORES}: {r[0]}: '{c}' is not '<1 to 5> — <evidence>' or '?'"
                )
    if names and STRONGEST in first and len(first[STRONGEST]) != len(names) + 1:
        errors.append(f"{STRONGEST}: needs one row per repo, ours included")
    return errors, {
        "title": head[0].removeprefix("# Comparison: "),
        "detail": sections.pop("detail"),
        "snapshot": meta.get("snapshot"),
        "theirs": len(names),
        "sections": sections,
    }


def comparison_body(doc: dict, navlinks: str) -> str:
    theirs, sections = doc["theirs"], doc["sections"]
    repos = doc["title"].split(" vs ")
    title = doc["title"]
    if theirs > 3:
        title = f"{theirs} competitors against {repos[-1]}"
    scored = next(len(r) - 1 for kind, r in sections[SCORES] if kind == "table")
    eyebrow = {
        GLANCE: f"{theirs + 1} repos",
        INVENTORY: f"{scored} capabilities",
        SCORES: f"{scored} capabilities",
        STRONGEST: f"{theirs + 1} repos",
    }
    lead, parts = "", []
    for name, found in sections.items():
        if name == "Positioning in one line":
            lead = "".join(
                f'<p class="lead">{md(b[0])}</p>' for kind, b in found if kind == "p"
            )
            found = [b for b in found if b[0] != "p"]
            if not found:
                continue
        inner = []
        for kind, rows in found:
            if kind == "table" and name in COMPARE:
                inner.append(panels(rows))
            elif kind == "table" and name == STRONGEST:
                cards = "\n      ".join(
                    f'<details class="x"><summary><span class="n">{md(repo)}</span>'
                    f'<h3>{md(best)}</h3></summary><div class="more"><p>'
                    f"<strong>Weakest at:</strong> {md(worst)}</p></div></details>"
                    for repo, best, worst in rows[1:]
                )
                inner.append(f'    <div class="cards">\n      {cards}\n    </div>')
            else:
                inner.append(plain((kind, rows)))
        content = "\n".join(inner)
        parts.append(
            f'  <section>\n    <div class="sec-head"><span class="eyebrow">'
            f"{eyebrow.get(name, 'Comparison')}</span><h2>{md(name)}</h2></div>\n"
            f"{content}\n  </section>"
        )
    body_html = "\n\n".join(parts)
    detail = "\n".join(plain(b) for b in doc["detail"]).replace(
        '<p class="muted">', '<p class="muted source">'
    )
    return f"""<body>
<header class="topbar"><div class="topbar-in">
  <span class="eyebrow">Competitor analysis</span>
  <nav aria-label="Reports">
    {navlinks}
  </nav>
</div></header>

<main>
  <div class="hero">
    <div>
      <span class="eyebrow">Comparison · snapshot {html.escape(str(doc["snapshot"]))}</span>
      <h1>{md(title)}</h1>
      {lead}
    </div>
    <div class="facts">
      <div><span class="numeric">{theirs}</span><span class="muted">competitors</span></div>
      <div><span class="numeric">{scored}</span><span class="muted">capabilities scored</span></div>
    </div>
  </div>

{body_html}

{detail}
</main>
</body>
</html>
"""


def load_comparison(path: Path) -> tuple[int, list[str], dict]:
    """Return (exit code, messages, comparison) for a `.md` file."""
    import yaml

    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return 1, ["no frontmatter, start from competitor-comparison.template.md"], {}
    try:
        meta = yaml.safe_load(m[1])
    except yaml.YAMLError as e:
        return 1, [f"frontmatter: {e}"], {}
    name, _, version = str(
        meta.get("schema") if isinstance(meta, dict) else ""
    ).partition("/")
    if name != "competitor-comparison":
        return 2, ["not a competitor-comparison file, a report is its .yaml"], {}
    if version != "v1":
        return 3, [f"{name}/{version} not rendered, this script knows {name}/v1"], {}
    errors, doc = read_comparison(meta, text[m.end() :])
    return (1 if errors else 0), errors, doc


def render(art, path: Path, theme: str | None) -> tuple[int, str]:
    """Write the page of one source file. Return (exit code, message), the message empty on 0."""
    comparison = path.suffix == ".md"
    if comparison:
        code, errors, doc = load_comparison(path)
        if code:
            return code, "\n".join(f"{path}: {e}" for e in errors)
    else:
        try:
            errors, mod, doc = art.validate(path)
        except art.NoModel as e:
            return 3, f"{path}: {e}"
        if errors:
            return 1, "\n".join(errors)
        if not hasattr(mod, "LEGEND"):
            return 2, f"{path}: render-page.py renders competitor-report files only"
    name = "Comparison" if comparison else doc.competitor
    folder = path.resolve().parent
    if theme is None:
        found = sorted((folder / "themes").glob("*.css"))
        theme = found[0].stem if len(found) == 1 else "meridian"
    css = folder / "themes" / f"{theme}.css"
    if not css.is_file():
        return 2, f"{css}: missing, copy the theme's theme.css there first"
    shell = TEMPLATE.read_text(encoding="utf-8")
    head = shell[shell.index("<html") : shell.index("</head>") + len("</head>")]
    head = head.replace("{{page title}}", f"{html.escape(name)} · Competitor analysis")
    head = head.replace("{{theme}}", html.escape(theme))
    page = path.with_suffix(".html")
    navlinks = nav(folder, page, name)
    if comparison:
        # A link to a report goes to its page when there is one.
        content = re.sub(
            r'<a href="([\w.-]+)\.md">',
            lambda m: (
                f'<a href="{m[1]}.html">'
                if (folder / f"{m[1]}.html").is_file()
                else m[0]
            ),
            comparison_body(doc, navlinks),
        )
    else:
        content = body(doc, mod.LEGEND, navlinks)
    art.write_atomic(page, f"<!doctype html>\n{head}\n{content}")
    return 0, ""


def rebuild_others(art, own: Path) -> None:
    """Rebuild the folder's other pages, so each links the page just written, in its own theme."""
    for page in sorted(own.parent.glob("*.html")):
        if page.name == own.name:
            continue
        suffix = ".md" if page.name == "comparison.html" else ".yaml"
        source = page.with_suffix(suffix)
        try:
            if source.is_file():
                theme = THEME.search(page.read_text(encoding="utf-8"))
                code, message = render(art, source, theme and html.unescape(theme[1]))
            else:
                code, message = 2, f"no {source.name} to build it from"
        except Exception as e:  # one broken file must not stop the rest
            code, message = 2, f"{type(e).__name__}: {e}"
        if code:
            print(f"{page.name}: not rebuilt, so its links may be old: {message}")


def main(argv: list[str]) -> int:
    theme = None
    if len(argv) == 3 and argv[1] == "--theme":
        theme = argv[2]
    elif len(argv) != 1:
        print("usage: render-page.py <slug>.yaml | comparison.md [--theme <name>]")
        return 2
    path = Path(argv[0])
    art = load_artifact()
    code, message = render(art, path, theme)
    if code:
        print(message)
    else:
        rebuild_others(art, path.resolve().with_suffix(".html"))
    return code


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main(sys.argv[1:]))
    except Exception as e:  # anything unexpected is exit 2, never an empty exit 1
        print(f"render-page.py failed: {type(e).__name__}: {e}")
        sys.exit(2)
