#!/usr/bin/env bash
# Nightly off-site backup of the website database (I3, 18 Dec 2026). Run by .github/workflows/db-backup.yml.
# Exports the tables the website owns, and stores an encrypted copy in the private Cloudflare R2 bucket ONLY when
# something has changed since the last stored copy. Keeping: tools/backup/prune.py.
#
# Needs (GitHub secrets): DB_URL (the read-only backup_reader login, Session pooler address), BACKUP_PASSPHRASE,
# R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY; (GitHub variables): R2_ACCOUNT_ID, R2_BUCKET.
set -euo pipefail
: "${DB_URL:?}" "${BACKUP_PASSPHRASE:?}" "${R2_ACCOUNT_ID:?}" "${R2_BUCKET:?}"
here="$(cd "$(dirname "$0")" && pwd)"
work="$(mktemp -d)"; trap 'rm -rf "$work"' EXIT
mkdir "$work/backup"; cd "$work/backup"

# 1. the export: the website's own schemas (tables, data, functions, row security), the migration history,
#    the scheduled jobs (pg_cron) and a row count per table, so a restore can be checked
pg_dump "$DB_URL" --schema=public --schema=private --schema=supabase_migrations --format=plain --file=database.sql
psql "$DB_URL" -X -q -v ON_ERROR_STOP=1 -c "\copy (select jobname, schedule, command, active from cron.job order by jobname) to 'cron-jobs.csv' csv header"
psql "$DB_URL" -X -q -v ON_ERROR_STOP=1 -At -f "$here/row-counts.sql" > row-counts.txt

# 2. the fingerprint: the contents only, without the export's comments and its one-off \restrict key
fp=$( { grep -vE '^(--|\\restrict|\\unrestrict)' database.sql; cat cron-jobs.csv; } | sha256sum | cut -c1-64 )
echo "fingerprint $fp"

export AWS_ACCESS_KEY_ID="$R2_ACCESS_KEY_ID" AWS_SECRET_ACCESS_KEY="$R2_SECRET_ACCESS_KEY" AWS_DEFAULT_REGION=auto \
       AWS_REQUEST_CHECKSUM_CALCULATION=when_required AWS_RESPONSE_CHECKSUM_VALIDATION=when_required
s3() { aws s3 --endpoint-url "https://${R2_ACCOUNT_ID}.r2.cloudflarestorage.com" "$@"; }

last=$(s3 cp "s3://${R2_BUCKET}/db/latest.sha256" - 2>/dev/null || true)
if [ "$last" = "$fp" ] && [ "${FORCE:-}" != "true" ]; then
  echo "Unchanged since the last stored copy: nothing stored."
  echo "result=unchanged" >> "${GITHUB_OUTPUT:-/dev/null}"; exit 0
fi

# 3. store: packed, compressed and encrypted (AES-256) before it leaves this machine
name="db/$(date -u +%Y-%m-%d_%H%M)_${fp:0:12}.tar.gz.gpg"
tar -czf - database.sql cron-jobs.csv row-counts.txt \
  | gpg --batch --yes --quiet --symmetric --cipher-algo AES256 --pinentry-mode loopback \
        --passphrase-fd 3 --output "$work/out.gpg" 3<<<"$BACKUP_PASSPHRASE"
s3 cp "$work/out.gpg" "s3://${R2_BUCKET}/$name" --no-progress
printf '%s' "$fp" | s3 cp - "s3://${R2_BUCKET}/db/latest.sha256"
echo "Stored $name ($(stat -c %s "$work/out.gpg") bytes)"
echo "result=stored" >> "${GITHUB_OUTPUT:-/dev/null}"

# 4. keeping: the newest 30 versions, plus the first version of each of the last 12 months
s3 ls "s3://${R2_BUCKET}/db/" | awk '{print $4}' | grep '\.tar\.gz\.gpg$' | python3 "$here/prune.py" > "$work/delete.txt"
while read -r old; do [ -n "$old" ] && s3 rm "s3://${R2_BUCKET}/db/$old"; done < "$work/delete.txt"
echo "Removed $(grep -c . "$work/delete.txt" || true) old copies."
