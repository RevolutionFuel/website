-- Applied 8 Dec 2026 as migration location_websites_contacts_photos.
-- Official website, contact details and a photo for each location.
--
-- * ports.website_url: the location's official website (port authority, marina or yard).
--   Shown on the page unless website_public is false. Fuel docks are never linked (the build skips them),
--   because a fuel dock is the supplier itself.
-- * ports.photo_*: a free-licence photo (Wikimedia Commons, licences that allow commercial use),
--   with the credit and licence shown under it. photo_public switches it off.
-- * port_contacts: telephone and email from the official website. One row per location.
--   Hidden by default: the public key can only read rows with public = true, so hidden contact
--   details are not readable through the website's API at all, not just left off the page.

alter table public.ports add column if not exists website_url text;
alter table public.ports add column if not exists website_public boolean not null default true;
alter table public.ports add column if not exists website_checked_at timestamptz;
alter table public.ports add column if not exists photo_file_url text;      -- direct link to the original file
alter table public.ports add column if not exists photo_page_url text;      -- the file's page on Commons
alter table public.ports add column if not exists photo_credit text;        -- author, as the licence asks
alter table public.ports add column if not exists photo_licence text;       -- e.g. CC BY-SA 4.0
alter table public.ports add column if not exists photo_licence_url text;
alter table public.ports add column if not exists photo_public boolean not null default true;

create table if not exists public.port_contacts (
  id uuid primary key,
  port_id uuid not null unique references public.ports(id) on delete cascade,
  phone text,
  email text,
  source_url text,                  -- the page the details were taken from
  public boolean not null default false,
  checked_at timestamptz,
  notes text,
  created_at timestamptz not null default now(),
  updated_at timestamptz
);

alter table public.port_contacts enable row level security;
drop policy if exists "Public read" on public.port_contacts;
create policy "Public read" on public.port_contacts for select to anon, authenticated
  using (public);
