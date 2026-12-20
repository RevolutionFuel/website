// "Page not found" (404.html): suggest the page the visitor probably wanted.
// Reads the address they asked for (an old Webflow link, a bookmark, a typo), compares its
// words with the site's own location list (yacht-fuel/search-index.json) and offers the
// closest places as buttons. Old glossary and guide addresses get those sections instead.

const ROOT = new URL('../../', import.meta.url);
const box = document.getElementById('nf-suggest');
const list = box?.querySelector('ul');

const fold = s => String(s).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase()   // accents, case,
  .replace(/[\u2019\u2018'`\u00b4.]/g, '').replace(/[-\u2010-\u2014_/,]+/g, ' ').replace(/\s+/g, ' ');   // apostrophes, full stops, dashes (audit)
const STOP = new Set(['website', 'locations', 'location', 'countries', 'country', 'yacht', 'fuel', 'fuelling', 'bunkering',
  'superyacht', 'html', 'htm', 'index', 'www', 'en', 'page', 'pages', 'port', 'ports', 'marina', 'the', 'of', 'de', 'di']);

function words(path) {
  let p = path;
  try { p = decodeURIComponent(path); } catch { /* keep as is */ }
  return fold(p).split(/[^a-z0-9]+/).filter(w => w.length > 1 && !STOP.has(w));
}

// edit distance, for typos ("gibralter")
function lev(a, b) {
  if (Math.abs(a.length - b.length) > 3) return 99;
  let prev = Array.from({ length: b.length + 1 }, (_, i) => i);
  for (let i = 1; i <= a.length; i++) {
    const cur = [i];
    for (let j = 1; j <= b.length; j++) cur[j] = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
    prev = cur;
  }
  return prev[b.length];
}

function score(q, e) {
  const name = fold(e.n + ' ' + (e.a || '')).split(/[^a-z0-9]+/).filter(Boolean);
  const qs = q.join(' '), ns = fold(e.n).replace(/[^a-z0-9]+/g, ' ').trim();
  if (qs === ns) return 100;
  let hits = 0;
  for (const w of q) if (name.some(n => n === w || (w.length > 4 && lev(w, n) <= (w.length > 7 ? 2 : 1)))) hits++;
  if (!hits) return 0;
  const cover = hits / q.length, tight = hits / Math.max(name.length, 1);
  return 40 * cover + 30 * tight + (e.t === 'Country' || e.t === 'Island' ? 0 : 5);
}

function add(href, label, note) {
  const li = document.createElement('li');
  const a = document.createElement('a');
  a.className = 'btn btn-gold'; a.href = href; a.textContent = label;
  li.append(a);
  if (note) { const s = document.createElement('span'); s.textContent = note; li.append(s); }
  list.append(li);
}

async function suggest() {
  if (!box) return;
  const path = location.pathname.replace(/^\/website\//, '/');
  const q = words(path);
  let shown = 0;
  if (/glossary/i.test(path)) { add(new URL('glossary/', ROOT).href, 'The yacht fuel glossary'); shown++; }
  if (/guide|blog|article/i.test(path)) { add(new URL('guide/', ROOT).href, 'The Yacht Fuel Guide'); shown++; }
  if (q.length) {
    const index = await fetch(new URL('yacht-fuel/search-index.json', ROOT)).then(r => r.json()).catch(() => []);
    const best = index.map(e => [score(q, e), e]).filter(([s]) => s >= 45).sort((a, b) => b[0] - a[0]).slice(0, 3);
    for (const [, e] of best) { add(new URL('yacht-fuel/' + e.p, ROOT).href, `Yacht fuel in ${e.n}`, e.c || e.t); shown++; }
  }
  if (shown) box.hidden = false;
}
suggest();
