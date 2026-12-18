-- G5 (18 Dec 2026): a daily check for website forms whose email to the desk failed.
-- Applied as two migrations: website_submissions_email_retry_tracking and daily_unsent_enquiry_check.
-- The check itself is in supabase/functions/submit-enquiry (dailyCheck); GitHub reads the unsent
-- count each morning (.github/workflows/enquiry-email-check.yml).

alter table public.website_submissions
  add column if not exists email_retries integer not null default 0,
  add column if not exists email_warned_at timestamptz;
comment on column public.website_submissions.email_retries is 'How many times the daily check has retried the email (G5).';
comment on column public.website_submissions.email_warned_at is 'When the daily check last warned the desk that this one could not be emailed (G5).';

-- the token that lets the database start the check is made here and never leaves the database
create extension if not exists pg_cron;
create schema if not exists private;
revoke all on schema private from public, anon, authenticated;
create table if not exists private.settings (key text primary key, value text not null);
revoke all on private.settings from public, anon, authenticated;
insert into private.settings (key, value)
  values ('submissions_check_token', encode(extensions.gen_random_bytes(32), 'hex'))
  on conflict (key) do nothing;

create or replace function public.submissions_check_token_ok(t text)
returns boolean language sql security definer set search_path = '' stable as $$
  select exists (select 1 from private.settings where key = 'submissions_check_token' and value = t);
$$;
revoke all on function public.submissions_check_token_ok(text) from public, anon, authenticated;
grant execute on function public.submissions_check_token_ok(text) to service_role;

-- every day at 07:41 UTC
select cron.unschedule('daily-unsent-enquiry-check') where exists (select 1 from cron.job where jobname = 'daily-unsent-enquiry-check');
select cron.schedule('daily-unsent-enquiry-check', '41 7 * * *', $$
  select net.http_post(
    url := 'https://rcmnlpnahbqfczudrftl.supabase.co/functions/v1/submit-enquiry',
    headers := jsonb_build_object('content-type', 'application/json',
      'x-check-token', (select value from private.settings where key = 'submissions_check_token')),
    body := '{}'::jsonb,
    timeout_milliseconds := 60000);
$$);

-- G8 (18 Dec 2026): the visitor is emailed a copy of their own answers (migration website_submissions_customer_copy)
alter table public.website_submissions
  add column if not exists copy_sent_at timestamptz,
  add column if not exists copy_error text;
-- G6 (18 Dec 2026): forms are kept 6 years; the daily check deletes older ones and their attachments
comment on table public.website_submissions is 'Website enquiries and credit applications, written only by the submit-enquiry Edge Function. Kept 6 years (G6, decided 18 Dec 2026): the daily check deletes older ones and their attachments.';

-- I3 (18 Dec 2026), migration backup_reader_role: read-only login for the nightly off-site backup.
create role backup_reader nologin bypassrls noinherit connection limit 2;
alter role backup_reader set default_transaction_read_only = on;
alter role backup_reader set statement_timeout = '5min';
grant usage on schema public, private, supabase_migrations to backup_reader;
grant select on all tables in schema public, private, supabase_migrations to backup_reader;
grant select on all sequences in schema public, private, supabase_migrations to backup_reader;
alter default privileges for role postgres in schema public grant select on tables to backup_reader;
alter default privileges for role postgres in schema public grant select on sequences to backup_reader;
alter default privileges for role postgres in schema private grant select on tables to backup_reader;
grant usage on schema cron to backup_reader;
grant select on cron.job to backup_reader;
