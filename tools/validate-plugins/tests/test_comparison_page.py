import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

SCRIPT = (
    Path(__file__).resolve().parents[3]
    / "plugins/standalone/ceh-competitor-analysis/skills/compare-competitors/scripts/render-page.py"
)
# One process for every case, because each `uv run` start costs seconds on a busy Windows machine.
DRIVER = """
import contextlib, importlib.util, io, json, sys
spec = importlib.util.spec_from_file_location("render_page", sys.argv[1])
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
for line in sys.stdin:
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = mod.main(json.loads(line))
    print(json.dumps([code, out.getvalue()]), flush=True)
"""
GLANCE = (
    "One-line pitch",
    "Organizing principle",
    "Unit of install",
    "Components (counts)",
    "Invocation / trigger",
    "Quality gate",
    "Versioning",
)


def comparison(names=("alpha", "beta"), score="4 — a.md Inventory"):
    cols = [*names, "ours"]

    def table(first, rows):
        lines = [f"| {first} | " + " | ".join(f"**{c}**" for c in cols) + " |"]
        lines.append("| --- |" + " --- |" * len(cols))
        return "\n".join(lines + [f"| {r} | " + " | ".join(c) + " |" for r, c in rows])

    glance = [(g, [f"{g} of {c}" for c in cols]) for g in GLANCE]
    parts = ["`run \\| test`", "orch-\\* <b>x</b>"] + ["—"] * (len(cols) - 2)
    strong = "\n".join(f"| {c} | Speed of {c} | Size of {c} |" for c in cols)
    return f"""---
schema: competitor-comparison/v1
snapshot: 2026-12-23
competitors: [{", ".join(names)}]
---

# Comparison: {" vs ".join(cols)}

Detail per competitor: [alpha.md](alpha.md),
[site](https://example.com/a?b=1&c=2), [bad](javascript:alert(1)). Snapshot date 2026-12-23.

## At a glance

{table("", glance)}

"Skill" also covers a **playbook**.

## Inventory by capability

`—` means none.

{table("Capability", [("Review", parts)])}

## Scores

{table("Capability", [("Review", [score] * len(cols))])}

## Where each one is strongest

| Repo | Strongest at | Weakest at |
| --- | --- | --- |
{strong}

## Positioning in one line

- **alpha:** fast.
- **ours:** careful.

Alpha is faster and we check more.
"""


def report(name):
    return f"""schema: competitor-report/v2
competitor: {name}
source: https://example.com/{name}
analysed: 2026-12-23
summary: A kit.
verdict: Small.
fields:
  read: web pages
  author: Someone
  version: "1.0"
  version_from: the site
  license: MIT
  size: 1 skill
  size_command: ls
take:
  adopt_now: []
  build: []
  skip: []
how_it_works: [Install, Run, Read]
oh_wow: []
inventory:
  groups:
    - group: Skills
      count: 1
      items: review
coverage:
  - group: Skills
    rows:
      - component: review
        evidence: skills/review
        what: Reviews code
        rating: Covered
        ours: ceh-git-workflow
"""


