// Map on each location page (country, island, cruising area and port pages).
//
// Country, island and cruising area pages: the locations in that place use the
// main-map pins (transit hub pin, standard pin); every other location uses the
// "a location's own map" round markers, so it is clear they are outside it.
// Port pages: the page's own location is the large standard pin; every other
// location is a round marker (gold for transit hubs, blue for the rest); the current
// weather there sits top right (weather.js).
//
// The map is the page header: its key sits over the top left and a card with the heading
// overlaps its bottom edge (the Ports page has its heading over the map's top left instead).
//
// The all-locations map (the Ports page, {"focus": "all"}): every location with the
// main-map pins, at 2/3 size (grouping into numbered badges is available but off).
// When the map is ready, .loc-map fires 'rfmap:ready' with
// { map, markers (by page path), show(path) } for the page's own script.
//
// The page says what it is about in data-map on .loc-map, e.g.
//   {"focus": "group", "key": "france/"}           country, island or area page path
//   {"focus": "port",  "key": "france/antibes/"}   port page path
// and where the location data is in data-src (yacht-fuel/map-data.json, written
// by scripts/build_locations.py).

import { loadLeaflet, loadCluster, clusterIcon, createMap, markerIcon, markerZ, esc, pinUrl, SHOW_MAP_CREDITS, MAP_CREDITS } from './rf-map.js?v=0952a165';
import { addWeather, addPictureWeather } from './weather.js?v=e0ee7e7b';

// ?mapshot: the page is being photographed for its map picture (tools/map-shots): the map starts at once,
// with no weather, controls or text over it, and reports when every tile has drawn.
const SHOT = /[?&]mapshot(=|&|$)/.test(location.search);

const NEAR_COUNT = 4;          // port pages: fit the view to the page's location and its nearest neighbours
const NEAR_MAX_NM = 60;        // ... but only those within this distance
const GROUP_MAX_ZOOM = 11;
// All-locations map: group ordinary locations into numbered badges until zoomed in
// (off for now, 30 Nov 2026), and draw its pins at 2/3 of their standard size.
const CLUSTER_ALL = false;
const ALL_SCALE = 2 / 3;
const PORT_MAX_ZOOM = 13;
// Fit the starting view into the part of the map that is clear of the text: on the card layout the key
// (top left) and the card overlapping the bottom; on the Ports page the heading (top left) and the facts
// (bottom left). More room at the top because pins stand up from their point.
function fitOptions(el) {
  const box = el.getBoundingClientRect();
  const hero = el.parentElement;
  let padTop = 64, padBottom = 30;
  if (hero.classList.contains('loc-hero-card')) {
    const key = hero.querySelector('.map-key');
    const card = hero.querySelector('.loc-card');
    if (card) padBottom = Math.max(0, box.bottom - card.getBoundingClientRect().top) + 24;
    if (key) {
      const k = key.getBoundingClientRect();
      if (k.top - box.top < box.height / 2) padTop = k.bottom - box.top + 48;     // key top left (wide screens)
      else padBottom = Math.max(padBottom, box.bottom - k.top + 12);              // key bottom left (phones)
    }
  } else {
    const over = getComputedStyle(el).position === 'absolute';      // text sits over the map (wide screens)
    const top = hero.querySelector('.loc-hero-top');
    const bottom = hero.querySelector('.loc-hero-bottom');
    if (over && top) padTop = top.getBoundingClientRect().bottom - box.top + 56;
    if (over && bottom && bottom.offsetHeight) padBottom = box.bottom - bottom.getBoundingClientRect().top + 16;
  }
  // never squeeze the map into less than 40% of its height
  const spare = Math.max(0, padTop + padBottom - box.height * 0.6);
  return { paddingTopLeft: [40, padTop - spare / 2], paddingBottomRight: [70, padBottom - spare / 2], animate: false };
}

// The copy button next to a location's position (key facts)
document.addEventListener('click', e => {
  const b = e.target.closest('.copy-pos');
  if (!b) return;
  navigator.clipboard?.writeText(b.dataset.copy).then(() => {
    b.classList.add('copied');
    setTimeout(() => b.classList.remove('copied'), 1600);
  }).catch(() => {});
});

const rad = d => d * Math.PI / 180;
function distNm(a, b) {
  const h = Math.sin(rad(b.lat - a.lat) / 2) ** 2
    + Math.cos(rad(a.lat)) * Math.cos(rad(b.lat)) * Math.sin(rad(b.lon - a.lon) / 2) ** 2;
  return 2 * 3440.065 * Math.asin(Math.min(1, Math.sqrt(h)));
}

