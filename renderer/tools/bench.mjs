// Usage: node tools/bench.mjs [liveOutDir]. Build-time benchmark over the golden live outputs.
// PROXY: the renderer is single-page only, so multi-page plans are flattened into one page (same sections, same
// component set). Tokens are the archetype defaults + the plan accent (the real tokens come from Python's resolve_tokens).
// Runs every brief sequentially (cold, no cache), then all of them again with concurrency 2 (the worker's setting).
import { readFileSync, readdirSync, rmSync, mkdtempSync, statSync } from "node:fs";
import { randomUUID } from "node:crypto";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { buildVersion } from "../render/build.js";

const dir = resolve(process.argv[2] ?? "../api/.live_out");
const archetypes = JSON.parse(readFileSync("../api/app/library/archetypes.json", "utf8"));
const files = readdirSync(dir).filter((f) => /^brief\d+\.json$/.test(f)).sort();

const sizeOf = (p) => readdirSync(p, { withFileTypes: true }).reduce((n, e) => n + (e.isDirectory() ? sizeOf(join(p, e.name)) : statSync(join(p, e.name)).size), 0);
const pct = (xs, p) => { const s = [...xs].sort((a, b) => a - b); return s[Math.min(s.length - 1, Math.ceil((p / 100) * s.length) - 1)]; };

function versionFor(file) {
  const { plan, content } = JSON.parse(readFileSync(join(dir, file), "utf8"));
  const sections = plan.pages.flatMap((p) => p.sections);
  const keys = sections.map((s) => s.key);
  if (new Set(keys).size !== keys.length) throw new Error(`${file}: duplicate section keys across pages`);
  const flat = { ...plan, pages: [{ slug: "/", title: "Home", sections }] };
  return {
    file, sections: sections.length, pages: plan.pages.length,
    version: {
      id: randomUUID(), project_id: randomUUID(), build_hash: null, plan: flat, content,
      tokens: { tokens: { ...archetypes[plan.archetype].tokens, accent: plan.theme.accent }, theme: plan.theme, seed: 0, notes: [] },
    },
  };
}

const out = mkdtempSync(join(tmpdir(), "wb-bench-"));
const jobs = files.map(versionFor);
const time = async (j) => {
  const t = performance.now();
  try { await buildVersion({ version: j.version, buildsDir: out }); return { ms: performance.now() - t }; }
  catch (e) { return { ms: performance.now() - t, error: e.message.slice(0, 160) }; }
};

console.log("sequential (cold):");
const seq = [];
for (const j of jobs) {
  const r = await time(j);
  seq.push(r);
  const bytes = r.error ? 0 : sizeOf(join(out, j.version.project_id, j.version.id));
  console.log(`  ${j.file} ${j.pages}p/${j.sections}s  ${(r.ms / 1000).toFixed(1)}s  ${(bytes / 1024).toFixed(0)} KB${r.error ? "  FAILED: " + r.error : ""}`);
}
const ok = seq.filter((r) => !r.error).map((r) => r.ms / 1000);
console.log(`  p50 ${pct(ok, 50).toFixed(1)}s  p95 ${pct(ok, 95).toFixed(1)}s  max ${Math.max(...ok).toFixed(1)}s  (${ok.length}/${seq.length} ok)`);

console.log("concurrency 2 (fresh ids):");
const again = files.map(versionFor);
const conc = [];
const t0 = performance.now();
await Promise.all([0, 1].map(async (lane) => { for (let i = lane; i < again.length; i += 2) conc.push((await time(again[i])).ms / 1000); }));
console.log(`  wall ${((performance.now() - t0) / 1000).toFixed(1)}s for ${again.length} builds  per-build p50 ${pct(conc, 50).toFixed(1)}s p95 ${pct(conc, 95).toFixed(1)}s`);
rmSync(out, { recursive: true, force: true });
