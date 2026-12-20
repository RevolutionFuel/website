// Shared map module for every map on the site: base layers, brand markers, popups.
//
// Base layers follow the trade system's proven setup (handover, 30 Nov 2026):
// Leaflet 1.9.4, with the OpenFreeMap map in brand colours drawn by MapLibre GL (vector), OpenStreetMap
// "Street" as the automatic fallback if Ocean can't load, and OpenSeaMap sea marks
// on top. There is no layer switch.
//
// Markers are the brand marker pack (brand/03_Brand_pack/map-pins/, sizes and
// usage in Brand_Colour_Palette_and_Map_Pins.md section 4). Teardrop pins anchor
// at the tip, round markers at their centre.

// Base map (decided 17 Dec 2026, pre-launch list A3): OpenFreeMap's free vector tiles (no key, commercial use
// allowed, https://openfreemap.org), Positron style recoloured in brand colours: the sea in Ocean Blue, land in
// the pale purple neutrals. Replaced MapTiler Ocean, which needed a paid plan for a commercial site.
const BASE_STYLE_URL = 'https://tiles.openfreemap.org/styles/positron';
// The map libraries are served from the site itself (assets/vendor/, pre-launch list E4), not a public CDN.
const VENDOR = new URL('../vendor/', import.meta.url).href;
const LEAFLET = VENDOR + 'leaflet-1.9.4/leaflet';
const MAPLIBRE = VENDOR + 'maplibre-gl-5.24.0/maplibre-gl';
const MAPLIBRE_LEAFLET_JS = VENDOR + 'maplibre-gl-leaflet-0.1.4/leaflet-maplibre-gl.js';
const CLUSTER = VENDOR + 'leaflet.markercluster-1.5.3/';

const ROOT = new URL('../../', import.meta.url);
const PINS = new URL('brand/03_Brand_pack/map-pins/', ROOT);

// The attribution line (OpenFreeMap, OpenMapTiles, OpenStreetMap, OpenSeaMap) is hidden on the dev site
// for now, at John's request (10 Dec 2026). IT IS REQUIRED ON THE LIVE SITE (OpenFreeMap's terms and the
// OpenStreetMap / OpenSeaMap licences): set this back to true before launch.
export const SHOW_MAP_CREDITS = false;
// The same credits as text, for the picture of a map shown before the live map starts (location-map.js).
export const MAP_CREDITS = '<a href="https://openfreemap.org" target="_blank" rel="noopener">OpenFreeMap</a> '
  + '<a href="https://www.openmaptiles.org/" target="_blank" rel="noopener">&copy; OpenMapTiles</a> '
  + '<a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">&copy; OpenStreetMap contributors</a>'
  + ' | Sea marks &copy; <a href="https://www.openseamap.org" target="_blank" rel="noopener">OpenSeaMap</a> contributors';

export const TYPE_KEY = { 'Port': 'port', 'Marina': 'marina', 'Anchorage': 'anchorage', 'Shipyard': 'shipyard', 'Fuel Dock': 'fuel-dock' };

// The marker designs: file pattern, image size [w, h] in px, anchor point, and
// where on the image a popup or tooltip should open (its top edge).
const s = (w, vw, vh) => w * vh / vw;
export const MARKERS = {
  // Main map
  pin:      { file: 'pin-{t}.svg',       size: [32, s(32, 48, 62)],          anchor: [16, 32 * 60.5 / 48],      top: 32 * 1.5 / 48,  z: 200 },
  hubPin:   { file: 'pin-hub-{t}.svg',   size: [40 * 56 / 48, 40 * 70 / 48], anchor: [40 * 28 / 48, 40 * 64.5 / 48], top: 40 * 1.25 / 48, z: 300 },
  // A location's own map
  ownPin:   { file: 'pin-{t}.svg',       size: [40, s(40, 48, 62)],          anchor: [20, 40 * 60.5 / 48],      top: 40 * 1.5 / 48,  z: 400 },
  hubRound: { file: 'round-hub-other-{t}.svg', size: [28 * 56 / 53.5, 28 * 56 / 53.5], round: true, z: 100 },
  other:    { file: 'round-other-{t}.svg', size: [20, 20], round: true, z: 0 },
  // Passage planner: transit hubs (gold round hub)
  hubGold:  { file: 'round-hub-{t}.svg', size: [28 * 56 / 53.5, 28 * 56 / 53.5], round: true, z: 100 },
};