let dataPromise = null;
function loadData(src) {
  dataPromise ??= fetch(src, { priority: 'low' }).then(r => { if (!r.ok) throw new Error(`map data: ${r.status}`); return r.json(); })
    .then(d => d.p.map(([name, lat, lon, t, hub, path, place, groups]) =>
      ({ name, lat, lon, type: d.t[t], hub: !!hub, path, place, groups: groups.map(g => d.k[g]) })));
  return dataPromise;
}

// Popup for a location: the name and place on a purple band, the type (with its pin) and transit hub
// as tags, and a gold button to the location's page (not on its own page). site.css .map-pop
function popupHtml(p, base, isSelf) {
  const href = `${base}${esc(p.path)}`;
  const name = isSelf ? `<span class="mp-name">${esc(p.name)}</span>` : `<a class="mp-name" href="${href}">${esc(p.name)}</a>`;
  return `<div class="map-pop">`
    + `<div class="mp-head">${name}${p.place ? `<span class="mp-place">${esc(p.place)}</span>` : ''}</div>`
    + `<div class="mp-body"><div class="mp-tags">`
    + `<span class="mp-tag"><img src="${pinUrl(p.type)}" alt="" width="12" height="16">${esc(p.type)}</span>`
    + (p.hub ? '<span class="mp-tag mp-hub">Transit hub</span>' : '')
    + `</div>`
    + (isSelf ? '' : `<a class="mp-go" href="${href}">Yacht fuel at ${esc(p.name)}<span aria-hidden="true">&rsaquo;</span></a>`)
    + `</div></div>`;
}

async function build(el) {
  const cfg = JSON.parse(el.dataset.map);
  const base = new URL('./', new URL(el.dataset.src, location.href)).href;   // the yacht-fuel/ folder
  const all = cfg.focus === 'all';
  const [places] = await Promise.all([loadData(el.dataset.src), loadLeaflet()]);
  if (all && CLUSTER_ALL) await loadCluster();
  // {"freeZoom": false} in data-map keeps the all-locations map from zooming on scroll (the front page).
  const map = createMap(el, { freeZoom: cfg.freeZoom ?? all });
  const FIT = fitOptions(el);
  el.classList.add('ready');

  const isGroup = cfg.focus === 'group';
  const self = isGroup || all ? null : places.find(p => p.path === cfg.key);
  const inside = isGroup ? places.filter(p => p.groups.includes(cfg.key)) : all ? places : [];
  const cluster = all && CLUSTER_ALL ? L.markerClusterGroup({
    iconCreateFunction: clusterIcon, showCoverageOnHover: false, maxClusterRadius: 48,
    disableClusteringAtZoom: 10, spiderfyOnMaxZoom: false, removeOutsideVisibleBounds: true,
  }).addTo(map) : null;
  const markers = new Map();

  for (const p of places) {
    let kind;
    if (p === self) kind = 'ownPin';
    else if (all || (isGroup && p.groups.includes(cfg.key))) kind = p.hub ? 'hubPin' : 'pin';
    else kind = p.hub ? 'hubRound' : 'other';
    const m = L.marker([p.lat, p.lon], { icon: markerIcon(kind, p.type, all ? ALL_SCALE : 1), title: p.name, alt: p.name, zIndexOffset: markerZ(kind) * 10, riseOnHover: true,
      keyboard: false })   // F2: not Tab stops (hundreds of pins); the page's own location lists and the Ports list view serve keyboards
      .bindPopup(popupHtml(p, base, p === self), { closeButton: false, autoPanPadding: [20, 20] });
    m.addTo(cluster && !p.hub ? cluster : map);        // hubs are never grouped
    markers.set(p.path, m);
  }

  // A location's own page: the current weather there, top right
  if (self && !SHOT) addWeather(map, self.lat, self.lon);

  // The starting view
  if ((isGroup || all) && inside.length) {
    const b = L.latLngBounds(inside.map(p => [p.lat, p.lon]));
    if (inside.length === 1) map.fitBounds(b.getCenter().toBounds(40000), { ...FIT, maxZoom: 10 });
    else map.fitBounds(b, { ...FIT, maxZoom: GROUP_MAX_ZOOM });
    // the whole world fits at the lowest zoom; start one step closer, still centred on the locations
    if (all) map.setZoom(map.getZoom() + 1, { animate: false });
    if (all && !SHOT) startNearVisitor(map, FIT);     // the picture shows the whole world
  } else if (self && !isGroup) {
    const near = places.filter(p => p !== self).map(p => [distNm(self, p), p])
      .sort((a, b) => a[0] - b[0]).slice(0, NEAR_COUNT).filter(([d]) => d <= NEAR_MAX_NM).map(([, p]) => p);
    if (near.length) {
      // centre on the page's location, wide enough to show its neighbours on every side
      const span = Math.max(...near.map(p => Math.max(Math.abs(p.lat - self.lat), Math.abs(p.lon - self.lon))));
      map.fitBounds([[self.lat - span, self.lon - span], [self.lat + span, self.lon + span]],
        { ...FIT, maxZoom: PORT_MAX_ZOOM });
    } else {
      map.fitBounds(L.latLng(self.lat, self.lon).toBounds(30000), { ...FIT, maxZoom: 10 });
    }
  } else {
    map.setView([30, 10], 2, { animate: false });
  }

  // Zoom to a location and open its popup (used by the Ports page search).
  const show = path => {
    const m = markers.get(path);
    if (!m) return false;
    const open = () => { map.setView(m.getLatLng(), Math.max(map.getZoom(), 11), { animate: false }); m.openPopup(); };
    if (cluster && cluster.hasLayer(m)) cluster.zoomToShowLayer(m, open); else open();
    return true;
  };
  el.dispatchEvent(new CustomEvent('rfmap:ready', { detail: { map, markers, show } }));
  if (SHOT) {
    const ok = await drawn(map, el, 30000);
    const b = map.getBounds();
    const ocean = Object.values(map._layers).some(l => typeof l.getMaplibreMap === 'function');
    window.__mapshot = { done: true, complete: ok, ocean, zoom: map.getZoom(),
      bounds: [b.getSouth(), b.getWest(), b.getNorth(), b.getEast()], self: self ? [self.lat, self.lon] : null };
  }
  return map;
}

