// `bun run test`: the styling lock and the schemas, for every entry in the catalogue. No browser and
// no agent. A new component is covered as soon as it is in catalogue/index.ts.
import { describe, expect, test } from "bun:test";
import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { catalogue, type CanvasComponent } from "../src/catalogue";
import { parseArgs } from "../src/catalogue/define";

// What the canvas does with a tool call: parse the arguments, render what was parsed.
function place(entry: CanvasComponent, args: Record<string, unknown>): string {
  const parsed = parseArgs(entry, JSON.stringify(args));
  if ("error" in parsed) throw new Error(parsed.error);
  return renderToStaticMarkup(createElement(entry.Component, parsed.props));
}

test("every name is used once", () => {
  const names = catalogue.map((entry) => entry.name);
  expect(names).toEqual([...new Set(names)]);
});

for (const entry of catalogue) {
  describe(entry.name, () => {
    test("renders its example", () => {
      expect(place(entry, entry.example)).not.toBe("");
    });

    test("ignores styling the agent sends", () => {
      const styled = { ...entry.example, style: { color: "red" }, className: "from-agent" };
      expect(place(entry, styled)).toBe(place(entry, entry.example));
    });

    test("refuses arguments with a required field left out", () => {
      for (const [key, field] of Object.entries(entry.schema.shape)) {
        if (field.safeParse(undefined).success) continue; // optional, or has a default
        const { [key]: _, ...rest } = entry.example;
        expect(parseArgs(entry, JSON.stringify(rest))).toHaveProperty("error");
      }
    });
  });
}
