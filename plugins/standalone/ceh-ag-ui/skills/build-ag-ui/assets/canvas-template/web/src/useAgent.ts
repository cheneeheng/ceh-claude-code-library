import { HttpAgent, randomUUID, type Message, type RunAgentParameters } from "@ag-ui/client";
import { useEffect, useMemo, useState } from "react";
import type { CanvasComponent } from "./catalogue";
import { parseArgs } from "./catalogue/define";

export type Block = { id: string; name: string; props: Record<string, unknown> };

// Stops an agent that keeps calling tools from looping forever.
const MAX_TOOL_ROUNDS = 5;

export function useAgent(catalogue: CanvasComponent[]) {
  const agent = useMemo(
    () => new HttpAgent({ url: import.meta.env.VITE_AGENT_URL ?? "/agent" }),
    [],
  );
  const [messages, setMessages] = useState<Message[]>([]);
  const [blocks, setBlocks] = useState<Block[]>([]);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const sub = agent.subscribe({ onMessagesChanged: ({ messages }) => setMessages([...messages]) });
    return () => sub.unsubscribe();
  }, [agent]);

  function render(name: string, rawArgs: string, id: string): string {
    const parsed = parseArgs(catalogue.find((c) => c.name === name)!, rawArgs);
    if ("error" in parsed) return `error: ${parsed.error}`;
    setBlocks((b) => [...b, { id, name, props: parsed.props }]);
    return "rendered";
  }

  const tools = catalogue.map(({ name, description, parameters, example }) => ({
    name,
    description,
    parameters,
    metadata: { example },
  }));

  // One user action = runs until the agent stops calling catalogue tools.
  async function drive(params: RunAgentParameters = {}) {
    setRunning(true);
    setError(null);
    try {
      for (let round = 0; round < MAX_TOOL_ROUNDS; round++) {
        const { newMessages } = await agent.runAgent({ ...params, tools });
        params = {};
        const calls = newMessages
          .flatMap((m) => (m.role === "assistant" ? (m.toolCalls ?? []) : []))
          .filter((c) => catalogue.some((entry) => entry.name === c.function.name));
        if (calls.length === 0) break;
        for (const call of calls) {
          const content = render(call.function.name, call.function.arguments, call.id);
          agent.addMessage({ id: randomUUID(), role: "tool", toolCallId: call.id, content });
        }
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setRunning(false);
    }
  }

  async function send(text: string) {
    agent.addMessage({ id: randomUUID(), role: "user", content: text });
    await drive();
  }

  return { messages, blocks, running, error, send, abort: () => agent.abortRun() };
}
