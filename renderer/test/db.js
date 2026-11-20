// In-process Postgres (PGlite) with the REAL migrations applied. Never connects to a network database.
import { PGlite } from "@electric-sql/pglite";
import { readFileSync, readdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const migrationsDir = join(dirname(fileURLToPath(import.meta.url)), "../../supabase/migrations");
// Every up-migration in order (not the preflight check, not the .down rollbacks).
const migrations = readdirSync(migrationsDir).filter((f) => f.endsWith(".sql") && !f.endsWith(".down.sql") && !f.startsWith("0000")).sort().map((f) => readFileSync(join(migrationsDir, f), "utf8"));
const OWNER = "33333333-3333-4333-8333-333333333333";

export async function makeDb() {
  const pg = new PGlite();
  await pg.exec(`
    create role anon; create role authenticated;
    create schema auth;
    create table auth.users (id uuid primary key);
    create function auth.uid() returns uuid language sql as $$ select null::uuid $$;
    insert into auth.users values ('${OWNER}');
  `);
  for (const m of migrations) await pg.exec(m);
  return pg;
}

export async function seedJob(pg, { stage = "render", status = "queued", attempts = 0, version } = {}) {
  const project = (await pg.query(`insert into wb_projects (owner, name) values ($1, 'p') returning id::text`, [OWNER])).rows[0].id;
  const job = (await pg.query(
    `insert into wb_jobs (project_id, stage, status, attempts, request_text) values ($1, $2, $3, $4, 'make me a website please') returning id::text`,
    [project, stage, status, attempts],
  )).rows[0].id;
  if (version) {
    const v = (await pg.query(
      `insert into wb_versions (project_id, job_id, brief, plan, content, review, tokens, score) values ($1,$2,'{}',$3,$4,'{}',$5,90) returning id::text, project_id::text`,
      [project, job, JSON.stringify(version.plan), JSON.stringify(version.content), JSON.stringify(version.tokens)],
    )).rows[0];
    return { project, job, version: v.id };
  }
  return { project, job };
}

/** A db handle that runs every statement as the wb_renderer role, so grants and RLS are really enforced. */
export function asRenderer(pg) {
  return {
    async query(text, params) {
      await pg.exec("set role wb_renderer");
      try { return await pg.query(text, params); } finally { await pg.exec("reset role"); }
    },
  };
}
