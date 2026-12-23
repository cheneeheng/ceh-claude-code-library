"""The server's loop against a scripted model: no credentials, no API call.

    uv run python -m unittest

The Messages API rejects a request whose history holds a `tool_use` with no `tool_result` in the
next message, or whose earlier turns were edited, so one slip breaks every later request of the
thread. Add a case for each backend tool you add.
"""

import asyncio
import unittest
from types import SimpleNamespace as NS
from unittest import mock

import main as server


def text(value):
    return NS(type="text", text=value)


def call(call_id, name="show_note"):
    return NS(type="tool_use", id=call_id, name=name, input={})


class ScriptedModel:
    """Stands in for `client.beta.messages`: each request gets the next (stop_reason, content)."""

    def __init__(self, *replies):
        self.replies = list(replies)
        self.histories = []

    def stream(self, **request):
        self.histories.append(list(request["messages"]))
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
        for index, block in enumerate(self.final.content):
            yield NS(type="content_block_start", index=index, content_block=block)
            if block.type == "text":
                delta = NS(type="text_delta", text=block.text)
                yield NS(type="content_block_delta", index=index, delta=delta)
            elif block.type == "tool_use":
                delta = NS(type="input_json_delta", partial_json="{}")
                yield NS(type="content_block_delta", index=index, delta=delta)
            yield NS(type="content_block_stop", index=index)

    async def get_final_message(self):
        return self.final


class AgentServerTranscriptTests(unittest.TestCase):
    def setUp(self):
        self.thread = server.Thread()
        self.histories = []
        # Only the tools a test registers, whatever main.py defines.
        tools = mock.patch.dict(server.BACKEND_TOOLS, clear=True)
        tools.start()
        self.addCleanup(tools.stop)

    def run_turn(self, message, *replies):
        """One POST /agent: fold the new message in, then run the scripted model."""
        if isinstance(message, str):
            message = NS(id=message, role="user", content=message)
        run = NS(
            messages=[message],
            tools=[NS(name="show_note", description="A note", parameters=None)],
        )
        server.fold_in(self.thread, run)
        model = ScriptedModel(*replies)

        async def drain():
            return [e async for e in server.run_claude(self.thread, run)]

        with mock.patch.object(server, "client", NS(beta=NS(messages=model))):
            try:
                return asyncio.run(drain())
            finally:
                self.assertEqual([], model.replies, "the loop made fewer requests")
                self.histories += model.histories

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

    def test_canvas_call_ends_the_run_and_its_result_starts_the_next(self):
        events = self.run_turn("one", ("tool_use", [text("Here"), call("t1")]))
        self.assertEqual(
            ["TextMessageStart", "TextMessageContent", "TextMessageEnd"]
            + ["ToolCallStart", "ToolCallArgs", "ToolCallEnd"],
            [type(e).__name__.removesuffix("Event") for e in events],
        )
        result = NS(id="r1", role="tool", tool_call_id="t1", content="rendered")
        self.run_turn(result, ("end_turn", [text("Done")]))
        self.assert_every_call_answered()
        self.assertEqual("rendered", self.thread.transcript[2]["content"][0]["content"])

    def test_backend_result_waits_for_the_canvas(self):
        async def lookup(args):
            return "42"

        server.BACKEND_TOOLS["lookup"] = ("Look up", {"type": "object"}, lookup)
        self.run_turn("one", ("tool_use", [call("t1", "lookup"), call("t2")]))
        result = NS(id="r2", role="tool", tool_call_id="t2", content="rendered")
        self.run_turn(result, ("end_turn", [text("Done")]))
        self.assert_every_call_answered()
        answers = [b["content"] for b in self.thread.transcript[2]["content"]]
        self.assertEqual(["42", "rendered"], answers)

    def test_every_request_starts_with_the_previous_one(self):
        async def lookup(args):
            return "42"

        server.BACKEND_TOOLS["lookup"] = ("Look up", {"type": "object"}, lookup)
        self.run_turn(
            "one",
            ("tool_use", [call("t1", "lookup")]),
            ("end_turn", [text("It is 42")]),
        )
        self.run_turn("two", ("end_turn", [text("Hello")]))
        self.assertEqual(3, len(self.histories))
        for earlier, later in zip(self.histories, self.histories[1:]):
            self.assertEqual(earlier, later[: len(earlier)])

    def test_call_cut_off_by_max_tokens_is_answered_on_the_next_run(self):
        events = self.run_turn("one", ("max_tokens", [text("Here"), call("t1")]))
        self.assertEqual("max_tokens", events[-1].code)
        self.run_turn("two", ("end_turn", [text("Hello")]))
        self.assert_every_call_answered()
        self.assertTrue(self.thread.transcript[2]["content"][0]["is_error"])

    def test_call_in_a_turn_with_any_other_stop_reason_is_answered(self):
        for stop_reason in ("refusal", "model_context_window_exceeded"):
            with self.subTest(stop_reason):
                self.thread = server.Thread()
                self.run_turn("one", (stop_reason, [call("t1")]))
                self.run_turn("two", ("end_turn", [text("Hello")]))
                self.assert_every_call_answered()

    def test_call_whose_backend_handler_raised_is_answered(self):
        async def broken(args):
            raise RuntimeError("database is down")

        server.BACKEND_TOOLS["lookup"] = ("Look up", {"type": "object"}, broken)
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

        server.BACKEND_TOOLS["lookup"] = ("Look up", {"type": "object"}, lookup)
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
