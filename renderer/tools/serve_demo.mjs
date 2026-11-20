// Dev helper: build versions and serve them exactly like production. Prints one preview URL per version.
//   node tools/serve_demo.mjs                      the fixture version
//   node tools/serve_demo.mjs a.json [b.json ...]  wb_versions payloads (e.g. api/.live_out/brief6.json from run_live.py)
import { mkdtempSync, readFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { basename, join } from "node:path";
import { buildVersion } from "../render/build.js";
import { createPreviewServer } from "../server.js";
import { makeVersion, PROJECT } from "../test/fixtures.js";

const files = process.argv.slice(2);
// Deterministic uuids per file so the preview URLs stay the same across runs.
const versionId = (i) => `22222222-2222-4222-8222-${String(i + 1).padStart(12, "0")}`;
const versions = files.length
  ? files.map((f, i) => ({ ...JSON.parse(readFileSync(f, "utf8")), id: versionId(i), project_id: PROJECT, build_hash: null, label: basename(f) }))
  : [{ ...makeVersion(), label: "fixture" }];

const buildsDir = mkdtempSync(join(tmpdir(), "wb-demo-"));
for (const v of versions) await buildVersion({ version: v, buildsDir });
// APP_ORIGIN: the page allowed to frame these previews (CSP frame-ancestors), e.g. the Blizad dev server.
createPreviewServer({ buildsDir, appOrigin: process.env.APP_ORIGIN ?? "http://localhost:3000" }).listen(Number(process.env.PORT ?? 0), function () {
  for (const v of versions) console.log(`${v.label}  http://localhost:${this.address().port}/p/${PROJECT}/${v.id}/`);
});
