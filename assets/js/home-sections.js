// Front page: each section fills the screen and, as you scroll, the next one slides up over it
// while it drifts back and dims a little (the same move as the hero; see site.css,
// "Full-screen sections").
//
// Each section is position: sticky. A section taller than the screen sticks only once its
// foot reaches the bottom of the screen (a negative top), so nothing is ever hidden before
// it has been read. This script sets that top, and --cover (0 to 1: how much of the section
// the next one has covered) for the dimming and drift. It only reads layout on resize, and
// only writes two custom properties per section on scroll.
const still = matchMedia('(prefers-reduced-motion: reduce)');
const after = document.querySelector('.home-after');
const secs = after ? [...after.children].filter(el => el.matches('.home-sec')) : [];

let vh = 0, hdr = 0, raf = 0;

function layout() {
  vh = innerHeight;
  hdr = document.querySelector('header.site')?.offsetHeight || 0;
  for (const s of secs) s.style.top = Math.min(hdr, vh - s.offsetHeight) + 'px';
  update();
}

function update() {
  raf = 0;
  const span = Math.max(1, vh - hdr);
  secs.forEach((s, i) => {
    const next = s.nextElementSibling;
    if (!next) return;
    const cover = Math.min(1, Math.max(0, (vh - next.getBoundingClientRect().top) / span));
    s.style.setProperty('--cover', cover.toFixed(3));
  });
}

function start() {
  if (!secs.length || still.matches) return;
  document.documentElement.classList.add('home-stack');
  layout();
  addEventListener('scroll', () => { if (!raf) raf = requestAnimationFrame(update); }, { passive: true });
  addEventListener('resize', layout);
  // sections change height as maps, prices and fonts load
  if ('ResizeObserver' in window) { const ro = new ResizeObserver(layout); secs.forEach(s => ro.observe(s)); }
}

start();