// The standard pin artwork for a location type (popups show it beside the type)
export const pinUrl = locationType => new URL(`pin-${TYPE_KEY[locationType] || 'port'}.svg`, PINS).href;

const iconCache = new Map();
// scale: draw the marker smaller or larger than its standard map size (the Ports map uses 2/3).
const COARSE = typeof matchMedia === 'function' && matchMedia('(pointer: coarse)').matches;
export function markerIcon(kind, locationType, scale = 1) {
  const t = TYPE_KEY[locationType] || 'port';       // unknown or blank types use the Port artwork
  const key = `${kind}:${t}:${scale}`;
  if (iconCache.has(key)) return iconCache.get(key);
  const m = MARKERS[kind];
  // On touch screens the round markers are drawn at least 24 px across, the smallest tap target
  // the accessibility standard allows (pre-launch list D2)
  if (m.round && COARSE && m.size[0] * scale < 24) scale = 24 / m.size[0];
  const [w, h] = m.size.map(x => x * scale);
  const anchor = m.round ? [w / 2, h / 2] : m.anchor.map(x => x * scale);
  const top = m.round ? 0 : m.top * scale;
  const icon = L.icon({
    iconUrl: new URL(m.file.replace('{t}', t), PINS).href,
    iconSize: [w, h], iconAnchor: anchor,
    popupAnchor: [0, top - anchor[1] + 2], tooltipAnchor: [0, top - anchor[1]],
    className: `rf-marker rf-marker-${kind}`,
  });
  iconCache.set(key, icon);
  return icon;
}
export const markerZ = kind => MARKERS[kind].z;

// ---------- loading Leaflet and MapLibre on demand

function loadScript(src) {
  return new Promise((resolve, reject) => {
    const el = document.createElement('script');
    el.src = src; el.onload = resolve; el.onerror = () => reject(new Error(`Could not load ${src}`));
    document.head.appendChild(el);
  });
}
function loadCss(href) {
  if (document.querySelector(`link[href="${href}"]`)) return;
  const el = document.createElement('link');
  el.rel = 'stylesheet'; el.href = href;
  document.head.appendChild(el);
}

let leafletLoading = null;
export function loadLeaflet() {
  if (window.L) return Promise.resolve();
  loadCss(`${LEAFLET}.css`);
  leafletLoading ??= loadScript(`${LEAFLET}.js`).catch(e => { leafletLoading = null; throw e; });
  return leafletLoading;
}

// Marker clustering (the all-locations map): loaded only where it is used.
let clusterLoading = null;
export function loadCluster() {
  if (L.markerClusterGroup) return Promise.resolve();
  loadCss(`${CLUSTER}MarkerCluster.css`);
  clusterLoading ??= loadScript(`${CLUSTER}leaflet.markercluster.js`).catch(e => { clusterLoading = null; throw e; });
  return clusterLoading;
}

// Cluster badge: purple circle, gold count and gold outline, a little bigger for bigger groups.
export function clusterIcon(cluster) {
  const n = cluster.getChildCount();
  const size = n < 10 ? 32 : n < 50 ? 38 : 44;
  return L.divIcon({ html: `<span>${n}</span>`, className: 'rf-cluster', iconSize: [size, size] });
}

