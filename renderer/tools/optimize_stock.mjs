// Usage: node tools/optimize_stock.mjs <inputDir> <tags.json>
// Turns raw downloads into the stock library: <=1600px wide WebP under 250 KB (narrower if a grainy photo needs it), named by content hash, appended to
// stock/manifest.json. tags.json maps an ORIGINAL file name to its metadata:
//   { "IMG_0412.jpg": { "tags": ["wedding","couple"], "mode": "dark", "source": "unsplash.com/photos/...", "licence": "Unsplash" } }
// Files not listed in tags.json are skipped (and reported), so nothing is added untagged. Re-running is safe (same bytes, same name).
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import sharp from "sharp";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const stock = process.env.STOCK_DIR ? resolve(process.env.STOCK_DIR) : join(root, "stock");
const [inputDir, tagsFile] = process.argv.slice(2);
if (!inputDir || !tagsFile) { console.error("usage: node tools/optimize_stock.mjs <inputDir> <tags.json>"); process.exit(2); }
const tags = JSON.parse(readFileSync(tagsFile, "utf8"));
const manifestPath = join(stock, "manifest.json");
const manifest = existsSync(manifestPath) ? JSON.parse(readFileSync(manifestPath, "utf8")) : { images: [] };
mkdirSync(stock, { recursive: true });

let added = 0;
for (const [name, meta] of Object.entries(tags)) {
  const src = join(inputDir, name);
  if (!existsSync(src)) { console.warn(`skip ${name}: not found in ${inputDir}`); continue; }
  if (!meta.tags?.length || !meta.licence || !meta.source) { console.warn(`skip ${name}: needs tags, source and licence`); continue; }
  // Quality first (82 down to 46); if a grainy photo still will not fit 250 KB, step the width down (1600, 1400, 1200).
  let buf;
  search: for (const width of [1600, 1400, 1200]) {
    for (let quality = 82; quality >= 46; quality -= 6) {
      buf = await sharp(src).rotate().resize({ width, withoutEnlargement: true }).webp({ quality }).toBuffer();
      if (buf.length <= 250 * 1024) break search;
    }
  }
  const slug = name.replace(/\.[^.]+$/, "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 40) || "img";
  const file = `${slug}-${createHash("sha256").update(buf).digest("hex").slice(0, 8)}.webp`;
  writeFileSync(join(stock, file), buf);
  const m = await sharp(buf).metadata();
  const entry = { file, tags: meta.tags.map((t) => t.toLowerCase()), mode: meta.mode ?? "any", orientation: m.width >= m.height ? "landscape" : "portrait", source: meta.source, licence: meta.licence };
  const at = manifest.images.findIndex((i) => i.file === file);
  if (at >= 0) manifest.images[at] = entry; else { manifest.images.push(entry); added++; }
  console.log(`${name} -> ${file} (${(buf.length / 1024).toFixed(0)} KB)`);
}
writeFileSync(manifestPath, JSON.stringify(manifest, null, 2) + "\n");
console.log(`added ${added}, library now has ${manifest.images.length} images. Run: node tools/check_stock.mjs`);
