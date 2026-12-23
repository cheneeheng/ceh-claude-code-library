"""The agent server build-ag-ui-agent bundles: every tool call in its transcript gets a result.

The Messages API rejects a request whose history holds a `tool_use` with no `tool_result` in the
next message, so one unanswered call breaks every later request of the thread. The model is
scripted, so no call is made. The server's packages are replaced by stubs when they are missing.
To run against the real ones:

    uv run --no-project --with "ag-ui-protocol>=1" --with "anthropic>=1.9" --with fastapi \
        python -m unittest tools/validate-plugins/tests/test_ag_ui_agent_server.py
"""

import asyncio
import importlib.util
import sys
import types
import unittest
from pathlib import Path
from types import SimpleNamespace as NS
from unittest import mock

SERVER = (
    Path(__file__).resolve().parents[3]
    / "plugins/standalone/ceh-ag-ui/skills/build-ag-ui-agent/assets/agent-server/main.py"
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


def load_server():
    stubs = {}
    if not all(importlib.util.find_spec(p) for p in ("ag_ui", "anthropic", "fastapi")):
        stubs = {name: Stub(name) for name in ("ag_ui", *PACKAGES)}
    spec = importlib.util.spec_from_file_location("ag_ui_agent_server", SERVER)
    module = importlib.util.module_from_spec(spec)
    # Registered, because the dataclass decorator looks its module up.
    with mock.patch.dict(sys.modules, {**stubs, spec.name: module}):
        spec.loader.exec_module(module)
    return module


def text(value):
    return NS(type="text", text=value)


def call(call_id, name="show_note"):
    return NS(type="tool_use", id=call_id, name=name, input={})


class ScriptedModel:
    """Stands in for `client.beta.messages`: each request gets the next (stop_reason, content)."""

    def __init__(self, *replies):
        self.replies = list(replies)

    def stream(self, **request):
        stop_reason, content = self.replies.pop(0)
        return ScriptedStream(NS(stop_reason=stop_reason, content=content))


class ScriptedStream:
    def __init__(self, final):
        self.final = final

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False

    async def __aiter__(self):
        for event in ():
            yield event

    async def get_final_message(self):
        return self.final


class AgentServerTranscriptTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Once: with the real packages, each load imports all of them again.
        cls.server = load_server()

    def setUp(self):
        self.server.BACKEND_TOOLS.clear()
        self.thread = self.server.Thread()

    def run_turn(self, message, *replies):
        """One POST /agent: fold the user's message in, then run the scripted model."""
        run = NS(
            messages=[NS(id=message, role="user", content=message)],
            tools=[NS(name="show_note", description="A note", parameters=None)],
        )
        self.server.fold_in(self.thread, run)
        self.server.client = NS(beta=NS(messages=ScriptedModel(*replies)))

        async def drain():
            return [e async for e in self.server.run_claude(self.thread, run)]

        return asyncio.run(drain())

    def assert_every_call_answered(self):
        """The API's rule: results for exactly the calls of a turn, first in the next message."""
        transcript = self.thread.transcript
        for turn, following in zip(transcript, [*transcript[1:], {"content": []}]):
            if turn["role"] != "assistant":
                continue
            calls = [b.id for b in turn["content"] if b.type == "tool_use"]
            results = [b for b in following["content"] if b["type"] == "tool_result"]
            self.assertCountEqual(calls, [r["tool_use_id"] for r in results])
            self.assertEqual(results, following["content"][: len(results)])

    def test_call_cut_off_by_max_tokens_is_answered_on_the_next_run(self):
        events = self.run_turn("one", ("max_tokens", [text("Here"), call("t1")]))
        self.assertEqual("max_tokens", events[-1].code)
        self.run_turn("two", ("end_turn", [text("Hello")]))
        self.assert_every_call_answered()
        self.assertTrue(self.thread.transcript[2]["content"][0]["is_error"])

    def test_call_in_a_turn_with_any_other_stop_reason_is_answered(self):
        for stop_reason in ("refusal", "model_context_window_exceeded"):
            with self.subTest(stop_reason):
                self.setUp()
                self.run_turn("one", (stop_reason, [call("t1")]))
                self.run_turn("two", ("end_turn", [text("Hello")]))
                self.assert_every_call_answered()

    def test_call_whose_backend_handler_raised_is_answered(self):
        async def broken(args):
            raise RuntimeError("database is down")

        self.server.BACKEND_TOOLS["lookup"] = ("Look up", {"type": "object"}, broken)
        with self.assertRaises(RuntimeError):
            self.run_turn("one", ("tool_use", [call("t1", "lookup"), call("t2")]))
        self.run_turn("two", ("end_turn", [text("Hello")]))
        self.assert_every_call_answered()

    def test_call_dropped_before_a_fallback_gets_no_result(self):
        content = [call("t1"), NS(type="fallback"), text("Hi"), call("t2")]
        self.run_turn("one", ("max_tokens", content))
        self.run_turn("two", ("end_turn", [text("Hello")]))
        self.assert_every_call_answered()

    def test_answered_backend_call_gets_one_result(self):
        async def lookup(args):
            return "42"

        self.server.BACKEND_TOOLS["lookup"] = ("Look up", {"type": "object"}, lookup)
        self.run_turn(
            "one",
            ("tool_use", [call("t1", "lookup")]),
            ("end_turn", [text("It is 42")]),
        )
        self.run_turn("two", ("end_turn", [text("Hello")]))
        self.assert_every_call_answered()
        self.assertEqual("42", self.thread.transcript[2]["content"][0]["content"])


if __name__ == "__main__":
    unittest.main()
