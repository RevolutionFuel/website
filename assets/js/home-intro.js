// Front-page opening.
//
// 1. The animated logo plays on black (logo-intro.js). Mapbox is downloaded at once and
//    started during the logo's slow fill stage, where a brief hitch is least noticeable,
//    so the map and a whole rotation's tiles are ready when the logo has finished.
// 2. As the logo finishes, the live Mapbox globe with every delivery location fades in
//    behind it (camera path from John's Earth Studio comp, see globe-path.js).
// 3. The hero text is ordinary, visible page content waiting just below the first screen
//    (so search engines see it). Scrolling the first screen height brings it up over
//    the globe with a little parallax, while the logo rises into the centre of the
//    header and the header fades in. Everything follows the scroll position; nothing
//    moves on a timer. The globe stays as the hero's background and leaves with it.
//
// With reduced motion there is no opening: the finished logo is in the header and the
// hero shows straight away. Without JavaScript the page is the ordinary hero.
import { render as drawLogo, introEnd, cfg } from './logo-intro.js?v=730e2091';
import { PATH } from './globe-path.js?v=5a8b362c';

// Revolution Fuel public token, URL-restricted in the Mapbox account (add the live domain at launch).
const MAPBOX_TOKEN = 'pk.eyJ1IjoicmV2b2x1dGlvbmZ1ZWwiLCJhIjoiY214NG5zeDk2MDY0bjJ6czRzbXpycTRwbiJ9.swvr2wo7QD2aE4wlax5KFw';
const MAPBOX = 'https://cdn.jsdelivr.net/npm/mapbox-gl@3.36.0/dist/mapbox-gl';
const STYLE = 'mapbox://styles/mapbox/satellite-v9';
const LOOP_SECONDS = 40;                        // the 30 s Earth Studio path played at 75% speed
const PIN_SIZE = { loc: 0.55, hub: 0.95 };     // pin images are @2x: 32 px and 30 px across at 1.0
const ZOOM_OUT = Math.log2(1 / 0.9);             // globe shown 10% smaller than the Earth Studio framing
const VIEW_SCALE = 1.25;                         // matches the scale(1.25) on .hi-globe in site.css
const MAP_START = 2.2;                           // seconds after the logo starts: Mapbox starts during the slow fill
const PARALLAX = 80;                             // px the hero text lags behind at the start of the scroll

const body = document.body;
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const saveData = !!navigator.connection?.saveData;
const intro = body.classList.contains('intro');   // class set by the inline script at the top of the page

const header = document.querySelector('header.site');
const brandImg = header.querySelector('.brand img');
const hero = document.querySelector('.home-hero');
const backdrop = document.querySelector('.hi-backdrop');
const globeEl = backdrop.querySelector('.hi-globe');
const mapEl = document.getElementById('globeMap');
const logoLayer = document.querySelector('.hi-logo');
const logoSvg = document.getElementById('introLogo');
const hint = document.querySelector('.hi-hint');
const spacer = document.querySelector('.home-intro');

