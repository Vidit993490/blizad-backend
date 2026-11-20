// The guest-tool SQL (migration 0002 plus the statements api/app/jobs/store.py runs) against real Postgres semantics.
import { test } from "node:test";
import assert from "node:assert/strict";
import { makeDb, asRenderer } from "./db.js";

const OWNER = "33333333-3333-4333-8333-333333333333";
const take = async (pg, ip, limit) => (await pg.query("select wb_take_guest_quota($1, $2) as ok", [ip, limit])).rows[0].ok;

test("per-IP quota grants exactly the limit, per IP, and never overshoots", async () => {
  const pg = await makeDb();
  assert.deepEqual([await take(pg, "a", 2), await take(pg, "a", 2), await take(pg, "a", 2)], [true, true, false]);
  assert.equal(await take(pg, "b", 2), true); // another visitor is unaffected
  assert.equal((await pg.query("select used from wb_guest_usage where ip_hash = 'a'")).rows[0].used, 2);
});

test("concurrent requests cannot overshoot the per-IP limit", async () => {
  const pg = await makeDb();
  const results = await Promise.all(Array.from({ length: 8 }, () => take(pg, "burst", 3)));
  assert.equal(results.filter(Boolean).length, 3);
});

async function createGuest(pg, ip, perIp, global) {
  await pg.exec("begin");
  try {
    if (!(await take(pg, ip, perIp))) { await pg.exec("rollback"); return "ip_limit"; }
    if (!(await pg.query("select wb_take_quota($1::uuid, $2) as ok", [OWNER, global])).rows[0].ok) { await pg.exec("rollback"); return "global_limit"; }
    const p = (await pg.query("insert into wb_projects (owner, name, guest_ip_hash) values ($1::uuid, 'Untitled site', $2) returning id::text", [OWNER, ip])).rows[0].id;
    await pg.query("insert into wb_jobs (project_id, request_text) values ($1::uuid, 'a studio in pune please')", [p]);
    await pg.exec("commit");
    return p;
  } catch (e) { await pg.exec("rollback"); throw e; }
}

test("when the global cap refuses, the IP slot is rolled back with it", async () => {
  const pg = await makeDb();
  assert.match(await createGuest(pg, "a", 5, 1), /^[0-9a-f-]{36}$/);
  assert.equal(await createGuest(pg, "b", 5, 1), "global_limit");
  assert.equal((await pg.query("select count(*)::int as n from wb_guest_usage where ip_hash = 'b'")).rows[0].n, 0);
});

// ---- refund on failure (migration 0003): one trigger, whichever process fails the job -------------------------------

const used = async (pg) => ({
  owner: (await pg.query("select coalesce(sum(used), 0)::int as n from wb_usage")).rows[0].n,
  ip: (await pg.query("select coalesce(sum(used), 0)::int as n from wb_guest_usage")).rows[0].n,
});
const jobOf = async (pg, project) => (await pg.query("select id::text from wb_jobs where project_id = $1::uuid", [project])).rows[0].id;
const setStatus = (pg, job, status) => pg.query("update wb_jobs set status = $2 where id = $1::uuid", [job, status]);

test("a job failed by the Python side refunds both its global and its IP slot", async () => {
  const pg = await makeDb();
  const project = await createGuest(pg, "a", 5, 5);
  assert.deepEqual(await used(pg), { owner: 1, ip: 1 });
  await setStatus(pg, await jobOf(pg, project), "running");
  await pg.query("update wb_jobs set status = 'failed', error_code = 'timeout', locked_at = null where id = $1::uuid", [await jobOf(pg, project)]);
  assert.deepEqual(await used(pg), { owner: 0, ip: 0 });
});

test("a job failed by the RENDERER role refunds too (the gap that burned slots on build_failed)", async () => {
  const pg = await makeDb();
  const project = await createGuest(pg, "a", 5, 5);
  const job = await jobOf(pg, project);
  await pg.query("update wb_jobs set stage = 'render', status = 'running' where id = $1::uuid", [job]);
  const r = asRenderer(pg);
  await r.query("update wb_jobs set status = 'failed', error_code = 'build_failed', error_detail = 'x', locked_at = null where id = $1::uuid and status = 'running'", [job]);
  assert.deepEqual(await used(pg), { owner: 0, ip: 0 });
});

