#!/usr/bin/env python3
"""Print the last assistant reply of a Claude Code session, read from its transcript.

Usage: last-reply.py <session-id>

The transcript is `~/.claude/projects/*/<session-id>.jsonl`: the project folder is named for the
directory the session was launched in, so every project folder is searched. The reply is the
text blocks of the last assistant message that holds text, skipping subagent (sidechain) records
and the `<synthetic>` records Claude Code writes itself, such as a usage-limit notice.

Exit 0 with the text printed, 1 when no transcript has that id, 2 when it holds no assistant text
or the arguments are wrong.
"""

import json
import sys
from pathlib import Path

if len(sys.argv) != 2:
    sys.exit("usage: last-reply.py <session-id>")
sid = sys.argv[1]
found = sorted((Path.home() / ".claude" / "projects").glob(f"*/{sid}.jsonl"))
if not found:
    print(f"no transcript for {sid}", file=sys.stderr)
    sys.exit(1)
path = found[0]

# One pass: keep the text blocks of the newest message id that has text.
last_id, texts = None, []
with path.open(encoding="utf-8", errors="replace") as f:
    for line in f:
        try:
            rec = json.loads(line)
            msg = rec["message"]
            if (
                rec.get("type") != "assistant"
                or rec.get("isSidechain")
                or msg.get("model") == "<synthetic>"
            ):
                continue
            blocks = [b["text"] for b in msg["content"] if b.get("type") == "text"]
        except (ValueError, KeyError, TypeError, AttributeError):
            continue  # a partial last line, or a record of another shape
        if not blocks:
            continue
        if msg.get("id") != last_id:
            last_id, texts = msg.get("id"), []
        texts += blocks

if not texts:
    print(f"no assistant text in {path}", file=sys.stderr)
    sys.exit(2)
sys.stdout.reconfigure(encoding="utf-8")
print("\n".join(texts))
