-- Enquiries and credit applications sent from the website.
--
-- * Written only by the `submit-enquiry` Edge Function, which runs with the
--   service role. The public (anon) and signed-in roles have no access at all:
--   RLS is on and there are no policies, and table privileges are revoked, so the
--   publishable key in the website can neither read nor write this table.
-- * Read submissions in the Supabase dashboard (Table Editor > website_submissions).
-- * `form` holds what the visitor typed; `context` holds what the site added:
--   the page the form was opened from, the location pages viewed and any
--   passage plan from the fuel calculator.
-- * `email_sent_at` / `email_error` show whether the notification email went out,
--   so nothing is lost if email fails.

create table public.website_submissions (
  id            uuid primary key,                 -- supplied by the function (gen_random_uuid())
  reference     text not null unique,             -- shown to the visitor, e.g. ENQ-20261130-7K3F
  kind          text not null check (kind in ('enquiry', 'credit_application')),
  created_at    timestamptz not null default now(),
  form          jsonb not null,
  context       jsonb not null default '{}'::jsonb,
  contact_email text,
  ip_hash       text,                             -- salted hash, only for rate limiting
  user_agent    text,
  email_sent_at timestamptz,
  email_error   text
);

create index website_submissions_created_idx on public.website_submissions (created_at desc);
create index website_submissions_ip_idx on public.website_submissions (ip_hash, created_at desc);

alter table public.website_submissions enable row level security;
revoke all on public.website_submissions from anon, authenticated;

comment on table public.website_submissions is
  'Website enquiries and credit applications. Written by the submit-enquiry Edge Function only; no public access.';
