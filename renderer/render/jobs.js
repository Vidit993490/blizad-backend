// The wb_jobs side of the contract (supabase/migrations/0001_init.sql header). `db` is anything with
// query(text, params) -> { rows, rowCount | affectedRows }: a pg Pool in production, PGlite in tests.
// Touches only the columns granted to wb_renderer.
const MAX_ATTEMPTS = 2;
const count = (r) => r.rowCount ?? r.affectedRows ?? 0;

export async function claim(db) {
  const r = await db.query(
    `update wb_jobs set status = 'running', locked_at = now(), attempts = attempts + 1
     where id = (select id from wb_jobs where status = 'queued' and stage = 'render' order by created_at for update skip locked limit 1)
     returning id::text, project_id::text, attempts`,
  );
  return r.rows[0] ?? null;
}

export async function loadVersion(db, jobId) {
  const r = await db.query(
    `select id::text, project_id::text, plan, content, tokens, build_hash, template_version from wb_versions where job_id = $1::uuid`,
    [jobId],
  );
  return r.rows[0] ?? null;
}

/** False when the job is no longer ours (the reaper took it back). */
export async function heartbeat(db, jobId) {
  return count(await db.query(`update wb_jobs set locked_at = now() where id = $1::uuid and status = 'running'`, [jobId])) === 1;
}

/** Records the result and finishes the job. Guarded by status='running' so a reaped job is never overwritten. */
export async function succeed(db, job, versionId, { buildHash, templateVersion, previewUrl }) {
  await db.query(`update wb_versions set build_hash = $2, template_version = $3, preview_url = $4 where id = $1::uuid`, [versionId, buildHash, templateVersion, previewUrl]);
  return count(await db.query(`update wb_jobs set status = 'succeeded', locked_at = null where id = $1::uuid and status = 'running'`, [job.id])) === 1;
}

/** Unrenderable input fails at once; infrastructure errors retry until attempts run out. Returns "failed" | "requeued" | "lost". */
export async function fail(db, job, error, { retryable }) {
  if (retryable && job.attempts < MAX_ATTEMPTS) {
    const n = count(await db.query(`update wb_jobs set status = 'queued', locked_at = null where id = $1::uuid and status = 'running'`, [job.id]));
    return n ? "requeued" : "lost";
  }
  const detail = String(error?.message ?? error).slice(0, 500);
  const n = count(
    await db.query(
      `update wb_jobs set status = 'failed', error_code = 'build_failed', error_detail = $2, locked_at = null where id = $1::uuid and status = 'running'`,
      [job.id, detail],
    ),
  );
  return n ? "failed" : "lost";
}
