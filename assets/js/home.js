// Front page: compact Brent market panel (links to the oil market page).
import { overview, gauge } from './tv.js?v=c7e45487';

document.querySelectorAll('[data-mini]').forEach(t => overview(t, t.dataset.mini, 150));
const g = document.getElementById('miniGauge');
if (g) gauge(g, 290);
