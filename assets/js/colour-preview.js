// "Try a colour" preview (20 Dec 2026): recolours the whole site in this browser only, to see how it would look
// in another main colour. Opened by adding ?colours to any page's address; loaded by cta.js only then, or while
// a preview colour is in use, so ordinary visitors never download it.
//
// The chosen colour becomes Revolution Purple (--rf-purple-900); the rest of the purple scale is worked out from it
// in OKLCH with the same lightness steps as the brand scale, so text contrast stays much the same. The greys
// (which carry a faint purple tint) can follow the new hue, and the accent (Revolution Gold) can be changed too.
// The result is kept in localStorage ('rf-colours'); a small script in every page's head (site_chrome.head)
// applies it before the page first paints. "Back to brand colours" removes it.
//
// What it can't change: pictures with the colour drawn in (map pins and the map pictures, the purple logo files,
// favicons, the share image) and the PDFs' logo.

const KEY = 'rf-colours';
const root = document.documentElement;

// ---------- colour maths (sRGB <-> OKLCH) ----------
const hexToRgb = (h) => [0, 2, 4].map((i) => parseInt(h.slice(1 + i, 3 + i), 16) / 255);
const toLin = (c) => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);
const fromLin = (c) => (c <= 0.0031308 ? 12.92 * c : 1.055 * c ** (1 / 2.4) - 0.055);
function rgbToOklch([r, g, b]) {
  [r, g, b] = [r, g, b].map(toLin);
  const l = Math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b);
  const m = Math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b);
  const s = Math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b);
  const L = 0.2104542553 * l + 0.793617785 * m - 0.0040720468 * s;
  const A = 1.9779984951 * l - 2.428592205 * m + 0.4505937099 * s;
  const B = 0.0259040371 * l + 0.7827717662 * m - 0.808675766 * s;
  return { l: L, c: Math.hypot(A, B), h: (Math.atan2(B, A) * 180 / Math.PI + 360) % 360 };
}
function oklchToRgb({ l, c, h }) {               // linear-light result may fall outside 0..1 (out of gamut)
  const A = c * Math.cos(h * Math.PI / 180), B = c * Math.sin(h * Math.PI / 180);
  const l_ = (l + 0.3963377774 * A + 0.2158037573 * B) ** 3;
  const m_ = (l - 0.1055613458 * A - 0.0638541728 * B) ** 3;
  const s_ = (l - 0.0894841775 * A - 1.291485548 * B) ** 3;
  return [4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_,
          -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_,
          -0.0041960863 * l_ - 0.7034186147 * m_ + 1.707614701 * s_];
}
const inGamut = (rgb) => rgb.every((v) => v >= -1e-4 && v <= 1 + 1e-4);
function toHex(lch) {                            // keeps lightness and hue, lowers chroma until it fits sRGB
  let { c } = lch, lo = 0, hi = c;
  if (!inGamut(oklchToRgb(lch))) {
    for (let i = 0; i < 24; i++) { c = (lo + hi) / 2; if (inGamut(oklchToRgb({ ...lch, c }))) lo = c; else hi = c; }
    c = lo;
  }
  return '#' + oklchToRgb({ ...lch, c }).map((v) => Math.round(Math.min(1, Math.max(0, fromLin(Math.min(1, Math.max(0, v))))) * 255)
    .toString(16).padStart(2, '0')).join('').toUpperCase();
}
const channels = (hex) => hexToRgb(hex).map((v) => Math.round(v * 255)).join(' ');
const luminance = (hex) => { const [r, g, b] = hexToRgb(hex).map(toLin); return 0.2126 * r + 0.7152 * g + 0.0722 * b; };
const contrast = (a, b) => { const [x, y] = [luminance(a), luminance(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05); };

// ---------- the brand scales the new ones are modelled on ----------
const PURPLE = { 50: '#F6F4FF', 100: '#EAE6FE', 200: '#D4CDFE', 300: '#B8A9FE', 400: '#9A83F4', 500: '#7E64D7', 600: '#624AB2',
                 700: '#493689', 800: '#341D6D', 900: '#1F064F', 950: '#12032F', 990: '#080314', globe: '#4C339E' };
const GOLD = { 50: '#FFF8ED', 100: '#FEEED2', 200: '#FBDBA1', 300: '#F7BF4A', 400: '#DFA839', 500: '#C48F26', 600: '#A37104',
               700: '#7F5609', 800: '#5D3C03', 900: '#3C2400' };
const NEUTRAL = { 50: '#FAF9FF', 100: '#EFEFF8', 200: '#DFDEE7', 300: '#C7C6CF', 400: '#A4A3AC', 500: '#83828A', 600: '#62626E',
                  700: '#474652', 800: '#2D2C37', 900: '#181721' };
const BRAND = { main: PURPLE[900], accent: GOLD[300], greys: true };

// A new scale from one colour, pinned at the step that colour stands for (purple-900, gold-300).
function scaleFrom(ref, pin, hex) {
  const r = Object.fromEntries(Object.entries(ref).map(([k, v]) => [k, rgbToOklch(hexToRgb(v))]));
  const p = rgbToOklch(hexToRgb(hex)), q = r[pin];
  const top = Math.max(...Object.values(r).map((x) => x.l));
  const out = {};
  for (const [k, x] of Object.entries(r)) {
    if (k === String(pin)) { out[k] = hex.toUpperCase(); continue; }
    const l = x.l >= q.l ? x.l + (p.l - q.l) * (top - x.l) / (top - q.l)   // lighter steps: blend towards the pick
                         : x.l * p.l / q.l;                                 // darker steps: in proportion
    const c = Math.min(0.37, x.c * (q.c > 1e-4 ? p.c / q.c : 0));
    out[k] = toHex({ l, c, h: p.c < 0.005 ? x.h : p.h + (x.h - q.h) });
  }
  return out;
}

function variables({ main, accent, greys }) {
  const v = {};
  const P = scaleFrom(PURPLE, 900, main), G = scaleFrom(GOLD, 300, accent);
  for (const k of [50, 100, 200, 300, 400, 500, 600, 700, 800, 900, 950]) v[`--rf-purple-${k}`] = P[k];
  for (const k of [500, 600, 800, 900, 950, 990]) v[`--rf-purple-${k}-rgb`] = channels(P[k]);
  v['--rf-purple'] = v['--rf-logo-purple'] = P[900];
  v['--rf-globe-space'] = P.globe;
  for (const k of Object.keys(GOLD)) v[`--rf-gold-${k}`] = G[k];
  v['--rf-gold'] = G[300]; v['--rf-gold-300-rgb'] = channels(G[300]);
  if (greys) {
    const h = rgbToOklch(hexToRgb(main));
    for (const [k, hex] of Object.entries(NEUTRAL)) {
      const n = rgbToOklch(hexToRgb(hex));
      v[`--rf-neutral-${k}`] = h.c < 0.005 ? toHex({ ...n, c: 0 }) : toHex({ ...n, h: h.h });
    }
  }
  return v;
}

// ---------- applying and remembering ----------
let state;
try { state = JSON.parse(localStorage.getItem(KEY) || 'null'); } catch { state = null; }
state = { ...BRAND, ...(state || {}), panel: true };

function apply(save = true) {
  for (const p of [...root.style]) if (p.startsWith('--rf-')) root.style.removeProperty(p);
  const brand = state.main.toUpperCase() === BRAND.main && state.accent.toUpperCase() === BRAND.accent;
  const v = brand ? {} : variables(state);
  for (const [k, val] of Object.entries(v)) root.style.setProperty(k, val);
  document.querySelector('meta[name="theme-color"]')?.setAttribute('content', brand ? BRAND.main : v['--rf-purple-900']);
  if (save) try { localStorage.setItem(KEY, JSON.stringify({ main: state.main, accent: state.accent, greys: state.greys, panel: state.panel, v })); } catch { /* private browsing */ }
  report(v);
}

// ---------- the panel ----------
const PRESETS = [['Brand purple', '#1F064F'], ['Navy', '#0B2545'], ['Ocean', '#063B5C'], ['Deep teal', '#0B4A4F'],
                 ['Charcoal', '#22252B'], ['Burgundy', '#4A0F24']];
const style = document.createElement('style');
style.textContent = `
.rf-cp { position: fixed; left: 12px; bottom: 12px; z-index: 2147483000; width: 272px; font: 13px/1.35 Inter, system-ui, sans-serif;
  color: #1a1a1a; background: #fff; border: 1px solid #d0d0d8; border-radius: 12px; box-shadow: 0 10px 30px rgb(0 0 0 / .25); }
.rf-cp[data-min] .rf-cp-body { display: none; }
.rf-cp header { display: flex; align-items: center; justify-content: space-between; padding: 8px 10px 8px 12px; cursor: pointer; }
.rf-cp header b { font-size: 13px; }
.rf-cp header button { font: inherit; border: 0; background: none; cursor: pointer; padding: 2px 6px; color: #555; }
.rf-cp-body { padding: 0 12px 12px; border-top: 1px solid #eee; }
.rf-cp label.row { display: grid; grid-template-columns: 1fr 34px 78px; gap: 6px; align-items: center; margin-top: 9px; font-weight: 600; }
.rf-cp input[type=color] { width: 34px; height: 26px; padding: 0; border: 1px solid #ccc; border-radius: 5px; background: none; cursor: pointer; }
.rf-cp input[type=text] { width: 78px; font: inherit; font-family: ui-monospace, monospace; font-size: 12px; padding: 3px 5px; border: 1px solid #ccc; border-radius: 5px; }
.rf-cp .sw { display: flex; flex-wrap: wrap; gap: 5px; margin-top: 9px; }
.rf-cp .sw button { font: inherit; font-size: 11.5px; display: inline-flex; align-items: center; gap: 4px; padding: 2px 7px 2px 3px; border: 1px solid #ddd; border-radius: 99px; background: #fff; cursor: pointer; }
.rf-cp .sw i { width: 13px; height: 13px; border-radius: 50%; }
.rf-cp .greys { display: flex; gap: 6px; align-items: center; margin-top: 9px; }
.rf-cp .scale { display: grid; grid-template-columns: repeat(11, 1fr); height: 14px; margin-top: 10px; border-radius: 4px; overflow: hidden; }
.rf-cp .checks { margin: 8px 0 0; padding: 0; list-style: none; font-size: 12px; }
.rf-cp .checks li { display: flex; justify-content: space-between; padding: 1px 0; }
.rf-cp .checks .ok { color: #1b6e2a; } .rf-cp .checks .no { color: #b3261e; font-weight: 600; }
.rf-cp .acts { display: flex; gap: 6px; margin-top: 10px; }
.rf-cp .acts button { flex: 1; font: inherit; font-size: 12px; padding: 5px 6px; border: 1px solid #bbb; border-radius: 6px; background: #f6f6f8; cursor: pointer; }
.rf-cp p.note { margin: 8px 0 0; font-size: 11.5px; color: #666; }
@media print { .rf-cp { display: none !important; } }`;
document.head.append(style);

const box = document.createElement('aside');
box.className = 'rf-cp';
box.setAttribute('aria-label', 'Try a colour');
box.innerHTML = `
  <header><b>Try a colour</b><button type="button" data-min-btn aria-label="Minimise">&#8211;</button></header>
  <div class="rf-cp-body">
    <label class="row">Main colour <input type="color" data-k="main"><input type="text" data-k="main" maxlength="7" spellcheck="false"></label>
    <div class="sw">${PRESETS.map(([n, c]) => `<button type="button" data-preset="${c}"><i style="background:${c}"></i>${n}</button>`).join('')}</div>
    <label class="row">Accent colour <input type="color" data-k="accent"><input type="text" data-k="accent" maxlength="7" spellcheck="false"></label>
    <label class="greys"><input type="checkbox" data-greys> Tint the greys to match</label>
    <div class="scale" aria-hidden="true"></div>
    <ul class="checks"></ul>
    <div class="acts"><button type="button" data-reset>Back to brand colours</button><button type="button" data-close>Close</button></div>
    <p class="note">Only you see this, in this browser. The colour stays on as you move round the site, even after Close, until you go back to the brand colours. Add ?colours to an address to open this panel again.</p>
  </div>`;
document.body.append(box);
if (innerWidth < 600) box.toggleAttribute('data-min', true);   // on phones it opens folded, to leave the page visible

const $ = (s) => box.querySelectorAll(s);
function sync() {
  for (const k of ['main', 'accent']) $(`[data-k="${k}"]`).forEach((i) => { i.value = i.type === 'color' ? state[k].toLowerCase() : state[k].toUpperCase(); });
  box.querySelector('[data-greys]').checked = !!state.greys;
}
function report(v) {
  const s = (k) => v[k] || getComputedStyle(root).getPropertyValue(k).trim();
  box.querySelector('.scale').innerHTML = [50, 100, 200, 300, 400, 500, 600, 700, 800, 900, 950].map((k) => `<i style="background:${s(`--rf-purple-${k}`)}"></i>`).join('');
  const main = s('--rf-purple-900'), gold = s('--rf-gold-300'), gold7 = s('--rf-gold-700'), p7 = s('--rf-purple-700');
  const rows = [['White text on main', '#FFFFFF', main, 4.5], ['Accent text on main', gold, main, 4.5],
                ['Main text on white', main, '#FFFFFF', 4.5], ['Link shade on white', p7, '#FFFFFF', 4.5], ['Dark accent on white', gold7, '#FFFFFF', 4.5]];
  box.querySelector('.checks').innerHTML = rows.map(([n, a, b, min]) => {
    const r = contrast(a, b);
    return `<li>${n} <span class="${r >= min ? 'ok' : 'no'}">${r.toFixed(1)}:1 ${r >= min ? '&#10003;' : '&#10007;'}</span></li>`;
  }).join('');
}
const hexOk = (h) => /^#[0-9a-f]{6}$/i.test(h);
box.addEventListener('input', (e) => {
  const k = e.target.dataset.k;
  if (k) { let h = e.target.value.trim(); if (!h.startsWith('#')) h = '#' + h; if (hexOk(h)) { state[k] = h.toUpperCase(); sync(); apply(); } }
  if (e.target.matches('[data-greys]')) { state.greys = e.target.checked; apply(); }
});
box.addEventListener('click', (e) => {
  const b = e.target.closest('button, header');
  if (!b) return;
  if (b.dataset.preset) { state.main = b.dataset.preset; sync(); apply(); }
  else if (b.matches('[data-reset]')) { state = { ...BRAND, panel: true }; sync(); apply(false); try { localStorage.removeItem(KEY); } catch { /* */ } }
  else if (b.matches('[data-close]')) {
    // a preview colour stays on (without the panel) until ?colours is used again and it is reset
    state.panel = false;
    if (localStorage.getItem(KEY)) apply();
    box.remove();
  } else if (b.matches('[data-min-btn], header')) box.toggleAttribute('data-min');
});
sync();
apply(!!localStorage.getItem(KEY));
