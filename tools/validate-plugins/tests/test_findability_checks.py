import contextlib
import gzip
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import importlib.util
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest

SKILLS = (
    Path(__file__).resolve().parents[3] / "plugins/standalone/ceh-blog-and-seo/skills"
)
PAGE_HEAD = SKILLS / "make-page-crawlable/scripts/check-page-head.py"
LLMS_TXT = SKILLS / "write-llms-txt/scripts/check-llms-txt.py"

TITLE = "<title>Pricing: Acme</title>"
DESCRIPTION = '<meta name="description" content="Acme costs 5 euros a month.">'
CANONICAL = '<link rel="canonical" href="https://acme.test/pricing">'
JSON_LD = (
    '<script type="application/ld+json">'
    '{"@context": "https://schema.org", "@type": "Product"}</script>'
)
HEAD = TITLE + DESCRIPTION + CANONICAL + JSON_LD
LLMS = """# Acme

> Acme counts things for bakers.

Some prose.

## Docs

- [Quickstart]({url}/quickstart.md): Install (and run) it.
- [Wiki page]({url}/a_(b).md)

## Optional

- [Site]({url}/site)
"""


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem.replace("-", "_"), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Site(BaseHTTPRequestHandler):
    # Path to (status, content type, text). A path not listed is a 404.
    pages = {}

    def do_GET(self):
        status, kind, text = self.pages.get(self.path, (404, "text/html", "gone"))
        self.send_response(status)
        if status == 301:
            self.send_header("Location", text)
        self.send_header("Content-Type", kind)
        body = text.encode("utf-8")
        if self.path == "/zipped":
            self.send_header("Content-Encoding", "gzip")
            body = gzip.compress(body)
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