// The brand colours, applied to the style's layers when it loads.
async function brandStyle() {
  const s = await fetch(BASE_STYLE_URL).then(r => r.json());
  const set = (l, k, v) => { l.paint = { ...(l.paint || {}), [k]: v }; };
  const css = getComputedStyle(document.documentElement);
  const tok = (name, fallback) => css.getPropertyValue(name).trim() || fallback;
  for (const l of s.layers) {
    const id = l.id;
    if (l.type === 'background') set(l, 'background-color', '#F4F2F9');
    else if (/^water$|water_shadow|ocean/.test(id) && l.type === 'fill') set(l, 'fill-color', '#0093EB');
    else if (/waterway/.test(id) && l.type === 'line') set(l, 'line-color', '#0093EB');
    else if (/landcover|park|landuse/.test(id) && l.type === 'fill') set(l, 'fill-color', '#ECEAF3');
    else if (/building/.test(id) && l.type === 'fill') set(l, 'fill-color', '#E2DFEC');
    else if (/boundary/.test(id) && l.type === 'line') set(l, 'line-color', tok('--rf-purple-400', '#9A83F4'));
    else if (l.type === 'symbol' && /water|ocean|sea|marine/.test(id)) { set(l, 'text-color', '#FFFFFF'); set(l, 'text-halo-color', 'rgba(4,118,190,0.6)'); }
    else if (l.type === 'symbol') set(l, 'text-color', tok('--rf-purple-700', '#493689'));
  }
  return s;
}

let maplibreLoading = null;
function loadMaplibre() {
  if (window.maplibregl && L.maplibreGL) return Promise.resolve();
  loadCss(`${MAPLIBRE}.css`);
  maplibreLoading ??= loadScript(`${MAPLIBRE}.js`).then(() => loadScript(MAPLIBRE_LEAFLET_JS))
    .catch(e => { maplibreLoading = null; throw e; });
  return maplibreLoading;
}

// A Leaflet layer showing the brand-coloured base map through MapLibre. Fires 'fail' if it
// can't get the map up (MapLibre or OpenFreeMap unreachable).
function oceanLayer() {
  const Ocean = L.Layer.extend({
    getAttribution() {
      return '<a href="https://openfreemap.org" target="_blank" rel="noopener">OpenFreeMap</a> '
        + '<a href="https://www.openmaptiles.org/" target="_blank" rel="noopener">&copy; OpenMapTiles</a> '
        + '<a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">&copy; OpenStreetMap contributors</a>';
    },
    onAdd(map) {
      this._wanted = true;
      Promise.all([brandStyle(), loadMaplibre()]).then(([style]) => {
        if (!this._wanted || this._gl || !this._map) return;
        this._gl = L.maplibreGL({ style, attributionControl: false, interactive: false }).addTo(map);
        const gl = this._gl.getMaplibreMap();
        let loaded = false;
        gl.once('load', () => { loaded = true; this.fire('ready'); });
        gl.on('error', () => { if (!loaded) this.fire('fail'); });
      }).catch(() => { if (this._wanted) this.fire('fail'); });
    },
    onRemove(map) {
      this._wanted = false;
      if (this._gl) { map.removeLayer(this._gl); this._gl = null; }   // frees the WebGL context
    },
  });
  return new Ocean();
}

function addBaseLayers(map) {
  const street = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a> contributors',
    maxZoom: 18,
  });
  const ocean = oceanLayer();
  const seamarks = L.tileLayer('https://tiles.openseamap.org/seamark/{z}/{x}/{y}.png', {
    attribution: 'Sea marks &copy; <a href="https://www.openseamap.org" target="_blank" rel="noopener">OpenSeaMap</a> contributors',
    maxZoom: 18, zIndex: 5,
  });
  ocean.addTo(map);
  seamarks.addTo(map);

  // Never leave a blank map: if Ocean can't load, switch to Street without
  // overwriting the visitor's saved choice.
  ocean.on('fail', () => {
    if (!map.hasLayer(ocean)) return;
    map.removeLayer(ocean); street.addTo(map);
  });
  // No layer switch: every map shows the brand map with sea marks (Street only as the fallback).
}

