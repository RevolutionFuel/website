// Front-page opening.
//
// 1. The animated logo plays on black (logo-intro.js). Everything keeps time with the propeller:
//    one turn is one bar of five beats (see the settings in logo-intro.js). Mapbox is downloaded
//    at once but only started after the light pass (its start-up work made the drawing stutter);
//    the propeller keeps spinning smoothly meanwhile, on the graphics card.
// 2. The live globe with every delivery location fades in behind the logo on a bar line, the
//    first from beat 10 (the logo complete) once Mapbox is ready, over five bars (camera path from John's Earth
//    Studio comp, see globe-path.js; its loop is a whole number of turns, so the globe, its
//    glows and the propeller never drift apart).
//    One bar after the globe enters, the tagline (a copy of the hero's h1) comes in under the
//    logo, one word per beat; the Scroll hint arrives with its first word.
// 3. The hero text is ordinary, visible page content waiting just below the first screen
//    (so search engines see it). The first scroll, swipe or key press plays one smooth
//    1.6 s move: the page scrolls itself down to the hero, which rises over the globe with
//    a little parallax, while the logo flies into the centre of the header, the tagline's
//    words fly one after another into the h1 (then hand over to the real heading) and the
//    header fades in. Scrolling back up from the hero plays it in reverse.
// 4. The hero then stays put (sticky) and the rest of the page slides up over it, the
//    hero dimming as it's covered; the globe stops drawing once it's hidden.
//
// With reduced motion there is no opening: the finished logo is in the header and the
// hero shows straight away. Without JavaScript the page is the ordinary hero.
import * as logo from './logo-intro.js?v=c8309431';
import { PATH } from './globe-path.js?v=5a8b362c';
import { fxMap, fxTick } from './globe-fx.js?v=3a518f70';
import { createLogoVideo } from './logo-video.js?v=f79a825e';

// The "Adjust intro" panel (logo-tuner.js, a development aid) is only downloaded with ?dev in the address
// (19 Dec 2026: it was costing every visitor 9 KB on the page's critical path). Awaited here, before
// anything below runs, so saved adjustments are in place for the first frame, as before.
if (/[?&]dev(=|&|$)/.test(location.search)) await import('./logo-tuner.js?v=03594db8').catch(() => {});

// Revolution Fuel public token, URL-restricted in the Mapbox account (add the live domain at launch).
// The globe's own public token ("Website globe", 20 Dec 2026), limited in Mapbox to the site's addresses:
// www.revolutionfuel.com, website.revolutionfuel.com and revolutionfuel.github.io. Public by design: it is in every page.
const MAPBOX_TOKEN = 'pk.eyJ1IjoicmV2b2x1dGlvbmZ1ZWwiLCJhIjoiY214dmtoYmNyMG42NjMwc2Y1OWM2aGNiZCJ9.lpbcru8Ng42MYbT-91J2Wg';
const MAPBOX = new URL('../vendor/mapbox-gl-3.36.0/mapbox-gl', import.meta.url).href;   // served from the site (E4)
const STYLE = 'mapbox://styles/mapbox/satellite-v9';
const TEMPO = logo.globePlan();                  // the logo's tempo and the globe's cues, in seconds
const LOOP_SECONDS = 20 * TEMPO.bar;             // the 30 s Earth Studio path over twenty turns of the propeller (48 s; was 16, John 11 Dec)
const PIN_SIZE = { loc: 0.55, hub: 0.95 };     // pin images are @2x: 32 px and 30 px across at 1.0
const ZOOM_OUT = Math.log2(1 / 0.9);             // globe shown 10% smaller than the Earth Studio framing
const VIEW_SCALE = 1.25;                         // matches the scale(1.25) on .hi-globe in site.css
const PARALLAX = 80;                             // px the hero text lags behind at the start of the move
const MOVE_SECONDS = 1.6;                        // the animated move between the first screen and the hero

const body = document.body;
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
// No globe on data saver or on low-end devices (2 GB memory or 2 cores or fewer): the black backdrop stays.
const saveData = !!navigator.connection?.saveData
  || (navigator.deviceMemory && navigator.deviceMemory <= 2)
  || (navigator.hardwareConcurrency && navigator.hardwareConcurrency <= 2);
