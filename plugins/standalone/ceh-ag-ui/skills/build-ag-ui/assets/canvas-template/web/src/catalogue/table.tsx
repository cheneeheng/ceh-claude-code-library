import { z } from "zod";
import { card, cardTitle } from "../ui";
import { defineComponent } from "./define";

const cell = z.union([z.string(), z.number()]);

export const table = defineComponent({
  name: "show_table",
  description: "Rows of records with named columns. Use when the user needs to scan or compare records.",
  schema: z.object({
    title: z.string(),
    columns: z.array(z.string()).min(1),
    rows: z.array(z.array(cell)).describe("Each row has one cell per column, in column order"),
  }),
  example: {
    title: "Top regions",
    columns: ["Region", "Orders", "Revenue"],
    rows: [["North", 412, "$38,200"], ["South", 367, "$31,900"]],
  },
  Component: ({ title, columns, rows }) => (
    <article className={card}>
      {/* Cells wrap; the table scrolls sideways only when a phone is too narrow for it. */}
      <div className="overflow-x-auto">
        <table className="w-full text-sm">
        <caption className={`${cardTitle} mb-2 text-left`}>{title}</caption>
        <thead>
          <tr className="border-b">{columns.map((c) => <th key={c} scope="col" className="h-10 px-2 text-left font-medium">{c}</th>)}</tr>
        </thead>
        <tbody>
          {rows.map((row, i) => (
            <tr key={i} className="border-b last:border-0 hover:bg-muted/50">
              {columns.map((c, j) => (
                <td key={c} className={`p-2 ${typeof row[j] === "number" ? "tabular-nums" : ""}`}>{row[j] ?? ""}</td>
              ))}
            </tr>
          ))}
        </tbody>
        </table>
      </div>
    </article>
  ),
});
