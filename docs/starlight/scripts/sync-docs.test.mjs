// Run with `npm test`. Runs the real sync, so it rewrites the git-ignored generated pages.
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { fileURLToPath } from "node:url";
import { BASE, REPO } from "../site.mjs";

execFileSync(process.execPath, [fileURLToPath(new URL("sync-docs.mjs", import.meta.url))]);
const page = (slug) => readFileSync(new URL(`../src/content/docs/${slug}.md`, import.meta.url), "utf8");

test("a link to a README section goes to GitHub, because the home page has no such section", () => {
  assert.ok(page("reference/catalog").includes(`](${REPO}/blob/main/README.md#plugins)`));
  assert.ok(page("get-started").includes(`](${REPO}/blob/main/README.md#prerequisites)`));
});

test("a link to a published page stays on the site", () => {
  assert.ok(page("plugins/ceh-testing").includes(`](${BASE}/reference/environment-variables/)`));
});
