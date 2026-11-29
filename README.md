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
| `glossary.html` | `glossary_terms`, grouped by category |
| `tools/` | Folder name kept for URLs only; the Tools section is retired. Pages: market prices (`assets/js/market.js`, TradingView widgets via `assets/js/tv.js`), fuel calculator, fuel converter with Quantity and Price tabs (`assets/js/converters.js` loading `fuel-converter.js` and `price-converter.js`, exchange rates from api.frankfurter.dev), and the specification pages generated from `scripts/specs.py` (shown under Products). `tools/index.html` and `tools/price-converter.html` are redirects. Shared unit maths in `assets/js/units.js` |
| `guide/` | Yacht Fuel Guide, generated from `content/yacht-fuel-guide.md` |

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
