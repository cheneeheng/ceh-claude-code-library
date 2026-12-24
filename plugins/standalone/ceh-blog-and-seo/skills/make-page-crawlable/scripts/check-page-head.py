"""Check the title, meta description, canonical link and JSON-LD of a page as a crawler gets it.

    python3 check-page-head.py <url>...

Each page is fetched with one GET and no JavaScript runs, so what a client adds later does not
count. Prints one `PASS` or `FAIL` line per check. Open Graph tags, `robots.txt`, `sitemap.xml` and
redirects are not checked.

Exit codes: 0 every check passed, 1 at least one failed, a page that cannot be fetched included,
2 wrong usage or any other failure. Python 3.9+, no package needed.
"""

import gzip
import json
import sys
from html.parser import HTMLParser
from http.client import HTTPException
from urllib.request import Request, urlopen

MAX_TITLE = 60
MAX_DESCRIPTION = 155
# Some hosts refuse urllib's own name.
AGENT = {"User-Agent": "Mozilla/5.0 (compatible; page-head-check)"}


class Head(HTMLParser):
    def __init__(self):
        super().__init__()
        self.titles, self.descriptions, self.canonicals, self.json_ld = [], [], [], []
        self.svg = 0  # an icon's <title> is not the page's
        self.into = None  # the list whose last entry takes the text being read

    def handle_starttag(self, tag, attrs):
        # An attribute with no value is None.
        a = {name: value or "" for name, value in attrs}
        if tag == "svg":
            self.svg += 1
        elif tag == "title" and not self.svg:
            self.into = self.titles
        elif tag == "script":
            kind = a.get("type", "").split(";")[0].strip().lower()
            if kind == "application/ld+json":
                self.into = self.json_ld
        elif tag == "meta" and a.get("name", "").lower() == "description":
            self.descriptions.append(a.get("content", ""))
        elif tag == "link" and "canonical" in a.get("rel", "").lower().split():
            self.canonicals.append(a.get("href", ""))
        if tag in ("title", "script") and self.into is not None:
            self.into.append("")

    def handle_endtag(self, tag):
        if tag == "svg":
            self.svg = max(self.svg - 1, 0)
        elif tag in ("title", "script"):
            self.into = None

    def handle_data(self, data):
        if self.into:
            self.into[-1] += data


def one(name, found, limit=None):
    """(passed, line) for a part a page holds exactly once."""
    if len(found) != 1:
        return False, f"{name}: found {len(found)}, want exactly one"
    text = " ".join(found[0].split())
    if not text:
        return False, f"{name}: empty"
    if limit is None:
        return True, f"{name}: {text}"
    size = f"{len(text)} of {limit} characters"
    return len(text) <= limit, f"{name}: {text} ({size})"


def types(data):
    """Every `@type` at the top of a JSON-LD block, in its list or in its `@graph`."""
    found = []
    for node in data if isinstance(data, list) else [data]:
        if isinstance(node, dict):
            kind = node.get("@type", [])
            found += kind if isinstance(kind, list) else [kind]
            found += types(node.get("@graph", []))
    return found


def structured_data(blocks):
    name = "JSON-LD"
    if not blocks:
        return False, f"{name}: no block"
    found = []
    for number, block in enumerate(blocks, 1):
        try:
            kinds = types(json.loads(block))
        except ValueError as e:
            return False, f"{name}: block {number} is not JSON: {e}"
        if not kinds:
            return False, f"{name}: block {number} names no @type"
        found += kinds
    return True, f"{name}: {', '.join(map(str, found))}"


def check(url):
    try:
        with urlopen(Request(url, headers=AGENT), timeout=20) as r:
            charset = r.headers.get_content_charset() or "utf-8"
            body = r.read()
            if (
                r.headers.get("Content-Encoding") == "gzip"
            ):  # sent by some hosts unasked
                body = gzip.decompress(body)
            html = body.decode(charset, "replace")
    except (OSError, ValueError, LookupError, HTTPException) as e:
        return [(False, f"fetch: {type(e).__name__}: {e}")]
    head = Head()
    head.feed(html)
    head.close()
    return [
        one("title", head.titles, MAX_TITLE),
        one("description", head.descriptions, MAX_DESCRIPTION),
        one("canonical", head.canonicals),
        structured_data(head.json_ld),
    ]


def main(argv):
    if not argv or not all(a.startswith(("http://", "https://")) for a in argv):
        print("usage: check-page-head.py <http or https url>...")
        return 2
    ok = True
    for url in argv:
        print(url)
        for passed, line in check(url):
            print(f"{'PASS' if passed else 'FAIL'} {line}")
            ok = ok and passed
    return 0 if ok else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main(sys.argv[1:]))
    except Exception as e:  # anything unexpected is exit 2, never an empty exit 1
        print(f"check-page-head.py failed: {type(e).__name__}: {e}")
        sys.exit(2)
