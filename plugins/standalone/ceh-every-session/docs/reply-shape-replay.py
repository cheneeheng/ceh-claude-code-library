#!/usr/bin/env python3
"""Count past replies that break the output style's two bullet rules.

Usage: python reply-shape-replay.py <transcripts folder> [--show N]

<transcripts folder> is Claude Code's projects folder, `<home>/.claude/projects`: every
`*/*.jsonl` below it is read. Only transcripts that loaded the CEH Every Session output style
count. A reply is the assistant text after the last user line or tool result, up to the next user
line that is not a tool result, so each reply counts once.
The two rules, from `output-styles/ceh-every-session.md`:

- "never as the lead-in of a bullet": a `-`, `*` or `+` bullet that opens with bold text.
- "max 3": a fourth top-level bullet in one run. A non-indented, non-bullet line ends the run.

Lines inside code fences are skipped. A bold numbered item, such as `1. **What happened.**`, is
not caught: extending the bold pattern to numbered items must exclude the summary items
`N. **Topic** · _Status_`. See `DESIGN_NOTES.md`, "Reply-shape replay", for the baseline.
"""

import argparse
import json
import re
from pathlib import Path

STYLE = '"name":"ceh-every-session:CEH Every Session"'
BOLD_LEAD = re.compile(r"^\s*[-*+]\s+\*\*[^*\n]+\*\*")
TOP_BULLET = re.compile(r"^[-*+]\s")
MAX_BULLETS = 3


def problems(text: str) -> list[str]:
    found, run, fence = [], 0, False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fence, run = not fence, 0
            continue
        if fence:
            continue
        if BOLD_LEAD.match(line):
            found.append(f"bold lead-in: {line.strip()[:70]}")
        if TOP_BULLET.match(line):
            run += 1
            if run == MAX_BULLETS + 1:
                found.append(f"more than {MAX_BULLETS} bullets: {line.strip()[:70]}")
        elif line.strip() and not line[:1].isspace():
            run = 0
    return found


def replies(lines: list[str]):
    """Yield (line number of the next prompt, reply text) for each turn's final reply."""
    texts, seen_prompt = [], False
    for number, raw in enumerate(lines):
        try:
            entry = json.loads(raw)
        except ValueError:
            continue
        kind, content = entry.get("type"), (entry.get("message") or {}).get("content")
        # Every user line that is not a tool result starts a turn: a prompt, and also a meta line
        # such as a task notice or a message from another session.
        if kind == "user":
            if '"tool_result"' not in raw:
                if seen_prompt and "".join(texts).strip():
                    yield number, "\n".join(texts)
                seen_prompt = True
            texts = []
        elif kind == "assistant" and isinstance(content, list):
            texts += [c.get("text", "") for c in content if c.get("type") == "text"]
    if seen_prompt and "".join(texts).strip():
        yield len(lines), "\n".join(texts)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("transcripts", type=Path, help="Claude Code's projects folder")
    parser.add_argument("--show", type=int, default=10, help="flagged replies to print")
    args = parser.parse_args()
    files = turns = flagged = 0
    by_rule = {"bold lead-in": 0, "more than": 0}
    shown = []
    for path in sorted(args.transcripts.glob("*/*.jsonl")):
        text = path.read_text(encoding="utf-8", errors="replace")
        if STYLE not in text:
            continue
        files += 1
        for end, reply in replies(text.splitlines()):
            turns += 1
            found = problems(reply)
            if not found:
                continue
            flagged += 1
            for rule in by_rule:
                by_rule[rule] += any(f.startswith(rule) for f in found)
            if len(shown) < args.show:
                shown.append(f"{path.stem[:8]}:{end}  {found[0]}")
    share = 100 * flagged / turns if turns else 0
    print(
        f"{files} transcripts with the style, {turns} replies, {flagged} flagged ({share:.0f}%)"
    )
    print(
        f"  bold lead-in: {by_rule['bold lead-in']}, more than {MAX_BULLETS} bullets: {by_rule['more than']}"
    )
    print(*shown, sep="\n")


if __name__ == "__main__":
    main()
