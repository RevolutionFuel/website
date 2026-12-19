# Revolution Fuel Website: project rules

## Database
- The website uses ONLY the Supabase project **Revolution Fuel Website** (`rcmnlpnahbqfczudrftl`).
- NEVER connect to, query, or store credentials for the trade system database (`dxaajzdolalessivlseg`). There is deliberately no sync between them.
- The database holds public reference data only: ports, countries, islands, local regions, products, glossary. Never add orders, clients, suppliers, contacts, vessels or pricing.
- The one exception (decided 8 Dec 2026): the official phone and email of a port, marina or shipyard, taken from its own website, go in `port_contacts`. Rows are hidden by default (`public = false`); the "Public read" policy only returns rows with `public = true`, so hidden details can't be read with the publishable key at all. The official website goes in `ports.website_url` (`website_public` switches it off). Fuel docks are never linked from the site.
- Only the publishable key belongs in this repo. The service-role key and database password must never be committed.
- RLS is on for every table, with a single "Public read" SELECT policy. Any new public table needs RLS and a read policy. Any user input (e.g. enquiry form) goes in a new insert-only table; never loosen existing policies. Enquiries and credit applications go in `website_submissions`, written only by the `submit-enquiry` Edge Function; the public key has no access to it at all. Never give it a public read policy.
- `id` columns have no default: supply `gen_random_uuid()` on insert. There is no `updated_at` trigger; set it manually on edits.
- Schema changes go through migrations.
- Backups (I3, 18 Dec 2026): `.github/workflows/db-backup.yml` + `tools/backup/` export nightly through the read-only `backup_reader` role and store an encrypted copy in a private Cloudflare R2 bucket only when something changed. New tables in `public` get read access for it automatically; tables in a new schema need a grant to `backup_reader` and the schema added to `backup.sh` and `row-counts.sql`. Scripts must never print data or secrets (public repository, public logs).

## Display rules
- Hide countries where `public_hidden = true`.
- Hide ports where `public_visibility = 'hidden'` or whose country is hidden.
- Ports with `is_current = false` are old names; link via `previous_name_id` or hide.
- Use `country_id` / `island_id` / `local_region_id`, not the legacy text columns on `ports`.
- Towns and cities with two or more locations are rows in `cities`; ports link to them with `city_id`. A city gets its own page, and its locations sit under it in the address (`italy/genoa/genova-marina/`). `cities.town_port_id` is the ports row that stands for the town itself (e.g. the old "Genoa" entry): it gets no page of its own, its page is the city page. The legacy `ports.city` text is kept in step but is not used for structure.
- `aliases` (on countries, islands, cities and ports) hold local names and other spellings (Genova, Napoli). They show as "Also known as" on the page and feed the site search.
- Revolution Fuel's own photos (sent by John; decided 9 Dec 2026) go in `assets/img/own/` with `ports.photo_file_url = 'own:<file>'` and credit "Revolution Fuel". Resize to 1600 px and strip EXIF (no blurring needed; John, 9 Dec).
- Otherwise, location photos are free-licence images from Wikimedia Commons only (public domain, CC0, CC BY, CC BY-SA; never NC or ND), with the author and licence shown under the photo. Never copy photos from other websites. Candidates: the "Find location photos" workflow writes a contact sheet to `tools/photo-candidates/`; the chosen photo's fields go in `ports.photo_*`, and the build downloads it to `assets/img/locations/`.
- First-view styles (E6, 18 Dec 2026): after `responsive_images.py`, the build runs `tools/critical-css/inline.mjs` (Node, `npm ci` in that folder). It puts the rules each page's own HTML uses in a `<style>` between `<!--rf-critical-->` markers and loads the colour tokens and `site.css` without blocking. It undoes itself before each run, so pages always match the current `site.css`. The front page is left alone (its logo animation must not be restyled mid-play). Styles for elements that scripts add before anything shows need a pattern in its `ALWAYS` list. After building pages by hand, run it too.
- Photo sizes (E1, 18 Dec 2026): `scripts/responsive_images.py` runs last in the build. It makes 480/960 px (and 1280 px for stock and own photos) WebP copies in `assets/img/r/`, re-saves heavy JPEGs once at 1600 px, and adds `srcset`, `sizes`, `width` and `height` to every `<img>` of a photo in `assets/img/locations|own|site/`. New photos need nothing extra; after building pages by hand, run it too. CSS background photos need their phone copy named in `site.css`.
- `tax_guidance` (on countries, islands, cruising areas and ports) is source material for writing the location page introductions; it is not trade-desk text.

