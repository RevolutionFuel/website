// Front page: the Brent strip over the hero, the location search and map preview,
// the mini voyage planner and fuel converter, and the glossary term of the day.
import { overview, gauge } from './tv.js?v=1ed8acd6';
import { VOLUME_UNITS, MASS_UNITS } from './units.js?v=c3e4d58d';

// Runs fn once the page has finished loading and the browser has a quiet moment.
function whenIdle(fn) {
  const go = () => (window.requestIdleCallback ? requestIdleCallback(fn, { timeout: 3000 }) : setTimeout(fn, 200));
  if (document.readyState === 'complete') go(); else addEventListener('load', go, { once: true });
}

const $ = id => document.getElementById(id);
const fold = s => String(s).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase()   // accents, case,
  .replace(/[\u2019\u2018'`\u00b4.]/g, '').replace(/[-\u2010-\u2014_/,]+/g, ' ').replace(/\s+/g, ' ');   // apostrophes, full stops, dashes (audit)

// (The opening logo and globe are in home-intro.js.)

// Heavy extras (the TradingView charts, the Supabase client) wait until the opening
// has finished, so they don't make the logo and globe stutter on the first load.
// home-intro.js runs first and fires 'rf:opening-done' (or sets rfOpeningDone).
function afterOpening(fn) {
  if (window.rfOpeningDone || !document.body.classList.contains('intro')) fn();
  else document.addEventListener('rf:opening-done', fn, { once: true });
}
const esc = value => String(value ?? '').replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;').replaceAll("'", '&#39;');

// ---------- Brent strip (drawn only once the hero is on screen)

// The TradingView logo badges (and the gauge's symbol tag) are clipped off for now (hideLogo); John will put the
// attribution back by hand later. Drawn 40 px taller so the chart keeps its height.
// The two charts' text is in Arial, which has the same widths on every system, so the "1 day" label TradingView
// adds to the 24-hour change is always in the same place, where site.css masks it out (.mk-day).
// TradingView lays these widgets out differently at different widths (the price unit wraps when narrow, the
// change moves up beside the price when wide, the dial is cut off below about 240 px), so they are always drawn
// at one width, where the crops and the "1 day" mask are set, and scaled down to fit a narrower column. The scaling
// is a transform, not CSS zoom: Safari on iPhone draws a zoomed TradingView frame wrongly (a white box beside it);
// negative margins take back the space the unscaled box would still hold.
const DRAW_W = { chart: 200, dial: 240 };
// TradingView's price and change sit at the left of its box (16 to 144 px of the 200), so where the column
// has room the box is moved to put them in the middle, in line with the centred gauge.
const INK = { left: 16, right: 144 };
function fitWidgets() {
  document.querySelectorAll('.hh-market [data-mini], #miniGauge').forEach(el => {
    const w = el.id === 'miniGauge' ? DRAW_W.dial : DRAW_W.chart, have = el.parentElement.clientWidth;
    const k = Math.min(1, have / w), h = el.offsetHeight;
    el.style.width = w + 'px';
    el.style.transformOrigin = '0 0';
    el.style.transform = k < 1 ? `scale(${k.toFixed(3)})` : '';
    el.style.marginRight = k < 1 ? -(w * (1 - k)).toFixed(1) + 'px' : '';
    el.style.marginBottom = k < 1 ? -(h * (1 - k)).toFixed(1) + 'px' : '';
    if (el.id !== 'miniGauge')
      el.style.marginLeft = have >= w ? Math.min(have - INK.right, (have - (INK.left + INK.right)) / 2) + 'px' : '';
  });
}
fitWidgets();
addEventListener('resize', fitWidgets);
afterOpening(() => {
  document.querySelectorAll('[data-mini]').forEach(t => overview(t, t.dataset.mini, 160, { dark: true, compact: true, hideLogo: true, font: 'Arial, Helvetica, sans-serif' }));
  gauge($('miniGauge'), 360, { dark: true, hideLogo: true, show: 126 });
});

// ---------- Location search (same index as the Ports page)

let index = [];
const RANK = { Country: 0, Island: 1, 'Cruising area': 2 };
const input = $('homeSearch');
const results = $('homeResults');
const placeList = $('homePlaces');

// The index (17 KB) is fetched when someone first uses the search or the planner's place boxes, or once
// the page has loaded and gone quiet, whichever comes first, so it never competes with the opening
// (19 Dec 2026: it was on the page's critical request chain).
let indexLoading = null;
const loadIndex = () => indexLoading ??= fetch('yacht-fuel/search-index.json', { priority: 'low' }).then(r => r.json()).then(d => {
  index = d.map(x => ({ ...x, k: fold(`${x.n} ${x.c || ''}`) }));
  // The planner understands port, island and country names.
  const names = [...new Set(d.filter(x => x.t !== 'Cruising area').map(x => x.n))].sort((a, b) => a.localeCompare(b));
  placeList.innerHTML = names.map(n => `<option value="${esc(n)}"></option>`).join('');
  render();
}).catch(() => { indexLoading = null; });
[input, ...document.querySelectorAll('input[list="homePlaces"]')].forEach(el => {
  el.addEventListener('focus', loadIndex, { once: true });
  el.addEventListener('input', loadIndex, { once: true });
});
whenIdle(loadIndex);

function render() {
  const q = fold(input.value.trim());
  if (q.length < 2) { results.hidden = true; results.innerHTML = ''; return; }
  if (!index.length) { results.hidden = false; results.innerHTML = '<li class="none">Loading locations…</li>'; return; }   // not "no match" before the list is in
  const words = q.split(/\s+/);
  const found = index.filter(x => words.every(w => x.k.includes(w)))
    .sort((a, b) => (RANK[a.t] ?? 3) - (RANK[b.t] ?? 3) || (fold(a.n).startsWith(q) ? 0 : 1) - (fold(b.n).startsWith(q) ? 0 : 1) || a.n.localeCompare(b.n))
    .slice(0, 8);
  results.innerHTML = found.length
    ? found.map(x => `<li><a href="yacht-fuel/${esc(x.p)}">${esc(x.n)}</a> <span class="loc-type">${esc(x.t)}</span>${x.c ? `<span class="loc-where">${esc(x.c)}</span>` : ''}</li>`).join('')
    : `<li class="none">No matching locations. We may still be able to supply there: <a href="enquiry/?location=${encodeURIComponent(input.value.trim())}">make a fuel enquiry</a>.</li>`;
  results.hidden = false;
}
input.addEventListener('input', render);
input.addEventListener('focus', render);
input.addEventListener('keydown', e => {
  if (e.key === 'Enter') { const a = results.querySelector('a'); if (a) { e.preventDefault(); a.click(); } }
  if (e.key === 'Escape') { input.value = ''; render(); }
});
document.addEventListener('click', e => { if (!e.target.closest('.home-search')) results.hidden = true; });

// ---------- Map preview: start it when it scrolls near the screen

const mapEl = document.querySelector('.home-map');
if (mapEl) {
  const go = () => mapEl.dispatchEvent(new Event('rfmap:start'));
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) { io.disconnect(); go(); } }, { rootMargin: '300px' });
    io.observe(mapEl);
  } else go();
}

