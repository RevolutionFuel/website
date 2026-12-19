// Front page: the example places under the location search ("Popular and further afield").
// Each visit gets a fresh random mix: 6 transit hubs (from yacht-fuel/map-data.json, so new hubs
// appear by themselves) and 4 places from the further-afield list in the list's data-further
// attribute (scripts/home_page.py), never two from the same country. The HTML keeps a fixed
// set for search engines and visitors without JavaScript.
// Later (pre-launch list J1): weight the hubs by page views once analytics is running.

const list = document.querySelector('ul.examples[data-further]');
const N_HUBS = 6, N_FURTHER = 4;

function shuffle(a) {
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
  return a;
}
const country = path => path.split('/')[path.startsWith('areas/') ? 1 : 0];

async function fill() {
  const further = JSON.parse(list.dataset.further);
  const data = await fetch('yacht-fuel/map-data.json', { priority: 'low' }).then(r => r.json());
  const hubs = data.p.filter(r => r[4]).map(r => [r[0], r[5]]);
  if (!hubs.length) return;
  const used = new Set(), pick = [];
  for (const [name, path] of shuffle(hubs)) {
    if (pick.length >= N_HUBS) break;
    if (used.has(country(path))) continue;
    used.add(country(path)); pick.push([name, path]);
  }
  let n = 0;
  for (const [name, path] of shuffle(further)) {
    if (n >= N_FURTHER) break;
    if (used.has(country(path))) continue;
    used.add(country(path)); pick.push([name, path]); n++;
  }
  list.replaceChildren(...pick.map(([name, path]) => {
    const li = document.createElement('li'), a = document.createElement('a');
    a.href = 'yacht-fuel/' + path; a.textContent = name;
    li.append(a);
    return li;
  }));
}
// After the page has loaded and gone quiet (19 Dec 2026: map-data.json fetched straight away was the end of
// the page's longest critical request chain). The fixed set shows until then.
function whenIdle(fn) {
  const go = () => (window.requestIdleCallback ? requestIdleCallback(fn, { timeout: 3000 }) : setTimeout(fn, 200));
  if (document.readyState === 'complete') go(); else addEventListener('load', go, { once: true });
}
if (list) whenIdle(() => fill().catch(() => { /* keep the fixed set */ }));
