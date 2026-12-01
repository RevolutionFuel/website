// Front-page opening.
//
// 1. The animated logo plays on black (logo-intro.js).
// 2. Seven seconds in, the live Mapbox globe with every delivery location fades in
//    behind it (camera path from John's Earth Studio comp, see globe-path.js).
// 3. Scrolling the first screen height moves the logo up into the centre of the
//    header and slides the globe into its place in the hero, while the hero text,
//    buttons and Brent strip come in over it. Then the page scrolls on as normal.
//
// The black screen is a spacer (.home-intro) above the hero; the globe sits on a
// fixed layer (.hi-backdrop) under the page and leaves with the hero once past it.
// With reduced motion the spacer is never shown: finished logo in the header and a
// still globe. Without JavaScript the page is the ordinary hero.
import { render as drawLogo, introEnd, cfg } from './logo-intro.js?v=1de9bcbd';
import { PATH } from './globe-path.js?v=5a8b362c';

// Revolution Fuel public token, URL-restricted in the Mapbox account (add the live domain at launch).
const MAPBOX_TOKEN = 'pk.eyJ1IjoicmV2b2x1dGlvbmZ1ZWwiLCJhIjoiY214NG5zeDk2MDY0bjJ6czRzbXpycTRwbiJ9.swvr2wo7QD2aE4wlax5KFw';
const MAPBOX = 'https://cdn.jsdelivr.net/npm/mapbox-gl@3.36.0/dist/mapbox-gl';
const STYLE = 'mapbox://styles/mapbox/satellite-v9';
const LOOP_SECONDS = 30;
const PIN_SIZE = { loc: 0.55, hub: 0.95 };     // pin images are @2x: 32 px and 30 px across at 1.0
const GLOBE_DELAY = cfg.videoDelay + 2;        // seconds after the logo starts (7 s); the fade itself is 3.2 s, in site.css

const body = document.body;
const intro = body.classList.contains('intro');        // set by the inline script at the top of the page
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const saveData = !!navigator.connection?.saveData;

const header = document.querySelector('header.site');
const brandImg = header.querySelector('.brand img');
const spacer = document.querySelector('.home-intro');
const hero = document.querySelector('.home-hero');
const slot = hero.querySelector('.hh-globe-slot');
const backdrop = document.querySelector('.hi-backdrop');
const maskEl = backdrop.querySelector('.hi-mask');
const globeEl = backdrop.querySelector('.hi-globe');
const mapEl = document.getElementById('globeMap');
const logoLayer = document.querySelector('.hi-logo');
const logoSvg = document.getElementById('introLogo');
const hint = document.querySelector('.hi-hint');

