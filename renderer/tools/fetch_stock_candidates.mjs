// Usage: node tools/fetch_stock_candidates.mjs <candidates.json> <outDir>
// candidates.json: { "theme-name": [pexelsPhotoId, ...], ... }  (ids come from pexels.com/photo/<slug>-<id>/ page URLs)
// Downloads each candidate to <outDir> (keep it OUTSIDE the repo), then:
//   - skips portrait images and anything under 1200px wide (slots are landscape and shown large)
//   - measures mean brightness from the real pixels and proposes dark / light / any
//   - writes <outDir>/meta.json and numbered contact sheets <outDir>/sheet-<theme>.png for human review
// Nothing here puts a file in stock/: that is a deliberate, separate step (optimize_stock.mjs) after review.
// Pexels License: free for commercial use, no attribution required; do not resell unaltered copies, do not imply
// endorsement by people or brands shown. https://www.pexels.com/license/
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { join, resolve } from "node:path";
import sharp from "sharp";

const [candidatesFile, outArg] = process.argv.slice(2);
if (!candidatesFile || !outArg) { console.error("usage: node tools/fetch_stock_candidates.mjs <candidates.json> <outDir>"); process.exit(2); }
const out = resolve(outArg);
mkdirSync(out, { recursive: true });
const candidates = JSON.parse(readFileSync(candidatesFile, "utf8"));
const UA = "Mozilla/5.0 (compatible; blizad-stock-curation/1.0)";
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function download(id) {
  const url = `https://images.pexels.com/photos/${id}/pexels-photo-${id}.jpeg?auto=compress&cs=tinysrgb&w=1600`;
  for (let attempt = 1; attempt <= 2; attempt++) {
    try {
      const res = await fetch(url, { headers: { "User-Agent": UA }, signal: AbortSignal.timeout(30000) });
      if (res.ok && (res.headers.get("content-type") ?? "").startsWith("image/")) return Buffer.from(await res.arrayBuffer());
      if (res.status === 404) return null;
    } catch { /* retry */ }
    await sleep(800);
  }
  return null;
}

const jobs = Object.entries(candidates).flatMap(([theme, ids]) => ids.map((id) => ({ theme, id })));
const kept = [], skipped = [];
let next = 0;
async function worker() {
  while (next < jobs.length) {
    const { theme, id } = jobs[next++];
    const buf = await download(id);
    await sleep(150); // polite: four lanes, a pause after each file
    if (!buf) { skipped.push({ theme, id, why: "download failed" }); continue; }
    const m = await sharp(buf).metadata();
    if (m.height > m.width) { skipped.push({ theme, id, why: "portrait" }); continue; }
    if (m.width < 1200) { skipped.push({ theme, id, why: `only ${m.width}px wide` }); continue; }
    const { data } = await sharp(buf).resize(64, 64, { fit: "inside" }).greyscale().raw().toBuffer({ resolveWithObject: true });
    const luma = data.reduce((a, b) => a + b, 0) / data.length / 255;
    const file = `${theme}-${id}.jpg`;
    writeFileSync(join(out, file), buf);
    kept.push({ theme, id, file, width: m.width, height: m.height, bytes: buf.length, luma: +luma.toFixed(3), mode: luma < 0.36 ? "dark" : luma > 0.58 ? "light" : "any", source: `https://www.pexels.com/photo/${id}/` });
  }
}
await Promise.all(Array.from({ length: 4 }, worker));
kept.sort((a, b) => a.theme.localeCompare(b.theme) || a.id - b.id);
writeFileSync(join(out, "meta.json"), JSON.stringify({ kept, skipped }, null, 1));

// Contact sheets: 4 columns of 400x260 thumbnails, each labelled with theme, id and the measured brightness.
const W = 400, H = 260, COLS = 4, ROWS = 3, PER = COLS * ROWS;
const themes = [...new Set(kept.map((k) => k.theme))];
for (const theme of themes) {
  const items = kept.filter((k) => k.theme === theme);
  for (let page = 0; page * PER < items.length; page++) {
    const slice = items.slice(page * PER, page * PER + PER);
    const rows = Math.ceil(slice.length / COLS);
    const layers = [];
    for (const [i, it] of slice.entries()) {
      const thumb = await sharp(join(out, it.file)).resize(W, H, { fit: "cover" }).jpeg({ quality: 70 }).toBuffer();
      const label = Buffer.from(`<svg width="${W}" height="28" xmlns="http://www.w3.org/2000/svg"><rect width="100%" height="100%" fill="#000" fill-opacity="0.72"/><text x="8" y="19" font-family="Arial" font-size="15" fill="#fff">${it.id}  ${it.mode} ${it.luma}</text></svg>`);
      const x = (i % COLS) * W, y = Math.floor(i / COLS) * H;
      layers.push({ input: thumb, left: x, top: y }, { input: label, left: x, top: y + H - 28 });
    }
    await sharp({ create: { width: W * COLS, height: H * rows, channels: 3, background: "#222" } }).composite(layers).png().toFile(join(out, `sheet-${theme}${items.length > PER ? `-${page + 1}` : ""}.png`));
  }
}
console.log(`kept ${kept.length}, skipped ${skipped.length} (${skipped.map((s) => s.why).reduce((a, w) => ((a[w.replace(/\d+px/, "Npx")] = (a[w.replace(/\d+px/, "Npx")] ?? 0) + 1), a), {}) && JSON.stringify(skipped.reduce((a, s) => ((a[s.why.replace(/\d+px/, "Npx")] = (a[s.why.replace(/\d+px/, "Npx")] ?? 0) + 1), a), {}))})`);
console.log(`sheets in ${out}`);
