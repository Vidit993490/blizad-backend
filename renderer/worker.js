// Pull loop for stage='render' jobs. Runs as the wb_renderer database role (RENDERER_DATABASE_URL).
import pg from "pg";
import { buildVersion } from "./render/build.js";
import { RenderError } from "./render/errors.js";
import * as jobs from "./render/jobs.js";

const HEARTBEAT_MS = 30_000;
const IDLE_MS = 2_000;
const ERROR_BACKOFF_MS = 30_000;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

/** Handle one claimed job. Returns "succeeded" | "failed" | "requeued" | "lost". */
export async function runJob({ db, job, buildsDir, previewBaseUrl, log = console }) {
  const abort = new AbortController();
  let lost = false;
  const beat = setInterval(async () => {
    try {
      if (!(await jobs.heartbeat(db, job.id))) { lost = true; abort.abort(); }
    } catch (e) {
      log.error(`job ${job.id}: heartbeat failed: ${e.message}`);
    }
  }, HEARTBEAT_MS);
  try {
    const version = await jobs.loadVersion(db, job.id);
    if (!version) throw new RenderError("no version row for this job");
    const built = await buildVersion({ version, buildsDir, signal: abort.signal });
    if (lost) return "lost";
    const previewUrl = `${previewBaseUrl}/p/${version.project_id}/${version.id}/`;
    const ok = await jobs.succeed(db, job, version.id, { ...built, previewUrl });
    return ok ? "succeeded" : "lost";
  } catch (error) {
    if (lost) return "lost";
    log.error(`job ${job.id}: ${error.message}`);
    return jobs.fail(db, job, error, { retryable: !(error instanceof RenderError) });
  } finally {
    clearInterval(beat);
  }
}

export async function loop({ db, buildsDir, previewBaseUrl, concurrency = 2, signal, log = console }) {
  const lane = async () => {
    while (!signal?.aborted) {
      let job = null;
      try { job = await jobs.claim(db); } catch (e) {
        // Back off after a DB error (bad password, lockout): hammering the pooler only prolongs a circuit-breaker block.
        log.error(`claim failed: ${e.message} (retrying in ${ERROR_BACKOFF_MS / 1000}s)`);
        await sleep(ERROR_BACKOFF_MS);
      }
      if (!job) { await sleep(IDLE_MS); continue; }
      log.log(`job ${job.id}: ${await runJob({ db, job, buildsDir, previewBaseUrl, log })}`);
    }
  };
  await Promise.all(Array.from({ length: concurrency }, lane));
}

if (import.meta.url === `file://${process.argv[1].replaceAll("\\", "/")}` || process.argv[1]?.endsWith("worker.js")) {
  const url = process.env.RENDERER_DATABASE_URL;
  if (!url) throw new Error("RENDERER_DATABASE_URL is required (the wb_renderer role, not the service role)");
  const db = new pg.Pool({ connectionString: url, max: 4 });
  const stop = new AbortController();
  for (const s of ["SIGINT", "SIGTERM"]) process.on(s, () => stop.abort());
  await loop({
    db,
    buildsDir: process.env.BUILDS_DIR ?? "./builds",
    previewBaseUrl: (process.env.PREVIEW_BASE_URL ?? "http://localhost:8787").replace(/\/$/, ""),
    signal: stop.signal,
  });
  await db.end();
}