const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const lerp = (a, b, u) => a + (b - a) * u;
const smooth = (a, b, x) => { const u = clamp((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u); };
const ease = u => u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
const rad = d => d * Math.PI / 180;

// ---------------------------------------------------------------- layout

let L = {};
function measure() {
  const vw = innerWidth, vh = innerHeight;
  const hdrH = header.offsetHeight;
  document.documentElement.style.setProperty('--hdr-h', hdrH + 'px');
  const heroTop = hero.getBoundingClientRect().top + scrollY;
  const end = intro ? heroTop : 0;              // scroll position where the hero has arrived
  const start = intro ? spacer.getBoundingClientRect().top + scrollY : 0;
  const heroH = hero.offsetHeight;
  const sr = slot.getBoundingClientRect();
  const slotTop = sr.top + scrollY - heroTop;   // within the hero
  const sx = sr.left, sw = sr.width, sh = sr.height;
  // where the globe's centre and scale end up: cover the slot, centred on it
  const s1 = Math.max(sw / vw, sh / vh, 1);
  const cx1 = sx + sw / 2, cy1 = slotTop + sh / 2;
  const full = sw >= vw - 2;                    // phone: the globe stays behind everything, dimmed
  // logo: from the middle of the black screen to the header's logo
  const w0 = Math.min(vw <= 640 ? vw * 0.78 : Math.min(vw * 0.34, 720), vw - 32);
  const br = brandImg.getBoundingClientRect();
  const bH = Math.max(vh, heroH);
  L = { vw, vh, bH, hdrH, start, end, heroH, sx, sw, slotTop, sh, s1, cx1, cy1, full, w0,
        h0: w0 * 173 / 636, bx: br.left + br.width / 2, by: br.top + br.height / 2, bw: br.width };
  logoSvg.style.width = L.w0 + 'px';
  backdrop.style.height = bH + 'px';
  globeEl.style.width = vw + 'px'; globeEl.style.height = vh + 'px';
  if (map) { sizeMap(); map.resize(); applyFov(); }
}

// ---------------------------------------------------------------- scroll state

let p = intro ? 0 : 1, lastP = -1;
function progress() {
  if (!intro) return 1;
  return clamp((scrollY - L.start) / Math.max(1, L.end - L.start), 0, 1);
}

function place() {
  p = progress();
  const e = ease(p);
  const extra = Math.max(0, scrollY - L.end);  // how far past the hero's arrival

  // globe: from full screen into the hero slot, then away with the hero
  backdrop.style.transform = `translate3d(0, ${-extra}px, 0)`;
  const tx = lerp(0, L.cx1 - L.vw / 2, e), ty = lerp(0, L.cy1 - L.vh / 2, e), sc = lerp(1, L.s1, e);
  globeEl.style.transform = `translate3d(${tx}px, ${ty}px, 0) scale(${sc})`;
  globeEl.style.opacity = L.full ? lerp(1, 0.45, e).toFixed(3) : '';
  const a = (1 - e).toFixed(3);
  // soft left and bottom edges inside the hero, as the old video had (none on a phone)
  const fromBottom = L.bH - (L.slotTop + L.sh);
  maskEl.style.webkitMaskImage = maskEl.style.maskImage = L.full || e === 0 ? 'none'
    : `linear-gradient(to right, rgba(0,0,0,${a}) ${L.sx}px, #000 ${L.sx + L.sw * 0.35}px), linear-gradient(to top, rgba(0,0,0,${a}) ${fromBottom}px, #000 ${fromBottom + L.sh * 0.12}px)`;

  // header and hero text come in over the second half; the logo lands last
  const hdr = smooth(0.45, 0.9, p), land = smooth(0.88, 1, p);
  header.style.setProperty('--hdr-o', hdr.toFixed(3));
  header.style.setProperty('--brand-o', land.toFixed(3));
  header.classList.toggle('hdr-live', hdr > 0.5);
  hero.style.setProperty('--hero-o', smooth(0.3, 0.85, p).toFixed(3));

  // logo: centre of the screen → centre of the header
  const cx = lerp(L.vw / 2, L.bx, e), cy = lerp(L.vh / 2, L.by, e), w = lerp(L.w0, L.bw, e);
  logoLayer.style.transform = `translate3d(${cx - w / 2}px, ${cy - w * 173 / 636 / 2}px, 0) scale(${w / L.w0})`;
  logoLayer.style.opacity = (1 - land).toFixed(3);
  logoLayer.style.visibility = land >= 1 ? 'hidden' : '';
  if (hint) hint.style.opacity = (introDone ? 1 - smooth(0, 0.12, p) : 0).toFixed(3);

  // the globe stops drawing once it has scrolled away
  globeVisible = extra < Math.max(L.vh, L.heroH);
  lastP = p;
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
  map.jumpTo({ center: [((sample('lon', s) + 540) % 360) - 180, lat], pitch: sample('pitch', s), bearing: sample('bearing', s), zoom: zoomFor(sample('dist', s), lat) });
}

function loadMapbox() {
  return new Promise((res, rej) => {
    if (window.mapboxgl) return res();
    const css = document.createElement('link'); css.rel = 'stylesheet'; css.href = MAPBOX + '.css'; document.head.appendChild(css);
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

async function startGlobe() {
  loadPins();
  try { await loadMapbox(); } catch (e) { return; }      // no globe: the black backdrop stays
  mapboxgl.accessToken = MAPBOX_TOKEN;
  sizeMap();
  map = new mapboxgl.Map({
    container: mapEl, style: STYLE, projection: 'globe', interactive: false, attributionControl: false,
    center: [PATH.lon[0], PATH.lat[0]], zoom: 3.8, pitch: PATH.pitch[0], bearing: PATH.bearing[0], fadeDuration: 0
  });
  applyFov();
  map.on('style.load', () => {
    map.setFog({ 'range': [0.8, 8], 'color': 'rgba(186, 210, 235, 0.9)', 'high-color': '#245bde', 'horizon-blend': 0.03, 'space-color': '#000005', 'star-intensity': 0.6 });
    addPins().catch(() => {});
  });
  map.on('load', () => { camera(0); ready = true; });
}
let ready = false;

// ---------------------------------------------------------------- the loop

let t0 = performance.now(), introDone = still, raf = 0;
const END = introEnd();
function frame(now) {
  const t = (now - t0) / 1000;
  if (!still) {
    if (!introDone && t >= END) { introDone = true; place(); }
    if (logoLayer.style.visibility !== 'hidden') drawLogo(t);     // keeps spinning, as agreed for the hero
    // the globe fades in at 7 s, or as soon as the visitor starts scrolling
    if (ready && !globeOn && (t >= GLOBE_DELAY || p > 0.03)) { globeOn = true; globeT0 = now; backdrop.classList.add('globe-on'); }
    if (ready && globeOn && globeVisible) camera((now - globeT0) / 1000);
  } else if (ready && !globeOn) { globeOn = true; backdrop.classList.add('globe-on'); }
  if (progress() !== lastP) place();
  raf = requestAnimationFrame(frame);
}

// ---------------------------------------------------------------- go

if (still) drawLogo(END + 0.5);               // finished logo; the globe shows one still frame
measure(); place();
addEventListener('resize', () => { measure(); place(); });
addEventListener('scroll', place, { passive: true });
if (document.fonts?.ready) document.fonts.ready.then(() => { measure(); place(); });
if (!saveData) startGlobe();
raf = requestAnimationFrame(frame);
