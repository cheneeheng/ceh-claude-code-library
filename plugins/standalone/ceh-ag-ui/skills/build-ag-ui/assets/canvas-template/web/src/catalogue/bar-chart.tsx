import { z } from "zod";
import { card, cardTitle } from "../ui";
import { defineComponent } from "./define";

// Whole class names, so Tailwind finds them: the series colours from the theme's chart ramp.
const SERIES = ["bg-chart-1", "bg-chart-2", "bg-chart-3", "bg-chart-4"];

export const barChart = defineComponent({
  name: "show_bar_chart",
  description: "Compare a handful of values by length, such as totals per category. Up to about 12 bars.",
  schema: z.object({
    title: z.string(),
    unit: z.string().optional(),
    bars: z.array(z.object({ label: z.string(), value: z.number().nonnegative() })).min(1).max(12),
  }),
  example: { title: "Signups by channel", bars: [{ label: "Search", value: 540 }, { label: "Social", value: 310 }, { label: "Email", value: 190 }] },
  Component: ({ title, unit, bars }) => {
    const max = Math.max(...bars.map((b) => b.value)) || 1;
    return (
      <article className={card}>
        <h2 className={cardTitle}>{title}</h2>
        <ul className="grid grid-cols-[max-content_max-content_1fr] items-center gap-x-4 gap-y-2">
          {bars.map((bar, i) => (
            <li key={bar.label} className="contents">
              <span>{bar.label}</span>
              <span className="tabular-nums">
                {bar.value.toLocaleString()}
                {unit && ` ${unit}`}
              </span>
              {/* Width comes from the data. */}
              <div className="h-2 rounded-full bg-muted" aria-hidden="true">
                <div className={`h-full rounded-full ${SERIES[i % 4]}`} style={{ width: `${(bar.value / max) * 100}%` }} />
              </div>
            </li>
          ))}
        </ul>
      </article>
    );
  },
});
