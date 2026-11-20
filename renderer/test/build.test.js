import { test } from "node:test";
import assert from "node:assert/strict";
import { existsSync, mkdtempSync, readFileSync, readdirSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { buildVersion } from "../render/build.js";
import { RenderError } from "../render/errors.js";
import { makeVersion, PROJECT, VERSION } from "./fixtures.js";

test("builds a hand-written plan in under 45s and writes index.html + assets", async () => {
  const buildsDir = mkdtempSync(join(tmpdir(), "wb-builds-"));
  const t0 = Date.now();
  const r = await buildVersion({ version: makeVersion(), buildsDir });
  const secs = (Date.now() - t0) / 1000;
  console.log(`# build took ${secs.toFixed(1)}s`);
  assert.ok(secs < 45);
  const out = join(buildsDir, PROJECT, VERSION);
  assert.ok(existsSync(join(out, "index.html")));
  assert.ok(readdirSync(join(out, "assets")).some((f) => f.endsWith(".js")));
  const css = readdirSync(join(out, "assets")).filter((f) => f.endsWith(".css")).map((f) => readFileSync(join(out, "assets", f), "utf8")).join("");
  assert.match(css, /--accent:\s*#C8F135/i);
  assert.equal(r.skipped, false);
  const again = await buildVersion({ version: makeVersion({ build_hash: r.buildHash }), buildsDir });
  assert.equal(again.skipped, true);
});

test("rejects javascript: and data: hrefs before building", async () => {
  const buildsDir = mkdtempSync(join(tmpdir(), "wb-builds-"));
  for (const bad of ["javascript:alert(1)", "data:text/html,<script>1</script>", " JaVaScRiPt:alert(1)", "//evil.example"]) {
    const v = makeVersion();
    v.content.hero.primary.href = bad;
    await assert.rejects(buildVersion({ version: v, buildsDir }), RenderError, bad);
  }
});

test("rejects unknown components, multi-page plans and hostile token values", async () => {
  const buildsDir = mkdtempSync(join(tmpdir(), "wb-builds-"));
  const a = makeVersion(); a.plan.pages[0].sections[0].id = "HERO-99";
  await assert.rejects(buildVersion({ version: a, buildsDir }), /not available/);
  const b = makeVersion(); b.plan.pages.push({ slug: "/x", title: "x", sections: [] });
  await assert.rejects(buildVersion({ version: b, buildsDir }), /single-page/);
  const c = makeVersion(); c.tokens.tokens.accent = "red;} body{display:none";
  await assert.rejects(buildVersion({ version: c, buildsDir }), /bad value/);
});

test("rejects non-uuid ids so output paths cannot escape", async () => {
  await assert.rejects(buildVersion({ version: makeVersion({ id: "../../etc" }), buildsDir: tmpdir() }), /uuids/);
});
