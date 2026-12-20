// The site's own list of public locations, for the voyage planner's From/To lists and the enquiry
// form's location suggestions (K6, 20 Dec 2026). yacht-fuel/places.json is written by
// scripts/build_locations.py with the location pages, so it always matches them. Reading it is faster
// than asking the database from each visitor's browser, and keeps working if the database is slow or down.
//
// loadPlaces() -> [{ name, lat, lon, type, hub, country, countryAliases, island, islandAliases }]

const PLACES_URL = new URL('../../yacht-fuel/places.json', import.meta.url).href;
let loading = null;

export function loadPlaces() {
  loading ||= fetch(PLACES_URL)
    .then(r => { if (!r.ok) throw new Error(`places.json: ${r.status}`); return r.json(); })
    .then(d => d.p.map(([name, lat, lon, t, hub, ci, ii]) => {
      const c = d.c[ci] || ['', []];
      const i = ii >= 0 ? d.i[ii] : null;
      return {
        name, lat, lon, type: d.t[t] || 'Port', hub: !!hub,
        country: c[0], countryAliases: c[1] || [],
        island: i ? i[0] : null, islandAliases: i ? i[2] || [] : [],
      };
    }))
    .catch(e => { loading = null; throw e; });   // a failed load can be tried again
  return loading;
}