// No globe either where 3D graphics would be drawn by the processor instead of a graphics chip
// (old or very cheap phones, remote desktops, Google's PageSpeed test machines): the globe is
// redrawn every frame, and in software that keeps the page too busy to respond to taps.
function fastWebGL() {
  try {
    const c = document.createElement('canvas');
    const opts = { failIfMajorPerformanceCaveat: true };
    const gl = c.getContext('webgl2', opts) || c.getContext('webgl', opts);
    if (!gl) return false;
    const info = gl.getExtension('WEBGL_debug_renderer_info');
    const renderer = info ? String(gl.getParameter(info.UNMASKED_RENDERER_WEBGL)) : '';
    gl.getExtension('WEBGL_lose_context')?.loseContext();
    return !/swiftshader|llvmpipe|softpipe|software|basic render driver/i.test(renderer);
  } catch { return false; }
}
// ?globeshot=winter or summer (dev): only the globe, frozen over that region, with a button that saves it as a picture.
// The pictures stand in for the globe where it can't run (below). lat, lon, pitch, bearing and dist in the address adjust the view.
const SHOT = (location.search.match(/[?&]globeshot=(winter|summer)\b/) || [])[1] || null;
const SHOT_VIEWS = {
  winter: { lat: 23.62, lon: -73.97 },  // November to April: the Americas, the Bahamas and the Caribbean (John, 18 Dec)
  summer: { lat: 40.51, lon: 9.92 },    // May to October: the Mediterranean and Europe (John, 18 Dec)
};
const noGlobe = !SHOT && (saveData || /[?&]noglobe\b/.test(location.search) || !fastWebGL());
// Where there is no globe, a still picture of it takes its place, for the season (not on data saver)
const SEASON = [10, 11, 0, 1, 2, 3].includes(new Date().getMonth()) ? 'winter' : 'summer';
// John's screenshots of the opening at those two views: wide for landscape screens, tall for phones (18 Dec 2026)
const STILL_URL = new URL(`../img/site/globe-${SEASON}-${innerWidth / innerHeight < 0.9 ? 'tall' : 'wide'}.webp`, import.meta.url).href;
const stillGlobe = noGlobe && !navigator.connection?.saveData && !/[?&]noglobe=black\b/.test(location.search);
if (SHOT) body.classList.add('globeshot');   // the opening runs as usual (hidden), so the globe sits where it does in the opening
// The globe is redrawn every frame, so its pixel density is capped: a phone at 3x would otherwise
// draw about 14 times the pixels of a 1x laptop screen. 1.5x on phones and 2x elsewhere still look sharp.
const GLOBE_DPR = SHOT ? 2 : Math.min(devicePixelRatio || 1, Math.min(innerWidth, innerHeight) < 700 ? 1.5 : 2);
const intro = body.classList.contains('intro');   // class set by the inline script at the top of the page
// At most once a day (A19): note that it played; the inline script skips it for the next 24 hours
if (intro) { try { localStorage.setItem('rf-opening', String(Date.now())); } catch (e) { /* private mode: it plays every time */ } }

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
const tagEl = document.querySelector('.hi-tag');
const h1 = document.getElementById('home-h1');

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
  // where the hero has arrived: the foot of the first screen (the hero's own box moves once it sticks)
  const end = intro && !collapsed ? spacer.getBoundingClientRect().bottom + scrollY : 0;
  const start = intro && !collapsed ? spacer.getBoundingClientRect().top + scrollY : 0;
  const phone = vw <= 760;
  const w0 = Math.min(vw <= 640 ? vw * 0.78 : Math.min(vw * 0.34, 720), vw - 32);
  const stick = Math.min(0, vh - heroH);        // a hero taller than the screen sticks once its foot is in view
  // the globe is sized to the tallest the screen gets (the backdrop is 100lvh), not the current height: on a phone
  // the browser's bars hiding and returning change innerHeight, and the globe must not jump when they do (John, 20 Dec 2026)
  const gh = Math.max(vh, backdrop.clientHeight || 0);
  L = { vw, vh, gh, bH, heroH, phone, w0, start, end, stick, bx: br.left + br.width / 2, by: br.top + br.height / 2, bw: br.width,
        cx1: vw / 2, cy1: vh / 2 };            // the globe stays centred behind the hero
  document.documentElement.style.setProperty('--hdr-h', hdrH + 'px');
  logoSvg.style.width = w0 + 'px';
  hero.style.setProperty('--hero-top', stick + 'px');
  globeEl.style.width = vw + 'px';
  const grew = globeEl.style.height !== gh + 'px' || globeEl.dataset.w !== String(vw);
  globeEl.style.height = gh + 'px'; globeEl.dataset.w = vw;
  if (map && grew) { sizeMap(); map.resize(); applyFov(); }
  measureTag();
}

// ---------------------------------------------------------------- the tagline

