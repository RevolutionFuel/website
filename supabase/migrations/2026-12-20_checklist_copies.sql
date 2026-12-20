-- "Email me a copy" on the bunkering checklist (20 Dec 2026): one row per copy sent, so submit-enquiry can limit
-- how many go out per visitor and per day. No email address or checklist content is kept. Written only by the
-- Edge Function (service role); RLS on with no policies, so the public key cannot read or write it.
create table public.checklist_copies (
  id uuid primary key,
  created_at timestamptz not null default now(),
  ip_hash text
);
alter table public.checklist_copies enable row level security;
create index checklist_copies_created_at on public.checklist_copies (created_at);
create index checklist_copies_ip on public.checklist_copies (ip_hash, created_at);
comment on table public.checklist_copies is 'Rate limit log for the bunkering checklist''s "Email me a copy" (no addresses or content kept). Written only by submit-enquiry.';
