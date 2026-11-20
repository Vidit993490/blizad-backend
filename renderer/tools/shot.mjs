// Usage: node tools/shot.mjs <url> <outDir>. Fails on any console error or page error.
import { createRequire } from "node:module";
import { resolve } from "node:path";
const require = createRequire(resolve(process.cwd(), "../../blizad/package.json"));
const { chromium } = require("playwright");
const [url, out] = process.argv.slice(2);
const browser = await chromium.launch();
let bad = 0;
for (const [w, h] of [[1440, 900], [390, 844]]) {
  const page = await browser.newPage({ viewport: { width: w, height: h } });
  const errors = [];
  page.on("console", (m) => m.type() === "error" && errors.push(m.text()));
  page.on("pageerror", (e) => errors.push(String(e)));
  await page.goto(url, { waitUntil: "networkidle" });
  await page.waitForTimeout(1800);
  await page.screenshot({ path: `${out}/top-${w}.png` });
  await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
  await page.waitForTimeout(1800);
  await page.screenshot({ path: `${out}/bottom-${w}.png` });
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth > innerWidth);
  console.log(w, "errors:", errors.length, "h-overflow:", overflow, errors.slice(0, 3));
  bad += errors.length + (overflow ? 1 : 0);
}
await browser.close();
process.exit(bad ? 1 : 0);
