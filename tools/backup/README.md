# Website database backup (I3, decided 18 Dec 2026)

What it covers: the website's own schemas in the Supabase project **Revolution Fuel Website** (`public`, `private`,
`supabase_migrations`): every table and row (location text, glossary, products, photo details, enquiries and
credit applications), row security and policies, functions and triggers, plus a list of the scheduled jobs and a
row count per table. Not covered: files uploaded with enquiries (Supabase Storage) and Supabase's own `auth` schema.
Never the trade system's database.

- **Nightly** (`.github/workflows/db-backup.yml`, 02:23 UTC): `backup.sh` exports through the read-only
  `backup_reader` login and works out a fingerprint of the contents. If it matches the last stored copy, nothing
  is stored. Otherwise it stores `db/<date>_<time>_<fingerprint>.tar.gz.gpg`, encrypted with AES-256, in the
  private Cloudflare R2 bucket.
- **Keeping** (`prune.py`): the newest 30 versions, plus the first version of each of the 12 most recent months.
- **Monthly** (2nd of the month, 03:47 UTC, or "Run workflow" with *restore test* ticked): `restore-test.sh`
  restores the newest copy into a throwaway Postgres 17 on GitHub and checks every table's row count.
- A failed run emails GitHub's notification for scheduled workflows.

## Setting it up (once)

1. Supabase, SQL editor: give the backup login a password (make a long random one):
   `alter role backup_reader with login password '…';`
2. Supabase, Connect → **Session pooler**: copy the address and change the user to `backup_reader.rcmnlpnahbqfczudrftl`
   and the password to the one from step 1. (The direct address does not work from GitHub.)
3. Cloudflare, R2: create the bucket `revolution-fuel-website-backups` (location hint: Western Europe), then
   **Manage API tokens → Create API token**: permission *Object Read & Write*, **only this bucket**.
4. GitHub, repository Settings → Secrets and variables → Actions:
   - Secrets: `DB_URL` (step 2), `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY` (step 3),
     `BACKUP_PASSPHRASE` (a long random passphrase, also kept in the company password manager: without it no
     backup can be opened).
   - Variables: `R2_ACCOUNT_ID` (Cloudflare account ID), `R2_BUCKET` = `revolution-fuel-website-backups`.
5. Actions → Database backup → Run workflow, with both boxes ticked: first copy plus a restore test.

## Restoring for real

1. Download the copy from the R2 bucket (Cloudflare dashboard → R2 → the bucket → `db/`).
2. `gpg --decrypt copy.tar.gz.gpg > copy.tar.gz && tar -xzf copy.tar.gz` (asks for the passphrase).
3. `database.sql` recreates the three schemas with their data. Into the live project: take a fresh backup first,
   then run it with the `postgres` login after dropping or renaming the damaged schema; or restore into a new
   Supabase project and point the site at it. `cron-jobs.csv` lists the scheduled jobs to recreate with
   `cron.schedule`.
