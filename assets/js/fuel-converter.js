// Fuel quantity converter: volume ↔ volume, volume ↔ mass, API gravity ↔ density,
// with temperature correction to 15 °C.
//
// Volume correction uses the ASTM D1250-80 / API MPMS 11.1 Table 54B
// (generalised products) formulas. Results are approximate: commercial
// quantities are settled on the tables named in the supply contract.

const WATER_60F = 999.016; // kg/m³, density of water at 60 °F, for SG ↔ density

const VOLUME_UNITS = {           // litres per unit
  L:   { label: 'Litres', litres: 1 },
  m3:  { label: 'Cubic metres (m³)', litres: 1000 },
  usg: { label: 'US gallons', litres: 3.785411784 },
  ig:  { label: 'Imperial gallons', litres: 4.54609 },
  bbl: { label: 'Barrels (US, 42 USG)', litres: 158.987294928 },
};
const MASS_UNITS = {             // kilograms per unit
  mt: { label: 'Metric tonnes', kg: 1000 },
  kg: { label: 'Kilograms', kg: 1 },
  lt: { label: 'Long tons', kg: 1016.0469088 },
  st: { label: 'Short tons', kg: 907.18474 },
};

// Table 54B thermal expansion coefficient at 15 °C for a density in kg/m³.
function alpha15(rho) {
  if (rho < 770.5) return 346.4228 / rho ** 2 + 0.4388 / rho;     // gasolines
  if (rho < 787.5) return -0.00336312 + 2680.3206 / rho ** 2;     // transition zone
  if (rho < 839.0) return 594.5418 / rho ** 2;                    // jet fuels, kerosenes
  return 186.9696 / rho ** 2 + 0.4862 / rho;                      // fuel oils, diesel, gasoil
}

// Volume correction factor: converts a volume at t °C to its volume at 15 °C.
export function vcf(rho15, tC) {
  const a = alpha15(rho15);
  const dt = tC - 15;
  return Math.exp(-a * dt * (1 + 0.8 * a * dt));
}

export const apiFromDensity = rho => 141.5 / (rho / WATER_60F) - 131.5;
export const densityFromApi = api => (141.5 / (api + 131.5)) * WATER_60F;

// ---------- UI ----------
const $ = id => document.getElementById(id);
const fmt = (n, dp = 2) => Number.isFinite(n)
  ? n.toLocaleString('en-GB', { minimumFractionDigits: dp, maximumFractionDigits: dp }) : '–';

const els = {
  qty: $('qty'), unit: $('unit'), density: $('density'), api: $('api'), sg: $('sg'),
  temp: $('temp'), tempUnit: $('tempUnit'), air: $('air'),
  out: $('results'), notes: $('notes'), error: $('error'),
};

// Populate the unit dropdown.
els.unit.innerHTML =
  '<optgroup label="Volume">' + Object.entries(VOLUME_UNITS).map(([k, u]) => `<option value="${k}">${u.label}</option>`).join('') + '</optgroup>' +
  '<optgroup label="Weight">' + Object.entries(MASS_UNITS).map(([k, u]) => `<option value="${k}">${u.label}</option>`).join('') + '</optgroup>';
els.unit.value = 'L';

function syncFromDensity() {
  const rho = parseFloat(els.density.value);
  if (!Number.isFinite(rho)) return;
  els.api.value = apiFromDensity(rho).toFixed(1);
  els.sg.value = (rho / WATER_60F).toFixed(4);
}
function syncFromApi() {
  const api = parseFloat(els.api.value);
  if (!Number.isFinite(api)) return;
  const rho = densityFromApi(api);
  els.density.value = rho.toFixed(1);
  els.sg.value = (rho / WATER_60F).toFixed(4);
}
function syncFromSg() {
  const sg = parseFloat(els.sg.value);
  if (!Number.isFinite(sg)) return;
  const rho = sg * WATER_60F;
  els.density.value = rho.toFixed(1);
  els.api.value = apiFromDensity(rho).toFixed(1);
}

function tempC() {
  const t = parseFloat(els.temp.value);
  return els.tempUnit.value === 'F' ? (t - 32) * 5 / 9 : t;
}

function calculate() {
  els.error.textContent = '';
  const qty = parseFloat(els.qty.value);
  const rho = parseFloat(els.density.value);
  const t = tempC();
  if (!Number.isFinite(qty) || qty < 0) return show('Enter a quantity.');
  if (!Number.isFinite(rho) || rho < 600 || rho > 1100) return show('Enter a density at 15 °C between 600 and 1,100 kg/m³ (or an API gravity).');
  if (!Number.isFinite(t) || t < -20 || t > 100) return show('Enter a fuel temperature between −20 and 100 °C.');

  const factor = vcf(rho, t);
  const massDensity = els.air.checked ? rho - 1.1 : rho;   // kg per m³ at 15 °C

  let litresObs, litres15, kg;
  const u = els.unit.value;
  if (VOLUME_UNITS[u]) {
    litresObs = qty * VOLUME_UNITS[u].litres;
    litres15 = litresObs * factor;
    kg = (litres15 / 1000) * massDensity;
  } else {
    kg = qty * MASS_UNITS[u].kg;
    litres15 = (kg / massDensity) * 1000;
    litresObs = litres15 / factor;
  }

  const tLabel = els.tempUnit.value === 'F' ? `${els.temp.value} °F` : `${els.temp.value} °C`;
  const volRows = Object.values(VOLUME_UNITS).map(v =>
    `<tr><th scope="row">${v.label}</th><td>${fmt(litresObs / v.litres, v.litres >= 100 ? 3 : 0)}</td><td>${fmt(litres15 / v.litres, v.litres >= 100 ? 3 : 0)}</td></tr>`).join('');
  const massRows = Object.values(MASS_UNITS).map(m =>
    `<tr><th scope="row">${m.label}</th><td colspan="2">${fmt(kg / m.kg, m.kg >= 900 ? 3 : 0)}</td></tr>`).join('');

  els.out.innerHTML = `
    <table class="results">
      <thead><tr><th>Volume</th><th>At ${tLabel}</th><th>At 15 °C (standard)</th></tr></thead>
      <tbody>${volRows}</tbody>
      <thead><tr><th>Weight ${els.air.checked ? '(in air)' : '(in vacuum)'}</th><th colspan="2"></th></tr></thead>
      <tbody>${massRows}</tbody>
    </table>`;
  els.notes.innerHTML = `
    Density at 15 °C <strong>${fmt(rho, 1)} kg/m³</strong> ·
    API gravity <strong>${fmt(apiFromDensity(rho), 1)}°</strong> ·
    Volume correction factor to 15 °C <strong>${factor.toFixed(5)}</strong>`;
}

function show(msg) {
  els.error.textContent = msg;
  els.out.innerHTML = '';
  els.notes.innerHTML = '';
}

els.density.addEventListener('input', () => { syncFromDensity(); calculate(); });
els.api.addEventListener('input', () => { syncFromApi(); calculate(); });
els.sg.addEventListener('input', () => { syncFromSg(); calculate(); });
for (const el of [els.qty, els.unit, els.temp, els.tempUnit, els.air]) {
  el.addEventListener('input', calculate);
  el.addEventListener('change', calculate);
}
els.tempUnit.addEventListener('change', () => {
  // Convert the number shown so the physical temperature stays the same.
  const t = parseFloat(els.temp.value);
  if (Number.isFinite(t)) els.temp.value = els.tempUnit.value === 'F' ? (t * 9 / 5 + 32).toFixed(1) : ((t - 32) * 5 / 9).toFixed(1);
  calculate();
});

syncFromDensity();
calculate();