class FindabilityCase(unittest.TestCase):
    script = None

    @classmethod
    def setUpClass(cls):
        if cls.script is None:
            raise unittest.SkipTest("base class")
        cls.mod = load(cls.script)
        server = ThreadingHTTPServer(("127.0.0.1", 0), Site)
        cls.addClassCleanup(server.server_close)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        cls.addClassCleanup(server.shutdown)
        cls.url = f"http://127.0.0.1:{server.server_port}"

    def setUp(self):
        Site.pages = {}

    def run_main(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = self.mod.main(list(args))
        return code, out.getvalue()

    def fails(self, args, *shown):
        code, text = self.run_main(*args)
        self.assertEqual(code, 1, text)
        for part in shown:
            self.assertRegex(text, part)
        return text

    def command_line(self, *args):
        return subprocess.run(
            [sys.executable, str(self.script), *args],
            capture_output=True,
            encoding="utf-8",
        )


class PageHeadTests(FindabilityCase):
    script = PAGE_HEAD

    def serve(self, head, body="", status=200):
        html = f"<!doctype html><html><head>{head}</head><body>{body}</body></html>"
        Site.pages["/p"] = (status, "text/html; charset=utf-8", html)
        return f"{self.url}/p"

    def test_a_complete_page_passes_and_prints_what_it_found(self):
        code, text = self.run_main(self.serve(HEAD))
        self.assertEqual(code, 0, text)
        self.assertEqual(text.count("PASS"), 4, text)
        for shown in (
            "Pricing: Acme",
            "Acme costs 5 euros a month.",
            "https://acme.test/pricing",
            "Product",
        ):
            self.assertIn(shown, text)

    def test_each_part_missing_twice_or_empty_fails_that_part_alone(self):
        canonical_no_href = CANONICAL.replace(' href="https://acme.test/pricing"', "")
        for name, head in {
            "title": HEAD.replace(TITLE, ""),
            "title twice": HEAD + TITLE,
            "title empty": HEAD.replace("Pricing: Acme", " "),
            "description": HEAD.replace(DESCRIPTION, ""),
            "description twice": HEAD + DESCRIPTION,
            "description empty": HEAD.replace("Acme costs 5 euros a month.", ""),
            "canonical": HEAD.replace(CANONICAL, ""),
            "canonical twice": HEAD + CANONICAL,
            "canonical no href": HEAD.replace(CANONICAL, canonical_no_href),
            "JSON-LD": HEAD.replace(JSON_LD, ""),
            "JSON-LD broken": HEAD.replace('"Product"}', '"Product",}'),
            "JSON-LD no type": HEAD.replace('"@type"', '"kind"'),
            "JSON-LD second broken": HEAD + JSON_LD.replace("{", "", 1),
        }.items():
            with self.subTest(name):
                text = self.fails([self.serve(head)], f"FAIL {name.split()[0]}")
                self.assertEqual(text.count("FAIL"), 1, text)

    def test_length_limits_hold_at_the_limit_and_break_one_over(self):
        for name, old, limit in (
            ("title", "Pricing: Acme", 60),
            ("description", "Acme costs 5 euros a month.", 155),
        ):
            with self.subTest(name):
                at = self.serve(HEAD.replace(old, "é" * limit))
                self.assertEqual(self.run_main(at)[0], 0)
                over = self.serve(HEAD.replace(old, "é" * (limit + 1)))
                self.fails([over], f"FAIL {name}.*{limit + 1}")

    def test_markup_that_is_not_the_page_head_does_not_count(self):
        icon = "<svg><title>Icon</title></svg>"
        code, text = self.run_main(self.serve(HEAD, body=icon + "<!--" + TITLE + "-->"))
        self.assertEqual(code, 0, text)
        commented = HEAD.replace(CANONICAL, f"<!-- {CANONICAL} -->")
        self.fails([self.serve(commented)], "FAIL canonical")
        self.fails([self.serve(HEAD.replace(TITLE, ""), body=icon)], "FAIL title")

    def test_json_ld_in_a_graph_or_a_list_names_its_types(self):
        for data in (
            '{"@graph": [{"@type": "WebSite"}, {"@type": ["Article", "Thing"]}]}',
            '[{"@type": "WebSite"}, {"@type": "Article"}]',
        ):
            with self.subTest(data):
                block = f'<script type="application/ld+json">{data}</script>'
                url = self.serve(HEAD.replace(JSON_LD, block))
                code, text = self.run_main(url)
                self.assertEqual(code, 0, text)
                self.assertRegex(text, r"PASS JSON-LD.*WebSite.*Article")

    def test_a_page_sent_compressed_unasked_is_read(self):
        # schema.org answers this way.
        Site.pages["/zipped"] = (200, "text/html", HEAD)
        code, text = self.run_main(f"{self.url}/zipped")
        self.assertEqual(code, 0, text)

    def test_a_page_that_cannot_be_fetched_fails_and_the_next_is_checked(self):
        good = self.serve(HEAD)
        Site.pages["/error"] = (500, "text/html", HEAD)
        text = self.fails(
            [f"{self.url}/none", f"{self.url}/error", "http://127.0.0.1:1/", good],
            "FAIL fetch: .*404",
            "FAIL fetch: .*500",
            "FAIL fetch: .*URLError",
        )
        self.assertEqual(text.count("PASS"), 4, text)

    def test_command_line(self):
        for args, code, shown in (
            ([self.serve(HEAD)], 0, "PASS title"),
            ([], 2, "usage"),
            (["file:///etc/hosts"], 2, "usage"),
        ):
            with self.subTest(args):
                out = self.command_line(*args)
                self.assertEqual(out.returncode, code, out.stdout + out.stderr)
                self.assertIn(shown, out.stdout)


class LlmsTxtTests(FindabilityCase):
    script = LLMS_TXT

    def setUp(self):
        super().setUp()
        for path in ("/quickstart.md", "/a_(b).md"):
            Site.pages[path] = (200, "text/markdown", "# Page")
        Site.pages["/site"] = (200, "text/html", "<html>")
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.file = Path(scratch.name) / "llms.txt"

    def save(self, *replacements):
        """The path of a good llms.txt with each (old, new) applied."""
        text = LLMS.format(url=self.url)
        for old, new in replacements:
            self.assertIn(old, text)
            text = text.replace(old, new, 1)
        self.file.write_text(text, encoding="utf-8")
        return str(self.file)

    def test_a_good_file_passes_and_prints_every_link(self):
        code, text = self.run_main(self.save())
        self.assertEqual(code, 0, text)
        self.assertIn("PASS structure", text)
        for path in ("/quickstart.md", "/a_(b).md", "/site"):
            self.assertIn(f"PASS {self.url}{path}", text)

    def test_each_break_of_the_structure_names_its_line(self):
        for name, change, shown in (
            ("no H1", ("# Acme\n\n", ""), "FAIL line 1: .*H1"),
            ("second H1", ("Some prose.", "# More"), "FAIL line 5: "),
            ("no blockquote", ("> Acme", "Acme"), "FAIL .*blockquote"),
            ("late blockquote", ("> Acme", "Acme"), "FAIL .*blockquote"),
            ("H3", ("Some prose.", "### More"), "FAIL line 5: "),
            ("prose in a list", ("## Optional\n", "## Optional\n\nText.\n"), "FAIL line 14: "),
            ("bare bullet", ("- [Wiki page]", "- Wiki page\n- [Wiki page]"), "FAIL line 10: "),
            ("no colon", ("): Install", ") Install"), "FAIL line 9: "),
        ):  # fmt: skip
            with self.subTest(name):
                changes = [change]
                if name == "late blockquote":
                    changes.append(("## Docs\n", "## Docs\n\n> Late.\n"))
                self.fails([self.save(*changes)], shown)

    def test_a_link_that_does_not_resolve_fails_that_link_alone(self):
        Site.pages["/fallback.md"] = (200, "text/html; charset=utf-8", "<html>")
        Site.pages["/moved.md"] = (301, "text/plain", "/quickstart.md")
        for new, code, shown in (
            ("/gone.md", 1, r"FAIL \S+/gone\.md.*404"),
            ("/fallback.md", 1, r"FAIL \S+/fallback\.md.*HTML"),
            ("/moved.md", 0, r"PASS \S+/moved\.md.*quickstart\.md"),
            ("/quickstart.md#install", 0, r"PASS \S+/quickstart\.md#install"),
        ):
            with self.subTest(new):
                got, text = self.run_main(self.save(("/quickstart.md", new)))
                self.assertEqual(got, code, text)
                self.assertRegex(text, shown)
                self.assertEqual(text.count("FAIL"), code, text)

    def test_a_relative_link_needs_the_files_own_url(self):
        path = self.save((f"{self.url}/quickstart.md", "/quickstart.md"))
        self.fails([path], r"FAIL /quickstart\.md.*relative")
        served = self.file.read_text(encoding="utf-8")
        Site.pages["/llms.txt"] = (200, "text/plain", served)
        code, text = self.run_main(f"{self.url}/llms.txt")
        self.assertEqual(code, 0, text)

    def test_a_file_with_no_links_fails(self):
        self.file.write_text("# Acme\n\n> A summary.\n", encoding="utf-8")
        self.fails([str(self.file)], "FAIL .*no link")

    def test_command_line(self):
        for args, code, shown in (
            ([self.save()], 0, "PASS structure"),
            ([], 2, "usage"),
            ([str(self.file.with_name("none.txt"))], 2, "none.txt"),
            ([f"{self.url}/llms.txt"], 2, "404"),
        ):
            with self.subTest(args):
                out = self.command_line(*args)
                self.assertEqual(out.returncode, code, out.stdout + out.stderr)
                self.assertIn(shown, out.stdout)


if __name__ == "__main__":
    unittest.main()
