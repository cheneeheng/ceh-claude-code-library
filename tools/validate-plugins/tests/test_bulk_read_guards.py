import json
from pathlib import Path
import re
import unittest

HOOKS = (
    Path(__file__).resolve().parents[3]
    / "plugins/standalone/ceh-every-session/hooks/hooks.json"
)


class BulkReadGuardWiringTests(unittest.TestCase):
    def test_no_read_or_shell_call_starts_a_command_hook(self):
        """A command hook starts a process on every call, set or unset. The guards are opt-in, so
        only hooks/bulk-read-guards.ts, which reads the variable first, may start them."""
        groups = json.loads(HOOKS.read_text(encoding="utf-8"))["hooks"]["PreToolUse"]
        for tool in ("Read", "Bash", "PowerShell"):
            started = [
                hook["command"]
                for group in groups
                if re.fullmatch(group.get("matcher") or ".*", tool)
                for hook in group["hooks"]
            ]
            self.assertEqual(started, [], f"{tool} starts a process on every call")


if __name__ == "__main__":
    unittest.main()
