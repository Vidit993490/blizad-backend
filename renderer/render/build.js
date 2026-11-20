// Build one wb_versions row into static files under <buildsDir>/<project>/<version>/.
import { spawn } from "node:child_process";
import { createHash } from "node:crypto";
import { cpSync, existsSync, mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync, renameSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { RenderError } from "./errors.js";
import { fontsForTypePair } from "./fonts-v2.js";
import { fontsFor, indexHtml } from "./layout.js";
import { buildEntry } from "./page.js";
import { STOCK_DIR } from "./stock.js";
import { tokensToCss } from "./tokens.js";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const BUILD_TIMEOUT_MS = 120_000;
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/;

function filesUnder(dir) {
  return readdirSync(dir, { withFileTypes: true }).flatMap((e) => (e.isDirectory() ? filesUnder(join(dir, e.name)) : [join(dir, e.name)]));
}

/** Changes whenever any extracted component, style or the render code changes. */
export function templateVersion() {
  const h = createHash("sha256");
  for (const f of [...filesUnder(join(root, "src")), ...filesUnder(join(root, "render"))].sort()) h.update(f.slice(root.length)).update(readFileSync(f));
  const manifest = join(STOCK_DIR, "manifest.json");
  if (existsSync(manifest)) h.update("stock").update(readFileSync(manifest)); // changing the image library must rebuild
  return `slice-${h.digest("hex").slice(0, 12)}`;
}

export function buildHash(version, template) {
  return createHash("sha256").update(JSON.stringify([template, version.plan, version.content, version.tokens])).digest("hex");
}

export function outputDir(buildsDir, projectId, versionId) {
  if (!UUID.test(projectId) || !UUID.test(versionId)) throw new RenderError("ids must be uuids");
  return join(buildsDir, projectId, versionId);
}

function runBuild(dir, signal) {
  return new Promise((resolveRun, reject) => {
    const child = spawn(process.execPath, [join(root, "render/build_site.mjs"), dir], {
      cwd: root,
      stdio: ["ignore", "ignore", "pipe"],
      env: { PATH: process.env.PATH, NODE_ENV: "production" }, // no database URL or other secrets reach the build
    });
    let stderr = "";
    child.stderr.on("data", (d) => (stderr = (stderr + d).slice(-2000)));
    const kill = () => child.kill("SIGKILL");
    const timer = setTimeout(() => { kill(); reject(new Error(`build exceeded ${BUILD_TIMEOUT_MS / 1000}s`)); }, BUILD_TIMEOUT_MS);
    signal?.addEventListener("abort", () => { kill(); clearTimeout(timer); reject(new Error("build aborted")); }, { once: true });
    child.on("error", (e) => { clearTimeout(timer); reject(e); });
    child.on("close", (code) => {
      clearTimeout(timer);
      if (code === 0) resolveRun();
      else reject(new Error(`vite exited ${code}: ${stderr.trim()}`));
    });
  });
}

/** Returns { buildHash, templateVersion, skipped }. Throws RenderError for unrenderable input, Error for build failures. */
export async function buildVersion({ version, buildsDir, signal, stockDir = STOCK_DIR }) {
  const template = templateVersion();
  const hash = buildHash(version, template);
  const target = outputDir(buildsDir, version.project_id, version.id);

  if (version.build_hash === hash && existsSync(join(target, "index.html"))) return { buildHash: hash, templateVersion: template, skipped: true };

  const plan = version.plan;
  // v2 plans carry a Style DNA with its own type pair; v1 plans keep the archetype's font pairs.
  const fonts = plan?.style?.type ? fontsForTypePair(plan.style.type) : fontsFor(plan?.archetype, plan?.theme?.font_pair);
  // wb_versions.tokens is { tokens: {css custom properties}, theme, seed, notes } (api/app/jobs/runner.py version_payload).
  // Only the inner map is CSS; theme/seed/notes are metadata and must never reach the stylesheet.
  if (!version.tokens || typeof version.tokens.tokens !== "object") throw new RenderError('tokens: expected { tokens: {...} } as written by the pipeline');
  const tokensCss = tokensToCss(version.tokens.tokens);
  const { source, contentJson, images } = buildEntry({ plan, content: version.content, fontImports: fonts.imports, stockDir });

  const work = join(root, ".work", `${version.id}-${process.pid}-${Date.now()}`);
  mkdirSync(work, { recursive: true });
  try {
    writeFileSync(join(work, "index.html"), indexHtml(version.content?.nav?.brand ?? "Preview"));
    writeFileSync(join(work, "entry.tsx"), source);
    writeFileSync(join(work, "content.json"), contentJson);
    writeFileSync(join(work, "tokens.css"), tokensCss);
    writeFileSync(join(work, "fonts.css"), fonts.css);
    writeFileSync(join(work, "styles.css"), `${readFileSync(join(root, "src/styles/globals.css"), "utf8")}\n@source "../../src";\n`);
    await runBuild(work, signal);

    mkdirSync(dirname(target), { recursive: true });
    const staging = `${target}.tmp-${process.pid}`;
    rmSync(staging, { recursive: true, force: true });
    cpSync(join(work, "dist"), staging, { recursive: true });
    // Only the images this page actually uses (file names are content-hashed, so /assets/ caching is safe).
    if (images.length) {
      mkdirSync(join(staging, "assets", "stock"), { recursive: true });
      for (const file of images) cpSync(join(stockDir, file), join(staging, "assets", "stock", file));
    }
    rmSync(target, { recursive: true, force: true });
    renameSync(staging, target);
  } finally {
    rmSync(work, { recursive: true, force: true });
  }
  return { buildHash: hash, templateVersion: template, skipped: false };
}
