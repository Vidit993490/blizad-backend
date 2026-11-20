-- 0000_preflight: READ-ONLY. Run before 0001_init.sql. Changes nothing.
-- Expected on a correct, empty staging project: existing_wb_objects = 0 and total_users small / zero.
-- If existing_wb_objects > 0 or total_users looks like real customers, STOP: this is the wrong database.
select
  current_database() as database,
  (select count(*) from pg_tables where schemaname = 'public' and tablename like 'wb\_%') as existing_wb_objects,
  (select count(*) from pg_tables where schemaname = 'public') as total_public_tables,
  (select count(*) from auth.users) as total_users;
