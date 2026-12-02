import { z } from "zod";
import { card, cardTitle } from "../ui";
import { defineComponent } from "./define";

// A semantic tone, not a colour: the theme decides what each looks like, and the title's words
// carry the meaning, so a dot is never the only signal.
const TONE_DOT = { info: "bg-chart-1", success: "bg-chart-2", warning: "bg-chart-3", danger: "bg-destructive" };

export const callout = defineComponent({
  name: "show_callout",
  description: "A short message that needs attention: a result, a warning, or an error. Pick the tone by meaning.",
  schema: z.object({
    tone: z.enum(["info", "success", "warning", "danger"]),
    title: z.string(),
    body: z.string().optional(),
  }),
  example: { tone: "warning", title: "Budget at 90%", body: "Two campaigns will pause when it is reached." },
  Component: ({ tone, title, body }) => (
    <aside className={`${card} border-l-2 border-primary`} role={tone === "danger" ? "alert" : "note"}>
      <h2 className={`${cardTitle} flex items-center gap-2`}>
        <span className={`size-2 rounded-full ${TONE_DOT[tone]}`} aria-hidden="true" /> {title}
      </h2>
      {body && <p>{body}</p>}
    </aside>
  ),
});
