// Fuel converter page: quantity and price converters in two tabs.
import { QUANTITY } from './fuel-converter.js?v=01826480';
import { PRICE } from './price-converter.js?v=77f3d5d6';

const tabs = [...document.querySelectorAll('[role="tab"]')];
function select(name, focus) {
  tabs.forEach(t => {
    const on = t.getAttribute('aria-controls') === name;
    t.setAttribute('aria-selected', on);
    t.tabIndex = on ? 0 : -1;
    document.getElementById(t.getAttribute('aria-controls')).hidden = !on;
    if (on && focus) t.focus();
  });
}
tabs.forEach((t, i) => {
  t.addEventListener('click', () => {
    const name = t.getAttribute('aria-controls');
    select(name);
    history.replaceState(null, '', `#${name}`);
  });
  t.addEventListener('keydown', e => {
    const d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
    if (!d) return;
    const next = tabs[(i + d + tabs.length) % tabs.length];
    next.click(); next.focus();
  });
});
document.querySelectorAll('[data-tab]').forEach(a => a.addEventListener('click', e => {
  e.preventDefault();
  document.getElementById(`tab-${a.dataset.tab}`).click();
  window.scrollTo({ top: document.querySelector('.tabs').offsetTop - 10 });
}));
const start = location.hash.slice(1);
if (start === 'price' || start === 'quantity') select(start);
void QUANTITY; void PRICE;
