// Front page, from the hero down: a deck of full-screen slides.
//
// Once the opening has brought the page down to the hero (home-intro.js), the page stops
// scrolling for good: it is locked at the hero, and there is no way back up to the opening.
// From then on the hero and each section below it are slides exactly one screen tall
// (scaled to fit if need be). The first scroll, swipe or key press of a gesture plays one
// move to the next slide (or back): the content below the hero slides up over it with a CSS
// transform transition, which the graphics hardware runs on its own, so nothing can stutter,
// stop half way or snap back. The rest of a trackpad flick is swallowed.
//
// Without JavaScript, with reduced motion, or on phones (html.free-scroll, set by the inline
// script at the top of the page), the page simply scrolls; on phones the sections also keep
// their natural height instead of being fitted to the screen. On phones the first swipe still
// plays the opening's move, and once the hero is reached home-intro.js takes the opening out
// of the page, so there too scrolling back up stops at the hero.
const MOVE_MS = 900;
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const freeScroll = document.documentElement.classList.contains('free-scroll');
const intro = window.rfHomeIntro;
const root = document.documentElement;
const header = document.querySelector('header.site');
const hero = document.querySelector('.home-hero');
const after = document.querySelector('.home-after');
const footer = document.querySelector('footer.site');
const secs = after ? [...after.querySelectorAll(':scope > .home-sec')] : [];
const movers = [after, footer].filter(Boolean);

let deck = false, at = 0, stops = [], hdr = 0, vh = 0, base = 0;
let moving = false, settleUntil = 0, lastWheel = 0;

// ---------------------------------------------------------------- fitting

// Every section is exactly the space below the header; if its content is taller, it is
// scaled down to fit (CSS zoom, via --fit). site.css makes phones compact first.
function fitHero() {
  const text = hero?.querySelector('.hh-text'), strip = hero?.querySelector('.hh-market');
  if (!text) return;
  hero.style.setProperty('--hero-fit', '1');
  // the Brent panel takes room below the text only when it is a row along the foot (not beside the text)
  const below = strip && getComputedStyle(strip).bottom === '0px';
  hero.style.setProperty('--strip-h', below ? strip.offsetHeight + 'px' : '0px');
  const avail = hero.clientHeight - (header?.offsetHeight || 0) - (below ? strip.offsetHeight : 0) - 40;
  const need = text.getBoundingClientRect().height;
  hero.style.setProperty('--hero-fit', String(need > avail ? Math.max(0.6, Math.floor(avail / need * 1000) / 1000) : 1));
}

function fit(view) {
  fitHero();
  if (freeScroll) return;                        // phones: sections keep their natural height
  root.style.setProperty('--deck-h', view + 'px');
  for (const s of secs) {
    const wrap = s.querySelector(':scope > .wrap');
    if (!wrap) continue;
    s.style.setProperty('--fit', '1');
    const cs = getComputedStyle(s);
    const pad = parseFloat(cs.paddingTop) + parseFloat(cs.paddingBottom);
    const need = wrap.getBoundingClientRect().height + pad;
    const f = need > view ? Math.max(0.55, Math.floor((view - pad) / (need - pad) * 1000) / 1000) : 1;
    s.style.setProperty('--fit', String(f));
  }
}

// ---------------------------------------------------------------- the header