const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const lerp = (a, b, u) => a + (b - a) * u;
const smooth = (a, b, x) => { const u = clamp((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u); };
const ease = u => u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
const rad = d => d * Math.PI / 180;

// ---------------------------------------------------------------- layout

let L = {};
function measure() {
  // all the reading first, then the writing: reading the layout straight after changing
  // it makes the browser lay the page out twice ("forced reflow")
  const vw = innerWidth, vh = innerHeight;
  const hdrH = header.offsetHeight, heroH = hero.offsetHeight;
  const br = brandImg.getBoundingClientRect();
  const bH = Math.max(vh, heroH);
  const end = intro ? hero.getBoundingClientRect().top + scrollY : 0;      // where the hero has arrived
  const start = intro ? spacer.getBoundingClientRect().top + scrollY : 0;
  const phone = vw <= 760;
  const w0 = Math.min(vw <= 640 ? vw * 0.78 : Math.min(vw * 0.34, 720), vw - 32);
  L = { vw, vh, bH, heroH, phone, w0, start, end, bx: br.left + br.width / 2, by: br.top + br.height / 2, bw: br.width,
        cx1: vw / 2, cy1: vh / 2 };            // the globe stays centred behind the hero
  document.documentElement.style.setProperty('--hdr-h', hdrH + 'px');
  logoSvg.style.width = w0 + 'px';
  backdrop.style.height = bH + 'px';
  globeEl.style.width = vw + 'px'; globeEl.style.height = vh + 'px';
  if (map) { sizeMap(); map.resize(); applyFov(); }
}

// ---------------------------------------------------------------- the scroll

let p = intro ? 0 : 1, scrolled = !intro;

function place() {
  if (!L.vw) return;                            // not measured yet (first frame)
  p = intro ? clamp((scrollY - L.start) / Math.max(1, L.end - L.start), 0, 1) : 1;
  const e = ease(p);
  const extra = Math.max(0, scrollY - L.end);   // past the hero's arrival: the globe leaves with it

  backdrop.style.transform = `translate3d(0, ${-extra}px, 0)`;
  globeEl.style.opacity = L.phone ? lerp(1, 0.5, e).toFixed(3) : '';

  // header fades in over the second half; the logo lands last; the hero text catches up
  const hdr = smooth(0.35, 0.85, p), land = smooth(0.86, 1, p);
  header.style.setProperty('--hdr-o', hdr.toFixed(3));
  header.style.setProperty('--brand-o', land.toFixed(3));
  header.classList.toggle('hdr-live', hdr > 0.5);
  hero.style.setProperty('--hero-y', ((1 - e) * PARALLAX).toFixed(1) + 'px');

  // logo: centre of the screen → centre of the header
  const cx = lerp(L.vw / 2, L.bx, e), cy = lerp(L.vh / 2, L.by, e), w = lerp(L.w0, L.bw, e);
  logoLayer.style.transform = `translate3d(${cx - w / 2}px, ${cy - w * 173 / 636 / 2}px, 0) scale(${w / L.w0})`;
  logoLayer.style.opacity = (1 - land).toFixed(3);
  logoLayer.style.visibility = land >= 1 ? 'hidden' : '';
  if (hint) { hint.style.opacity = (introDone ? 1 - smooth(0, 0.12, p) : 0).toFixed(3); hint.style.pointerEvents = p > 0.05 || !introDone ? 'none' : ''; }

  globeVisible = extra < L.bH;                  // stop drawing the globe once it has scrolled away
  if (!scrolled && p > 0.01) { scrolled = true; startGlobe(); openingDone(); }
}
hint?.addEventListener('click', () => scrollTo({ top: L.end, behavior: still ? 'auto' : 'smooth' }));

// ---------------------------------------------------------------- the globe

let map = null, view = { W: 0, H: 0, fov: PATH.vfov, focal: 1 }, globeVisible = true, globeOn = false, globeT0 = 0;
const N = PATH.lat.length, ROLL = PATH.roll[0];

function sample(key, s) {                        // Catmull-Rom, wrapping round for a seamless loop
  const i = Math.floor(s), f = s - i;
  const v = k => { const lap = Math.floor(k / N), j = ((k % N) + N) % N; return PATH[key][j] + (key === 'lon' ? 360 * lap : 0); };
  const p0 = v(i - 1), p1 = v(i), p2 = v(i + 1), p3 = v(i + 2);
  return 0.5 * ((2 * p1) + (-p0 + p2) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (-p0 + 3 * p1 - 3 * p2 + p3) * f * f * f);
}

// Mapbox can't roll its camera, so the map is made bigger than the screen and its
// canvas rotated with CSS; the field of view is matched to Earth Studio's lens.
// The canvas also covers the distance the globe slides into the hero, so its tilted
// edge never shows during the move.
function sizeMap() {
  const w = L.vw + 2 * Math.abs(L.cx1 - L.vw / 2), h = L.vh + 2 * Math.abs(L.cy1 - L.vh / 2), r = Math.abs(rad(ROLL));
  const W = Math.ceil(w * Math.cos(r) + h * Math.sin(r)), H = Math.ceil(w * Math.sin(r) + h * Math.cos(r));
  mapEl.style.width = W + 'px'; mapEl.style.height = H + 'px';
  mapEl.style.setProperty('--roll', ROLL + 'deg');
  const focal = (L.vh / 2) / Math.tan(rad(PATH.vfov / 2));   // lens matched to the visible height
  view = { W, H, focal, fov: 2 * Math.atan((H / 2) / focal) * 180 / Math.PI };
}
function applyFov() { try { map.transform.fov = view.fov; } catch (e) { /* Mapbox's default lens */ } }
function zoomFor(distR, lat) {
  const size = Math.min(1024, Math.max(view.W, view.H)), adj = Math.log2(size / 1024);
  let z = 4;
  for (let k = 0; k < 6; k++) {
    const t = smooth(3 + adj, 5 + adj, z);
    const scale = 1 / ((1 - t) / Math.cos(rad(45)) + t / Math.cos(rad(lat)));
    z = Math.log2(((view.focal * scale) / distR) * 2 * Math.PI / 512);
  }
  return z;
}
function camera(t) {
  const s = ((t % LOOP_SECONDS) / LOOP_SECONDS) * N, lat = sample('lat', s);
  map.jumpTo({ center: [((sample('lon', s) + 540) % 360) - 180, lat], pitch: sample('pitch', s), bearing: sample('bearing', s), zoom: zoomFor(sample('dist', s), lat) - ZOOM_OUT });
}

// Mapbox is downloaded straight away (preload: network only) but only run, and the map
// built, once the logo has finished drawing, so its start-up work doesn't make the logo stutter.
function preloadMapbox() {
  const css = document.createElement('link'); css.rel = 'stylesheet'; css.href = MAPBOX + '.css'; document.head.appendChild(css);
  const pre = document.createElement('link'); pre.rel = 'preload'; pre.as = 'script'; pre.href = MAPBOX + '.js'; document.head.appendChild(pre);
}
function loadMapbox() {
  return new Promise((res, rej) => {
    if (window.mapboxgl) return res();
    const js = document.createElement('script'); js.src = MAPBOX + '.js'; js.onload = res; js.onerror = rej; document.head.appendChild(js);
  });
}

// pins: every delivery location, ordinary ones first and transit hubs on top. Two symbol
// layers draw in a fixed order, so overlapping pins never swap places.
const SLUG = { 'Port': 'port', 'Marina': 'marina', 'Anchorage': 'anchorage', 'Shipyard': 'shipyard', 'Fuel Dock': 'fuel-dock' };
const PIN_DIR = 'brand/03_Brand_pack/map-pins/png/';
let pinData = null, pinImages = null;
function loadPins() {
  pinData = fetch('yacht-fuel/map-data.json').then(r => r.json()).then(d => ({
    type: 'FeatureCollection',
    features: d.p.map(([name, lat, lon, ti, hub]) => ({ type: 'Feature', geometry: { type: 'Point', coordinates: [lon, lat] },
      properties: { icon: (hub ? 'hub-' : 'loc-') + SLUG[d.t[ti]], hub: hub ? 1 : 0, lat, name } }))
  }));
  pinImages = Promise.all(Object.values(SLUG).flatMap(s => [['loc-' + s, `round-${s}@2x.png`], ['hub-' + s, `round-hub-${s}@2x.png`]])
    .map(([k, f]) => fetch(PIN_DIR + f).then(r => r.blob()).then(createImageBitmap).then(img => [k, img])));
}
async function addPins() {
  const [data, imgs] = await Promise.all([pinData, pinImages]);
  for (const [k, img] of imgs) if (!map.hasImage(k)) map.addImage(k, img, { pixelRatio: 2 });
  if (!map.getSource('rf-locations')) map.addSource('rf-locations', { type: 'geojson', data });
  const layout = size => ({
    'icon-image': ['get', 'icon'], 'icon-size': size,
    'icon-allow-overlap': true, 'icon-ignore-placement': true,
    'icon-rotate': -ROLL, 'icon-rotation-alignment': 'viewport', 'icon-pitch-alignment': 'viewport',   // upright after the CSS roll
    'symbol-sort-key': ['-', ['get', 'lat']]
  });
  for (const [id, hub, size] of [['rf-pins-loc', 0, PIN_SIZE.loc], ['rf-pins-hub', 1, PIN_SIZE.hub]])
    if (!map.getLayer(id)) map.addLayer({ id, type: 'symbol', source: 'rf-locations', filter: ['==', ['get', 'hub'], hub], layout: layout(size) });
}

let globeStarted = false;
async function startGlobe() {
  if (globeStarted || saveData) return;
  globeStarted = true;
  try { await loadMapbox(); } catch (e) { return; }      // no globe: the black backdrop stays
  mapboxgl.accessToken = MAPBOX_TOKEN;
  if (!L.vw) measure();
  sizeMap();
  map = new mapboxgl.Map({
    container: mapEl, style: STYLE, projection: 'globe', interactive: false, attributionControl: false,
    center: [PATH.lon[0], PATH.lat[0]], zoom: 3.8, pitch: PATH.pitch[0], bearing: PATH.bearing[0], fadeDuration: 0,
    pixelRatio: (devicePixelRatio || 1) * VIEW_SCALE      // drawn sharper to make up for the CSS enlargement
  });
  applyFov();
  map.on('style.load', () => {
    map.setFog({ 'range': [0.8, 8], 'color': 'rgba(186, 210, 235, 0.9)', 'high-color': '#245bde', 'horizon-blend': 0.03, 'space-color': '#000000', 'star-intensity': 0 });
    addPins().catch(() => {});
  });
  map.on('load', () => warmUp().then(() => { camera(0); ready = true; }));
}

// Before the globe is shown, run the camera quickly through the whole rotation so the
// tiles for every view download in one go: the first turn is then smooth, and the
// page's network goes quiet early instead of fetching tiles for the first 40 s.
// Capped at 3 s; anything not fetched by then simply loads as the globe turns.
const WARM_KEYS = 12, WARM_MAX_MS = 3000;
function idleOr(ms) {
  return new Promise(res => { const tm = setTimeout(res, ms); map.once('idle', () => { clearTimeout(tm); res(); }); });
}
async function warmUp() {
  const stop = performance.now() + WARM_MAX_MS;
  for (let i = 0; i < WARM_KEYS && performance.now() < stop; i++) {
    camera(i * LOOP_SECONDS / WARM_KEYS);
    await idleOr(Math.max(50, Math.min(450, stop - performance.now())));
  }
}
let ready = false;

// ---------------------------------------------------------------- the loop

let t0 = performance.now(), introDone = still || !intro, raf = 0;
const END = introEnd();
function showGlobe(now) { globeOn = true; globeT0 = now; backdrop.classList.add('globe-on'); }
function frame(now) {
  const t = (now - t0) / 1000;
  if (!still) {
    if (t >= MAP_START) startGlobe();
    if (!introDone && t >= END) { introDone = true; place(); }
    if (logoLayer.style.visibility !== 'hidden') drawLogo(t);     // keeps spinning, as agreed for the hero
    // the globe fades in as the logo finishes (or as soon as the visitor scrolls)
    if (ready && !globeOn && (t >= END || p > 0.01 || !intro)) showGlobe(now);
    if (ready && globeOn && globeVisible) camera((now - globeT0) / 1000);
  } else if (ready && !globeOn) showGlobe(now);
  raf = requestAnimationFrame(frame);
}

// ---------------------------------------------------------------- go

if (still) drawLogo(END + 0.5);               // finished logo; the globe shows one still frame
else if (!intro) drawLogo(END + 0.5);
requestAnimationFrame(() => { measure(); place(); });   // before the first paint, once the page is laid out
addEventListener('resize', () => { measure(); place(); });
new ResizeObserver(() => { measure(); place(); }).observe(hero);   // e.g. once the Brent charts have drawn
addEventListener('scroll', place, { passive: true });
if (document.fonts?.ready) document.fonts.ready.then(() => { measure(); place(); });
function openingDone() { window.rfOpeningDone = true; document.dispatchEvent(new Event('rf:opening-done')); }
if (!saveData) { preloadMapbox(); loadPins(); }
if (!intro) { startGlobe(); openingDone(); }   // no opening: everything starts now
// (with the opening, the Brent charts and glossary wait for the first scroll: openingDone in place())
raf = requestAnimationFrame(frame);
