// Usage: node tools/smoke_all.mjs <url> [outDir]. Loads the smoke page, fails if any supported component (v1 + v2)
// throws, logs a console error, or the page overflows horizontally. Checks 1440 and 390 wide.
import { createRequire } from "node:module";
import { resolve } from "node:path";
const require = createRequire(resolve(process.cwd(), "../../blizad/package.json"));
const { chromium } = require("playwright");
const [url, out] = process.argv.slice(2);
const expected = JSON.parse((await import("node:fs")).readFileSync("src/components/sections/supported.json", "utf8"));
const browser = await chromium.launch();
let bad = 0;
for (const [w, h] of [[1440, 900], [390, 844]]) {
  const page = await browser.newPage({ viewport: { width: w, height: h } });
  const errors = [];
  page.on("console", (m) => m.type() === "error" && errors.push(m.text()));
  page.on("pageerror", (e) => errors.push(String(e)));
  await page.goto(url, { waitUntil: "networkidle" });
  await page.waitForTimeout(1500);
  const res = await page.evaluate(() => window.__smoke);
  const missing = expected.filter((id) => !res?.[id]);
  const failed = Object.entries(res ?? {}).filter(([, r]) => !r.ok);
  const mounted = await page.locator("[data-smoke]").count();
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth > innerWidth);
  const wide = overflow ? await page.evaluate(() => [...document.querySelectorAll("[data-smoke]")]
    .filter((e) => e.scrollWidth > innerWidth + 1).map((e) => e.dataset.smoke)) : [];
  console.log(w, { mounted, missing, failed: failed.map(([id, r]) => `${id}: ${r.error}`), errors: errors.slice(0, 5), overflow, wide });
  if (out) await page.screenshot({ path: `${out}/smoke-${w}.png`, fullPage: true });
  bad += missing.length + failed.length + errors.length + (overflow ? 1 : 0) + (mounted === expected.length ? 0 : 1);
}
await browser.close();
process.exit(bad ? 1 : 0);
