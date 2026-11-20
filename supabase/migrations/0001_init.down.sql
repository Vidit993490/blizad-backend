-- Rollback for 0001_init. Drops ONLY wb_-prefixed objects created by that migration. Run on staging only.
begin;
drop function if exists wb_take_quota(uuid, int);
drop table if exists wb_llm_calls, wb_usage, wb_versions, wb_jobs, wb_projects cascade;
revoke all on schema public from wb_renderer;
drop role if exists wb_renderer;
commit;
