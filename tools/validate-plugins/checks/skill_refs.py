"""skill-refs: every `plugin:component` mention of a live plugin, in docs, READMEs, rules, scripts and
hooks as much as in skills and agents, resolves to a real skill or agent."""

from __future__ import annotations

import re
import sys

from common import fail, known_components, main, plugin_dirs, rel
from hygiene import text_files

# The changelog and the done ideas record names as they were, and the ideas list proposes skills
# nobody has built.
SKIPPED = {"CHANGELOG.md", "docs/IDEAS.md", "docs/IDEAS_DONE.md"}


def check() -> None:
    comps = known_components()
    plugins = {d.name for d in plugin_dirs()}
    ref_pat = re.compile(r"\bceh-[a-z0-9-]+:[a-z0-9-]+\b")
    for doc in text_files():
        where = rel(doc)
        if where in SKIPPED:
            continue
        text = doc.read_text(encoding="utf-8")
        for ref in dict.fromkeys(ref_pat.findall(text)):
            plugin = ref.split(":", 1)[0]
            if plugin in plugins and ref not in comps:
                fail(where, f"skill reference '{ref}' does not resolve")


if __name__ == "__main__":
    sys.exit(main(check))
