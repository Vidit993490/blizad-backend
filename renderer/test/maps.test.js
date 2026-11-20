import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, readFileSync, readdirSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { buildVersion } from "../render/build.js";
import { makeVersion } from "./fixtures.js";

const fixtures = JSON.parse(readFileSync(new URL("../src/smoke/fixtures.json", import.meta.url), "utf8"));

test("the contact map is a link out, never an embedded google iframe (the preview CSP blocks frames)", async () => {
  const version = makeVersion();
  version.plan.pages[0].sections.push({ key: "visit", id: "CONTACT-02", surface: "base", intent: "" });
  version.content.visit = { ...fixtures["CONTACT-02"], address: "12 Park Road, Raipur", map_query: "12 Park Road, Raipur" };
  const buildsDir = mkdtempSync(join(tmpdir(), "wb-maps-"));
  await buildVersion({ version, buildsDir, stockDir: mkdtempSync(join(tmpdir(), "wb-nostock-")) });
  const out = join(buildsDir, version.project_id, version.id, "assets");
  const js = readdirSync(out).filter((f) => f.endsWith(".js")).map((f) => readFileSync(join(out, f), "utf8")).join("");
  assert.ok(js.includes("https://www.google.com/maps/search/?api=1&query="), "link to Google Maps");
  assert.ok(js.includes("Open in Google Maps"));
  assert.ok(!js.includes("output=embed"), "no embedded map");
  assert.ok(!js.includes("google.com/maps?q="), "no embed URL");
});
