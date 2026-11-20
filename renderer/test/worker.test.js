import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, existsSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { runJob } from "../worker.js";
import * as jobs from "../render/jobs.js";
import { asRenderer, makeDb, seedJob } from "./db.js";
import { makeVersion } from "./fixtures.js";

const quiet = { log() {}, error() {} };
const base = "http://localhost:8787";
const state = async (pg, id) => (await pg.query(`select status, stage, attempts, error_code, error_detail from wb_jobs where id = $1`, [id])).rows[0];

test("claim only takes stage='render' jobs, oldest first, never a Python-stage job", async () => {
  const pg = await makeDb();
  await seedJob(pg, { stage: "plan" });
  const db = asRenderer(pg);
  assert.equal(await jobs.claim(db), null);
  const a = await seedJob(pg, { version: makeVersion() });
  const claimed = await jobs.claim(db);
  assert.equal(claimed.id, a.job);
  assert.equal(claimed.attempts, 1);
  assert.equal(await jobs.claim(db), null);
});

test("a queued render job is built, gets a preview_url, and ends succeeded", async () => {
  const pg = await makeDb();
  const db = asRenderer(pg);
  const buildsDir = mkdtempSync(join(tmpdir(), "wb-w-"));
  const s = await seedJob(pg, { version: makeVersion() });
  const job = await jobs.claim(db);
  assert.equal(await runJob({ db, job, buildsDir, previewBaseUrl: base, log: quiet }), "succeeded");
  const v = (await pg.query(`select preview_url, build_hash, template_version from wb_versions where id = $1`, [s.version])).rows[0];
  assert.equal(v.preview_url, `${base}/p/${s.project}/${s.version}/`);
  assert.match(v.build_hash, /^[0-9a-f]{64}$/);
  assert.match(v.template_version, /^slice-/);
  assert.ok(existsSync(join(buildsDir, s.project, s.version, "index.html")));
  assert.equal((await state(pg, s.job)).status, "succeeded");
});

test("an unrenderable plan fails at once with build_failed and does not retry", async () => {
  const pg = await makeDb();
  const db = asRenderer(pg);
  const bad = makeVersion(); bad.content.hero.primary.href = "javascript:alert(1)";
  const s = await seedJob(pg, { version: bad });
  const job = await jobs.claim(db);
  assert.equal(await runJob({ db, job, buildsDir: mkdtempSync(join(tmpdir(), "wb-w-")), previewBaseUrl: base, log: quiet }), "failed");
  const row = await state(pg, s.job);
  assert.equal(row.status, "failed");
  assert.equal(row.error_code, "build_failed");
  assert.match(row.error_detail, /scheme/);
});

test("an infrastructure error requeues once, then fails on the last attempt", async () => {
  const pg = await makeDb();
  const db = asRenderer(pg);
  const s = await seedJob(pg, { version: makeVersion() });
  const broken = join(tmpdir(), "wb-not-a-dir-file");
  (await import("node:fs")).writeFileSync(broken, "x"); // a file where a directory is needed: mkdir fails
  let job = await jobs.claim(db);
  assert.equal(await runJob({ db, job, buildsDir: broken, previewBaseUrl: base, log: quiet }), "requeued");
  assert.equal((await state(pg, s.job)).status, "queued");
  job = await jobs.claim(db);
  assert.equal(job.attempts, 2);
  assert.equal(await runJob({ db, job, buildsDir: broken, previewBaseUrl: base, log: quiet }), "failed");
  assert.equal((await state(pg, s.job)).error_code, "build_failed");
});

test("a job the reaper took back is not overwritten by a late result", async () => {
  const pg = await makeDb();
  const db = asRenderer(pg);
  const s = await seedJob(pg, { version: makeVersion() });
  const job = await jobs.claim(db);
  await pg.query(`update wb_jobs set status = 'queued', locked_at = null where id = $1`, [s.job]); // what reap() does
  assert.equal(await jobs.heartbeat(db, job.id), false);
  assert.equal(await jobs.succeed(db, job, s.version, { buildHash: "h", templateVersion: "t", previewUrl: "u" }), false);
  assert.equal((await state(pg, s.job)).status, "queued");
  assert.equal(await jobs.fail(db, job, new Error("x"), { retryable: false }), "lost");
});

test("the wb_renderer role cannot touch columns outside its grants", async () => {
  const pg = await makeDb();
  const db = asRenderer(pg);
  const s = await seedJob(pg, { version: makeVersion() });
  await assert.rejects(db.query(`update wb_versions set plan = '{}' where id = $1`, [s.version]), /permission denied/);
  await assert.rejects(db.query(`update wb_jobs set request_text = 'x' where id = $1`, [s.job]), /permission denied/);
  await assert.rejects(db.query(`select * from wb_usage`), /permission denied/);
});
