// The main menu (built by scripts/site_chrome.py header()). The inline script in the header opens and
// closes it; this adds the rest:
//
// * Location search: the same index as the locations page (yacht-fuel/search-index.json, aliases
//   included), loaded the first time the menu opens. Arrow keys move through the results, Enter opens
//   the highlighted one, or the locations page with the search filled in if nothing is highlighted.
// * The menu closes when a link in it is followed, and on Escape.
// * While it is open, Tab and Shift+Tab stay inside the header and the menu, and scrolling, swiping
//   and keys inside it don't reach the front page's section deck.
//
// Pages built before this menu have no search box; the rest still applies.

const fold = s => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const RANK = { Country: 0, Island: 1, State: 2, 'Cruising area': 2, City: 2 };
const MAX = 8;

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
  let index = null, loading = null, sel = -1, found = [];

  const load = () => loading ??= fetch(new URL(input.dataset.index, location.href))
    .then(r => r.json())
    .then(d => { index = d.map(x => ({ ...x, k: fold(`${x.n} ${x.a || ''} ${x.c || ''}`) })); render(); })
    .catch(() => { loading = null; });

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

  function render() {
    const q = fold(input.value.trim());
    if (q.length < 2 || !index) { list.hidden = true; input.setAttribute('aria-expanded', 'false'); found = []; sel = -1; return; }
    const all = search(q);
    found = all.slice(0, MAX);
    sel = -1;
    const more = new URL('?q=' + encodeURIComponent(input.value.trim()) + '#list', base).href;
    list.innerHTML = found.length
      ? found.map((x, i) => `<li role="none"><a role="option" id="menu-r${i}" href="${esc(new URL(x.p, base).href)}" aria-selected="false">`
          + `<span class="r-name">${esc(x.n)}</span><span class="r-meta">${esc(x.t)}${x.c ? ' · ' + esc(x.c) : ''}</span></a></li>`).join('')
        + (all.length > MAX ? `<li role="none"><a role="option" class="r-all" href="${esc(more)}">All ${all.length} results &rsaquo;</a></li>` : '')
      : `<li class="r-none">No locations match “${esc(input.value.trim())}”. <a href="${esc(new URL('../enquiry.html', base).href)}">Ask us about it</a>.</li>`;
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