// A map in `el`. By default zooming is only with the on-screen + and - buttons
// (bottom right): no mouse wheel, double-click, box or pinch zoom, so scrolling the
// page never zooms the map; on touch screens one finger scrolls the page and two
// fingers move the map. A map that fills the window and has no page to scroll
// (the Ports page) passes { freeZoom: true } to get wheel, pinch and double-click
// zoom and one-finger dragging as well.
// "Show my location" button, above the zoom buttons (like Google Maps): asks the
// browser for the visitor's position, then shows about 100 miles around it, with
// a blue dot where they are. Nothing is stored or sent anywhere.
const LOCATE_RADIUS_M = 160934;      // 100 statute miles
const TARGET_SVG = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="7"/><circle cx="12" cy="12" r="2.5" fill="currentColor" stroke="none"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/></svg>';
function addLocateControl(map) {
  if (!('geolocation' in navigator)) return;
  let layers = null;
  const ctl = L.control({ position: 'bottomright' });
  ctl.onAdd = () => {
    const bar = L.DomUtil.create('div', 'leaflet-bar rf-locate');
    const btn = L.DomUtil.create('a', '', bar);
    btn.href = '#'; btn.setAttribute('role', 'button');
    btn.title = 'Show my location'; btn.setAttribute('aria-label', 'Show my location');
    btn.innerHTML = TARGET_SVG;
    const note = L.DomUtil.create('div', 'rf-locate-note', bar);
    note.setAttribute('role', 'status'); note.hidden = true;
    const say = text => { note.textContent = text; note.hidden = !text; if (text) setTimeout(() => { note.hidden = true; }, 6000); };
    L.DomEvent.disableClickPropagation(bar);
    L.DomEvent.on(btn, 'click', e => {
      L.DomEvent.preventDefault(e);
      if (bar.classList.contains('busy')) return;
      bar.classList.add('busy'); say('');
      navigator.geolocation.getCurrentPosition(pos => {
        bar.classList.remove('busy'); bar.classList.add('on');
        const here = L.latLng(pos.coords.latitude, pos.coords.longitude);
        layers?.remove();
        layers = L.layerGroup([
          ...(pos.coords.accuracy > 200 ? [L.circle(here, { radius: pos.coords.accuracy, className: 'rf-me-accuracy', interactive: false })] : []),
          L.circleMarker(here, { radius: 7, className: 'rf-me-dot', interactive: true }).bindTooltip('You are here'),
        ]).addTo(map);
        map.flyToBounds(here.toBounds(LOCATE_RADIUS_M * 2), { duration: 1.2 });
      }, err => {
        bar.classList.remove('busy', 'on');
        say(err.code === err.PERMISSION_DENIED
          ? 'Location is blocked. Allow location for this site in your browser settings, then try again.'
          : 'Your location could not be found just now. Please try again.');
      }, { enableHighAccuracy: false, timeout: 15000, maximumAge: 300000 });
    });
    // Moving the map away leaves the dot but turns the button back to grey, as on Google.
    map.on('dragstart', () => bar.classList.remove('on'));
    return bar;
  };
  ctl.addTo(map);
}

export function createMap(el, { freeZoom = false, locate = freeZoom, ...options } = {}) {
  const touch = L.Browser.mobile;
  const map = L.map(el, {
    worldCopyJump: true, minZoom: 2, maxZoom: 16, zoomSnap: 0.5,
    zoomControl: false, boxZoom: false,
    scrollWheelZoom: freeZoom, doubleClickZoom: freeZoom, touchZoom: freeZoom,
    dragging: freeZoom || !touch, ...options,
  });
  L.control.zoom({ position: 'bottomright' }).addTo(map);
  if (locate) addLocateControl(map);       // added after the zoom buttons, so it sits above them
  map.attributionControl.setPrefix(false);
  if (!SHOW_MAP_CREDITS) map.attributionControl.remove();   // see SHOW_MAP_CREDITS at the top
  addBaseLayers(map);
  if (touch && !freeZoom) {
    el.addEventListener('touchstart', e => { if (e.touches.length > 1) map.dragging.enable(); }, { passive: true });
    el.addEventListener('touchend', e => { if (e.touches.length === 0) map.dragging.disable(); }, { passive: true });
  }
  // Leaflet needs telling when its box changes size, or it draws grey tiles.
  if ('ResizeObserver' in window) new ResizeObserver(() => { if (el.offsetWidth) map.invalidateSize(); }).observe(el);
  return map;
}

export const esc = str => String(str ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
