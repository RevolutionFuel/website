// Oil market page: Brent chart with range buttons, change tiles and rating gauge.
import { overview, gauge } from './tv.js?v=3e9aaf9e';

const chart = document.getElementById('brentChart');
const show = key => overview(chart, key, 420);
document.querySelectorAll('input[name="range"]').forEach(r =>
  r.addEventListener('change', () => r.checked && show(r.value)));
show(document.querySelector('input[name="range"]:checked').value);

document.querySelectorAll('[data-tile]').forEach(t => overview(t, t.dataset.tile, 185));
gauge(document.getElementById('brentGauge'), 400);
