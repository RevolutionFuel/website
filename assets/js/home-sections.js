// Front page: below the hero, every section fills the screen (scaled to fit if need be), and
// the first scroll, swipe or key press of a gesture plays one smooth move to the next section
// (or back), like the move from the opening to the hero. The page never scrolls by itself in
// between; the rest of a trackpad flick is swallowed. Only the footer area scrolls normally.
// If the scrollbar or a link leaves the page between two sections, it moves to the nearer one.
//
// The opening above the hero (logo, globe and the move down to the hero) is handled by
// home-intro.js, which exposes window.rfHomeIntro; this script takes over from the hero down.
const MOVE_MS = 900;
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const intro = () => window.rfHomeIntro;
const after = document.querySelector('.home-after');
const secs = after ? [...after.querySelectorAll(':scope > .home-sec')] : [];

const clamp = (v, a, b) => Math.min(b, Math.max(a, v));

// Stops, top to bottom: [start, end] scroll positions where the page may rest. A section that
// fits the screen has start == end; a taller one can rest anywhere from its top to its foot.
let stops = [], hdr = 0, vh = 0;

// Every section must fit the screen. site.css makes phones compact; if a section's content
// is still taller than the space below the header, scale it down (CSS zoom, via --fit).
function fit(view) {
  for (const s of secs) {
    const wrap = s.querySelector(':scope > .wrap');
    if (!wrap) continue;
    s.style.setProperty('--fit', '1');
    const cs = getComputedStyle(s);
    const pad = parseFloat(cs.paddingTop) + parseFloat(cs.paddingBottom);
    const need = wrap.getBoundingClientRect().height + pad;
    const f = need > view ? Math.max(0.6, Math.floor((view - pad) / (need - pad) * 1000) / 1000) : 1;
    s.style.setProperty('--fit', String(f));
  }
}

function measure() {
  vh = innerHeight;
  hdr = document.querySelector('header.site')?.offsetHeight || 0;
  fit(vh - hdr);
  const view = vh - hdr, max = document.documentElement.scrollHeight - vh;
  const top = el => el.getBoundingClientRect().top + scrollY - hdr;
  const heroEnd = intro()?.end?.() ?? top(document.querySelector('.home-hero'));
  stops = [[heroEnd, heroEnd]];
  secs.forEach(s => { const t = top(s); stops.push([t, Math.max(t, t + s.offsetHeight - view)]); });
  // the call to action and footer below the last section
  const lastEnd = stops[stops.length - 1][1];
  if (max > lastEnd + 2) stops.push([Math.min(max, lastEnd + view), max]);
  stops = stops.map(([a, b]) => [Math.round(clamp(a, 0, max)), Math.round(clamp(b, 0, max))]);
}
const inPaged = () => stops.length && scrollY >= stops[0][0] - 2;
function current() {             // index of the stop the page is at or just past
  let i = 0;
  for (let k = 0; k < stops.length; k++) if (scrollY >= stops[k][0] - 2) i = k;
  return i;
}

// The move itself is the browser's own smooth scroll: it runs on the graphics thread, so it
// stays smooth even while the page is busy (a scroll driven frame by frame from script juddered).
let anim = null, settleUntil = 0, lastWheel = 0;
function moveTo(y) {
  y = Math.round(y);
  if (Math.abs(y - scrollY) < 2) return;
  const done = () => {
    if (anim !== token) return;
    anim = null; settleUntil = performance.now() + 250;
  };
  const token = {};
  anim = token;
  addEventListener('scrollend', done, { once: true });
  setTimeout(done, MOVE_MS + 600);                 // browsers without scrollend
  scrollTo({ top: y, behavior: 'smooth' });
}

// Only the footer area at the very end scrolls natively; everywhere else every gesture is a move.
const freeHere = () => { const [a, b] = stops[current()]; return b > a + 2; };
// Maps, fields and menus keep their own touch and wheel handling.
const ownInput = t => t?.closest?.('.loc-map, .leaflet-container, input, textarea, select, .home-results, nav');

// One gesture: down (+1) or up (-1). Returns true if it moved the page (so the browser's own
// scroll should be cancelled), false if the page is in the footer area and can scroll natively.
function gesture(dir) {
  const i = current(), [a, b] = stops[i];
  if (dir > 0) {
    if (scrollY < b - 2) return false;                 // more of this section below: scroll normally
    if (i + 1 < stops.length) moveTo(stops[i + 1][0]);
    return true;
  }
  if (scrollY > a + 2) return false;                   // more of this section above
  if (i === 0) return false;                           // at the hero: home-intro.js takes it from here
  moveTo(stops[i - 1][1]);
  return true;
}

