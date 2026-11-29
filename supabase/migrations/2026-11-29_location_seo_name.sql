-- Optional name used in location page titles, headings and search descriptions in place of name.
alter table public.countries add column seo_name text;
alter table public.islands add column seo_name text;
alter table public.local_regions add column seo_name text;
alter table public.ports add column seo_name text;
