-- Applied 29 Nov 2026 as migrations public_visibility_cascade + public_visibility_shared_islands.
-- Visibility switches on every level, and public-read rules that cascade:
-- a hidden country hides its islands and ports; a hidden island hides its ports.
-- Hidden rows cannot be read publicly at all (e.g. places under sanctions).

alter table public.islands       add column if not exists public_hidden boolean not null default false;
alter table public.local_regions add column if not exists public_hidden boolean not null default false;
alter table public.countries     add column if not exists hidden_note text;
alter table public.islands       add column if not exists hidden_note text;
alter table public.local_regions add column if not exists hidden_note text;
alter table public.ports         add column if not exists hidden_note text;

drop policy if exists "Public read" on public.countries;
create policy "Public read" on public.countries for select to anon, authenticated
  using (not coalesce(public_hidden, false));

-- Islands shared between countries (Saint Martin, Hispaniola, Ireland...) have no country_id.
drop policy if exists "Public read" on public.islands;
create policy "Public read" on public.islands for select to anon, authenticated
  using (not public_hidden
         and (country_id is null
              or exists (select 1 from public.countries c where c.id = islands.country_id)));

drop policy if exists "Public read" on public.local_regions;
create policy "Public read" on public.local_regions for select to anon, authenticated
  using (not public_hidden);

drop policy if exists "Public read" on public.ports;
create policy "Public read" on public.ports for select to anon, authenticated
  using (coalesce(public_visibility, 'inherit') <> 'hidden'
         and exists (select 1 from public.countries c where c.id = ports.country_id)
         and (island_id is null or exists (select 1 from public.islands i where i.id = ports.island_id)));
