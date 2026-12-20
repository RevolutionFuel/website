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

import { BRAND, contrast, variables } from './colour-scale.js?v=08b05a0b';

// ---------- applying and remembering ----------
if (/[?&]colours=off(&|$)/.test(location.search)) {
  try { localStorage.removeItem(KEY); } catch { /* */ }
  for (const p of [...root.style]) if (p.startsWith('--rf-')) root.style.removeProperty(p);
  delete root.dataset.rfColours;
  throw new Error('colour preview cleared');      // stops this module here: no panel
}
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
.rf-cp header button { font: inherit; font-size: 15px; border: 0; background: none; cursor: pointer; padding: 2px 7px; color: #444; }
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
  <header><b>Try a colour</b><span><button type="button" data-min-btn aria-label="Fold">&#8211;</button><button type="button" data-close aria-label="Close the panel" title="Close">&#10005;</button></span></header>
  <div class="rf-cp-body">
    <label class="row">Main colour <input type="color" data-k="main"><input type="text" data-k="main" maxlength="7" spellcheck="false"></label>
    <div class="sw">${PRESETS.map(([n, c]) => `<button type="button" data-preset="${c}"><i style="background:${c}"></i>${n}</button>`).join('')}</div>
    <label class="row">Accent colour <input type="color" data-k="accent"><input type="text" data-k="accent" maxlength="7" spellcheck="false"></label>
    <label class="greys"><input type="checkbox" data-greys> Tint the greys to match</label>
    <div class="scale" aria-hidden="true"></div>
    <ul class="checks"></ul>
    <div class="acts"><button type="button" data-reset>Back to brand colours</button><button type="button" data-close>Close panel</button></div>
    <p class="note">Only you see this, in this browser. A colour you pick stays on as you move round the site, even with the panel closed, until you press "Back to brand colours". Add ?colours to an address to open this panel again, or ?colours=off to clear everything.</p>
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
    delete root.dataset.rfColours;
    if (/[?&]colours(=|&|$)/.test(location.search)) history.replaceState(null, '', location.pathname + location.search.replace(/[?&]colours(=[^&]*)?/, '').replace(/^&/, '?') + location.hash);
    box.remove();
  } else if (b.matches('[data-min-btn], header')) box.toggleAttribute('data-min');
});
sync();
apply(!!localStorage.getItem(KEY));
