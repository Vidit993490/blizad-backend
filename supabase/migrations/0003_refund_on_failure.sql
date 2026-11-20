-- A job that ends in `failed` gives its quota slots back, no matter which process failed it.
-- Before this, only the Python worker refunded; the Node renderer's failure (build_failed) could not, because the
-- wb_renderer role has no grants on the usage tables. Doing it in a trigger means there is exactly one refunder.
begin;

create function wb_refund_failed_job() returns trigger
language plpgsql security definer set search_path = public as $$
declare
  v_owner uuid;
  v_ip text;
  v_day date;
begin
  -- The slot was taken on the project's creation day, so that is the day to give it back to.
  select p.owner, p.guest_ip_hash, p.created_at::date into v_owner, v_ip, v_day
    from wb_projects p where p.id = new.project_id;
  update wb_usage set used = greatest(used - 1, 0) where owner = v_owner and day = v_day;
  if v_ip is not null then  -- guest projects also hold one slot in their IP bucket
    update wb_guest_usage set used = greatest(used - 1, 0) where ip_hash = v_ip and day = v_day;
  end if;
  return new;
end;
$$;
revoke all on function wb_refund_failed_job() from public, anon, authenticated;

-- Fires once, on the transition into 'failed'. Re-saving an already failed row (or a requeue/success) never refunds.
create trigger wb_jobs_refund_on_failure
  after update of status on wb_jobs
  for each row
  when (new.status = 'failed' and old.status is distinct from 'failed')
  execute function wb_refund_failed_job();

commit;
