-- Applied 29 Nov 2026 as migration location_page_visitor_text.
alter table public.countries     add column if not exists visitor_text text;
alter table public.islands       add column if not exists visitor_text text;
alter table public.local_regions add column if not exists visitor_text text;
alter table public.ports         add column if not exists visitor_text text;
