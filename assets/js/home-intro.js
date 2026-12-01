// Front-page opening.
//
// 1. The animated logo plays on black (logo-intro.js).
// 2. Seven seconds in (Mapbox is downloaded at once but only started when the logo has
//    finished drawing, so it can't make the logo stutter), the live Mapbox globe with every delivery location fades in
//    behind it (camera path from John's Earth Studio comp, see globe-path.js).
// 3. The visitor's first scroll, swipe or key press (or, failing that, a timer 5 s after
//    the logo has finished) sets off one smooth move: the logo
//    rises into the centre of the header, the header appears, and the hero heading,
//    buttons and Brent strip rise into place over the globe, which stays as the hero's
//    background. The page is held still during the move, then scrolls on as normal,
//    the globe leaving with the hero.
//
// With reduced motion, or if the page opens part-way down, there is no opening: the
// finished logo is in the header and the hero shows straight away. Without
// JavaScript the page is the ordinary hero.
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
const GLOBE_DELAY = cfg.videoDelay + 2;        // seconds after the logo starts (7 s); the fade itself is 6.4 s, in site.css

const body = document.body;
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const saveData = !!navigator.connection?.saveData;
let intro = body.classList.contains('intro') && scrollY < 10;   // class set by the inline script at the top of the page
if (!intro) body.classList.remove('intro');

const header = document.querySelector('header.site');
const brandImg = header.querySelector('.brand img');
const hero = document.querySelector('.home-hero');
const backdrop = document.querySelector('.hi-backdrop');
const globeEl = backdrop.querySelector('.hi-globe');
const mapEl = document.getElementById('globeMap');
const logoLayer = document.querySelector('.hi-logo');
const logoSvg = document.getElementById('introLogo');
const hint = document.querySelector('.hi-hint');

const AUTO_SECONDS = 5;                         // with no scroll, the move starts on its own this long after the logo has finished
const MOVE_SECONDS = 1.6;                       // length of the move into the header and hero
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
  const phone = vw <= 760;
  const w0 = Math.min(vw <= 640 ? vw * 0.78 : Math.min(vw * 0.34, 720), vw - 32);
  L = { vw, vh, bH, heroH, phone, w0, bx: br.left + br.width / 2, by: br.top + br.height / 2, bw: br.width,
        cx1: vw / 2, cy1: vh / 2 };            // the globe stays centred behind the hero
  document.documentElement.style.setProperty('--hdr-h', hdrH + 'px');
  logoSvg.style.width = w0 + 'px';
  backdrop.style.height = bH + 'px';
  globeEl.style.width = vw + 'px'; globeEl.style.height = vh + 'px';
  if (map) { sizeMap(); map.resize(); applyFov(); }
}

// ---------------------------------------------------------------- the move

let p = intro ? 0 : 1, moveT0 = 0, moving = false;
const root = document.documentElement;
if (intro) { root.classList.add('hi-hold'); history.scrollRestoration = 'manual'; }

function go() {
  if (moving || p >= 1) return;
  moving = true; moveT0 = performance.now();
  startGlobe();
  // the globe comes in now if it hasn't yet
  if (ready && !globeOn) showGlobe(performance.now());
  removeTriggers();
}
let touchY = null;
const onWheel = e => { e.preventDefault(); if (e.deltaY > 0) go(); };
const onKey = e => { if (['ArrowDown', 'PageDown', ' ', 'Spacebar', 'End', 'Enter', 'Tab'].includes(e.key)) { e.preventDefault(); go(); } };
const onTouchStart = e => { touchY = e.touches[0].clientY; };
const onTouchMove = e => { e.preventDefault(); if (touchY !== null && touchY - e.touches[0].clientY > 8) go(); };
function addTriggers() {
  addEventListener('wheel', onWheel, { passive: false });
  addEventListener('keydown', onKey);
  addEventListener('touchstart', onTouchStart, { passive: true });
  addEventListener('touchmove', onTouchMove, { passive: false });
  hint?.addEventListener('click', go);
}
function removeTriggers() {
  removeEventListener('wheel', onWheel); removeEventListener('keydown', onKey);
  removeEventListener('touchstart', onTouchStart); removeEventListener('touchmove', onTouchMove);
}

function place() {
  if (!L.vw) return;                            // not measured yet (first frame)
  const e = ease(p);
  const extra = Math.max(0, scrollY);           // the globe leaves with the hero

  backdrop.style.transform = `translate3d(0, ${-extra}px, 0)`;
  globeEl.style.opacity = L.phone ? lerp(1, 0.5, e).toFixed(3) : '';

  // header, then hero text rising into place; the logo lands last
  const hdr = smooth(0.35, 0.85, p), land = smooth(0.86, 1, p), txt = smooth(0.3, 1, p);
  header.style.setProperty('--hdr-o', hdr.toFixed(3));
  header.style.setProperty('--brand-o', land.toFixed(3));
  header.classList.toggle('hdr-live', hdr > 0.5);
  hero.style.setProperty('--hero-o', txt.toFixed(3));
  hero.style.setProperty('--hero-y', ((1 - txt) * 48).toFixed(1) + 'px');

  // logo: centre of the screen → centre of the header
  const cx = lerp(L.vw / 2, L.bx, e), cy = lerp(L.vh / 2, L.by, e), w = lerp(L.w0, L.bw, e);
  logoLayer.style.transform = `translate3d(${cx - w / 2}px, ${cy - w * 173 / 636 / 2}px, 0) scale(${w / L.w0})`;
  logoLayer.style.opacity = (1 - land).toFixed(3);
  logoLayer.style.visibility = land >= 1 ? 'hidden' : '';
  if (hint) { hint.style.opacity = (introDone ? 1 - smooth(0, 0.15, p) : 0).toFixed(3); hint.style.pointerEvents = p > 0 || !introDone ? 'none' : ''; }

  globeVisible = extra < L.bH;                  // stop drawing the globe once it has scrolled away
}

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
    if (!introDone && t >= END) { introDone = true; place(); startGlobe(); }
    if (intro && !moving && p === 0 && t >= END + AUTO_SECONDS) go();   // the hero comes in for visitors who just watch
    if (logoLayer.style.visibility !== 'hidden') drawLogo(t);     // keeps spinning, as agreed for the hero
    if (ready && !globeOn && (t >= GLOBE_DELAY || !intro)) showGlobe(now);
    if (ready && globeOn && globeVisible) camera((now - globeT0) / 1000);
  } else if (ready && !globeOn) showGlobe(now);
  if (moving) {
    p = clamp((now - moveT0) / 1000 / MOVE_SECONDS, 0, 1);
    place();
    if (p >= 1) { moving = false; root.classList.remove('hi-hold'); openingDone(); }
  }
  raf = requestAnimationFrame(frame);
}

// ---------------------------------------------------------------- go

if (still) drawLogo(END + 0.5);               // finished logo; the globe shows one still frame
else if (!intro) drawLogo(END + 0.5);
requestAnimationFrame(() => { measure(); place(); });   // before the first paint, once the page is laid out
if (intro) addTriggers();
addEventListener('resize', () => { measure(); place(); });
new ResizeObserver(() => { measure(); place(); }).observe(hero);   // e.g. once the Brent charts have drawn
addEventListener('scroll', place, { passive: true });
if (document.fonts?.ready) document.fonts.ready.then(() => { measure(); place(); });
function openingDone() { window.rfOpeningDone = true; document.dispatchEvent(new Event('rf:opening-done')); }
if (!saveData) { preloadMapbox(); loadPins(); }
if (!intro) { startGlobe(); openingDone(); }   // no opening: everything starts now
raf = requestAnimationFrame(frame);
