"""repurposed-post/v2: a thread with a tweet over 280 characters is refused and the tweet named, and
no other format has the limit. Runs artifact.py through uv, skipped without it."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import shutil
import subprocess
import tempfile
import textwrap
import unittest

SCRIPT = (
    Path(__file__).resolve().parents[3]
    / "plugins/standalone/ceh-blog-and-seo/skills/repurpose-post/scripts/artifact.py"
)
UV = shutil.which("uv")

# (name, format, text, the message the model gives, or None when the file is valid)
CASES = [
    ("280 is allowed", "thread", "a" * 280 + "\n\n2/ " + "b" * 277, None),
    ("one over, first tweet", "thread", "a" * 281 + "\n\n2/ end", "tweet 1 has 281 characters"),
    ("one over, later tweet", "thread", "Start.\n\n2/ Then.\n\n3/ " + "c" * 278, "tweet 3 has 281 characters"),
    ("numbered from 1/", "thread", "1/ Start.\n\n2/ " + "b" * 278, "tweet 2 has 281 characters"),
    ("blank line inside a tweet counts", "thread", "a" * 140 + "\n\n" + "b" * 139, "tweet 1 has 281 characters"),
    ("a fraction starts no tweet", "thread", "a" * 270 + "\n1/2 of the runs", "tweet 1 has 286 characters"),
    ("a long URL counts as 23", "thread", "a" * 256 + " https://example.com/" + "p" * 100, None),
    ("[link] counts as 23", "thread", "a" * 257 + " [link]", "tweet 1 has 281 characters"),
    ("no limit elsewhere", "linkedin", "a" * 900, None),
]  # fmt: skip


def render(case: tuple, folder: str) -> subprocess.CompletedProcess:
    _, fmt, text, _ = case
    path = Path(folder) / f"post-{fmt}.yaml"
    path.write_text(
        f"schema: repurposed-post/v2\nsource: post.md\nformat: {fmt}\ndate: 2026-12-24\ntext: |\n"
        + textwrap.indent(text, "  ")
        + "\n",
        encoding="utf-8",
    )
    return subprocess.run(
        [UV, "run", "--quiet", "--script", str(SCRIPT), "render", str(path)],
        capture_output=True, text=True, encoding="utf-8", timeout=120,
    )  # fmt: skip


@unittest.skipUnless(UV, "uv is not installed")
class ThreadLengthTests(unittest.TestCase):
    def test_thread_with_a_tweet_over_280_characters_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(4) as pool:
            folders = [tempfile.mkdtemp(dir=tmp) for _ in CASES]
            results = list(pool.map(render, CASES, folders))
        for (name, _, _, message), r in zip(CASES, results):
            with self.subTest(name):
                self.assertEqual(r.returncode, 1 if message else 0, r.stdout + r.stderr)
                self.assertIn(message or "", r.stdout)


if __name__ == "__main__":
    unittest.main()
