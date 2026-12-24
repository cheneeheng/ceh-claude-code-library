"""Runs the test_main.py that build-ag-ui-agent bundles beside its agent server.

The cases live there, because they ship with the server. The server's packages are replaced by
stubs when they are missing, as in CI. In a copy of the server, `uv run python -m unittest` runs
the same cases against the real packages.
"""

import importlib
import importlib.util
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

SERVER = (
    Path(__file__).resolve().parents[3]
    / "plugins/standalone/ceh-ag-ui/skills/build-ag-ui-agent/assets/agent-server"
)
PACKAGES = ("ag_ui.core", "ag_ui.encoder", "anthropic", "fastapi", "fastapi.responses")


class Stub(types.ModuleType):
    """A module whose every name is a class that keeps its keyword arguments."""

    __path__ = []

    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)
        cls = type(
            name,
            (),
            {
                "__init__": lambda self, *a, **kw: self.__dict__.update(kw),
                "post": lambda self, path: lambda handler: handler,
            },
        )
        setattr(self, name, cls)
        return cls


def bundled_tests():
    stubs = {}
    if not all(importlib.util.find_spec(p) for p in ("ag_ui", "anthropic", "fastapi")):
        stubs = {name: Stub(name) for name in ("ag_ui", *PACKAGES)}
    # Both patches end here, so no other test sees the stubs or a module named `main`.
    with (
        mock.patch.dict(sys.modules, stubs),
        mock.patch.object(sys, "path", [str(SERVER), *sys.path]),
    ):
        return importlib.import_module("test_main")


AgentServerTranscriptTests = bundled_tests().AgentServerTranscriptTests


if __name__ == "__main__":
    unittest.main()