// Words of the h1, each in its own span, laid out at the h1's own font. Under the logo they sit on one
// line about as wide as the logo; on the move each flies to where that word is in the h1 at the end.
const TAG = [], TAGM = {};
// The word spans come already written in the page (scripts/home_page.py, 19 Dec 2026): Lighthouse counts this
// line (its spaces paint, though every word is still transparent) as the page's largest paint, so it has to be
// there in the first frame rather than appear once this script has run. Built here only if they're missing.
if (intro && !still && tagEl && h1 && h1.firstChild && h1.firstChild.nodeType === 3) {
  const words = h1.textContent.trim().split(/\s+/);
  const spans = [...tagEl.querySelectorAll(':scope > span')];
  if (spans.length === words.length && spans.every((el, i) => el.textContent === words[i])) {
    spans.forEach((el, i) => TAG.push({ el, word: words[i] }));
  } else {
    tagEl.textContent = '';
    words.forEach((w, i) => {
      if (i) tagEl.append(' ');
      const el = document.createElement('span'); el.textContent = w; tagEl.append(el);
      TAG.push({ el, word: w });
    });
  }
}
function measureTag() {
  if (!TAG.length || !L.vw) return;
  const cs = getComputedStyle(h1);
  for (const k of ['fontFamily', 'fontWeight', 'fontSize', 'fontStyle', 'lineHeight', 'letterSpacing', 'textTransform', 'color']) tagEl.style[k] = cs[k];
  // natural positions (layout, ignoring transforms)
  for (const w of TAG) { w.nx = w.el.offsetLeft; w.ny = w.el.offsetTop; w.nw = w.el.offsetWidth || 1; w.nh = w.el.offsetHeight; }
  const first = TAG[0], last = TAG[TAG.length - 1], W = last.nx + last.nw - first.nx;
  // under the logo: one line about as wide as the logo, a little below it
  const s0 = Math.min(1, 0.92 * L.w0 / W), logoH = L.w0 * 173 / 636;
  const x0 = L.vw / 2 - s0 * W / 2 - s0 * first.nx, y0 = L.vh / 2 + logoH / 2 + 0.2 * logoH;
  // in the h1, where it will be at the end of the move: not stuck yet, no parallax left
  if (scrollY > L.end + 1) return;            // keep the last targets once the hero has moved on
  const text = h1.firstChild, str = text.data;
  const par = (1 - p) * PARALLAX;
  let at = 0;
  for (const w of TAG) {
    const i = str.indexOf(w.word, at); at = i + w.word.length;
    const r = document.createRange(); r.setStart(text, i); r.setEnd(text, at);
    const rect = r.getBoundingClientRect();
    w.ix = x0 + s0 * w.nx; w.iy = y0 + s0 * w.ny; w.is = s0;
    w.tx = rect.left; w.ty = rect.top - par + scrollY - L.end; w.ts = rect.width / w.nw;
  }
  // The words move as one block, straight to the heading's place on screen at the end of the move: the block
  // reflows from its single line into the heading's lines around its own centre (so words never slide over
  // each other), moves across first (TAG_PX) to keep clear of the logo flying to the header,
  // arrives at TAG_PE of the move and waits there while the rest of the hero text rises up under
  // it. The real heading stays hidden until the move has finished, then takes over in the same place.
  const ic = TAG[0].iy, tc = (TAG[0].ty + TAG[TAG.length - 1].ty) / 2;
  TAGM.ic = ic;
  for (const w of TAG) { w.dyi = w.iy - ic; w.dyt = w.ty - tc; }
  TAGM.tc = tc;
}
// progress of the tagline to its place: steady at first, easing to a stop at pe (integral of 1 − smoothstep)
const TAG_A = 0.6, TAG_PE = 0.85, TAG_PX = 0.6;   // rises by 85% of the move; moves across (and reflows) by 60%, clear of the logo's path
function joinProgress(p, pe) {
  const u = p / pe; if (u >= 1) return 1; if (u <= 0) return 0;
  const w = clamp((u - TAG_A) / (1 - TAG_A), 0, 1);
  return (u - (1 - TAG_A) * (w * w * w - w * w * w * w / 2)) / (1 - (1 - TAG_A) / 2);
}
// home-sections.js may scale the hero text to fit the screen (--hero-fit): measure again whenever it does
let lastFit = '';
if (TAG.length) new MutationObserver(() => {
  const f = hero.style.getPropertyValue('--hero-fit') + '|' + hero.style.getPropertyValue('--strip-h');
  if (f !== lastFit && L.vw) { lastFit = f; measureTag(); }
}).observe(hero, { attributes: true, attributeFilter: ['style'] });
let tagBase = null;                       // logo time the tagline counts from (the globe's bar line)
const tagCfg = () => logo.cfg.tag, BEAT = logo.beat();   // read live: the adjuster can change it
const tagEnd = () => tagBase === null ? Infinity : tagBase + logo.sec(tagCfg().delay + tagCfg().step * (TAG.length - 1) + tagCfg().dur);
function placeTag() {
  if (!TAG.length || TAG[0].ix === undefined) return;
  const t = logo.time(), force = smooth(0, 0.2, p);         // scrolling early brings it in at once
  const done = scrollY >= L.end - 1, e = joinProgress(p, TAG_PE), ex = joinProgress(p, TAG_PX);
  TAG.forEach((w, i) => {
    const r0 = tagBase === null ? 0 : clamp((t - tagBase - logo.sec(tagCfg().delay + tagCfg().step * i)) / Math.max(1e-3, logo.sec(tagCfg().dur)), 0, 1);
    const rv = 1 - Math.pow(1 - r0, 3), a = Math.max(rv, force);
    const x = lerp(w.ix, w.tx, ex), y = lerp(TAGM.ic, TAGM.tc, e) + lerp(w.dyi, w.dyt, ex) + (1 - rv) * (1 - force) * 0.45 * w.nh * w.is, s = lerp(w.is, w.ts, ex);
    w.el.style.transform = `translate3d(${(x - w.nx).toFixed(2)}px, ${(y - w.ny).toFixed(2)}px, 0) scale(${s.toFixed(4)})`;
    w.el.style.opacity = a.toFixed(3);
  });
  tagEl.style.visibility = done ? 'hidden' : '';
  h1.style.opacity = done ? '1' : '0';      // the real heading takes over, in the same place, once the move is over
}

// ---------------------------------------------------------------- the scroll

let p = intro ? 0 : 1, scrolled = !intro, headerKept = false, collapsed = false;

function place() {
  if (!L.vw) return;                            // not measured yet (first frame)
  p = SHOT ? 0 : intro && !collapsed ? clamp((scrollY - L.start) / Math.max(1, L.end - L.start), 0, 1) : 1;   // ?globeshot: stays on the opening
  const e = p;                                  // the move itself is eased in time (animateTo)

  globeEl.style.opacity = L.phone ? lerp(1, 0.5, e).toFixed(3) : '';

  // header fades in over the second half; the logo lands last; the hero text catches up.
  // Once it has arrived the header (and its menu button) stays, even scrolling back up into the opening (phones).
  if (p >= 1) headerKept = true;
  const hdr = headerKept ? 1 : smooth(0.35, 0.85, p), land = smooth(0.86, 1, p);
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
  placeTag();

  // the hero stays put and the rest of the page slides over it: dim it as it's covered,
  // and stop drawing the globe once it's hidden
  const stuck = L.end - L.stick;                // scroll position where the hero sticks
  hero.style.setProperty('--cover', clamp((scrollY - stuck) / L.vh, 0, 1).toFixed(3));
  globeVisible = scrollY < L.end + L.heroH;
  if (!globePaused) backdrop.style.visibility = globeVisible ? '' : 'hidden';

  if (!scrolled && p > 0.01) { scrolled = true; startGlobe(); openingDone(); }
}