// On the hero the header's logo sits in the middle. On every slide after it the header looks as it does
// on the other pages: logo on the left, the tagline beside it. The hero's heading is the same phrase as
// the tagline, so on the way down it flies up into the header and becomes it (and back again on the
// way up): each word moves from its place in the heading to its place in the tagline, changing from
// the heading's look to the tagline's (white to gold, large to small capitals) as it goes.
const brand = header?.querySelector('.brand');
const hTag = header?.querySelector('.tagline');
const h1 = document.getElementById('home-h1');
const FLY_LAG = 0;                             // the heading is the tagline enlarged: it flies as one block (raise to stagger the words)
let docked = false, flight = 0, fly = null;
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const lerp = (a, b, u) => a + (b - a) * u;
const smooth = (a, b, x) => { const u = clamp((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u); };
const easeIO = u => u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;   // as the slides' cubic-bezier(0.65, 0, 0.35, 1)

// the words of an element's text and where each is on screen
function wordRects(el) {
  const t = [...el.childNodes].find(n => n.nodeType === 3 && n.data.trim());
  const out = [];
  if (!t) return out;
  for (const m of t.data.matchAll(/\S+/g)) {
    const r = document.createRange(); r.setStart(t, m.index); r.setEnd(t, m.index + m[0].length);
    out.push(r.getBoundingClientRect());
  }
  return out;
}
// the tagline's words as they will be with the header docked or not (measured without the transition)
function tagRects(state) {
  const was = header.classList.contains('hdr-docked');
  header.classList.add('hdr-measure');
  header.classList.toggle('hdr-docked', state);
  const r = wordRects(hTag);
  header.classList.toggle('hdr-docked', was);
  void header.offsetWidth;
  header.classList.remove('hdr-measure');
  return r;
}
// one copy of a word in the look of `src` (the heading or the tagline), with its text box measured
function wordCopy(text, src, color) {
  const cs = getComputedStyle(src), el = document.createElement('span');
  for (const k of ['fontFamily', 'fontWeight', 'fontSize', 'fontStyle', 'letterSpacing', 'textTransform']) el.style[k] = cs[k];
  el.style.color = color; el.textContent = text;
  fly.append(el);
  const s = el.getBoundingClientRect(), r = document.createRange(); r.selectNodeContents(el);
  const t = r.getBoundingClientRect();
  return { el, ox: t.left - s.left, oy: t.top - s.top, w: t.width || 1, h: t.height };
}
function place(c, x, cy, w, o) {      // text box at left x, centred on cy, w wide
  const k = w / c.w;
  c.el.style.transform = `translate3d(${(x - k * c.ox).toFixed(2)}px, ${(cy - k * (c.oy + c.h / 2)).toFixed(2)}px, 0) scale(${k.toFixed(4)})`;
  c.el.style.opacity = o.toFixed(3);
}
function landed(on) {                  // the end state: the tagline in the header, or the heading in the hero
  header.classList.toggle('hdr-tag', on);
  if (h1) h1.style.visibility = on ? 'hidden' : '';
  fly?.replaceChildren();
}
function setDock(on, animate) {
  if (!header || on === docked) return;
  docked = on;
  cancelAnimationFrame(flight);
  const text = h1?.textContent.trim().split(/\s+/) ?? [];
  const canFly = animate && !still && hTag && h1 && hTag.offsetWidth > 0 && h1.offsetWidth > 0 &&
                 text.length === (hTag.textContent.trim().split(/\s+/).length);
  if (!canFly) { header.classList.toggle('hdr-docked', on); landed(on); return; }
  const H = wordRects(h1), T = tagRects(true);
  if (!fly) { fly = document.createElement('div'); fly.className = 'hdr-fly'; fly.setAttribute('aria-hidden', 'true'); document.body.append(fly); }
  fly.replaceChildren();
  const words = text.map((w, i) => ({ a: wordCopy(w, h1, getComputedStyle(h1).color), b: wordCopy(w, hTag, getComputedStyle(hTag).color), H: H[i], T: T[i] }));
  header.classList.remove('hdr-tag');
  if (h1) h1.style.visibility = 'hidden';
  header.classList.toggle('hdr-docked', on);   // the logo moves (CSS transition, same timing as the slides)
  const n = words.length, t0 = performance.now();
  const frame = now => {
    const u = clamp((now - t0) / MOVE_MS, 0, 1);
    words.forEach((w, i) => {
      const k = on ? i : n - 1 - i;            // back down: the same flight played backwards
      const e = easeIO(clamp((u - k * FLY_LAG) / (1 - (n - 1) * FLY_LAG), 0, 1));
      const f = on ? e : 1 - e;               // 0: in the heading, 1: in the tagline
      const x = lerp(w.H.left, w.T.left, f), cy = lerp(w.H.top + w.H.height / 2, w.T.top + w.T.height / 2, f), wd = lerp(w.H.width, w.T.width, f);
      const mix = smooth(0.2, 0.8, f);
      place(w.a, x, cy, wd, 1 - mix); place(w.b, x, cy, wd, mix);
    });
    if (u < 1) flight = requestAnimationFrame(frame); else landed(on);
  };
  frame(t0);
}

// ---------------------------------------------------------------- the deck

// Stops: how far the content below the hero is shifted up for each slide. 0 is the hero;
// then each section's top under the header; last, the call to action and footer.
function measure() {
  vh = innerHeight;
  hdr = header?.offsetHeight || 0;
  fit(vh - hdr);
  const shift = -stops[at] || 0;                               // the shift currently applied
  const top = el => el.getBoundingClientRect().top - shift;    // position on screen with no shift
  stops = [0, ...secs.map(s => Math.round(top(s) - hdr))];
  const bottom = Math.round((footer || after).getBoundingClientRect().bottom - shift - vh);
  if (bottom > stops[stops.length - 1] + 2) stops.push(bottom);
}

function show(i, animate = true) {
  at = Math.max(0, Math.min(stops.length - 1, i));
  root.classList.toggle('deck-instant', !animate);
  for (const el of movers) el.style.setProperty('--deck-y', -stops[at] + 'px');
  hero?.style.setProperty('--cover', at > 0 ? '1' : '0');
  setDock(at > 0, animate);
  railPlace(animate);
  navPlace();
  intro?.globe?.(true);                          // drawn while the hero is (or is becoming) visible
  clearTimeout(show.t);
  if (animate) {
    moving = true;
    show.t = setTimeout(() => {
      moving = false; settleUntil = performance.now() + 250;
      if (at > 0) intro?.globe?.(false);         // the hero is covered: stop drawing the globe
    }, MOVE_MS + 30);
  } else {
    moving = false;
    if (at > 0) intro?.globe?.(false);
    requestAnimationFrame(() => requestAnimationFrame(() => root.classList.remove('deck-instant')));
  }
}

// Computers: up and down buttons beside the scroll rail move one slide at a time (John, 18 Dec 2026).
let navUp = null, navDown = null;
function navStart() {
  const nav = document.createElement('div');
  nav.className = 'deck-nav';
  nav.innerHTML = '<button type="button" class="deck-up" aria-label="Previous section" title="Previous section"></button>'
    + '<button type="button" class="deck-down" aria-label="Next section" title="Next section"></button>';
  [navUp, navDown] = nav.querySelectorAll('button');
  navUp.addEventListener('click', () => go(-1));
  navDown.addEventListener('click', () => go(1));
  document.body.append(nav);
}
function navPlace() {
  if (!navUp) return;
  navUp.disabled = at <= 0;
  navDown.disabled = at >= stops.length - 1;
}

function go(dir) {
  if (moving) return;
  const i = at + dir;
  if (i < 0 || i >= stops.length) return;        // the hero is as far up as the page goes
  show(i);
}

function enterDeck() {
  if (deck) return;
  deck = true;
  intro?.lock?.();                               // no way back up to the opening
  base = Math.round(intro?.end?.() ?? 0);
  const off = scrollY - base;                    // a restored scroll position or the scrollbar
  scrollTo({ top: base, behavior: 'instant' });
  root.classList.add('deck');
  settleUntil = performance.now() + 250;          // the rest of the gesture that brought the page here
  measure();
  let i = 0;
  for (let k = 0; k < stops.length; k++) if (Math.abs(stops[k] - off) < Math.abs(stops[i] - off)) i = k;
  show(i, false);
}

// ---------------------------------------------------------------- input

// One finger anywhere moves the page (the map needs two fingers on phones); only lists that
// scroll themselves (search results, the menu) keep their own swipes.
const ownInput = t => t?.closest?.('.home-results, nav');
const scrollsItself = t => t?.closest?.('.home-results, nav');

// Each burst of scrolling moves one slide, and a new burst moves on again straight away, even while the last
// move is still running (John, 20 Dec 2026), so several quick flicks run through several slides. A burst is a run
// of wheel events with no pause longer than BURST_GAP; on a trackpad the coasting that follows a flick belongs to
// the same burst (its steps only shrink), while a fresh flick during the coast is spotted by its steps growing.
const BURST_GAP = 140, MIN_STEP_MS = 160;
let lastDelta = 0, lastStep = 0, lastDir = 0;
function onWheel(e) {
  if (!deck || e.ctrlKey || scrollsItself(e.target)) return;
  e.preventDefault();
  const gap = e.timeStamp - lastWheel; lastWheel = e.timeStamp;
  const d = Math.abs(e.deltaY), dir = Math.sign(e.deltaY);
  const prev = lastDelta; lastDelta = d;
  if (d < 1) return;
  const fresh = gap > BURST_GAP || (dir && dir !== lastDir) || (d > prev * 1.6 + 4 && gap > 25);
  if (performance.now() < settleUntil && !fresh) { settleUntil = performance.now() + 250; return; }  // the gesture that opened the deck
  if (!fresh || e.timeStamp - lastStep < MIN_STEP_MS) return;
  lastStep = e.timeStamp; lastDir = dir;
  const i = at + dir;
  if (i < 0 || i >= stops.length) return;        // the hero is as far up as the page goes
  show(i);
}

let touchY = null;
function onTouchStart(e) { touchY = deck && !ownInput(e.target) && e.touches.length === 1 ? e.touches[0].clientY : null; }
function onTouchMove(e) {
  if (!deck) return;
  if (touchY === null) { if (!ownInput(e.target) && e.cancelable) e.preventDefault(); return; }
  if (e.cancelable) e.preventDefault();
  const dy = touchY - e.touches[0].clientY;
  if (Math.abs(dy) < 8) return;
  touchY = null;
  go(Math.sign(dy));
}

function onKey(e) {
  if (!deck || e.target.closest?.('input, textarea, select, [contenteditable]')) return;
  if (e.key === 'Home') { e.preventDefault(); show(0); return; }
  if (e.key === 'End') { e.preventDefault(); show(stops.length - 1); return; }
  const dir = { ArrowDown: 1, PageDown: 1, ArrowUp: -1, PageUp: -1 }[e.key] ?? (e.key === ' ' ? (e.shiftKey ? -1 : 1) : 0);
  if (!dir) return;
  e.preventDefault();
  go(dir);
}

// Tabbing to a link, or following an in-page link, shows the slide it is on.
function slideOf(el) {
  const i = secs.findIndex(s => s.contains(el));
  if (i >= 0) return i + 1;
  if (hero?.contains(el)) return 0;
  return after?.contains(el) || footer?.contains(el) ? stops.length - 1 : -1;
}
function onFocus(e) {
  if (!deck || e.target === document.body) return;
  const i = slideOf(e.target);
  if (i >= 0 && i !== at) show(i);
}
function onClick(e) {
  const a = e.target.closest?.('a[href^="#"]');
  if (!deck || !a || a.getAttribute('href').length < 2) return;
  const el = document.getElementById(a.getAttribute('href').slice(1));
  const i = el ? slideOf(el) : -1;
  if (i >= 0) { e.preventDefault(); show(i); }
}

// ---------------------------------------------------------------- the scroll rail

// With the opening and the sections moving by script the browser's scrollbar can't show where the visitor
// is (once the hero is reached the page itself no longer scrolls), so it is hidden (html.has-rail, set by
// the inline script at the top of the page) and this rail stands in for it, styled like the scrollbar on
// the other pages: the thumb is the screen's share of the whole front page, opening to footer, and sits
// where the screen is. Click or drag it to move between sections.
let rail = null, thumb = null, railDrag = null;
function railLength() {                         // how far the whole page moves, opening to footer
  if (deck) return base + stops[stops.length - 1];
  const end = intro?.end?.() ?? 0, h = innerHeight - (header?.offsetHeight || 0);
  return end + secs.length * h + (footer?.offsetHeight || 0);   // the sections fill one screen each
}
function railPlace(animate) {
  if (!rail) return;
  const len = Math.max(1, railLength()), pos = deck ? base + stops[at] : scrollY;
  const H = rail.clientHeight, th = Math.max(36, H * innerHeight / (len + innerHeight));
  rail.classList.toggle('glide', !!animate);
  thumb.style.height = th + 'px';
  thumb.style.transform = `translateY(${((H - th) * Math.min(1, Math.max(0, pos / len))).toFixed(1)}px)`;
}
function railTo(clientY) {                       // the section nearest a point on the rail
  if (!deck) return;
  const r = rail.getBoundingClientRect(), f = (clientY - r.top) / r.height;
  const want = f * (base + stops[stops.length - 1]) - base;
  let i = 0;
  for (let k = 0; k < stops.length; k++) if (Math.abs(stops[k] - want) < Math.abs(stops[i] - want)) i = k;
  if (i !== at) show(i);
}
function railStart() {
  rail = document.createElement('div'); rail.className = 'page-rail'; rail.setAttribute('aria-hidden', 'true');
  thumb = document.createElement('div'); thumb.className = 'page-rail-thumb'; rail.append(thumb);
  document.body.append(rail);
  rail.addEventListener('pointerdown', e => {
    if (!deck) return;
    e.preventDefault(); rail.setPointerCapture(e.pointerId); railDrag = e.pointerId; rail.classList.add('held');
    railTo(e.clientY);
  });
  rail.addEventListener('pointermove', e => { if (railDrag === e.pointerId) railTo(e.clientY); });   // the move re-aims mid-flight
  const end = e => { if (railDrag === e.pointerId) { railTo(e.clientY); railDrag = null; rail.classList.remove('held'); } };
  rail.addEventListener('pointerup', end); rail.addEventListener('pointercancel', end);
  addEventListener('scroll', () => { if (!deck) railPlace(false); }, { passive: true });
  addEventListener('resize', () => railPlace(false));
  railPlace(false);
}

// ---------------------------------------------------------------- start

let lastW = innerWidth, lastH = innerHeight, rq = 0;
function relayout() {
  if (!deck || rq) return;
  rq = requestAnimationFrame(() => {
    rq = 0;
    base = Math.round(intro?.end?.() ?? base);
    scrollTo({ top: base, behavior: 'instant' });
    measure(); show(at, false);
  });
}
function onResize() {
  if (innerWidth === lastW && Math.abs(innerHeight - lastH) < 2) return;
  lastW = innerWidth; lastH = innerHeight;
  relayout();
}

// Phones and tablets: the planner and the converter share one screen as two tabs.
const planGrid = document.querySelector('.plan-grid');
planGrid?.querySelectorAll('.plan-tabs [data-tab]').forEach(btn => btn.addEventListener('click', () => {
  planGrid.dataset.show = btn.dataset.tab;
  planGrid.querySelectorAll('.plan-tabs [data-tab]').forEach(b => b.setAttribute('aria-selected', String(b === btn)));
  if (deck) relayout(); else fit(innerHeight - (header?.offsetHeight || 0));
}));

function start() {
  if (!secs.length) return;
  if (still || !intro || freeScroll) {            // no deck: the page scrolls (sections fit, except on phones)
    root.classList.remove('has-rail');            // so the browser's own scrollbar does the job
    const fitOnly = () => fit(innerHeight - (header?.offsetHeight || 0));
    fitOnly(); addEventListener('resize', fitOnly); addEventListener('load', fitOnly);
    // the header docks (logo left, tagline beside it) once the sections cover the hero
    const dockOnScroll = () => setDock(!!after && after.getBoundingClientRect().top <= (header?.offsetHeight || 0) + 1, false);
    addEventListener('scroll', dockOnScroll, { passive: true }); dockOnScroll();
    return;
  }
  fit(innerHeight - (header?.offsetHeight || 0));
  if (root.classList.contains('has-rail')) railStart();
  navStart();
  // the market strip fills in after the first scroll: fit the hero text again straight away, so it
  // doesn't shrink just after the opening move lands (home-intro.js re-aims the tagline at it)
  const strip = hero?.querySelector('.hh-market');
  if (strip && window.ResizeObserver) new ResizeObserver(() => { if (!deck) fitHero(); }).observe(strip);
  // the deck starts as soon as the page reaches the hero, however it got there
  const check = () => { if (!deck && !intro.busy() && scrollY >= intro.end() - 1) enterDeck(); };
  addEventListener('scroll', check, { passive: true });
  document.addEventListener('rf:hero-reached', check);
  requestAnimationFrame(() => requestAnimationFrame(check));
  addEventListener('wheel', onWheel, { passive: false });
  addEventListener('touchstart', onTouchStart, { passive: true });
  addEventListener('touchmove', onTouchMove, { passive: false });
  addEventListener('keydown', onKey);
  addEventListener('resize', onResize);
  addEventListener('focusin', onFocus);
  addEventListener('click', onClick);
  addEventListener('load', relayout);
  document.fonts?.ready.then(relayout);
}

start();
