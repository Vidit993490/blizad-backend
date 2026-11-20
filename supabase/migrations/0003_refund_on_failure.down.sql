-- Rolls back 0003_refund_on_failure.sql. After this, only the Python worker refunds (if its code still does).
begin;
drop trigger if exists wb_jobs_refund_on_failure on wb_jobs;
drop function if exists wb_refund_failed_job();
commit;
