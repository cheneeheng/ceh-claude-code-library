"""Check the structure of an llms.txt, and that every link in it resolves.

    python3 check-llms-txt.py <llms.txt file or url>

Structure: the first line is the only H1, a blockquote stands before the first H2, no other heading
level is used, and an H2 section holds only `- [name](url)` lines, each with optional `: notes`.
A link resolves when a GET ends in status 200. A `.md` link answered with HTML fails, because that
is a site's fallback page. A relative link is resolved against the URL the file was read from.
Prints one `PASS` or `FAIL` line for the structure and for each link. Which links earn a place, and
their order, is not checked.

Exit codes: 0 everything passed, 1 at least one check failed, 2 wrong usage, a file that cannot be
read, or any other failure. Python 3.9+, no package needed.
"""

import re
import sys
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPException
from pathlib import Path
from urllib.parse import quote, urljoin, urlsplit
from urllib.request import Request, urlopen

HEADING = re.compile(r"(#{1,6})\s")
LINK = re.compile(r"- \[.+?\]\((\S+?)\)(?::\s.*)?")
# Some hosts refuse urllib's own name.
AGENT = {"User-Agent": "Mozilla/5.0 (compatible; llms-txt-check)"}


def get(url):
    # Letters outside ASCII are percent-encoded, as a browser does. `%` stays, for an encoded URL.
    safe = quote(url, safe="%/:?#[]@!$&'()*+,;=~")
    return urlopen(Request(safe, headers=AGENT), timeout=20)


def parse(text):
    """(problems, links) of the file's text."""
    problems, links = [], []
    summary = section = started = False
    for number, line in enumerate(text.splitlines(), 1):
        line = line.rstrip()
        if not line:
            continue
        heading = HEADING.match(line)
        level = len(heading[1]) if heading else 0
        if not started:
            started = True
            if level == 1:
                continue
            problems.append(f"line {number}: the file does not open with an H1")
        if level == 2:
            section = True
        elif level:
            problems.append(f"line {number}: only one H1 and H2 sections: {line}")
        elif section:
            link = LINK.fullmatch(line)
            if link:
                links.append(link[1])
            else:
                problems.append(f"line {number}: not `- [name](url): notes`: {line}")
        elif line.startswith(">"):
            summary = True
    if not summary:
        problems.append("no summary blockquote before the first H2")
    if not links:
        problems.append("no link in an H2 section")
    return problems, links


def resolve(link, base):
    """(passed, line) for one link."""
    url = urljoin(base, link)
    if not url.startswith(("http://", "https://")):
        why = "not an http link, and a relative one needs the llms.txt's own url"
        return False, f"{link}: {why}"
    try:
        with get(url) as r:
            status, kind, final = r.status, r.headers.get_content_type(), r.url
    except (OSError, ValueError, HTTPException) as e:
        return False, f"{link}: {type(e).__name__}: {e}"
    if status != 200:
        return False, f"{link}: status {status}"
    if urlsplit(url).path.endswith(".md") and kind == "text/html":
        return False, f"{link}: answers with HTML, not Markdown"
    moved = "" if final.split("#")[0] == url.split("#")[0] else f" -> {final}"
    return True, link + moved


def main(argv):
    if len(argv) != 1:
        print("usage: check-llms-txt.py <llms.txt file or url>")
        return 2
    source, base = argv[0], ""
    try:
        if source.startswith(("http://", "https://")):
            with get(source) as r:
                text, base = r.read().decode("utf-8-sig"), r.url
        else:
            text = Path(source).read_text(encoding="utf-8-sig")
    except (OSError, ValueError, HTTPException) as e:
        print(f"{source}: {type(e).__name__}: {e}")
        return 2
    problems, links = parse(text)
    results = [(False, p) for p in problems] or [(True, "structure")]
    with ThreadPoolExecutor(8) as pool:
        results += pool.map(lambda link: resolve(link, base), links)
    for passed, line in results:
        print(f"{'PASS' if passed else 'FAIL'} {line}")
    return 0 if all(passed for passed, _ in results) else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main(sys.argv[1:]))
    except Exception as e:  # anything unexpected is exit 2, never an empty exit 1
        print(f"check-llms-txt.py failed: {type(e).__name__}: {e}")
        sys.exit(2)