// Resolves once every tile, the brand map and every pin image in the map has finished drawing and stayed
// that way for a moment (true), or after `timeout` ms (false).
function drawn(map, el, timeout) {
  return new Promise(resolve => {
    const t0 = performance.now();
    let calm = 0;
    const check = () => {
      let busy = false;
      for (const l of Object.values(map._layers)) {
        if (typeof l.isLoading === 'function' && l.isLoading()) busy = true;
        if (typeof l.getMaplibreMap === 'function') {
          const gl = l.getMaplibreMap();
          if (!gl || !gl.loaded() || !gl.areTilesLoaded()) busy = true;
        }
      }
      if (!busy && !Object.values(map._layers).some(l => typeof l.getMaplibreMap === 'function')
          && performance.now() - t0 < 8000) busy = true;        // the brand map may still be on its way
      for (const img of el.querySelectorAll('.leaflet-pane img')) if (!img.complete) busy = true;
      calm = busy ? 0 : calm + 1;
      if (calm >= 3) return resolve(true);
      if (performance.now() - t0 > timeout) return resolve(false);
      setTimeout(check, 250);
    };
    setTimeout(check, 400);
  });
}

function start(el, { keepPicture = false } = {}) {
  return build(el).catch(err => {
    console.error(err);
    if (keepPicture) return null;            // the picture stays: better than an error over the header
    el.classList.add('failed');
    el.innerHTML = '<p class="map-error">The map could not load. Please check your connection and reload the page.</p>';
  });
}

// The map waits until the rest of the page (heading, text, photo) has loaded and the browser is
// idle, so it doesn't hold up the first view (E3, 18 Dec 2026). Touching, clicking, scrolling over or
// tabbing into the map starts it straight away; it never waits more than 4 seconds.
function whenSettled(el) {
  return new Promise(resolve => {
    let done = false;
    const go = () => { if (!done) { done = true; resolve(); } };
    for (const t of ['pointerdown', 'touchstart', 'wheel', 'focusin']) el.addEventListener(t, go, { once: true, passive: true });
    const idle = () => ('requestIdleCallback' in window ? requestIdleCallback(go, { timeout: 1500 }) : setTimeout(go, 200));
    if (document.readyState === 'complete') idle(); else addEventListener('load', idle, { once: true });
    setTimeout(go, 4000);
  });
}

