# Revolution Fuel Website

Development build of the new Revolution Fuel website, hosted on GitHub Pages while in active development.

## How it works

- Plain static HTML, CSS and JavaScript: no build step. GitHub Pages serves the repository root.
- Pages read reference data (ports, countries, islands, local regions, products, glossary) directly from the **Revolution Fuel Website** Supabase project using the public publishable key in `assets/js/supabase.js`.
- The database is read-only for the website. Content is edited in Supabase, not here.

## Pages

| Page | Data |
|---|---|
| `index.html` | Home |
| `ports.html` | `ports` joined to `countries`, current and visible ports only |
| `glossary.html` | `glossary_terms`, grouped by category, written into the page by `scripts/build_data_pages.py` (daily, in the location pages workflow) so search engines see every term; `assets/js/glossary.js` only filters |
| `products.html` | `products` where `public_visible`, written into the page by `scripts/build_data_pages.py` (same workflow) |
| `tools/` | Folder name kept for URLs only; the Tools section is retired. Pages: market prices (`assets/js/market.js`, TradingView widgets via `assets/js/tv.js`), fuel calculator, fuel converter with Quantity and Price tabs (`assets/js/converters.js` loading `fuel-converter.js` and `price-converter.js`, exchange rates from api.frankfurter.dev), and the specification pages generated from `scripts/specs.py` (shown under Products). `tools/index.html` and `tools/price-converter.html` are redirects. Shared unit maths in `assets/js/units.js` |
| `guide/` | Yacht Fuel Guide, generated from `content/yacht-fuel-guide.md` |
| `enquiry.html`, `credit-application.html` | Step-by-step fuel enquiry and credit account forms (`scripts/forms.py`, `assets/js/forms.js`); see *Enquiries* below |

## Sea routing (fuel calculator)

The fuel calculator routes passages through water using `assets/data/sea-grid.bin`, a 0.1° water/land grid built from Natural Earth 1:10m land (public domain) with canals and narrow straits opened by hand (Suez, Panama, Kiel, Bosporus, Dardanelles, Messina, Corinth, and others). Routing (`assets/js/sea-route.js`) runs in a Web Worker (`assets/js/sea-route-worker.js`). To rebuild the grid, for example to open another passage:

```
cd scripts/sea-grid
npm install
node build_sea_grid.mjs
```

## Shared header and footer

`scripts/site_chrome.py` holds the header, footer, menu, favicon links and tagline used on every page. After changing it, or any page content in `scripts/build_pages.py`, run:

```
python3 scripts/build_pages.py
python3 scripts/build_guide.py
```

## Browser caching

`scripts/build_pages.py` stamps a content hash on every script, stylesheet, import and data file (`?v=…`, via `scripts/version_assets.py`), so visitors always get the latest version after an update. Always rebuild with it after editing anything in `assets/`.

## Updating the Yacht Fuel Guide

`content/yacht-fuel-guide.md` is the master copy. After editing it:

```
pip install markdown
python3 scripts/build_guide.py
```

Then commit both the Markdown and the regenerated `guide/` pages.

## Front-page intro adjuster (development only)

