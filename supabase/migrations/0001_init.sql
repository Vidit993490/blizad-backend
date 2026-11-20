-- 0001_init: Website Builder core tables.
-- SAFETY: apply ONLY to a new, empty STAGING Supabase project. Never to the Blizad production database.
-- Every object is namespaced with the wb_ prefix so it can never collide with an existing table.
-- Nothing here drops, truncates or alters existing objects.
--
-- JOBS CONTRACT (shared by the Python worker and the Node renderer; enforced by tests/test_migration_contract.py)
--   status: queued | running | succeeded | failed
--   stage : intake | plan | copy | review | render
--   Python worker : claims status='queued' AND stage<>'render'; on success sets stage='render', status='queued'.
--   Node renderer : claims status='queued' AND stage='render'; on success sets status='succeeded'.
--   Both heartbeat locked_at every 30s; the reaper requeues running jobs idle for 5 minutes (max 2 attempts).

-- Run 0000_preflight.sql (read-only) first. This file is all-or-nothing and NOT meant to be re-run:
-- a second run fails on "already exists" and changes nothing.
begin;

create table wb_projects (
  id uuid primary key default gen_random_uuid(),
  owner uuid not null references auth.users(id) on delete cascade,
  name text not null check (char_length(name) between 1 and 120),
  created_at timestamptz not null default now()
);
create index wb_projects_owner_idx on wb_projects (owner, created_at desc);

create table wb_jobs (
  id uuid primary key default gen_random_uuid(),
  project_id uuid not null references wb_projects(id) on delete cascade,
  status text not null default 'queued' check (status in ('queued','running','succeeded','failed')),
  stage text not null default 'intake' check (stage in ('intake','plan','copy','review','render')),
  attempts int not null default 0,
  error_code text check (error_code in ('llm_invalid','plan_invalid','quality_failed','build_failed','timeout','llm_unavailable')),
  error_detail text,
  locked_at timestamptz,
  request_text text not null check (char_length(request_text) between 10 and 4000),
  created_at timestamptz not null default now()
);
create index wb_jobs_claim_idx on wb_jobs (stage, created_at) where status = 'queued';
create index wb_jobs_project_idx on wb_jobs (project_id, created_at desc);

create table wb_versions (
  id uuid primary key default gen_random_uuid(),
  project_id uuid not null references wb_projects(id) on delete cascade,
  job_id uuid not null references wb_jobs(id) on delete cascade,
  brief jsonb not null,
  plan jsonb not null,
  content jsonb not null,
  review jsonb not null,
  tokens jsonb not null,
  score int not null check (score between 0 and 100),
  build_hash text,
  template_version text,
  preview_url text,
  created_at timestamptz not null default now()
);
create index wb_versions_project_idx on wb_versions (project_id, created_at desc);

create table wb_llm_calls (
  id bigint generated always as identity primary key,
  job_id uuid not null references wb_jobs(id) on delete cascade,
  stage text not null,
  model text not null,
  prompt_version text,
  tokens_in int not null default 0,
  tokens_out int not null default 0,
  latency_ms int not null default 0,
  created_at timestamptz not null default now()
);
create index wb_llm_calls_job_idx on wb_llm_calls (job_id);

create table wb_usage (
  owner uuid not null references auth.users(id) on delete cascade,
  day date not null default current_date,
  used int not null default 0,
  primary key (owner, day)
);

-- Row level security: a signed-in user sees only their own rows. The API/worker use the service role (bypasses RLS).
alter table wb_projects enable row level security;
alter table wb_jobs enable row level security;
alter table wb_versions enable row level security;
alter table wb_llm_calls enable row level security;
alter table wb_usage enable row level security;

create policy wb_projects_owner on wb_projects for select using (owner = auth.uid());
create policy wb_jobs_owner on wb_jobs for select
  using (exists (select 1 from wb_projects p where p.id = wb_jobs.project_id and p.owner = auth.uid()));
create policy wb_versions_owner on wb_versions for select
  using (exists (select 1 from wb_projects p where p.id = wb_versions.project_id and p.owner = auth.uid()));
create policy wb_usage_owner on wb_usage for select using (owner = auth.uid());
-- wb_llm_calls has no policy: clients never read it (cost/debug trail, service role only).

-- Atomic daily quota: one statement, so concurrent requests cannot overshoot the limit.
-- Returns true when a generation slot was granted.
create function wb_take_quota(p_owner uuid, p_limit int) returns boolean
language sql security definer set search_path = public as $$
  with upsert as (
    insert into wb_usage (owner, day, used) values (p_owner, current_date, 1)
    on conflict (owner, day) do update set used = wb_usage.used + 1
      where wb_usage.used < p_limit
    returning 1
  )
  select exists (select 1 from upsert);
$$;
revoke all on function wb_take_quota(uuid, int) from public, anon, authenticated;

-- Narrow role for the Node renderer: no service-role key, no access to anything else.
-- NOTE: set its password out-of-band (alter role wb_renderer password '...') and never commit it.
do $$ begin
  if not exists (select 1 from pg_roles where rolname = 'wb_renderer') then
    create role wb_renderer login noinherit;
  end if;
end $$;
grant usage on schema public to wb_renderer;
grant select on wb_versions, wb_jobs to wb_renderer;
grant update (preview_url, build_hash, template_version) on wb_versions to wb_renderer;
grant update (status, stage, locked_at, attempts, error_code, error_detail) on wb_jobs to wb_renderer;

-- wb_renderer is not a bypass-RLS role, so it needs explicit policies or it would see zero rows.
create policy wb_versions_renderer_select on wb_versions for select to wb_renderer using (true);
create policy wb_versions_renderer_update on wb_versions for update to wb_renderer using (true) with check (true);
create policy wb_jobs_renderer_select on wb_jobs for select to wb_renderer using (true);
create policy wb_jobs_renderer_update on wb_jobs for update to wb_renderer using (true) with check (true);

commit;
