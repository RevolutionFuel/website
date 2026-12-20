// A glossary term's own page (glossary/<term>/, built by scripts/build_glossary_terms.py; 20 Dec 2026).
// Moving to another term (the list at the side, the nearby terms, previous and next, a term linked in a
// definition, or the left and right arrow keys) swaps the term in place and changes the address, so reading
// round the glossary feels like one page while every term keeps a real page of its own.
const side = document.querySelector('.gt-list');
const find = document.querySelector('.gt-find input');
const cache = new Map();
const termOf = (href) => {
  try {
    const u = new URL(href, location.href);
    if (u.origin !== location.origin) return null;
    const m = u.pathname.match(/\/glossary\/([a-z0-9-]+)\/?$/);
    return m ? { slug: m[1], url: u.href.split('#')[0] } : null;
  } catch { return null; }
};

function markCurrent(slug, scroll) {
  side?.querySelectorAll('[aria-current]').forEach((a) => a.removeAttribute('aria-current'));
  const a = side?.querySelector(`[data-term="${slug}"]`);
  if (!a) return;
  a.setAttribute('aria-current', 'page');
  if (scroll) {
    const box = side.getBoundingClientRect(), r = a.getBoundingClientRect();
    if (r.top < box.top || r.bottom > box.bottom) side.scrollTop += r.top - box.top - box.height / 3;
  }
}

async function fetchTerm(url) {
  if (!cache.has(url)) cache.set(url, fetch(url).then((r) => (r.ok ? r.text() : Promise.reject(r.status)))
    .then((t) => new DOMParser().parseFromString(t, 'text/html')).catch((e) => { cache.delete(url); throw e; }));
  return cache.get(url);
}

async function go(t, push = true) {
  let doc;
  try { doc = await fetchTerm(t.url); } catch { location.href = t.url; return; }
  const next = doc.getElementById('gt-main'), cur = document.getElementById('gt-main');
  if (!next || !cur) { location.href = t.url; return; }
  cur.replaceWith(next);
  document.title = doc.title;
  for (const sel of ['meta[name="description"]', 'link[rel="canonical"]', 'meta[property="og:title"]', 'meta[property="og:description"]', 'meta[property="og:url"]']) {
    const a = document.head.querySelector(sel), b = doc.head.querySelector(sel);
    if (a && b) a.replaceWith(b.cloneNode(true));
  }
  document.head.querySelectorAll('script[type="application/ld+json"]').forEach((s) => s.remove());
  doc.head.querySelectorAll('script[type="application/ld+json"]').forEach((s) => document.head.append(s.cloneNode(true)));
  const crumbs = document.querySelector('.gt-page > .crumbs'), nc = doc.querySelector('.gt-page > .crumbs');
  if (crumbs && nc) crumbs.replaceWith(nc);
  if (push) history.pushState({ slug: t.slug }, '', t.url);
  markCurrent(t.slug, true);
  const top = next.getBoundingClientRect().top;
  if (top < 0 || top > innerHeight * 0.6) next.scrollIntoView({ block: 'start' });
  next.querySelector('h1')?.setAttribute('tabindex', '-1');
  next.querySelector('h1')?.focus({ preventScroll: true });
  prefetch();
}

function prefetch() {
  const idle = window.requestIdleCallback || ((f) => setTimeout(f, 300));
  idle(() => document.querySelectorAll('#gt-main .gt-pn a').forEach((a) => { const t = termOf(a.href); if (t) fetchTerm(t.url).catch(() => {}); }));
}

document.addEventListener('click', (e) => {
  if (e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
  const a = e.target.closest('a[href]');
  if (!a || !a.closest('.gt-page') || a.target) return;
  const t = termOf(a.href);
  if (!t) return;
  e.preventDefault();
  go(t);
});

addEventListener('popstate', () => { const t = termOf(location.href); if (t) go(t, false); });

addEventListener('keydown', (e) => {
  if (e.altKey || e.ctrlKey || e.metaKey || e.target.closest?.('input, textarea, select, [contenteditable]')) return;
  const a = document.querySelector(e.key === 'ArrowLeft' ? '#gt-main .gt-prev' : e.key === 'ArrowRight' ? '#gt-main .gt-next' : null);
  if (!a) return;
  e.preventDefault();
  go(termOf(a.href));
});

// Find a term in the side list
find?.addEventListener('input', () => {
  const q = find.value.trim().toLowerCase();
  side.querySelectorAll('li').forEach((li) => { li.hidden = !!q && !li.textContent.toLowerCase().includes(q); });
  side.querySelectorAll('.gt-list-h').forEach((h) => { const ul = h.nextElementSibling; h.hidden = !!q && ![...ul.children].some((li) => !li.hidden); });
});

history.replaceState({ slug: termOf(location.href)?.slug }, '');
markCurrent(document.getElementById('gt-main')?.dataset.term, true);
prefetch();