On the dev site the front page has an **Adjust intro** button (bottom left, beside the globe's trial buttons) that opens live controls for the animated logo: `assets/js/logo-tuner.js`, adjusting `assets/js/logo-intro.js`. Adjustments are kept in that browser only; **Copy settings** gives the values to make into the built-in `DEFAULTS`. It switches itself on only on `*.github.io` and local test servers. Before launch, remove it from the front page's `script` list in `scripts/build_pages.py`. Notes: `brand/05_Project_notes/Website_Logo_Intro_Animation.md`.

### Page addresses

Static pages and tools use directory-style addresses (17 Dec 2026): `about/`, `products/`, `enquiry/`, `credit-application/`, `company-details/`, `glossary/`, `voyage-planner/`, `fuel-converter/`, `market-prices/`, and the spec sheets under `products/` (`products/mgo-specifications/` etc.). The builders still name pages by their old file names; `MOVES` in `scripts/site_chrome.py` maps them, `relink()` rewrites every link and `final_path()` gives the file written. The old addresses are small forwarding pages.

### Staging and live

This repository, published by GitHub Pages at revolutionfuel.github.io/website, is the **staging** site: everything is on it, including working files, and it stays out of search engines. The **live** site gets only a clean copy: `python3 scripts/build_live.py` (or the "Build live site" job in GitHub Actions, run by hand) copies the pages, location pages, guide, tools, assets and the brand files the pages load into `_live/`, leaves out scripts, database files, content notes, brand notes, test pages and candidate sheets, and stops if any page refers to a file that isn't in the copy. Still to add once the host is chosen: live settings (real address, no `noindex`, live robots.txt and sitemap) and the upload.

### Before launch

Things switched off or set for the dev site that must change when the site goes live:

- **Map credits:** set `SHOW_MAP_CREDITS` back to `true` in `assets/js/rf-map.js` (the attribution line on every map: OpenFreeMap / OpenMapTiles / OpenStreetMap / OpenSeaMap, hidden since 10 Dec 2026; required by the map data licences). The base map is OpenFreeMap in brand colours (free, no key) since 17 Dec 2026, so there is no map logo to show.
- **Photo credits:** delete the rule hiding `figure.loc-photo figcaption` in `assets/css/site.css` (hidden since 10 Dec 2026; the CC BY and CC BY-SA licences of the Wikimedia Commons photos require the author and licence to be shown).
- **TradingView logos:** the front page's Brent panel clips them off (`hideLogo` in `assets/js/home.js`); put the attribution back.
- **Intro adjuster and globe trial buttons:** remove `assets/js/logo-tuner.js` from the front page's script list in `scripts/build_pages.py`, and set `TUNE_PANEL = false` in `assets/js/globe-fx.js` (the globe trial panel).
- **Search engines:** remove the `noindex` meta tags and the blocking `robots.txt`, and change `SITE_URL` in `scripts/site_chrome.py` to the live address.

## Running locally

Any static server works, for example:

```
python3 -m http.server 8000
```

then open http://localhost:8000.

## Brand

Logo files, colour tokens, map pins and the animated logo are in [`brand/`](brand/README.md).

## Rules

See [CLAUDE.md](CLAUDE.md). In short: no secrets in this repo, no link to the trade system, and the dev site stays out of search engines (`robots.txt` plus `noindex` tags).

## Location pages (`yacht-fuel/`)

Generated by `scripts/build_locations.py` from the Supabase database, using only the publishable key. Do not edit by hand.

- A GitHub Action (`.github/workflows/build-locations.yml`) rebuilds them once a day (03:17 UTC), on demand (Actions → "Build location pages" → Run workflow), and whenever the builder changes. It commits only when something changed.
- Layout: `yacht-fuel/<country>/`, `<country>/<island>/`, `<country>/<island>/<port>/`, mainland ports at `<country>/<port>/`, shared islands at `islands/<island>/`, cruising areas at `areas/<area>/`. A country that is a single island of the same name (Barbados, Malta) gets one page.
- Hiding: set `public_hidden` on a country, island or cruising area, or `public_visibility = 'hidden'` on a port (reason in `hidden_note`). The database's public-read rules cascade (country → islands → ports), so hidden places cannot be read publicly at all and drop off the site at the next rebuild.
- `scripts/location-data-report.md` lists possible duplicates and other data to tidy; it is refreshed on each build.
- Offline test: `python3 scripts/build_locations.py --fixture` (small sample in `scripts/fixtures/locations.json`); don't commit pages built from the fixture.

## Enquiries and calls to action

- **Every page** loads `assets/js/cta.js` (from the shared footer). Location pages carry `<meta name="rf-location">`; each visit is kept in the visitor's browser (localStorage `rf.visits`, last 25, 90 days). Clicking any link to the enquiry or credit form notes the page it was clicked on (`rf.launch`). The header has a "Make a fuel enquiry" button; location pages have a call-to-action panel.
- **Fuel calculator:** the yacht's consumption, tank, reserve and unit figures are saved in the browser as they are entered (`rf.calc.yacht`) and filled in on the next visit ("Forget my figures" clears them). The latest plan is kept as `rf.plan`, with a link that reopens it (`?from=&to=&wp=&speed=…`).
- **Forms** (`enquiry.html`, `credit-application.html`): the steps, labels and conditional questions are defined in `scripts/forms.py`; run `python3 scripts/build_pages.py` after editing. Answers are kept in the browser tab until sent. Every enquiry includes what the site adds (the page it was opened from, up to 12 locations viewed, and the passage plan when the form was opened from the calculator or the plan is under 48 hours old); sending the form implies agreement, so there is no opt-out or consent box. The enquiry asks only for delivery, quantity, yacht name and contact details; company, invoicing, yacht particulars (flag, length, GRT, IMO, private or commercial) and tank details are on the credit application.
- **Credit application after an enquiry:** the thank-you page offers the credit application (optional, can be done later once a quote is accepted). The enquiry's yacht name, contact name, email, role and preferred currency are kept in the browser for 180 days (`rf.credit.prefill`, added to by each enquiry) and fill in the credit form whenever it is opened. The credit email lists the related enquiry references. "Clear these details" on the credit form, or sending it, removes them.
- **Sending:** the forms post to the Supabase Edge Function `submit-enquiry` (`supabase/functions/submit-enquiry/`), which checks the submission (allowed origins, honeypot, minimum fill time, size limits, 6 per hour per visitor), stores it in `website_submissions` (no public access) and emails the desk through Resend. The email lists the visitor's answers first, then where the form was opened, the locations viewed and the passage plan; Reply-To is the visitor.
- **Secrets** (Supabase dashboard > Edge Functions > Secrets, never in the repo): `RESEND_API_KEY`, `MAIL_FROM` (default `Revolution Fuel website <website@revolutionfuel.com>`), `ENQUIRY_TO` (default `fuel@revolutionfuel.com`), `CREDIT_TO` (default: same as `ENQUIRY_TO`), optional `ALLOWED_ORIGINS`. Without `RESEND_API_KEY` submissions are still stored and `email_error` says why.
- **Redeploying the function:** `supabase functions deploy submit-enquiry --no-verify-jwt --project-ref rcmnlpnahbqfczudrftl`.
