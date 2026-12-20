// The main menu (built by scripts/site_chrome.py header()). The inline script in the header opens and
// closes it; this adds the rest:
//
// * Search: places from the locations page's index (yacht-fuel/search-index.json, aliases included),
//   then glossary terms, guide chapters and sections and the product pages (search-extra.json,
//   from scripts/build_search_extra.py; H3, 18 Dec 2026). Both load the first time the menu opens. Arrow keys move through the results, Enter opens
//   the highlighted one, or the locations page with the search filled in if nothing is highlighted.
// * The menu closes when a link in it is followed, and on Escape.
// * While it is open, Tab and Shift+Tab stay inside the header and the menu, and scrolling, swiping
//   and keys inside it don't reach the front page's section deck.
//
// Pages built before this menu have no search box; the rest still applies.

const fold = s => String(s).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase()   // accents, case,
  .replace(/[\u2019\u2018'`\u00b4.]/g, '').replace(/[-\u2010-\u2014_/,]+/g, ' ').replace(/\s+/g, ' ');   // apostrophes, full stops, dashes (audit)
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const RANK = { Country: 0, Island: 1, State: 2, 'Cruising area': 2, City: 2 };
const MAX = 8;                                   // results shown in all
const EXTRA_RANK = { Product: 0, Glossary: 1, Guide: 2 };

export function siteMenu() {
  const header = document.querySelector('header.site');
  const nav = header?.querySelector('#site-nav');
  const btn = header?.querySelector('.nav-toggle');
  if (!nav || !btn) return;
  const isOpen = () => btn.getAttribute('aria-expanded') === 'true';
  const close = () => { btn.setAttribute('aria-expanded', 'false'); document.body.classList.remove('nav-open'); };

  // follow a link: close the menu (a link to a place on the same page wouldn't reload it)
  nav.addEventListener('click', e => { if (e.target.closest('a')) close(); });

  // keep the front page's deck from treating the menu's scrolling and keys as its own
  for (const ev of ['wheel', 'touchstart', 'touchmove']) nav.addEventListener(ev, e => e.stopPropagation(), { passive: true });
  nav.addEventListener('keydown', e => { if (e.key !== 'Escape' && e.key !== 'Tab') e.stopPropagation(); });

  // Tab stays inside the header and the menu while it is open
  header.addEventListener('keydown', e => {
    if (e.key !== 'Tab' || !isOpen()) return;
    const items = [...header.querySelectorAll('a[href], button, input')].filter(el => el.offsetParent || el === document.activeElement);
    const first = items[0], last = items[items.length - 1];
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  });

  const input = nav.querySelector('#menu-q');
  if (!input) return;
  const list = nav.querySelector('#menu-results');
  const base = new URL(input.dataset.base, location.href);
  const top = new URL('../', base);                // the top of the site
  let index = null, extra = [], loading = null, sel = -1, found = [];

  const load = () => loading ??= Promise.all([
    fetch(new URL(input.dataset.index, location.href)).then(r => r.json()),
    fetch(new URL('search-extra.json', top)).then(r => (r.ok ? r.json() : [])).catch(() => []),
  ]).then(([places, more]) => {
    index = places.map(x => ({ ...x, k: fold(`${x.n} ${x.a || ''} ${x.c || ''}`) }));
    extra = more.map(x => ({ ...x, href: new URL(x.p, top).href, k: fold(`${x.n} ${x.k || ''}`) }));
    render();
  }).catch(() => { loading = null; });

  // load the index when the menu opens (watching the button, so it works whichever script opens it)
  new MutationObserver(() => {
    if (!isOpen()) return;
    load();
    if (matchMedia('(min-width: 861px) and (hover: hover)').matches) setTimeout(() => input.focus({ preventScroll: true }), 60);
  }).observe(btn, { attributes: true, attributeFilter: ['aria-expanded'] });
  input.addEventListener('focus', load);

  function search(q) {
    const words = q.split(/\s+/);
    return index.filter(x => words.every(w => x.k.includes(w)))
      .sort((a, b) => (RANK[a.t] ?? 3) - (RANK[b.t] ?? 3)
        || (fold(a.n).startsWith(q) ? 0 : 1) - (fold(b.n).startsWith(q) ? 0 : 1) || a.n.localeCompare(b.n));
  }

  // glossary, guide and product pages: names that start with the search first, then products, terms, guide
  function searchExtra(q) {
    const words = q.split(/\s+/);
    return extra.filter(x => words.every(w => x.k.includes(w)))
      .sort((a, b) => (fold(a.n) === q ? 0 : 1) - (fold(b.n) === q ? 0 : 1)
        || (fold(a.n).startsWith(q) ? 0 : 1) - (fold(b.n).startsWith(q) ? 0 : 1)
        || EXTRA_RANK[a.t] - EXTRA_RANK[b.t] || a.n.length - b.n.length);
  }

  function render() {
    const q = fold(input.value.trim());
    if (q.length < 2 || !index) { list.hidden = true; input.setAttribute('aria-expanded', 'false'); found = []; sel = -1; return; }
    const all = search(q), pages = searchExtra(q);
    // places first; if there are pages too, keep room for up to four of them
    const nPlaces = Math.min(all.length, pages.length ? Math.max(MAX - Math.min(pages.length, 4), MAX - pages.length) : MAX);
    const places = all.slice(0, nPlaces), others = pages.slice(0, MAX - places.length);
    found = [...places, ...others];
    sel = -1;
    const more = new URL('?q=' + encodeURIComponent(input.value.trim()) + '#list', base).href;
    const row = (x, i, href, meta) => `<li role="none"><a role="option" id="menu-r${i}" href="${esc(href)}" aria-selected="false">`
      + `<span class="r-name">${esc(x.n)}</span><span class="r-meta">${esc(meta)}</span></a></li>`;
    list.innerHTML = found.length
      ? places.map((x, i) => row(x, i, new URL(x.p, base).href, x.t + (x.c ? ' · ' + x.c : ''))).join('')
        + (all.length > places.length ? `<li role="none"><a role="option" class="r-all" href="${esc(more)}">All ${all.length} locations &rsaquo;</a></li>` : '')
        + (others.length && places.length ? '<li class="r-group" role="presentation">On the site</li>' : '')
        + others.map((x, i) => row(x, places.length + i, x.href, x.t === 'Guide' ? `Guide · ${x.c}` : x.t)).join('')
      : `<li class="r-none">Nothing matches “${esc(input.value.trim())}”. <a href="${esc(new URL('../enquiry/', base).href)}">Ask us about it</a>.</li>`;
    list.hidden = false;
    input.setAttribute('aria-expanded', 'true');
    input.removeAttribute('aria-activedescendant');
  }

  function highlight(i) {
    const opts = [...list.querySelectorAll('[role="option"]')];
    if (!opts.length) return;
    sel = (i + opts.length) % opts.length;
    opts.forEach((o, j) => o.setAttribute('aria-selected', String(j === sel)));
    opts[sel].scrollIntoView({ block: 'nearest' });
    input.setAttribute('aria-activedescendant', opts[sel].id || '');
  }

  input.addEventListener('input', render);
  input.addEventListener('keydown', e => {
    if (e.key === 'ArrowDown') { e.preventDefault(); highlight(sel + 1); }
    else if (e.key === 'ArrowUp') { e.preventDefault(); highlight(sel - 1); }
    else if (e.key === 'Escape' && input.value) { e.preventDefault(); e.stopPropagation(); input.value = ''; render(); }
  });
  input.form.addEventListener('submit', e => {
    e.preventDefault();
    const q = input.value.trim();
    const pick = list.querySelectorAll('[role="option"]')[sel] || (found.length === 1 && list.querySelector('[role="option"]'));
    close();
    location.href = pick ? pick.href : new URL(q ? '?q=' + encodeURIComponent(q) + '#list' : '', base).href;
  });
}
