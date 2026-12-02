import { useState, type FormEvent } from "react";
import { Button } from "@ui-sdk/react/button";
import { Input } from "@ui-sdk/react/input";
import { catalogue } from "./catalogue";
import { useAgent } from "./useAgent";
import { buttonOutline, buttonOutlineSm, buttonPrimary, eyebrow, input } from "./ui";

// "show_bar_chart" -> "bar chart": the phrase the mock agent listens for.
const phrase = (name: string) => name.replace(/^show_/, "").replaceAll("_", " ");

export function App() {
  const { messages, blocks, running, error, send, abort } = useAgent(catalogue);
  const [draft, setDraft] = useState("");

  function submit(text: string) {
    if (!text.trim() || running) return;
    setDraft("");
    void send(text.trim());
  }

  function onSubmit(e: FormEvent) {
    e.preventDefault();
    submit(draft);
  }

  return (
    <div className="grid h-screen grid-cols-[1fr_24rem] bg-background">
      <main className="flex flex-col gap-4 overflow-auto p-8" aria-label="Canvas">
        {blocks.length === 0 ? (
          <section className="m-auto max-w-lg text-center">
            <p className={eyebrow}>Canvas</p>
            <h1 className="mt-2 text-2xl font-semibold">Ask for something to see it here</h1>
            <p className="mt-2 text-muted-foreground">The agent answers with components from this app's catalogue.</p>
            <div className="mt-4 flex flex-wrap justify-center gap-2">
              {catalogue.slice(0, 4).map((c) => (
                <Button key={c.name} className={buttonOutlineSm} onClick={() => submit(`Show a ${phrase(c.name)}`)}>
                  Show a {phrase(c.name)}
                </Button>
              ))}
            </div>
          </section>
        ) : (
          blocks.map((block) => {
            const Component = catalogue.find((c) => c.name === block.name)!.Component;
            return <Component key={block.id} {...block.props} />;
          })
        )}
      </main>

      <aside className="flex flex-col border-l bg-sidebar text-sidebar-foreground" aria-label="Conversation">
        <ol className="flex flex-1 flex-col gap-2 overflow-auto p-4" aria-live="polite">
          {messages
            .filter((m) => (m.role === "user" || m.role === "assistant") && typeof m.content === "string" && m.content)
            .map((m) => (
              <li
                key={m.id}
                className={m.role === "user" ? "self-end rounded-lg bg-muted px-3 py-2" : "self-start whitespace-pre-wrap"}
              >
                {m.content as string}
              </li>
            ))}
        </ol>
        {error && <p role="alert" className="px-4 text-destructive">{error}</p>}
        <form onSubmit={onSubmit} className="flex gap-2 border-t p-4">
          <label htmlFor="prompt" className="sr-only">Message the agent</label>
          <Input id="prompt" className={input} value={draft} onValueChange={setDraft} autoComplete="off" placeholder="Message the agent" />
          {running ? (
            <Button className={buttonOutline} onClick={abort}>Stop</Button>
          ) : (
            <Button type="submit" className={buttonPrimary}>Send</Button>
          )}
        </form>
      </aside>
    </div>
  );
}
