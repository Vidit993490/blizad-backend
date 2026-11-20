// Usage: node tools/check_stock.mjs [--min N]. Fails (exit 1) when the stock library is not shippable.
// Checks: manifest valid, every file exists and is a real WebP <=250 KB and <=1600px wide, source + licence recorded,
// and coverage: at least N images (default 24) with >=6 dark and >=6 light, so every aesthetic has something to show.
import { existsSync, readFileSync, readdirSync, statSync } from "node:fs";
import { join } from "node:path";
import sharp from "sharp";
import { STOCK_DIR, loadManifest } from "../render/stock.js";

const min = Number(process.argv[process.argv.indexOf("--min") + 1]) || 24;
const problems = [];
const manifest = loadManifest(); // throws on unsafe names, missing tags, bad mode
const seen = new Set();
for (const i of manifest.images) {
  if (seen.has(i.file)) problems.push(`${i.file}: listed twice`);
  seen.add(i.file);
  const path = join(STOCK_DIR, i.file);
  if (!existsSync(path)) { problems.push(`${i.file}: file missing`); continue; }
  if (statSync(path).size > 250 * 1024) problems.push(`${i.file}: over 250 KB`);
  try {
    const m = await sharp(path).metadata();
    if (m.format !== "webp") problems.push(`${i.file}: not a WebP`);
    if (m.width > 1600) problems.push(`${i.file}: wider than 1600px`);
  } catch { problems.push(`${i.file}: unreadable image`); }
  if (!i.source || !i.licence) problems.push(`${i.file}: source and licence are required`);
}
for (const f of readdirSync(STOCK_DIR).filter((f) => f.endsWith(".webp"))) if (!seen.has(f)) problems.push(`${f}: on disk but not in manifest.json`);
const count = (mode) => manifest.images.filter((i) => (i.mode ?? "any") === mode).length;
if (manifest.images.length < min) problems.push(`only ${manifest.images.length} images, need at least ${min}`);
if (count("dark") < 6) problems.push(`only ${count("dark")} dark images, need 6`);
if (count("light") < 6) problems.push(`only ${count("light")} light images, need 6`);
console.log(`${manifest.images.length} images (${count("dark")} dark, ${count("light")} light, ${count("any")} any)`);
if (problems.length) { console.error(problems.map((p) => `  - ${p}`).join("\n")); process.exit(1); }
console.log("stock library OK");