## Content
- Content should not tell readers to contact local suppliers directly; customers should always come to Revolution Fuel.
- Do not try to define whether Revolution Fuel acts as trader or broker.

## Brand
- The brand pack lives in `brand/`. Read `brand/README.md` before any design work; the palette and pins are in `brand/03_Brand_pack/Brand_Colour_Palette_and_Map_Pins.md`, the animated logo notes in `brand/05_Project_notes/Website_Logo_Intro_Animation.md`.
- Logo: five-blade propeller mark + "Revolution" (bold) over "Fuel" (light). Horizontal lockup is the primary form. Use the SVGs in `brand/02_Vector_logo_set_rebuilt/`; never redraw or trace the logo. On purple, the site uses the white lockup with a gold propeller (`RevolutionFuel_lockup-horizontal_white_gold-propeller.svg`).
- Colours: use the tokens in `brand/03_Brand_pack/colour-tokens/revolution-fuel-colours.css` (`--rf-*`), not ad-hoc hex values. Revolution Purple, Revolution Gold, Ocean Blue, plus a purple-tinted neutral scale.
- Contrast rules: gold (`--rf-gold-300`) is never used for text on white; use `--rf-gold-700` instead. White text on blue needs `--rf-blue-600` (blue-500 is large text only).
- Typeface: Inter, the company font (decided 18 Dec 2026), self-hosted as one variable file in `assets/fonts/` (how it was made: `assets/fonts/README.md`). Don't load fonts from Google or another host.
- Revolution Purple is `#1F064F` everywhere (decided 28 Nov 2026). The logo files were recoloured from the EPS value `#1B004F`; don't reintroduce it.
- Map pins (`brand/03_Brand_pack/map-pins/`) map one-to-one to `ports.location_type`: Port, Marina, Anchorage, Shipyard, Fuel Dock; anchor point is the pin tip.
- Animated logo: build the live hero from `brand/04_Animated_logo/revolution-fuel-hero.html` + `hero.mp4`. The Tune panel is development-only. Never deploy a base64 single-file preview. The front page must still have real HTML text for SEO.
- Front-page logo animation as video (18 Dec 2026): visitors see a transparent video in `assets/video/` (WebM with alpha; stacked-alpha H.264 for Safari and iPhones), recorded frame by frame from the live animation in `assets/js/logo-intro.js` by `tools/logo-video/record.js`, and played by `assets/js/logo-video.js` (the live logo takes over when it ends). After any change to the logo animation's settings or markup, re-record the video. The live drawing is still used with changed dev-tuner settings, on data saver, or with `?live` in the address.
- Original designer EPS files are not in the repo yet (`brand/01_Original_logo_files/README.md` lists them).

## Hosting
- Live host (decided 18 Dec 2026, I2): Cloudflare, as a static-files Worker (`wrangler.jsonc`, `tools/cloudflare/`). Only what `tools/cloudflare/assemble.sh` gathers into `dist/` is published; add new top-level page folders there. The same Cloudflare account will hold the trade system on a subdomain behind Cloudflare Access: never give the website Worker a route, binding, secret or link to it. DNS moves from IONOS to Cloudflare; Microsoft 365 mail and Resend records must be copied across exactly.
- Staging and live (decided 19 Dec 2026): GitHub Pages from `main` is staging (every push, and the daily/data-change rebuild, lands there). Until launch (John, 19 Dec 2026) Cloudflare still builds from `main`, so every push also reaches website.revolutionfuel.com. From launch (launch list J10) it builds from the `production` branch only, which moves only when John publishes: Actions -> "Publish to live" (`.github/workflows/publish-live.yml`, a fast-forward of `production` to `main`). Never push to `production` directly. Staging must stay out of search engines: keep `robots.txt` and the `noindex` tags in the source. The live copy drops them only when `tools/cloudflare/live-indexing` says `on` (launch day). Forms sent from anywhere but www.revolutionfuel.com email with "[TEST from <address>]" in the subject.
- Links and asset paths must be relative (the site is served from a `/website/` sub-path).
