import { z } from "zod";
import { card, eyebrow } from "../ui";
import { defineComponent } from "./define";

export const stat = defineComponent({
  name: "show_stat",
  description:
    "One headline number with its label and optional change versus a previous period. Use for a single KPI; use show_bar_chart to compare several.",
  schema: z.object({
    label: z.string(),
    value: z.number(),
    unit: z.string().optional(),
    change: z.number().optional().describe("Percent change; negative for a decrease"),
  }),
  example: { label: "Active users", value: 12840, change: 4.2 },
  Component: ({ label, value, unit, change }) => (
    <article className={card} aria-label={label}>
      <p className={eyebrow}>{label}</p>
      <p className="font-heading text-3xl font-semibold tabular-nums">
        {value.toLocaleString()}
        {unit && <span className="text-muted-foreground"> {unit}</span>}
      </p>
      {change !== undefined && (
        // The sign carries the direction. Only a fall takes a colour, and the theme picks it.
        <p className={`tabular-nums ${change < 0 ? "text-destructive" : "text-muted-foreground"}`}>
          {change > 0 ? "+" : ""}
          {change}%
        </p>
      )}
    </article>
  ),
});