// The picture of the map (19 Dec 2026). Location pages open with a picture of their map, made by
// tools/map-shots and written into the page by scripts/map_pictures.py, so the page shows its map at once and
// the heavy map libraries don't run while it loads. The live map starts the moment someone shows interest:
// the mouse over it, a touch, a click, the wheel or the keyboard. The picture stays on top until the live
// map has drawn, then fades away. The weather (port pages) shows over the picture straight away.
function pictureFirst(el) {
  const pic = el.querySelector('.map-pic');
  const ui = [];
  const settle = fn => {
    const go = () => ('requestIdleCallback' in window ? requestIdleCallback(fn, { timeout: 1500 }) : setTimeout(fn, 200));
    if (document.readyState === 'complete') go(); else addEventListener('load', go, { once: true });
  };
  settle(() => {
    if (SHOW_MAP_CREDITS) {
      const c = document.createElement('div');
      c.className = 'map-pic-credit'; c.innerHTML = MAP_CREDITS;
      el.append(c); ui.push(c);
    }
    const wx = el.dataset.wx && el.dataset.wx.split(',').map(Number);
    if (wx && wx.length === 2 && wx.every(Number.isFinite)) {
      ui.push(addPictureWeather(el, wx[0], wx[1], credit => {
        const c = el.querySelector('.map-pic-credit');
        if (c) c.innerHTML += ' | ' + credit;
      }));
    }
  });
  let started = false;
  const live = () => {
    if (started) return;
    started = true;
    for (const t of EVENTS) el.removeEventListener(t, onEvent);
    pic.classList.add('waiting');           // lets touches and the mouse through to the map underneath
    el.addEventListener('rfmap:ready', async e => {
      await drawn(e.detail.map, el, 6000);
      ui.forEach(n => n.remove());
      pic.classList.add('out');
      setTimeout(() => pic.remove(), 400);
    }, { once: true });
    start(el, { keepPicture: true }).then(map => { if (!map) pic.classList.remove('waiting'); });
  };
  const EVENTS = ['pointerover', 'pointerdown', 'touchstart', 'wheel', 'focusin', 'keydown'];
  const onEvent = e => { if (e.type !== 'pointerover' || e.pointerType === 'mouse') live(); };
  for (const t of EVENTS) el.addEventListener(t, onEvent, { passive: true });
  el.addEventListener('rfmap:wake', live, { once: true });
}

// A page that may open with the map hidden (the Ports page's list view) marks it
// data-defer and fires 'rfmap:start' on it once the map is showing.
// The Ports page's map has a picture too: it shows when the page switches to the map, and the live map
// starts on interaction (or when ports-map.js sends 'rfmap:wake', e.g. on focusing the search).
for (const el of document.querySelectorAll('.loc-map[data-map]')) {
  const deferred = 'defer' in el.dataset;
  if (SHOT) {
    document.documentElement.classList.add('mapshot');
    el.querySelector('.map-pic')?.remove();
    if (deferred) el.addEventListener('rfmap:start', () => start(el), { once: true });
    else start(el);
  } else if (deferred) {
    el.addEventListener('rfmap:start', () => (el.querySelector('.map-pic') ? pictureFirst(el) : start(el)), { once: true });
  } else if (el.querySelector('.map-pic')) pictureFirst(el);
  else whenSettled(el).then(() => start(el));
}

// The all-locations map opens on the visitor's part of the world: about 1,000 statute miles
// each way around the main city of the browser's time zone (Europe/London -> London). Nothing
// is asked or sent: the time zone is a setting the browser already shares with every page.
// The "Show my location" button (rf-map.js) is still there for an exact position, with permission.
const REGION_RADIUS_M = 1609344;        // 1,000 statute miles
async function startNearVisitor(map, fit) {
  let tz = '';
  try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone || ''; } catch { return; }
  if (!tz || /^(Etc|UTC|GMT)/.test(tz)) return;
  try {
    const { default: centres } = await import(new URL('./tz-centres.js?v=eaabd877', import.meta.url).href);
    const c = centres[tz];
    if (!c) return;
    // zoom so the region fills the map, then centre the city in the part not covered by the heading
    // (padding the fit for the heading as well would zoom out far beyond 1,000 miles on a laptop screen)
    const here = L.latLng(c[0], c[1]);
    const zoom = Math.max(map.getMinZoom(), Math.min(6, map.getBoundsZoom(here.toBounds(2 * REGION_RADIUS_M), false)));
    map.setView(here, zoom, { animate: false });
    const shift = ((fit.paddingTopLeft?.[1] || 0) - (fit.paddingBottomRight?.[1] || 0)) / 2;
    if (shift) map.panBy([0, -shift], { animate: false });
  } catch { /* keep the world view */ }
}
