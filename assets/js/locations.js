// Location hub: instant search over every country, island, cruising area and port page.
const input = document.getElementById('loc-search');
const results = document.getElementById('loc-results');
const regions = document.querySelector('.regions');
let index = [];

const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const fold = s => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
const RANK = { Country: 0, Island: 1, 'Cruising area': 2 };

fetch(new URL('./search-index.json', import.meta.url.replace(/assets\/js\/.*$/, 'yacht-fuel/')))
  .then(r => r.json()).then(d => { index = d.map(x => ({ ...x, k: fold(`${x.n} ${x.c || ''}`) })); render(); });

function render() {
  const q = fold(input.value.trim());
  if (q.length < 2) { results.hidden = true; regions.hidden = false; return; }
  const words = q.split(/\s+/);
  const hits = index.filter(x => words.every(w => x.k.includes(w)))
    .sort((a, b) => (RANK[a.t] ?? 3) - (RANK[b.t] ?? 3) || (fold(a.n).startsWith(q) ? 0 : 1) - (fold(b.n).startsWith(q) ? 0 : 1) || a.n.localeCompare(b.n))
    .slice(0, 40);
  results.innerHTML = hits.length
    ? hits.map(x => `<li><a href="${esc(x.p)}">${esc(x.n)}</a> <span class="loc-type">${esc(x.t)}</span>${x.c ? `<span class="loc-where">${esc(x.c)}</span>` : ''}</li>`).join('')
    : '<li class="none">No matching locations. We may still be able to supply there: make a fuel enquiry.</li>';
  results.hidden = false;
  regions.hidden = true;
}
input.addEventListener('input', render);
