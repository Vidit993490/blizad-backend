// Usage: node tools/stock_coverage.mjs [dir-with-brief*.json]   (default ../api/.live_out)
// For every real generated site, runs the same picker the renderer uses and reports how many image slots would get a
// stock photo versus keep the gradient, plus the slots that stay empty so weak tags can be fixed with data.
// Slots that stay empty are by design (a wrong photo is worse than a gradient); this shows which ones are worth tagging for.
import { readFileSync, readdirSync } from "node:fs";
import { join, resolve } from "node:path";
import { explainMatch, injectImages, loadManifest } from "../render/stock.js";

const dir = resolve(process.argv.slice(2).find((a) => !a.startsWith("--")) ?? "../api/.live_out");
const manifest = loadManifest();
const files = readdirSync(dir).filter((f) => /^brief\d+\.json$/.test(f)).sort();
let total = 0, filled = 0;
const empty = [];

function slots(value, path, out, inAvatars = false) {
  if (Array.isArray(value)) value.forEach((v, i) => slots(v, `${path}.${i}`, out, inAvatars));
  else if (value && typeof value === "object") {
    if (typeof value.alt === "string" && ("image_prompt" in value || "src" in value)) { if (!inAvatars) out.push({ path, slot: value }); return; }
    for (const [k, v] of Object.entries(value)) slots(v, `${path}.${k}`, out, inAvatars || /^avatars?$/.test(k));
  }
}

for (const f of files) {
  const { plan, content } = JSON.parse(readFileSync(join(dir, f), "utf8"));
  const order = plan.pages.flatMap((p) => p.sections.map((s) => s.key));
  const mode = plan.theme?.mode;
  const before = []; slots(content, "", before);
  const { content: after, used } = injectImages({ content, order, mode, manifest });
  const got = []; slots(after, "", got);
  const hit = got.filter((g) => g.slot.src).length;
  total += before.length; filled += hit;
  if (process.argv.includes("--explain") && process.argv.includes(`--only=${f.replace(".json", "")}`)) {
    for (const g of got) console.log(`   ${g.path.padEnd(34)} ${(g.slot.alt + " | " + (g.slot.image_prompt ?? "")).slice(0, 78).padEnd(78)} -> ${g.slot.src ? g.slot.src.split("/").pop().replace(/-[0-9a-f]{8}\.webp$/, "") + "   [" + explainMatch(g.slot, g.slot.src.split("/").pop(), manifest).join(" ") + "]" : "(gradient)"}`);
  }
  console.log(`${f}  ${plan.archetype.padEnd(18)} ${mode.padEnd(5)} slots ${String(before.length).padStart(2)}  photos ${String(hit).padStart(2)}  (${used.length} distinct)`);
  for (const g of got.filter((x) => !x.slot.src)) empty.push(`${f} ${g.path}: ${(g.slot.alt + " | " + (g.slot.image_prompt ?? "")).slice(0, 110)}`);
}
console.log(`\n${filled} of ${total} image slots got a photo (${Math.round((filled / total) * 100)}%). The rest keep the gradient.`);
if (process.argv.includes("--list")) console.log("\nstill empty:\n" + empty.map((e) => "  " + e).join("\n"));
else console.log("(run with --list to see the slots that stay empty)");