@unittest.skipUnless(shutil.which("uv"), "needs uv")
class ComparisonPageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        needs = ["--with", "pydantic>=2,<3", "--with", "pyyaml>=6,<7"]
        cls.driver = subprocess.Popen(
            ["uv", "run", "--no-project", *needs, "python", "-c", DRIVER, str(SCRIPT)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            encoding="utf-8",
        )
        # Leaving the process closes its input, which ends its loop, and waits for it.
        cls.enterClassContext(cls.driver)

    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.dir = Path(scratch.name)
        (self.dir / "themes").mkdir()
        (self.dir / "themes/tide.css").write_text(":root{}", encoding="utf-8")
        (self.dir / "alpha.html").write_text(
            "<title>Alpha · Competitor analysis</title>", encoding="utf-8"
        )

    def run_main(self, text, name="comparison.md", *args):
        path = self.dir / name
        path.write_text(text, encoding="utf-8")
        self.driver.stdin.write(json.dumps([str(path), *args]) + "\n")
        self.driver.stdin.flush()
        return json.loads(self.driver.stdout.readline())

    def page(self, text):
        code, out = self.run_main(text)
        self.assertEqual(code, 0, out)
        return (self.dir / "comparison.html").read_text(encoding="utf-8")

    def test_page_carries_every_part_of_the_markdown(self):
        page = self.page(comparison())
        for part in (
            "<title>Comparison · Competitor analysis</title>",
            'href="themes/tide.css"',
            '<a href="comparison.html" aria-current="page">Comparison</a>',
            '<a href="alpha.html">Alpha</a>',
            "Comparison · snapshot 2026-12-23",
            "<h1>alpha vs beta vs ours</h1>",
            '<p class="lead">Alpha is faster and we check more.</p>',
            '<span class="numeric">2</span><span class="muted">competitors</span>',
            '<span class="numeric">1</span><span class="muted">capabilities scored</span>',
            "<td>Versioning of beta</td>",
            '"Skill" also covers a <strong>playbook</strong>.',
            "<code>—</code> means none.",
            "<td>4 — a.md Inventory</td>",
            '<span class="n">beta</span><h3>Speed of beta</h3>',
            "<strong>Weakest at:</strong> Size of beta",
            "<li><strong>ours:</strong> careful.</li>",
        ):
            self.assertIn(part, page)
        self.assertNotIn("{{", page)

    def test_markdown_syntax_becomes_html_and_competitor_text_stays_text(self):
        page = self.page(comparison())
        self.assertIn("<td><code>run | test</code></td>", page)
        self.assertIn("<td>orch-* &lt;b&gt;x&lt;/b&gt;</td>", page)
        # A report link goes to its page when there is one.
        self.assertIn('<a href="alpha.html">alpha.md</a>', page)
        self.assertIn('<a href="https://example.com/a?b=1&amp;c=2">site</a>', page)
        self.assertNotIn('href="javascript', page)

    def test_wide_table_splits_with_our_column_in_each_panel(self):
        names = [f"c{i}" for i in range(1, 8)]
        page = self.page(comparison(names))
        # Seven competitors in two panels, for each of the three tables.
        self.assertEqual(page.count("<th><strong>ours</strong></th>"), 6)
        self.assertEqual(page.count("<th><strong>c7</strong></th>"), 3)
        self.assertIn('<h3 class="cov-group">c1 to c4</h3>', page)
        self.assertIn("<h1>7 competitors against ours</h1>", page)

    def test_extra_section_is_kept(self):
        page = self.page(
            comparison() + "\n## Next steps\n\n1. Adopt `x`.\n2. Skip y.\n"
        )
        self.assertIn("<h2>Next steps</h2>", page)
        self.assertIn("<ol><li>Adopt <code>x</code>.</li><li>Skip y.</li></ol>", page)

    def test_wrong_input_exits_1_names_it_and_leaves_the_old_page(self):
        good = comparison()
        page = self.dir / "comparison.html"
        page.write_text("<title>old</title>", encoding="utf-8")
        cases = {
            "frontmatter": (good.split("---\n\n", 1)[1], "frontmatter"),
            "no-competitors": (
                good.replace("[alpha, beta]", "[]"),
                "competitors",
            ),
            "no-section": (good.replace("## Scores", "## Points"), "Scores"),
            "section-twice": (good + "\n## Scores\n\nx\n", "Scores"),
            "no-title": (good.replace("# Comparison: ", "", 1), "# Comparison:"),
            "short-row": (
                good.replace(" | Versioning of beta", ""),
                "At a glance: row 'Versioning'",
            ),
            "missing-row": (
                good.replace("| Quality gate |", "| Gate |"),
                "Quality gate",
            ),
            "one-competitor-short": (
                good.replace("[alpha, beta]", "[alpha, beta, gamma]"),
                "At a glance",
            ),
            "score-6": (comparison(score="6 — a.md"), "Scores: Review"),
            "score-no-evidence": (comparison(score="4"), "Scores: Review"),
            "score-word": (comparison(score="good — a.md"), "Scores: Review"),
            "score-rows": (
                good.replace("| Review | 4", "| Security | 4"),
                "Scores",
            ),
            "repo-missing": (
                good.replace("| beta | Speed of beta | Size of beta |\n", ""),
                "Where each one is strongest",
            ),
            "fence": (good + "\n```mermaid\nx\n```\n", "code block"),
        }
        for name, (text, where) in cases.items():
            with self.subTest(name):
                code, out = self.run_main(text)
                self.assertEqual(code, 1, out)
                self.assertIn(where, out)
                self.assertIn("comparison.md: ", out)
                self.assertIn("old", page.read_text(encoding="utf-8"))

    def read(self, name):
        return (self.dir / name).read_text(encoding="utf-8")

    def test_earlier_pages_link_a_page_rendered_later(self):
        self.page(comparison())
        self.assertEqual(self.run_main(report("Gamma"), "gamma.yaml")[0], 0)
        code, out = self.run_main(report("Beta"), "beta.yaml")
        self.assertEqual(code, 0, out)
        link = '<a href="beta.html">Beta</a>'
        self.assertIn(link, self.read("gamma.html"))
        self.assertIn(
            '<a href="gamma.html" aria-current="page">Gamma</a>',
            self.read("gamma.html"),
        )
        self.assertIn(link, self.read("comparison.html"))

    def test_comparison_links_a_report_page_built_after_it(self):
        text = comparison().replace("[alpha.md](alpha.md)", "[beta.md](beta.md)")
        self.assertIn('<a href="beta.md">beta.md</a>', self.page(text))
        self.run_main(report("Beta"), "beta.yaml")
        self.assertIn('<a href="beta.html">beta.md</a>', self.read("comparison.html"))

    def test_other_pages_keep_their_theme(self):
        (self.dir / "themes/dusk.css").write_text(":root{}", encoding="utf-8")
        self.run_main(report("Gamma"), "gamma.yaml", "--theme", "dusk")
        self.run_main(report("Beta"), "beta.yaml", "--theme", "tide")
        page = self.read("gamma.html")
        self.assertIn('href="themes/dusk.css"', page)
        self.assertIn('<a href="beta.html">Beta</a>', page)

    def test_a_page_that_cannot_be_rebuilt_is_named_and_left(self):
        self.run_main(report("Gamma"), "gamma.yaml")
        old = {n: self.read(n) for n in ("alpha.html", "gamma.html")}
        (self.dir / "gamma.yaml").write_text("schema: competitor-report/v2\n")
        code, out = self.run_main(report("Beta"), "beta.yaml")
        self.assertEqual(code, 0, out)
        self.assertIn('<a href="gamma.html">Gamma</a>', self.read("beta.html"))
        for name, text in old.items():
            self.assertIn(f"{name}: not rebuilt", out)
            self.assertEqual(self.read(name), text)

    def test_unknown_score_needs_no_evidence(self):
        self.assertIn("<td>?</td>", self.page(comparison(score="?")))

    def test_other_files_are_refused_and_leave_no_page(self):
        report = "---\nschema: competitor-report/v2\n---\n\n# Alpha\n"
        newer = comparison().replace("comparison/v1", "comparison/v2")
        for name, text, code, args in (
            ("beta.md", report, 2, ()),
            ("newer.md", newer, 3, ()),
            ("themeless.md", comparison(), 2, ("--theme", "none")),
        ):
            with self.subTest(name):
                got, out = self.run_main(text, name, *args)
                self.assertEqual(got, code, out)
                self.assertFalse((self.dir / name).with_suffix(".html").exists())


if __name__ == "__main__":
    unittest.main()
