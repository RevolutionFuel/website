import { supabase, esc } from './supabase.js?v=db21f6e7';

const table = document.getElementById('ports');
const search = document.getElementById('search');
const countrySelect = document.getElementById('country');
const status = document.getElementById('status');

let ports = [];

// One brand map pin per location type; unknown types fall back to the Port pin.
const PIN_DIR = 'brand/03_Brand_pack/map-pins/';
const PINS = { 'Port': 'pin-port.svg', 'Marina': 'pin-marina.svg', 'Anchorage': 'pin-anchorage.svg',
               'Shipyard': 'pin-shipyard.svg', 'Fuel Dock': 'pin-fuel-dock.svg' };
const pinFor = type => PIN_DIR + (PINS[type] || PINS['Port']);

async function load() {
  const { data, error } = await supabase
    .from('ports')
    .select('id, name, slug, location_type, city, latitude, longitude, public_visibility, is_current, countries(name, public_hidden)')
    .eq('is_current', true)
    .order('name');

  if (error) {
    status.textContent = 'Could not load ports. Please try again later.';
    console.error(error);
    return;
  }

  // Visibility rules from the database handover: hide a port if it is
  // marked hidden, or if its country is hidden.
  ports = data.filter(p => p.public_visibility !== 'hidden' && !p.countries?.public_hidden);

  const countries = [...new Set(ports.map(p => p.countries?.name).filter(Boolean))].sort();
  countrySelect.innerHTML = '<option value="">All countries</option>' +
    countries.map(c => `<option>${esc(c)}</option>`).join('');

  render();
}

function render() {
  const q = search.value.trim().toLowerCase();
  const country = countrySelect.value;
  const shown = ports.filter(p =>
    (!country || p.countries?.name === country) &&
    (!q || p.name.toLowerCase().includes(q) || (p.city || '').toLowerCase().includes(q)));

  status.textContent = `${shown.length} of ${ports.length} locations`;

  table.innerHTML = shown.map(p => {
    const map = p.latitude != null
      ? `<a href="https://www.google.com/maps?q=${p.latitude},${p.longitude}" target="_blank" rel="noopener">Map</a>`
      : '';
    return `<tr>
      <td>${esc(p.name)}</td>
      <td><span class="type"><img src="${pinFor(p.location_type)}" alt="" width="20" height="26">${esc(p.location_type)}</span></td>
      <td>${esc(p.city)}</td>
      <td>${esc(p.countries?.name)}</td>
      <td>${map}</td>
    </tr>`;
  }).join('');
}

search.addEventListener('input', render);
countrySelect.addEventListener('change', render);
load();
