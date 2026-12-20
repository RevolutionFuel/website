// Colour scales for the "Try a colour" preview and the office colour (20 Dec 2026): works out the site's
// colour variables (--rf-purple-*, --rf-gold-*, the greys and the -rgb channel tokens) from one main colour and
// one accent, in OKLCH, with the same lightness steps as the brand scales. Used by colour-preview.js and cta.js.

// ---------- colour maths (sRGB <-> OKLCH) ----------
export const hexToRgb = (h) => [0, 2, 4].map((i) => parseInt(h.slice(1 + i, 3 + i), 16) / 255);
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
export const contrast = (a, b) => { const [x, y] = [luminance(a), luminance(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05); };

// ---------- the brand scales the new ones are modelled on ----------
const PURPLE = { 50: '#F6F4FF', 100: '#EAE6FE', 200: '#D4CDFE', 300: '#B8A9FE', 400: '#9A83F4', 500: '#7E64D7', 600: '#624AB2',
                 700: '#493689', 800: '#341D6D', 900: '#1F064F', 950: '#12032F', 990: '#080314', globe: '#4C339E' };
const GOLD = { 50: '#FFF8ED', 100: '#FEEED2', 200: '#FBDBA1', 300: '#F7BF4A', 400: '#DFA839', 500: '#C48F26', 600: '#A37104',
               700: '#7F5609', 800: '#5D3C03', 900: '#3C2400' };
const NEUTRAL = { 50: '#FAF9FF', 100: '#EFEFF8', 200: '#DFDEE7', 300: '#C7C6CF', 400: '#A4A3AC', 500: '#83828A', 600: '#62626E',
                  700: '#474652', 800: '#2D2C37', 900: '#181721' };
export const BRAND = { main: PURPLE[900], accent: GOLD[300], greys: true };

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

export function variables({ main, accent, greys }) {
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