// ---------- Mini fuel converter (weight in air, no temperature correction)

const NF = {};   // one formatter per precision: toLocaleString builds a new one on every call (slow at start-up on phones)
const fmt = (n, d = 0) => (NF[d] ??= new Intl.NumberFormat('en-GB', { maximumFractionDigits: d, minimumFractionDigits: 0 })).format(n);
function convert() {
  const qty = parseFloat($('mcQty').value);
  const unit = $('mcUnit').value;
  const dens = parseFloat($('mcDens').value), rho = dens - 1.1;   // kg/m³ in air
  const out = $('mcOut');
  if (!(qty >= 0) || !(dens >= 600 && dens <= 1100)) { out.innerHTML = ''; return; }
  const litres = unit === 'mt' ? qty * MASS_UNITS.mt.kg / rho * 1000 : qty * VOLUME_UNITS[unit].litres;
  const tonnes = litres / 1000 * rho / 1000;
  const rows = [
    ['mt', 'Metric tonnes', tonnes, 2],
    ['L', 'Litres', litres, 0],
    ['usg', 'US gallons', litres / VOLUME_UNITS.usg.litres, 0],
    ['ig', 'Imperial gallons', litres / VOLUME_UNITS.ig.litres, 0],
    ['m3', 'Cubic metres', litres / 1000, 2],
  ].filter(([code]) => code !== unit);
  out.innerHTML = rows.map(([, label, val, d]) => `<div><dt>${label}</dt><dd>${fmt(val, d)}</dd></div>`).join('');
}
['mcQty', 'mcUnit', 'mcDens'].forEach(id => $(id).addEventListener('input', convert));
// Choosing a fuel fills in its typical density; typing a known density (from the delivery note or product
// data sheet) shows "Known density" unless it happens to be one of the typical values.
$('mcFuel').addEventListener('change', () => {
  const v = $('mcFuel').value;
  if (v) { $('mcDens').value = v; convert(); } else $('mcDens').select();
});
$('mcDens').addEventListener('input', () => {
  const v = String(parseFloat($('mcDens').value));
  $('mcFuel').value = [...$('mcFuel').options].some(o => o.value === v) ? v : '';
});
convert();

// ---------- Glossary: a term of the day

afterOpening(() => import('./supabase.js?v=80eb2d99').then(({ supabase }) => supabase.from('glossary_terms').select('term, definition')).then(({ data, error }) => {
  if (error || !data?.length) return;
  const day = Math.floor(Date.now() / 86400000);
  const t = data.sort((a, b) => a.term.localeCompare(b.term))[day % data.length];
  $('glossTerm').innerHTML = `<dt>${esc(t.term)}</dt><dd>${esc(t.definition)}</dd><dd class="gloss-more">Read the full definition</dd>`;
  document.querySelector('.gloss-card .kicker').textContent = 'Glossary: term of the day';
  readMore();
}).catch(() => {}));

// A definition too long for the card is cut off; clicking it (or Enter / Space) opens it in place.
function readMore() {
  const box = $('glossTerm'), dd = box.querySelector('dd'), more = box.querySelector('.gloss-more');
  if (!dd || !more || dd.scrollHeight <= dd.clientHeight + 1) return;
  box.classList.add('can-open');
  box.tabIndex = 0; box.setAttribute('role', 'button'); box.setAttribute('aria-expanded', 'false');
  const toggle = () => {
    const open = box.classList.toggle('open');
    box.setAttribute('aria-expanded', String(open));
    more.textContent = open ? 'Show less' : 'Read the full definition';
  };
  box.addEventListener('click', toggle);
  box.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); toggle(); } });
}
readMore();
