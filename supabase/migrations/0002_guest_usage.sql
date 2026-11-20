-- Public "try the builder" tool: anonymous visitors generate under one fixed guest owner (env GUEST_OWNER_ID, a real
-- auth.users row created once by hand). Abuse control is per hashed IP per day here, plus the existing wb_take_quota on
-- the guest owner as a global daily cap. Raw IPs are never stored: only HMAC(salt, ip).
begin;

create table wb_guest_usage (
  ip_hash text not null,
  day date not null default current_date,
  used int not null default 0,
  primary key (ip_hash, day)
);
-- RLS on with no policies: only the service role (the API) can touch it. The renderer database role has no grant on it at all.
alter table wb_guest_usage enable row level security;

-- Which guest IP bucket a project was created from, so a failed job can refund that bucket.
-- NULL for every normal (signed-in) project, which is also how guest projects are told apart.
alter table wb_projects add column guest_ip_hash text;
create index wb_projects_guest_created on wb_projects (created_at) where guest_ip_hash is not null;

-- Same single-statement atomic pattern as wb_take_quota: concurrent requests cannot overshoot the limit.
create function wb_take_guest_quota(p_ip_hash text, p_limit int) returns boolean
language sql security definer set search_path = public as $$
  with upsert as (
    insert into wb_guest_usage (ip_hash, day, used) values (p_ip_hash, current_date, 1)
    on conflict (ip_hash, day) do update set used = wb_guest_usage.used + 1
      where wb_guest_usage.used < p_limit
    returning 1
  )
  select exists (select 1 from upsert);
$$;
revoke all on function wb_take_guest_quota(text, int) from public, anon, authenticated;

commit;
