#!/usr/bin/env bash
# Monthly check that the newest stored backup can really be restored (I3). Run by .github/workflows/db-backup.yml
# against a throwaway Postgres 17 on the GitHub runner, never against the live database.
# Downloads the newest copy, decrypts it, restores it and checks every table's row count against the count taken
# at backup time. Fails (so GitHub emails) if it can't be decrypted, restored, or a count differs.
set -euo pipefail
: "${TEST_DB_URL:?}" "${BACKUP_PASSPHRASE:?}" "${R2_ACCOUNT_ID:?}" "${R2_BUCKET:?}"
here="$(cd "$(dirname "$0")" && pwd)"
work="$(mktemp -d)"; trap 'rm -rf "$work"' EXIT; cd "$work"

export AWS_ACCESS_KEY_ID="$R2_ACCESS_KEY_ID" AWS_SECRET_ACCESS_KEY="$R2_SECRET_ACCESS_KEY" AWS_DEFAULT_REGION=auto \
       AWS_REQUEST_CHECKSUM_CALCULATION=when_required AWS_RESPONSE_CHECKSUM_VALIDATION=when_required
s3() { aws s3 --endpoint-url "https://${R2_ACCOUNT_ID}.r2.cloudflarestorage.com" "$@"; }

newest=$(s3 ls "s3://${R2_BUCKET}/db/" | awk '{print $4}' | grep '\.tar\.gz\.gpg$' | sort | tail -1)
[ -n "$newest" ] || { echo "No backups stored yet."; exit 1; }
echo "Testing $newest"
s3 cp "s3://${R2_BUCKET}/db/$newest" copy.gpg --no-progress
gpg --batch --quiet --decrypt --pinentry-mode loopback --passphrase-fd 3 --output copy.tar.gz copy.gpg 3<<<"$BACKUP_PASSPHRASE"
tar -xzf copy.tar.gz

# the Supabase roles the website's grants and policies name
psql "$TEST_DB_URL" -X -q -v ON_ERROR_STOP=1 <<'SQL'
set client_min_messages = warning;
drop schema if exists public, private, supabase_migrations cascade;   -- the export creates them (scratch database only)
do $$ begin
  perform 1;
  if not exists (select 1 from pg_roles where rolname='anon') then create role anon nologin; end if;
  if not exists (select 1 from pg_roles where rolname='authenticated') then create role authenticated nologin; end if;
  if not exists (select 1 from pg_roles where rolname='service_role') then create role service_role nologin bypassrls; end if;
  if not exists (select 1 from pg_roles where rolname='backup_reader') then create role backup_reader nologin; end if;
end $$;
SQL
psql "$TEST_DB_URL" -X -q -v ON_ERROR_STOP=1 -f database.sql > restore.log 2>&1 \
  || { echo "Restore failed:"; tail -20 restore.log; exit 1; }
psql "$TEST_DB_URL" -X -q -v ON_ERROR_STOP=1 -At -f "$here/row-counts.sql" > restored-counts.txt
if diff -u row-counts.txt restored-counts.txt; then
  echo "Restore OK: $(wc -l < row-counts.txt) tables, $(awk -F'|' '{s+=$2} END {print s}' row-counts.txt) rows, $(($(wc -l < cron-jobs.csv) - 1)) scheduled jobs on record."
else
  echo "Row counts differ after restore."; exit 1
fi
