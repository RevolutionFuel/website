# Third-party libraries, served from the site (pre-launch list E4, 18 Dec 2026)

The maps and the database client used to load from public CDNs (unpkg, jsDelivr, esm.sh). They are now
copied here, so every page depends only on this site (plus the map tile and database services themselves).
Each folder name carries the version; the files are the packages' own `dist` builds (source-map lines removed).

| Folder / file | Package | Used by |
| --- | --- | --- |
| `mapbox-gl-3.36.0/` | mapbox-gl 3.36.0 (Mapbox Web SDK licence, `LICENSE.txt`) | front-page globe (`assets/js/home-intro.js`) |
| `leaflet-1.9.4/` | leaflet 1.9.4 (BSD-2) | every map (`assets/js/rf-map.js`), voyage planner (`scripts/build_pages.py`) |
| `maplibre-gl-5.24.0/` | maplibre-gl 5.24.0 (BSD-3) | the vector base map inside Leaflet |
| `maplibre-gl-leaflet-0.1.4/` | @maplibre/maplibre-gl-leaflet 0.1.4 (ISC) | joins the two |
| `leaflet.markercluster-1.5.3/` | leaflet.markercluster 1.5.3 (MIT) | loaded by `rf-map.js` where clustering is used |
| `jspdf-4.2.1/` | jsPDF 4.2.1 (MIT), `dist/jspdf.umd.min.js` | loaded on demand by `assets/js/checklist.js` ("Save or share as PDF") |
| `supabase-js-2.120.1.mjs` | @supabase/supabase-js 2.120.1 (MIT), bundled to one ES module | `assets/js/supabase.js` |

## Updating one

```
npm install mapbox-gl@<version> leaflet@<version> maplibre-gl@<version> @maplibre/maplibre-gl-leaflet@<version> \
            leaflet.markercluster@<version> @supabase/supabase-js@<version> esbuild
# copy node_modules/<pkg>/dist/... into a new folder named <pkg>-<version>, then change the path in the file that uses it
echo "export { createClient } from '@supabase/supabase-js';" > sb.js
npx esbuild sb.js --bundle --format=esm --minify --target=es2020 --outfile=assets/vendor/supabase-js-<version>.mjs
sed -i '/sourceMappingURL/d' assets/vendor/*/*.js assets/vendor/*.mjs
```

Use a new folder or file name for a new version (browsers keep these files for a long time once E5 is done).
