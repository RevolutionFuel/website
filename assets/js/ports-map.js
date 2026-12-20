// The Ports page (yacht-fuel/): a full-screen map of every location, with the title,
// search and a Map / List switch over it. List view shows the countries by region
// and the cruising areas instead. The view is kept in the address (#list) so it can
// be linked to, and remembered on this device.
//
// Search covers every country, island, cruising area and location page. On the map,
// picking a location zooms to it and opens its popup; anything else opens its page.
// In list view the results replace the lists, as before.

const hero = document.querySelector('.ports-hero');
const mapEl = hero.querySelector('.loc-map');
const input = document.getElementById('loc-search');
const results = document.getElementById('loc-results');
const lists = document.querySelector('.ports-lists');
const VIEW_PREF = 'rf-ports-view';

const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const fold = s => String(s).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase()   // accents, case,
  .replace(/[\u2019\u2018'`\u00b4.]/g, '').replace(/[-\u2010-\u2014_/,]+/g, ' ').replace(/\s+/g, ' ');   // apostrophes, full stops, dashes (audit)
const RANK = { Country: 0, Island: 1, State: 2, 'Cruising area': 2, City: 2 };

// ---------- Map / List switch

let view = 'map';
let mapStarted = false;
let mapApi = null;
mapEl.addEventListener('rfmap:ready', e => { mapApi = e.detail; });

function setView(v, remember = true) {
  view = v === 'list' ? 'list' : 'map';
  document.body.dataset.portsView = view;
  for (const b of hero.querySelectorAll('[data-view]')) b.setAttribute('aria-pressed', String(b.dataset.view === view));
  if (remember) {
    try { localStorage.setItem(VIEW_PREF, view); } catch { /* storage blocked */ }
    history.replaceState(null, '', view === 'list' ? '#list' : location.pathname + location.search);
  }
  if (view === 'map') {
    sizeHero();
    if (!mapStarted) { mapStarted = true; mapEl.dispatchEvent(new Event('rfmap:start')); }
    else mapApi?.map.invalidateSize();
  }
  render();
}
for (const b of hero.querySelectorAll('[data-view]')) b.addEventListener('click', () => setView(b.dataset.view));

// The map fills the window below the site header.
function sizeHero() {
  const top = document.querySelector('header.site')?.getBoundingClientRect().bottom + window.scrollY || 0;
  document.documentElement.style.setProperty('--chrome-h', `${Math.round(top)}px`);
}
window.addEventListener('resize', sizeHero);

// ---------- Search

let index = [];
// a search passed in the address (?q=, from the menu's location search) fills the box
const passedQ = new URLSearchParams(location.search).get('q');
if (passedQ) input.value = passedQ;
fetch(new URL('./search-index.json', document.querySelector('script[src*="ports-map.js"]').src.replace(/assets\/js\/.*$/, 'yacht-fuel/')))
  .then(r => r.json()).then(d => { index = d.map(x => ({ ...x, k: fold(`${x.n} ${x.a || ''} ${x.c || ''}`) })); render(); });

function hits() {
  const q = fold(input.value.trim());
  if (q.length < 2) return null;
  const words = q.split(/\s+/);
  return index.filter(x => words.every(w => x.k.includes(w)))
    .sort((a, b) => (RANK[a.t] ?? 3) - (RANK[b.t] ?? 3) || (fold(a.n).startsWith(q) ? 0 : 1) - (fold(b.n).startsWith(q) ? 0 : 1) || a.n.localeCompare(b.n));
}

// F2: screen readers hear how many results there are as the visitor types
const status = document.createElement('p');
status.className = 'visually-hidden'; status.setAttribute('role', 'status');
input.closest('.ports-search')?.after(status);
let statusT = 0;
function announce(text) { clearTimeout(statusT); statusT = setTimeout(() => { status.textContent = text; }, 400); }

function render() {
  if (!index.length && input.value.trim().length >= 2) { results.hidden = false; results.innerHTML = '<li class="none">Loading locations…</li>'; return; }   // not "no match" before the list is in
  const found = hits();
  lists.hidden = view === 'list' && !!found;
  if (!found) { results.hidden = true; results.innerHTML = ''; announce(''); return; }
  const shown = found.slice(0, view === 'map' ? 8 : 40);
  results.innerHTML = shown.length
    ? shown.map(x => `<li><a href="${esc(x.p)}" data-path="${esc(x.p)}">${esc(x.n)}</a> <span class="loc-type">${esc(x.t)}</span>${x.c ? `<span class="loc-where">${esc(x.c)}</span>` : ''}</li>`).join('')
    : `<li class="none">No matching locations. We may still be able to supply there: <a href="../enquiry/?location=${encodeURIComponent(input.value.trim())}">make a fuel enquiry</a>.</li>`;
  results.hidden = false;
  announce(shown.length ? `${found.length} ${found.length === 1 ? 'result' : 'results'}${found.length > shown.length ? `, ${shown.length} shown` : ''}. Use the down arrow to reach them.` : 'No matching locations.');
}
input.addEventListener('input', render);

// On the map, a location result zooms the map to it; countries, islands and areas open their page.
results.addEventListener('click', e => {
  const a = e.target.closest('a[data-path]');
  if (!a || view !== 'map' || !mapApi) return;
  if (mapApi.show(a.dataset.path)) {
    e.preventDefault();
    results.hidden = true;
    // the list has gone: keyboard focus moves to the location's pop-up (its page link), or back to the search
    setTimeout(() => (document.querySelector('.leaflet-popup .mp-go, .leaflet-popup a') || input).focus(), 60);
  }
});
input.addEventListener('keydown', e => {
  if (e.key === 'Enter') { const first = results.querySelector('a'); if (first) { e.preventDefault(); first.click(); } }
  if (e.key === 'Escape') { input.value = ''; render(); }
  if (e.key === 'ArrowDown') { const first = results.querySelector('a'); if (first && !results.hidden) { e.preventDefault(); first.focus(); } }
});
// up and down move through the results; Escape (or up from the first) goes back to the search box
results.addEventListener('keydown', e => {
  const links = [...results.querySelectorAll('a')], i = links.indexOf(document.activeElement);
  if (i < 0) return;
  if (e.key === 'ArrowDown') { e.preventDefault(); links[Math.min(i + 1, links.length - 1)].focus(); }
  if (e.key === 'ArrowUp') { e.preventDefault(); (i ? links[i - 1] : input).focus(); }
  if (e.key === 'Escape') { e.preventDefault(); input.focus(); }
});
input.addEventListener('focus', render);
// someone heading for the search will want the live map (the page opens with its picture): start it now
input.addEventListener('focus', () => mapEl.dispatchEvent(new Event('rfmap:wake')), { once: true });
document.addEventListener('click', e => { if (view === 'map' && !e.target.closest('.ports-search, #loc-results')) results.hidden = true; });

// ---------- Start

let start = location.hash === '#list' ? 'list' : 'map';
if (!location.hash) { try { start = localStorage.getItem(VIEW_PREF) || 'map'; } catch { /* storage blocked */ } }
setView(start, false);

// The header map icon links to #map: switch to the map when already on this page.
window.addEventListener('hashchange', () => { if (location.hash === '#map' || location.hash === '#list') setView(location.hash.slice(1)); });
document.querySelector('.header-map')?.addEventListener('click', () => { if (location.hash === '#map') setView('map'); });
