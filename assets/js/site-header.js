// The site header on every page but the front page: it stays at the top of the screen, slides away
// while the visitor scrolls down and comes back as soon as they scroll up, wherever they are on the
// page. (The front page has its own fixed header: assets/js/home-intro.js and home-sections.js.)
//
// --hdr-shown is the height of the header while it is showing (0 while it is away), so things
// that stick to the top of the screen (the guide's contents, the planner's results) sit below it.
const THRESHOLD = 8;                       // px of scrolling in one direction before the header moves

export function headroom() {
  const header = document.querySelector('header.site');
  if (!header || document.body.classList.contains('home')) return;
  const root = document.documentElement;
  document.body.classList.add('hdr-roams');
  let away = false, anchorY = scrollY, quietUntil = 0;
  const show = h => root.style.setProperty('--hdr-shown', h ? header.offsetHeight + 'px' : '0px');
  const set = a => {
    if (a === away) return;
    away = a;
    header.classList.toggle('hdr-away', a);
    show(!a);
  };
  show(true);
  addEventListener('scroll', () => {
    const y = scrollY, d = y - anchorY;
    if (y <= header.offsetHeight) { set(false); anchorY = y; return; }     // near the top: always there
    if (document.body.classList.contains('nav-open') || performance.now() < quietUntil) { anchorY = y; return; }
    if (d > THRESHOLD) { set(true); anchorY = y; }
    else if (d < -THRESHOLD) { set(false); anchorY = y; }
    else if ((d > 0) === away) anchorY = y;                               // still going the same way
  }, { passive: true });
  addEventListener('resize', () => show(!away));
  header.addEventListener('focusin', () => set(false));                 // tabbing into it brings it back
  // a jump to a place on the page (contents, footnotes) shouldn't be covered by the header coming back
  document.addEventListener('click', e => {
    const a = e.target.closest?.('a[href^="#"]');
    if (a && a.getAttribute('href').length > 1 && !header.contains(a)) { set(true); quietUntil = performance.now() + 800; }
  });
}
