"""The scope guard runs before every edit of a cloud orchestrator, within a 10 s limit, so the size of
the folder the edited file is in must not slow it down."""

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = (
    Path(__file__).resolve().parents[3]
    / "plugins/standalone/ceh-session-orchestration/scripts/orchestrator-scope-guard.py"
)
spec = importlib.util.spec_from_file_location("orchestrator_scope_guard", SCRIPT)
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)


class CloudPlacesTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.home = Path(scratch.name).resolve()

    def link(self, at, to):
        try:
            at.symlink_to(to, target_is_directory=True)
        except OSError:
            self.skipTest("Windows without the symlink right")

    def calls(self, target):
        """How many calls one look at target makes: the work done, whatever the machine's load."""
        n = 0

        def count(frame, event, arg):
            nonlocal n
            n += event in ("call", "c_call")

        sys.setprofile(count)
        try:
            found = guard.cloud_places(target)
        finally:
            sys.setprofile(None)
        self.assertFalse(found[0])
        return n

    def test_a_file_outside_any_repository_costs_the_same_in_a_full_folder(self):
        for name in ("few", "many"):
            (self.home / name).mkdir()
        for i in range(40):
            (self.home / "many" / f"entry{i}").mkdir()
        few, many = (
            self.calls(self.home / name / "scratch" / "body.md")
            for name in ("few", "many")
        )
        self.assertEqual(few, many)

    def test_a_link_to_a_workspace_that_is_not_beside_the_code_is_followed(self):
        workspace = self.home / "elsewhere" / "deep" / "ws"
        (workspace / ".git").mkdir(parents=True)
        (self.home / "code" / ".git").mkdir(parents=True)
        self.link(self.home / "code" / ".agents_workspace", workspace)
        self.assertEqual(
            guard.cloud_places(self.home / "code/.agents_workspace/BACKLOG.md"),
            (True, workspace),
        )

    def test_a_path_that_leaves_the_link_again_is_judged_where_it_ends(self):
        workspace = self.home / "ws"
        (workspace / ".git").mkdir(parents=True)
        (self.home / "code" / ".git").mkdir(parents=True)
        other = self.home / "other"
        (other / ".git").mkdir(parents=True)
        self.link(self.home / "code" / ".agents_workspace", workspace)
        self.link(workspace / "handoff", other)
        self.assertEqual(
            guard.cloud_places(self.home / "code/.agents_workspace/handoff/h.md"),
            (True, other / ".agents_workspace"),
        )


if __name__ == "__main__":
    unittest.main()
