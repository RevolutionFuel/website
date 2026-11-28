// Products page: the public catalogue from the products table (public_visible rows).
import { supabase, esc } from './supabase.js';

const GROUPS = [
  { name: 'Marine and diesel fuels', id: 'fuels' },
  { name: 'Alternative fuels', id: 'alternative' },
  { name: 'Petrol', id: 'petrol' },
  { name: 'Aviation fuels', id: 'aviation' },
  { name: 'Lubricants and greases', id: 'lubricants' },
  { name: 'Fluids and additives', id: 'fluids' },
  { name: 'Services', id: 'services' },
];

// Fuel grades with their own specification pages.
const SPEC_PAGES = {
  'Marine Gas Oil': 'tools/mgo-specifications.html',
  'Auto Gas Oil': 'tools/ago-en590-specifications.html',
  'Ultra Low Sulphur Diesel': 'tools/ulsd-specifications.html',
};

const root = document.getElementById('catalogue');
const status = document.getElementById('status');

async function load() {
  const { data, error } = await supabase
    .from('products')
    .select('name, public_name, public_group, public_family, public_sort')
    .eq('public_visible', true);
  if (error) {
    status.textContent = 'Could not load products. Please try again later.';
    console.error(error);
    return;
  }
  status.textContent = '';
  const label = p => p.public_name || p.name;
  const bySort = (a, b) => (a.public_sort ?? 999) - (b.public_sort ?? 999) || label(a).localeCompare(label(b), 'en-GB', { numeric: true });

  for (const g of GROUPS) {
    const items = data.filter(p => p.public_group === g.name).sort(bySort);
    const section = document.querySelector(`[data-group="${g.id}"] .items`);
    if (!section) continue;
    if (!items.length) { section.closest('section').hidden = true; continue; }

    if (g.id === 'lubricants') {
      const families = new Map();
      for (const p of items) {
        const f = p.public_family || 'Other';
        if (!families.has(f)) families.set(f, []);
        families.get(f).push(p);
      }
      section.innerHTML = [...families].sort(([a], [b]) => a.localeCompare(b)).map(([f, ps]) => `
        <details class="family">
          <summary>${esc(f)} <span class="count">${ps.length}</span></summary>
          <ul>${ps.map(p => `<li>${esc(label(p))}</li>`).join('')}</ul>
        </details>`).join('');
    } else {
      section.innerHTML = `<ul class="product-list">${items.map(p => {
        const spec = SPEC_PAGES[p.name];
        return `<li><span>${esc(label(p))}</span>${spec ? ` <a class="spec-link" href="${spec}">Specifications</a>` : ''}</li>`;
      }).join('')}</ul>`;
    }
  }
}

load();
