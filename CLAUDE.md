# Revolution Fuel Website: project rules

## Database
- The website uses ONLY the Supabase project **Revolution Fuel Website** (`rcmnlpnahbqfczudrftl`).
- NEVER connect to, query, or store credentials for the trade system database (`dxaajzdolalessivlseg`). There is deliberately no sync between them.
- The database holds public reference data only: ports, countries, islands, local regions, products, glossary. Never add orders, clients, suppliers, contacts, vessels or pricing.
- Only the publishable key belongs in this repo. The service-role key and database password must never be committed.
- RLS is on for every table, with a single "Public read" SELECT policy. Any new public table needs RLS and a read policy. Any user input (e.g. enquiry form) goes in a new insert-only table; never loosen existing policies.
- `id` columns have no default: supply `gen_random_uuid()` on insert. There is no `updated_at` trigger; set it manually on edits.
- Schema changes go through migrations.

## Display rules
- Hide countries where `public_hidden = true`.
- Hide ports where `public_visibility = 'hidden'` or whose country is hidden.
- Ports with `is_current = false` are old names; link via `previous_name_id` or hide.
- Use `country_id` / `island_id` / `local_region_id`, not the legacy text columns on `ports`.
- Country `tax_guidance` was written for the trade desk; review before showing publicly.

## Content
- Content should not tell readers to contact local suppliers directly; customers should always come to Revolution Fuel.
- Do not try to define whether Revolution Fuel acts as trader or broker.

## Hosting
- GitHub Pages from the repository root (public repo). The dev site must stay out of search engines: keep `robots.txt` and `noindex` meta tags until launch.
- Links and asset paths must be relative (the site is served from a `/website/` sub-path).
