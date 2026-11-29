-- Applied 29 Nov 2026 as migration location_page_text.
alter table public.countries     add column if not exists intro_text text, add column if not exists guide_text text, add column if not exists text_reviewed_at date;
alter table public.islands       add column if not exists intro_text text, add column if not exists guide_text text, add column if not exists text_reviewed_at date;
alter table public.local_regions add column if not exists intro_text text, add column if not exists guide_text text, add column if not exists text_reviewed_at date;
alter table public.ports         add column if not exists intro_text text, add column if not exists guide_text text, add column if not exists text_reviewed_at date;