function onWheel(e) {
  if (e.defaultPrevented || e.ctrlKey || intro()?.busy?.()) return;
  const gap = e.timeStamp - lastWheel; lastWheel = e.timeStamp;
  if (!inPaged() || !e.deltaY) return;
  const free = freeHere();
  if (anim) { e.preventDefault(); return; }
  // the rest of a trackpad flick after a move: swallow it rather than moving again
  if (performance.now() < settleUntil && gap < 200) {
    settleUntil = performance.now() + 250; e.preventDefault(); return;
  }
  // the first wheel event of a gesture starts the move; the page itself never scrolls
  if (gesture(Math.sign(e.deltaY)) || !free) e.preventDefault();
}

// Touch: the page never follows the finger; a swipe of a few pixels starts the move.
let touchY = null, touchFree = false;
function onTouchStart(e) {
  touchY = ownInput(e.target) || e.touches.length > 1 ? null : e.touches[0].clientY;
  touchFree = stops.length ? freeHere() : true;
}
function onTouchMove(e) {
  if (!inPaged() || intro()?.busy?.() || e.defaultPrevented) return;
  if (anim) { e.preventDefault(); return; }
  if (touchY === null) return;
  const dy = touchY - e.touches[0].clientY;
  if (!touchFree) e.preventDefault();
  if (Math.abs(dy) < 8) return;
  if (gesture(Math.sign(dy))) { e.preventDefault(); touchY = null; }
}

function onKey(e) {
  if (e.target.closest?.('input, textarea, select, [contenteditable]') || !inPaged()) return;
  const down = ['ArrowDown', 'PageDown'].includes(e.key) || (e.key === ' ' && !e.shiftKey);
  const up = ['ArrowUp', 'PageUp'].includes(e.key) || (e.key === ' ' && e.shiftKey);
  if (!down && !up) return;
  if (anim) { e.preventDefault(); return; }
  if (gesture(down ? 1 : -1) || !freeHere()) e.preventDefault();
}

// After any scroll comes to rest (a flick in a tall section, the scrollbar, a link),
// make sure the page is not left between two sections.
let restTimer = 0;
function onScroll() {
  if (anim) return;
  clearTimeout(restTimer);
  restTimer = setTimeout(() => {
    if (anim || !inPaged() || intro()?.busy?.()) return;
    const i = current(), [, b] = stops[i];
    if (scrollY <= b + 2 || i + 1 >= stops.length) return;
    const next = stops[i + 1][0];
    moveTo(scrollY - b < next - scrollY ? b : next);
  }, 140);
}

// Phones: the planner and the converter share one screen as two tabs.
const planGrid = document.querySelector('.plan-grid');
planGrid?.querySelectorAll('.plan-tabs [data-tab]').forEach(btn => btn.addEventListener('click', () => {
  planGrid.dataset.show = btn.dataset.tab;
  planGrid.querySelectorAll('.plan-tabs [data-tab]').forEach(b => b.setAttribute('aria-selected', String(b === btn)));
  queueMeasure();
}));

let mq = 0, lastW = innerWidth, lastH = innerHeight;
function queueMeasure() { if (!mq) mq = requestAnimationFrame(() => { mq = 0; measure(); }); }
// Phones resize the screen as the address bar slides away; re-measuring then would shift the
// stops mid-move. Only a real change (width, rotation, a big height change) re-measures.
function onResize() {
  if (innerWidth === lastW && Math.abs(innerHeight - lastH) < 160) return;
  lastW = innerWidth; lastH = innerHeight; queueMeasure();
}

function start() {
  if (!secs.length) return;
  if (still || !window.rfHomeIntro) {            // no paging, but sections still made to fit
    const fitOnly = () => fit(innerHeight - (document.querySelector('header.site')?.offsetHeight || 0));
    fitOnly(); addEventListener('resize', fitOnly); addEventListener('load', fitOnly);
    return;
  }
  measure();
  addEventListener('resize', onResize);
  addEventListener('load', queueMeasure);
  document.fonts?.ready.then(queueMeasure);
  if ('ResizeObserver' in window) new ResizeObserver(queueMeasure).observe(after);
  addEventListener('wheel', onWheel, { passive: false });
  addEventListener('touchstart', onTouchStart, { passive: true });
  addEventListener('touchmove', onTouchMove, { passive: false });
  addEventListener('keydown', onKey);
  addEventListener('scroll', onScroll, { passive: true });
}

start();
