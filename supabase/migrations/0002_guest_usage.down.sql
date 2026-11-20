-- Rolls back 0002_guest_usage.sql. Guest projects keep existing as ordinary rows owned by the guest user.
begin;
drop function if exists wb_take_guest_quota(text, int);
drop index if exists wb_projects_guest_created;
alter table wb_projects drop column if exists guest_ip_hash;
drop table if exists wb_guest_usage;
commit;
