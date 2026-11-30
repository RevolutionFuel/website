-- Rebuild the location pages whenever the location data changes.
--
-- After any insert, update or delete on countries, islands, local_regions, ports
-- or products, the database asks GitHub to run the "Build location pages"
-- workflow (RevolutionFuel/website, .github/workflows/build-locations.yml).
-- The pages are live about a minute later.
--
-- * The request is sent by pg_net after the edit is committed, so it never slows
--   down or blocks an edit, and a failed request can't undo one.
-- * Triggers are per statement, so a bulk edit sends one request, not one per row.
-- * The workflow allows one run plus one waiting run, so a burst of edits ends in
--   a single rebuild that includes the last edit.
-- * The GitHub token lives only in Supabase Vault, as a secret named
--   'github_workflow_token' (a fine-grained token for RevolutionFuel/website with
--   Actions: read and write). It is never in the repository. Without the secret,
--   nothing is sent and edits work as before.
-- * private.request_location_build() can also be run by hand in the SQL editor:
--     select private.request_location_build();

create extension if not exists pg_net with schema extensions;

create schema if not exists private;
revoke all on schema private from public, anon, authenticated;

create or replace function private.request_location_build()
returns bigint
language plpgsql
security definer
set search_path = ''
as $$
declare
  token text;
begin
  select decrypted_secret into token
  from vault.decrypted_secrets
  where name = 'github_workflow_token'
  limit 1;

  if token is null or token = '' then
    return null;                      -- not set up yet: do nothing
  end if;

  return net.http_post(
    url := 'https://api.github.com/repos/RevolutionFuel/website/actions/workflows/build-locations.yml/dispatches',
    headers := jsonb_build_object(
      'Authorization', 'Bearer ' || token,
      'Accept', 'application/vnd.github+json',
      'X-GitHub-Api-Version', '2022-11-28',
      'User-Agent', 'revolution-fuel-website-db',
      'Content-Type', 'application/json'),
    body := jsonb_build_object('ref', 'main')
  );
end;
$$;

create or replace function private.on_location_data_change()
returns trigger
language plpgsql
security definer
set search_path = ''
as $$
begin
  perform private.request_location_build();
  return null;
end;
$$;

revoke all on function private.request_location_build() from public, anon, authenticated;
revoke all on function private.on_location_data_change() from public, anon, authenticated;

do $$
declare
  t text;
begin
  foreach t in array array['countries', 'islands', 'local_regions', 'ports', 'products'] loop
    execute format('drop trigger if exists rebuild_location_pages on public.%I', t);
    execute format(
      'create trigger rebuild_location_pages after insert or update or delete on public.%I '
      'for each statement execute function private.on_location_data_change()', t);
  end loop;
end;
$$;