test("a failure is refunded exactly once, however often the row is touched afterwards", async () => {
  const pg = await makeDb();
  const project = await createGuest(pg, "a", 5, 5);
  await createGuest(pg, "b", 5, 5); // a second visitor's slot must stay untouched
  const job = await jobOf(pg, project);
  await setStatus(pg, job, "failed");
  await setStatus(pg, job, "failed"); // same status again
  await pg.query("update wb_jobs set error_detail = 'later edit' where id = $1::uuid", [job]);
  assert.deepEqual(await used(pg), { owner: 1, ip: 1 });
  assert.equal((await pg.query("select used from wb_guest_usage where ip_hash = 'b'")).rows[0].used, 1);
});

test("success, retry and requeue never refund", async () => {
  const pg = await makeDb();
  const project = await createGuest(pg, "a", 5, 5);
  const job = await jobOf(pg, project);
  for (const status of ["running", "queued", "running", "succeeded"]) await setStatus(pg, job, status);
  assert.deepEqual(await used(pg), { owner: 1, ip: 1 });
});

test("a signed-in project refunds only its own usage, never a guest bucket", async () => {
  const pg = await makeDb();
  await createGuest(pg, "a", 5, 5); // guest slot that must stay
  await pg.query("select wb_take_quota($1::uuid, 5)", [OWNER]);
  const project = (await pg.query("insert into wb_projects (owner, name) values ($1::uuid, 'mine') returning id::text", [OWNER])).rows[0].id;
  const job = (await pg.query("insert into wb_jobs (project_id, request_text) values ($1::uuid, 'a studio in pune please') returning id::text", [project])).rows[0].id;
  await setStatus(pg, job, "failed");
  assert.deepEqual(await used(pg), { owner: 1, ip: 1 }); // 2 owner slots taken, 1 given back; the guest IP slot is intact
});

test("counters never go below zero", async () => {
  const pg = await makeDb();
  const project = await createGuest(pg, "a", 5, 5);
  await pg.query("update wb_usage set used = 0");
  await pg.query("update wb_guest_usage set used = 0");
  await setStatus(pg, await jobOf(pg, project), "failed");
  assert.deepEqual(await used(pg), { owner: 0, ip: 0 });
});

test("the refund goes to the day the slot was taken, not to today", async () => {
  const pg = await makeDb();
  const project = await createGuest(pg, "a", 5, 5);
  await pg.query("update wb_projects set created_at = now() - interval '1 day' where id = $1::uuid", [project]);
  await pg.query("update wb_usage set day = current_date - 1");
  await pg.query("update wb_guest_usage set day = current_date - 1");
  await pg.query("insert into wb_usage (owner, day, used) values ($1::uuid, current_date, 2)", [OWNER]);
  await setStatus(pg, await jobOf(pg, project), "failed");
  assert.equal((await pg.query("select used from wb_usage where day = current_date")).rows[0].used, 2); // today untouched
  assert.equal((await pg.query("select used from wb_usage where day = current_date - 1")).rows[0].used, 0);
});

test("pruning deletes only old guest projects and cascades to jobs", async () => {
  const pg = await makeDb();
  const oldGuest = await createGuest(pg, "a", 5, 5);
  const newGuest = await createGuest(pg, "b", 5, 5);
  const normal = (await pg.query("insert into wb_projects (owner, name) values ($1::uuid, 'mine') returning id::text", [OWNER])).rows[0].id;
  await pg.query("update wb_projects set created_at = now() - interval '30 hours' where id in ($1::uuid, $2::uuid)", [oldGuest, normal]);
  const gone = (await pg.query("delete from wb_projects where guest_ip_hash is not null and created_at < now() - make_interval(hours => $1) returning id::text", [24])).rows.map((r) => r.id);
  assert.deepEqual(gone, [oldGuest]);
  const left = (await pg.query("select id::text from wb_projects")).rows.map((r) => r.id).sort();
  assert.deepEqual(left, [newGuest, normal].sort());
  assert.equal((await pg.query("select count(*)::int as n from wb_jobs where project_id = $1::uuid", [oldGuest])).rows[0].n, 0);
});

test("the renderer role cannot read hashed IPs or guest usage", async () => {
  const pg = await makeDb();
  const r = asRenderer(pg);
  await assert.rejects(r.query("select * from wb_guest_usage"), /permission denied/);
  await assert.rejects(r.query("select guest_ip_hash from wb_projects"), /permission denied/);
  await assert.rejects(r.query("select wb_take_guest_quota('x', 1)"), /permission denied/);
});
