#!/usr/bin/env python3
"""Print the last assistant messages of a Claude Code session, read from its transcript.

Usage: last-reply.py <session-id>

The transcript is `~/.claude/projects/*/<session-id>.jsonl`: the project folder is named for the
directory the session was launched in, so every project folder is searched. A message is the
text blocks of one assistant message id that holds text, skipping subagent (sidechain) records
and the `<synthetic>` records Claude Code writes itself, such as a usage-limit notice. The last
CEH_ORCHESTRATION_LAST_REPLIES messages (default 3, also for a value that is not a whole number of
at least 1) print oldest first, separated by a `---` line, because the very last one may only be
a note on the orchestration's state.

Exit 0 with the text printed, 1 when no transcript has that id, 2 when it holds no assistant text
or the arguments are wrong.
"""

import json
import os
import sys
from collections import deque
from pathlib import Path

if len(sys.argv) != 2:
    sys.exit("usage: last-reply.py <session-id>")
sid = sys.argv[1]
found = sorted((Path.home() / ".claude" / "projects").glob(f"*/{sid}.jsonl"))
if not found:
    print(f"no transcript for {sid}", file=sys.stderr)
    sys.exit(1)
path = found[0]
raw = os.environ.get("CEH_ORCHESTRATION_LAST_REPLIES", "").strip()
count = int(raw) if raw.isdecimal() and int(raw) >= 1 else 3

# One pass: keep the text blocks of the newest `count` message ids that have text.
last_id, messages = None, deque(maxlen=count)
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
            last_id = msg.get("id")
            messages.append([])
        messages[-1] += blocks

if not messages:
    print(f"no assistant text in {path}", file=sys.stderr)
    sys.exit(2)
sys.stdout.reconfigure(encoding="utf-8")
print("\n\n---\n\n".join("\n".join(m) for m in messages))
