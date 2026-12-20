#!/usr/bin/env bash
# Gathers the public website into dist/ for Cloudflare. Only what visitors need is published:
# the pages, assets/, search-extra.json, robots.txt and the few brand files the pages use.
# Never published: scripts/, tools/, supabase/, content/, .github/, the rest of brand/, notes (*.md).
set -euo pipefail
cd "$(dirname "$0")/../.."
rm -rf dist && mkdir dist

# top-level files
# only the real top-level pages: about.html, glossary.html and the other top-level .html files are "moved" notes for
# addresses used during development on GitHub Pages; on Cloudflare they would answer /about, /products etc.
# with a refresh page instead of the folder's own page (sweep, 19 Dec 2026)
cp index.html 404.html robots.txt search-extra.json dist/
cp tools/cloudflare/_headers dist/_headers
# browsers and some crawlers ask for /favicon.ico whatever the page says; serve the real icon, not the 404 page
cp brand/02_Vector_logo_set_rebuilt/favicon.ico dist/favicon.ico

# page folders and assets
for d in about yacht-bunker-delivery-note what-is-a-bunker-delivery-note bunkering-checklist company-details credit-application enquiry fuel-converter glossary guide \
         market-prices policies privacy products terms voyage-planner yacht-fuel assets; do
  cp -R "$d" dist/
done

# the brand files the pages load (logo, favicon, colour tokens, map pins)
for d in brand/02_Vector_logo_set_rebuilt brand/03_Brand_pack/colour-tokens brand/03_Brand_pack/map-pins; do
  mkdir -p "dist/$(dirname "$d")" && cp -R "$d" "dist/$d"
done

# working files that sit beside published ones
rm -rf dist/assets/video/earth-flyover
# build records the pages never load (the map-picture and photo-size steps keep them in the repository)
rm -f dist/assets/img/maps/manifest.json dist/assets/img/r/manifest.json
find dist \( -name '*.md' -o -name '*.jsx' -o -name '*.py' -o -name '*.pyc' -o -name '.DS_Store' \
          -o -name '__pycache__' -o -name '*.eps' -o -name '*.ai' \) -prune -exec rm -rf {} +

# the 404 page is served at any depth, so it links by full address; on Cloudflare the site is at the
# top of the domain, so those become root links (/assets/...) and never reach back to GitHub. Its share
# picture (og:image, a content= address) must stay a full address, so that one gets the live address instead.
sed -i -E 's#content="https://revolutionfuel\.github\.io/website/#content="https://www.revolutionfuel.com/#g; s#https://revolutionfuel\.github\.io/website/#/#g' dist/404.html

# The live address (A12, 19 Dec 2026): the pages' canonical links, structured data and share tags are written
# for staging (SITE_URL in scripts/site_chrome.py); the published copy names www.revolutionfuel.com instead.
grep -rlZ 'revolutionfuel\.github\.io/website' dist --include='*.html' --include='*.xml' --include='*.json' --include='*.txt' \
  | xargs -0 -r sed -i -E 's#https://revolutionfuel\.github\.io/website/?#https://www.revolutionfuel.com/#g'
echo "Live address: $(grep -rl 'revolutionfuel\.github\.io' dist | wc -l) files still name staging"
# One sitemap of every page (A6), and the old site's addresses (A18)
python3 tools/cloudflare/sitemap.py
python3 tools/cloudflare/redirects.py

# shrink the published JavaScript and CSS (the repository's files stay readable; 19 Dec 2026)
(cd tools/minify && npm ci --no-audit --no-fund --loglevel=error)
node tools/minify/minify.mjs dist

# Visitor statistics (J1, 19 Dec 2026): Cloudflare Web Analytics, cookie-free, counted on the published copy only
# (not on GitHub staging). Added to every real page, not to the small "moved" redirect pages. The token is public.
BEACON="<script type=\"module\" src=\"https://static.cloudflareinsights.com/beacon.min.js\" data-cf-beacon='{\"token\": \"0e1d3698f9a24e189e550a3732bd0480\"}'></script>"
find dist -name '*.html' -print0 | xargs -0 grep -L 'http-equiv="refresh"' | while IFS= read -r f; do
  grep -q 'cloudflareinsights' "$f" || sed -i "s#</body>#${BEACON//&/\\&}</body>#" "$f"
done
echo "Visitor statistics: $(grep -rl cloudflareinsights dist --include='*.html' | wc -l) pages"

# Search engines (launch switch): tools/cloudflare/live-indexing says "off" until launch day. While it is
# off, the live copy is hidden exactly like staging. Set it to "on" at launch: then, in the live copy only,
# the noindex tags come out of every page, robots.txt allows crawling and the X-Robots-Tag header goes.
# Staging (GitHub Pages, the main branch) is never changed by this and stays hidden.
if [ "$(tr -d '[:space:]' < tools/cloudflare/live-indexing)" = "on" ]; then
  find dist -name '*.html' -print0 | xargs -0 sed -i -E 's#[[:space:]]*<meta name="robots" content="noindex[^"]*">##'
  cp tools/cloudflare/robots-live.txt dist/robots.txt
  echo "Search engines: ALLOWED (live-indexing on)"
else
  cat tools/cloudflare/_headers-hidden >> dist/_headers
  echo "Search engines: hidden (live-indexing off)"
fi

echo "dist: $(find dist -type f | wc -l) files, $(du -sh dist | cut -f1)"