// The move between the first screen and the hero is played, not dragged: a scroll, swipe
// or key press there scrolls the page to the other end over MOVE_SECONDS. (The scrollbar
// still works directly; the move then simply follows it.)
let anim = null, settle = false, lastWheel = 0, touchY = null, locked = false;
function animateTo(y) {
  if (SHOT) return;                             // ?globeshot: a drag frames the globe, it doesn't move the page
  if (anim) return;
  const from = scrollY, dist = Math.abs(y - from);
  if (dist < 2) return;
  if (y > from) measureTag();                   // where the h1's words are right now
  anim = { from, to: y, t0: performance.now(), dur: 1000 * MOVE_SECONDS * Math.max(0.35, dist / Math.max(1, L.end - L.start)) };
  startGlobe();
}
const inMove = () => scrollY < L.end - 1;
const atOrInMove = () => scrollY > 0 && scrollY <= L.end + 1;
function onWheel(e) {
  if (locked) return;                            // past the hero: home-sections.js has the page
  const gap = e.timeStamp - lastWheel; lastWheel = e.timeStamp;
  if (anim) { e.preventDefault(); return; }
  if (settle && gap < 200) { e.preventDefault(); return; }   // the tail of a trackpad flick after the move
  settle = false;
  if (e.deltaY > 0 && inMove()) { e.preventDefault(); animateTo(L.end); }
  else if (e.deltaY < 0 && atOrInMove()) { e.preventDefault(); animateTo(0); }
}
function onKey(e) {
  if (locked) return;
  if (e.target.closest?.('input, textarea, select, [contenteditable]')) return;
  const down = ['ArrowDown', 'PageDown'].includes(e.key) || (e.key === ' ' && !e.shiftKey);
  const up = ['ArrowUp', 'PageUp', 'Home'].includes(e.key) || (e.key === ' ' && e.shiftKey);
  if (anim && (down || up)) { e.preventDefault(); return; }
  if (down && inMove()) { e.preventDefault(); animateTo(L.end); }
  else if (up && atOrInMove()) { e.preventDefault(); animateTo(0); }
}
function onTouchMove(e) {
  if (locked) return;
  if (anim) { e.preventDefault(); return; }
  if (touchY === null) return;
  const dy = touchY - e.touches[0].clientY;
  if (Math.abs(dy) < 10) return;
  if (dy > 0 && inMove()) { e.preventDefault(); touchY = null; animateTo(L.end); }
  else if (dy < 0 && atOrInMove()) { e.preventDefault(); touchY = null; animateTo(0); }
}
if (intro) {
  addEventListener('wheel', onWheel, { passive: false });
  addEventListener('keydown', onKey);
  addEventListener('touchstart', e => { touchY = e.touches[0].clientY; }, { passive: true });
  addEventListener('touchmove', onTouchMove, { passive: false });
}
hint?.addEventListener('click', () => { if (!locked) animateTo(L.end); });
// for assets/js/home-sections.js, which pages through the sections below the hero
// lock(): once the hero is reached the opening is over for good (no way back up to it);
// globe(false): the hero is covered, so stop drawing the globe.
// Phones (html.free-scroll: no deck, the page below the hero scrolls normally): once the hero is
// reached the opening's screen is taken out of the page, so scrolling back up stops at the hero,
// as the deck does on computers. The opening plays at most once a day (A19; see the inline script).
const freeScroll = document.documentElement.classList.contains('free-scroll');
function collapse() {
  if (collapsed || !intro || anim || scrollY < L.end - 1) return;
  const y = scrollY - L.end;
  collapsed = true; locked = true;
  if (hint) hint.style.display = 'none';
  spacer.style.display = 'none';
  scrollTo({ top: Math.max(0, y), behavior: 'instant' });
  measure(); place();
}
if (freeScroll) {
  document.addEventListener('rf:hero-reached', collapse);
  addEventListener('scroll', () => { if (!collapsed && !anim && scrollY >= L.end - 1) collapse(); }, { passive: true });
}
let globePaused = false;
window.rfHomeIntro = {
  end: () => L.end, busy: () => !!anim,
  lock: () => { locked = true; if (hint) hint.style.display = 'none'; },
  globe: on => { globePaused = !on; backdrop.style.visibility = on ? '' : 'hidden'; },
};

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
  const w = L.vw + 2 * Math.abs(L.cx1 - L.vw / 2), h = L.gh, r = Math.abs(rad(ROLL));
  const W = Math.ceil(w * Math.cos(r) + h * Math.sin(r)), H = Math.ceil(w * Math.sin(r) + h * Math.cos(r));
  mapEl.style.width = W + 'px'; mapEl.style.height = H + 'px';
  mapEl.style.setProperty('--roll', ROLL + 'deg');
  const focal = (L.gh / 2) / Math.tan(rad(PATH.vfov / 2));   // lens matched to the visible height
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
let shotStarted = false;
function shotView() {
  const q = new URLSearchParams(location.search), num = (k, d) => (q.has(k) && isFinite(+q.get(k)) ? +q.get(k) : d);
  const v = SHOT_VIEWS[SHOT];
  return { lat: num('lat', v.lat), lon: num('lon', v.lon), pitch: num('pitch', 44.4), bearing: num('bearing', -1.5), dist: num('dist', 1.93) };
}
function camera(t) {
  if (SHOT) { if (shotStarted) return; const v = shotView(); map.jumpTo({ center: [v.lon, v.lat], pitch: v.pitch, bearing: v.bearing, zoom: zoomFor(v.dist, v.lat) - ZOOM_OUT }); return; }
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

// pins (fetched at low priority: they first show once the globe fades in, seconds after the first paint):
// every delivery location, ordinary ones first and transit hubs on top. Two symbol
// layers draw in a fixed order, so overlapping pins never swap places.
const SLUG = { 'Port': 'port', 'Marina': 'marina', 'Anchorage': 'anchorage', 'Shipyard': 'shipyard', 'Fuel Dock': 'fuel-dock' };
const PIN_DIR = 'brand/03_Brand_pack/map-pins/png/';
let pinData = null, pinImages = null;
function loadPins() {
  pinData = fetch('yacht-fuel/map-data.json', { priority: 'low' }).then(r => r.json()).then(d => ({
    type: 'FeatureCollection',
    features: d.p.map(([name, lat, lon, ti, hub]) => ({ type: 'Feature', geometry: { type: 'Point', coordinates: [lon, lat] },
      properties: { icon: (hub ? 'hub-' : 'loc-') + SLUG[d.t[ti]], hub: hub ? 1 : 0, lat, name } }))
  }));
  // one image that fails to load (a dropped connection on a phone) only costs its own look: that kind of pin
  // falls back to a plain gold dot, and every other pin still shows
  pinImages = Promise.all(Object.values(SLUG).flatMap(s => [['loc-' + s, `round-${s}@2x.png`, 64], ['hub-' + s, `round-hub-${s}@2x.png`, 59]])
    .map(([k, f, px]) => fetch(PIN_DIR + f, { priority: 'low' }).then(r => { if (!r.ok) throw new Error(r.status); return r.blob(); })
      .then(createImageBitmap).catch(() => plainPin(px)).then(img => [k, img])));
}
function plainPin(px) {                    // gold dot with a purple ring, the size of the pin it stands in for
  const c = document.createElement('canvas'); c.width = c.height = px;
  const g = c.getContext('2d'), r = px / 2;
  g.beginPath(); g.arc(r, r, r * 0.62, 0, Math.PI * 2);
  g.fillStyle = '#F7BF4A'; g.fill(); g.lineWidth = px * 0.09; g.strokeStyle = getComputedStyle(document.documentElement).getPropertyValue('--rf-purple-900').trim() || '#1F064F'; g.stroke();
  return g.getImageData(0, 0, px, px);
}
async function addPins() {
  const [data, imgs] = await Promise.all([pinData, pinImages]);
  for (const [k, img] of imgs) try { if (!map.hasImage(k)) map.addImage(k, img, { pixelRatio: 2 }); } catch (e) {}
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
  if (globeStarted) return;
  globeStarted = true;
  if (noGlobe) { if (stillGlobe) showStill(); return; }
  try { await loadMapbox(); } catch (e) { return; }      // no globe: the black backdrop stays
  mapboxgl.accessToken = MAPBOX_TOKEN;
  if (!L.vw) measure();
  sizeMap();
  map = new mapboxgl.Map({
    container: mapEl, style: STYLE, projection: 'globe', interactive: false, attributionControl: false,
    center: [PATH.lon[0], PATH.lat[0]], zoom: 3.8, pitch: PATH.pitch[0], bearing: PATH.bearing[0], fadeDuration: 0,
    maxTileCacheSize: TILE_CACHE,          // keeps the tiles for the whole turn, so later laps never fetch them again
    pixelRatio: GLOBE_DPR * VIEW_SCALE,     // drawn sharper to make up for the CSS enlargement
    preserveDrawingBuffer: !!SHOT          // ?globeshot: the picture can be read back
  });
  applyFov();
  map.on('style.load', () => {
    map.setFog({ 'range': [0.8, 8], 'color': 'rgba(186, 210, 235, 0.9)', 'high-color': '#245bde', 'horizon-blend': 0.03, 'space-color': '#000000', 'star-intensity': 0 });
    // the cinematic finish (grade, space and rim, hub glow): globe-fx.js
    addPins().catch(() => {}).then(() => fxMap(map));
  });
  map.on('load', () => warmUp().then(() => { camera(0); ready = true; if (SHOT) { shotStarted = true; shotTools(); } }));
}

// ?globeshot: drag to frame the globe (the zoom stays the live globe's), then save the map canvas as a picture.
// The file name records the view and the window height it was made at, so the still can be scaled to match.
function shotTools() {
  const v = shotView(), roll = rad(ROLL);
  const bar = document.createElement('div');
  bar.className = 'globeshot-save';
  bar.innerHTML = '<b></b> <span class="gs-turn"><button type="button" data-b="-3" aria-label="Turn left">&#8634;</button>'
    + '<button type="button" data-b="3" aria-label="Turn right">&#8635;</button>'
    + '<button type="button" data-p="-3">Tilt &minus;</button><button type="button" data-p="3">Tilt +</button></span>'
    + ' <button type="button" class="gs-save">Save picture</button> <a href="?globeshot=winter">Winter</a> <a href="?globeshot=summer">Summer</a>';
  const label = bar.querySelector('b');
  const show = () => {
    label.textContent = `${SHOT}: lat ${v.lat.toFixed(1)}, lon ${v.lon.toFixed(1)}, turn ${v.bearing.toFixed(0)}°, tilt ${v.pitch.toFixed(0)}° · drag to move`;
    const q = new URLSearchParams(location.search); q.set('lat', v.lat.toFixed(2)); q.set('lon', v.lon.toFixed(2));
    q.set('bearing', v.bearing.toFixed(1)); q.set('pitch', v.pitch.toFixed(1));
    history.replaceState(null, '', '?' + q);
  };
  const apply = () => { map.jumpTo({ center: [v.lon, v.lat], pitch: v.pitch, bearing: v.bearing, zoom: zoomFor(v.dist, v.lat) - ZOOM_OUT }); show(); };
  // the bar hides 2 s after the globe is let go (for a clean screenshot on a phone); a tap without dragging brings it back
  let drag = null, moved = false, hideT = 0;
  const hideSoon = () => { clearTimeout(hideT); hideT = setTimeout(() => bar.classList.add('hidden'), 2000); };
  addEventListener('pointerdown', e => { if (!e.target.closest('.globeshot-save')) { drag = { x: e.clientX, y: e.clientY }; moved = false; } });
  addEventListener('pointerup', () => { if (!drag) return; drag = null; if (moved) hideSoon(); else { bar.classList.toggle('hidden'); clearTimeout(hideT); } });
  addEventListener('pointermove', e => {
    if (!drag) return;
    let dx = e.clientX - drag.x, dy = e.clientY - drag.y; drag = { x: e.clientX, y: e.clientY };
    if (Math.abs(dx) + Math.abs(dy) > 0) { moved = true; bar.classList.add('hidden'); }
    // undo the canvas's CSS roll and enlargement, then put under the centre the point that was dragged there
    const mx = (dx * Math.cos(roll) + dy * Math.sin(roll)) / VIEW_SCALE, my = (-dx * Math.sin(roll) + dy * Math.cos(roll)) / VIEW_SCALE;
    const c = map.project([v.lon, v.lat]), ll = map.unproject([c.x - mx, c.y - my]);
    if (!isFinite(ll.lat) || !isFinite(ll.lng)) return;
    v.lon = ((ll.lng + 540) % 360) - 180; v.lat = clamp(ll.lat, -70, 70);
    apply();
  });
  // turn (bearing: the globe spins about the centre of the screen) and tilt (pitch: towards or away from the horizon);
  // held down, the buttons repeat. Keys: Q/E turn, W/S tilt.
  const nudge = (b, p) => { v.bearing = ((v.bearing + b + 540) % 360) - 180; v.pitch = clamp(v.pitch + p, 0, 70); apply(); };
  let rep = 0;
  bar.querySelectorAll('[data-b], [data-p]').forEach(btn => {
    const go = () => nudge(+(btn.dataset.b || 0), +(btn.dataset.p || 0));
    btn.addEventListener('pointerdown', e => { e.preventDefault(); go(); clearInterval(rep); rep = setInterval(go, 120); });
    for (const t of ['pointerup', 'pointerleave', 'pointercancel']) btn.addEventListener(t, () => clearInterval(rep));
  });
  addEventListener('keydown', e => {
    const k = e.key.toLowerCase();
    if (k === 'q') nudge(-1, 0); else if (k === 'e') nudge(1, 0); else if (k === 'w') nudge(0, 1); else if (k === 's') nudge(0, -1);
  });
  window.__globeShot = () => new Promise(res => { map.once('idle', () => res(map.getCanvas())); map.triggerRepaint(); });
  bar.querySelector('.gs-save').onclick = async () => {
    const c = await window.__globeShot(), pr = map.getPixelRatio();
    c.toBlob(b => {
      const a = document.createElement('a');
      a.href = URL.createObjectURL(b);
      a.download = `globe-${SHOT}_vh${Math.round(L.vh)}_pr${pr}_lat${v.lat.toFixed(2)}_lon${v.lon.toFixed(2)}_turn${v.bearing.toFixed(0)}_tilt${v.pitch.toFixed(0)}.png`;
      a.click();
    }, 'image/png');
  };
  document.body.append(bar);
  apply();
}

// No globe (no graphics chip, low-end device): the season's still picture of the opening, full screen in the
// globe's place. It fades in with the globe; it doesn't slide with the scroll, and carries its own dimming and flare.
function showStill() {
  const img = new Image();
  img.onload = () => {
    const el = document.createElement('div');
    // the tall winter picture was framed on a phone (John, 18 Dec): shown its whole width, standing on the bottom of
    // the screen (above it is space); the others fill the screen
    el.className = 'hi-still' + (/winter-tall/.test(STILL_URL) ? ' hi-still-fit' : '');
    el.style.backgroundImage = `url("${STILL_URL}")`;
    backdrop.querySelector('.hi-mask').prepend(el);
    backdrop.classList.add('has-still');
    ready = true;
  };
  img.src = STILL_URL;
}

// Before the globe is shown, run the camera quickly through the whole rotation so the
// tiles for every view download in one go: the first turn is then smooth, and the
// page's network goes quiet early instead of fetching tiles for the first 40 s.
// Capped at 1.2 s (and the bar line it enters on) so the globe isn't kept waiting. Views are
// visited coarse to fine (every fourth first), so a warm-up cut short still covers the whole
// turn; anything not fetched by then loads as the globe turns, and stays in the tile cache.
const WARM_KEYS = 24, WARM_MAX_MS = 1200;
// tiles kept in memory: enough for every view of the loop (fewer on phones, to spare their memory)
const TILE_CACHE = Math.min(innerWidth, innerHeight) < 700 ? 160 : 320;
function idleOr(ms) {
  return new Promise(res => { const tm = setTimeout(res, ms); map.once('idle', () => { clearTimeout(tm); res(); }); });
}
// the warm-up uses the time left before the bar line the globe will enter on
function nextEntrance() {
  const t = logo.time(), at = Math.max(TEMPO.at, Math.ceil((t + 0.3) / TEMPO.bar) * TEMPO.bar);
  return performance.now() + (at - t) * 1000 - 50;
}
async function warmUp() {
  const stop = Math.min(performance.now() + WARM_MAX_MS, intro && !still ? Math.max(performance.now() + 250, nextEntrance()) : Infinity);
  const order = [0, 2, 1, 3].flatMap(r => Array.from({ length: WARM_KEYS / 4 }, (_, k) => 4 * k + r));
  for (let i = 0; i < order.length && performance.now() < stop; i++) {
    camera(order[i] * LOOP_SECONDS / WARM_KEYS);
    await idleOr(Math.max(50, Math.min(450, stop - performance.now())));
  }
}
let ready = false;

// ---------------------------------------------------------------- the loop

let introDone = still || !intro, raf = 0;
// The logo's own clock (it starts on the first frame drawn, and the dev-site adjuster can pause it).
// The globe's cues are on the propeller's beat: it starts loading after the light pass, and enters
// on a bar line, so its clock (camera loop, glows) starts exactly when the propeller is in its logo position.
// the Scroll hint: on the beat the tagline starts coming in (John, 19 Dec 2026; it used to wait for the whole
// tagline), or the bar line after the logo's last effect when there is no tagline
const tagStart = () => tagBase === null ? Infinity : tagBase + logo.sec(tagCfg().delay);
const hintAt = () => TAG.length ? Math.ceil(tagStart() / BEAT - 1e-6) * BEAT : Math.ceil((logo.animEnd() - 0.01) / TEMPO.bar) * TEMPO.bar;
const root = document.documentElement.style;
root.setProperty('--turn', TEMPO.bar + 's');             // CSS rhythms (Scroll arrow, lens flare drift)
root.setProperty('--globe-fade', TEMPO.fade + 's');
function showGlobe(now, late = 0) {                       // late: seconds since the bar line it belongs to
  globeOn = true; globeT0 = now - late * 1000;
  backdrop.style.setProperty('--globe-delay', (-late).toFixed(3) + 's');
  backdrop.classList.add('globe-on');
}
// The camera runs on its own clock, which never jumps: when a frame is late (Mapbox decoding new
// tiles, say), it moves on by at most CAM_STEP and then eases back into time over about half a
// second, so a stall shows as a barely visible slowing rather than a jump. The glows stay on the beat.
const CAM_STEP = 1 / 40, CAM_CATCH = 0.08, CAM_SNAP = 1;   // s per frame at most; share of the lag made up per frame; s
let camT = null, camNow = 0;
function cameraTime(now, g) {
  if (camT === null || Math.abs(g - camT) > CAM_SNAP) { camT = g; camNow = now; return camT; }
  camT += Math.min((now - camNow) / 1000, CAM_STEP);
  camT += (g - camT) * CAM_CATCH;
  camNow = now;
  return camT;
}
let lastPose = null;
// The logo waits for the page's start-up work (modules, layout, fonts, first images) to finish, so its
// first strokes don't stutter: the page's load event and three smooth frames, or 1.2 s at most (18 Dec 2026).
let gateOpen = still || !intro, pageLoaded = document.readyState === 'complete', gateT0 = null, gateLast = 0, calm = 0;
if (!pageLoaded) addEventListener('load', () => { pageLoaded = true; }, { once: true });

// The logo as a pre-made video (logo-video.js; John, 18 Dec 2026: drawn live, it stuttered on phones). Used unless
// the logo's settings have been changed on the dev site (the video shows the standard ones), on data saver, or
// with ?live in the address. If the video is not ready within 2.5 s, or won't play, the live logo is used instead.
const LOGO_LAYERS = [logoSvg, document.querySelector('.hi-prop')];
let lv = null, videoOn = false;
if (intro && !still && !saveData && !/[?&]live\b/.test(location.search)
    && JSON.stringify(logo.cfg) === JSON.stringify(logo.DEFAULTS)) {
  try { lv = createLogoVideo(document.querySelector('.intro-logo-box')); } catch (e) { lv = null; }
}
function dropVideo() { if (lv) { lv.stop(); lv = null; } }
function startVideo() {
  videoOn = true;
  for (const el of LOGO_LAYERS) el.style.visibility = 'hidden';
  lv.start().then(ok => { if (!ok) endVideo(0); });
}
// hand over to the live logo at time t (the video's end, or wherever it was stopped)
function endVideo(t) {
  if (!videoOn) return;
  videoOn = false;
  logo.seek(Math.min(t, logo.totalDuration()));
  logo.follow(logo.time());
  for (const el of LOGO_LAYERS) el.style.visibility = '';
  dropVideo();
}
logo.onManual(() => { if (videoOn) endVideo(lv ? lv.time() : 0); else dropVideo(); });

function frame(now) {
  if (!gateOpen) {
    if (gateT0 === null) gateT0 = now;
    calm = pageLoaded && now - gateLast < 34 ? calm + 1 : 0;
    gateLast = now;
    if (lv && (lv.failed || now - gateT0 > 2500)) dropVideo();          // too slow to arrive: draw it live
    const settled = calm >= 3 || now - gateT0 > 1200;
    if (settled && (!lv || lv.ready)) {
      gateOpen = true; performance.mark?.('rf-logo-start');
      if (lv) startVideo();
    } else { raf = requestAnimationFrame(frame); return; }
  }
  if (!still) {
    if (videoOn && lv && (lv.ended() || lv.time() >= logo.totalDuration() - 0.001)) endVideo(logo.totalDuration());
    const t = videoOn ? logo.follow(lv.time()) : logo.tick(now);
    if (videoOn) logo.hazeAt(t);
    if (t >= TEMPO.load) startGlobe();
    // the tagline counts from the globe's bar line (or two bars after it was due, if there is no globe)
    if (tagBase === null && t >= TEMPO.at + 2 * TEMPO.bar) tagBase = TEMPO.at + 2 * TEMPO.bar;
    if (!introDone && t >= hintAt()) {                    // the Scroll hint arrives as the tagline starts
      introDone = true; place();
      hint?.classList.add('arriving');                    // fades in (site.css)
      if (hint) hint.style.setProperty('--hint-delay', (-(logo.poseClock() % TEMPO.bar)).toFixed(3) + 's');
    }
    if (logoLayer.style.visibility !== 'hidden') { if (videoOn) lv.sync(); else logo.draw(); }
    // the globe enters on the first bar line from TEMPO.at once Mapbox is ready (or at once if the visitor scrolls)
    const pose = logo.poseClock();
    if (ready && !globeOn) {
      if (p > 0.01 || !intro) showGlobe(now);
      else if (t >= TEMPO.at && lastPose !== null && Math.floor(pose / TEMPO.bar) > Math.floor(lastPose / TEMPO.bar))
        { const late = pose - Math.floor(pose / TEMPO.bar) * TEMPO.bar; showGlobe(now, late); if (tagBase === null) tagBase = t - late; }
    }
    if (TAG.length && p < 1 && tagBase !== null && t < tagEnd() + 0.1) placeTag();
    lastPose = pose;
    if (map && ready && globeOn && globeVisible && !globePaused) { const g = (now - globeT0) / 1000; camera(cameraTime(now, g)); fxTick(now, g, TEMPO.bar); }
    else camT = null;                                     // not drawing: pick up the time again on return, without a spin
  } else if (ready && !globeOn) showGlobe(now);
  if (anim) {
    const u = clamp((now - anim.t0) / anim.dur, 0, 1);
    scrollTo({ top: Math.round(lerp(anim.from, anim.to, ease(u))), behavior: 'instant' });
    place();                         // move the logo and hero in the same frame as the page, not one behind
    if (u >= 1) { anim = null; settle = true; if (anim === null && scrollY >= L.end - 1) document.dispatchEvent(new Event('rf:hero-reached')); }
  }
  raf = requestAnimationFrame(frame);
}

// ---------------------------------------------------------------- go

if (still || !intro) logo.finish();           // finished logo, upright and sharp; the globe shows one still frame
requestAnimationFrame(() => { measure(); place(); });   // before the first paint, once the page is laid out
addEventListener('resize', () => { measure(); place(); });
new ResizeObserver(() => { measure(); place(); }).observe(hero);   // e.g. once the Brent charts have drawn
addEventListener('scroll', place, { passive: true });
if (document.fonts?.ready) document.fonts.ready.then(() => { measure(); place(); });
function openingDone() { window.rfOpeningDone = true; document.dispatchEvent(new Event('rf:opening-done')); }
if (!noGlobe) { preloadMapbox(); loadPins(); }
else if (stillGlobe) { const l = document.createElement('link'); l.rel = 'preload'; l.as = 'image'; l.href = STILL_URL; document.head.appendChild(l); }
if (!intro) { startGlobe(); openingDone(); }   // no opening: everything starts now
// (with the opening, the Brent charts and glossary wait for the first scroll: openingDone in place())
raf = requestAnimationFrame(frame);

// Dev check (add ?tiles to the address): counts the globe's satellite tile requests per turn of the loop,
// so we can see the tile cache holding (after the first turn, a turn should fetch nothing new).
if (/[?&]tiles\b/.test(location.search) && 'PerformanceObserver' in window) {
  performance.setResourceTimingBufferSize?.(10000);
  const box = document.createElement('pre');
  box.style.cssText = 'position:fixed;left:8px;bottom:8px;z-index:9999;background:#000c;color:#0f0;font:12px/1.4 monospace;padding:6px 8px;margin:0;pointer-events:none';
  document.body.appendChild(box);
  const laps = {};
  new PerformanceObserver(list => {
    for (const e of list.getEntries()) {
      if (!/api\.mapbox\.com\/v4\//.test(e.name)) continue;
      const lap = globeOn ? Math.floor((performance.now() - globeT0) / 1000 / LOOP_SECONDS) + 1 : 0;
      const l = laps[lap] ??= { req: 0, net: 0 };
      l.req++; if (e.transferSize > 0) l.net++;
    }
  }).observe({ type: 'resource', buffered: true });
  setInterval(() => {
    const lap = globeOn ? Math.floor((performance.now() - globeT0) / 1000 / LOOP_SECONDS) + 1 : 0;
    box.textContent = `turn ${lap} (${LOOP_SECONDS.toFixed(0)} s each)\n` +
      Object.entries(laps).map(([k, v]) => `${k === '0' ? 'warm-up' : 'turn ' + k}: ${v.req} tile requests, ${v.net} from the network`).join('\n');
  }, 1000);
}
