// Fuel price converter: any currency and unit (per litre, gallon, m³, barrel,
// tonne) into every other, using density for volume ↔ weight and daily
// mid-market reference rates from Frankfurter (api.frankfurter.dev, blended
// central bank rates; free for commercial use, attribution optional).

import { VOLUME_UNITS } from './units.js?v=c3e4d58d';

const CURRENCIES = [            // display order agreed with Revolution Fuel
  { code: 'USD', name: 'US dollars', symbol: '$', dp: 2 },
  { code: 'EUR', name: 'Euros', symbol: '€', dp: 2 },
  { code: 'GBP', name: 'Pounds sterling', symbol: '£', dp: 2 },
  { code: 'CAD', name: 'Canadian dollars', symbol: 'C$', dp: 2 },
  { code: 'AUD', name: 'Australian dollars', symbol: 'A$', dp: 2 },
  { code: 'NZD', name: 'New Zealand dollars', symbol: 'NZ$', dp: 2 },
  { code: 'JPY', name: 'Japanese yen', symbol: '¥', dp: 0 },
];

// Price units: how many litres (at 15 °C) or kilograms one unit is.
const PRICE_UNITS = {
  L:   { label: 'per litre', litres: VOLUME_UNITS.L.litres },
  usg: { label: 'per US gallon', litres: VOLUME_UNITS.usg.litres },
  ig:  { label: 'per imperial gallon', litres: VOLUME_UNITS.ig.litres },
  m3:  { label: 'per m³', litres: VOLUME_UNITS.m3.litres },
  bbl: { label: 'per barrel', litres: VOLUME_UNITS.bbl.litres },
  mt:  { label: 'per metric tonne', kg: 1000 },
};

const $ = id => document.getElementById('p-' + id);   // ids are prefixed on the combined converter page
const els = {
  price: $('price'), currency: $('currency'), unit: $('unit'), density: $('density'),
  answer: $('answer'), matrix: $('matrix'), rates: $('rates'), rateNote: $('rateNote'), error: $('error'), reset: $('resetRates'),
};

// rates[code] = units of that currency per 1 USD
let rates = { USD: 1 };
let ratesDate = null;
let refRates = null;   // the loaded reference rates, for 'restore'

els.currency.innerHTML = CURRENCIES.map(c => `<option value="${c.code}">${c.code} · ${c.name}</option>`).join('');
els.unit.innerHTML = Object.entries(PRICE_UNITS).map(([k, u]) => `<option value="${k}">${u.label}</option>`).join('');
els.currency.value = 'EUR';
els.unit.value = 'L';

const fmt = (n, dp) => Number.isFinite(n)
  ? n.toLocaleString('en-GB', { minimumFractionDigits: dp, maximumFractionDigits: dp }) : '–';

// Decimal places: small unit prices need more precision.
function dpFor(cur, unitKey, value) {
  if (cur.code === 'JPY') return value < 100 ? 2 : 0;
  return value < 10 ? 4 : 2;
}

function renderRates() {
  els.rates.innerHTML = CURRENCIES.filter(c => c.code !== 'USD').map(c => `
    <tr><th scope="row">${c.code} <span class="hint">${c.name}</span></th>
      <td><input type="number" step="any" min="0" inputmode="decimal" data-code="${c.code}" value="${rates[c.code] ?? ''}" aria-label="${c.code} per 1 US dollar"></td></tr>`).join('');
  els.rates.querySelectorAll('input').forEach(inp => inp.addEventListener('input', () => {
    const v = parseFloat(inp.value);
    if (Number.isFinite(v) && v > 0) {
      rates[inp.dataset.code] = v;
      els.reset.hidden = !refRates;
      setRateNote(true);
      calculate();
    }
  }));
}

function setRateNote(custom) {
  if (custom) { els.rateNote.textContent = 'Using your own exchange rates.'; return; }
  const when = new Date(ratesDate).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' });
  els.rateNote.textContent = `Mid-market rates from central bank data, updated each working day. Rates for ${when}.`;
}

els.reset.addEventListener('click', () => {
  rates = { ...refRates };
  els.reset.hidden = true;
  setRateNote(false);
  renderRates();
  calculate();
});

async function loadRates() {
  els.rateNote.textContent = 'Loading exchange rates…';
  try {
    const codes = CURRENCIES.filter(c => c.code !== 'USD').map(c => c.code.toLowerCase()).join(',');
    const res = await fetch(`https://api.frankfurter.dev/v2/rates?base=usd&quotes=${codes}`);
    if (!res.ok) throw new Error(res.status);
    const data = await res.json();
    for (const row of data) rates[row.quote] = row.rate;
    ratesDate = data[0]?.date;
    const missing = CURRENCIES.filter(c => !rates[c.code]);
    if (missing.length) throw new Error('missing ' + missing.map(c => c.code).join(', '));
    refRates = { ...rates };
    setRateNote(false);
  } catch (e) {
    console.error(e);
    els.rateNote.textContent = 'Exchange rates could not be loaded. Open "Use your own exchange rates" to convert between currencies.';
    document.querySelector('.rates-edit').open = true;
  }
  renderRates();
  calculate();
}

function calculate() {
  els.error.textContent = '';
  const price = parseFloat(els.price.value);
  const rho = parseFloat(els.density.value);
  const from = CURRENCIES.find(c => c.code === els.currency.value);
  const unit = PRICE_UNITS[els.unit.value];
  if (!Number.isFinite(price) || price < 0) return fail('Enter a price.');
  if (!Number.isFinite(rho) || rho < 600 || rho > 1100) return fail('Enter a density at 15 °C between 600 and 1,100 kg/m³.');
  if (!rates[from.code]) return fail(`Enter an exchange rate for ${from.code}.`);

  // Normalise to US dollars per litre at 15 °C. Tonnes are weight in air (density less 1.1 kg/m³), the bunkering
  // norm and the same basis as the quantity converter and the voyage planner (audit, 20 Dec 2026).
  const rhoAir = rho - 1.1;
  const litresPerUnit = unit.litres ?? (unit.kg / rhoAir) * 1000;
  const usdPerLitre = price / rates[from.code] / litresPerUnit;

  const cols = CURRENCIES.filter(c => rates[c.code]);
  const head = `<tr><th></th>${cols.map(c => `<th scope="col">${c.code}</th>`).join('')}</tr>`;
  const rows = Object.entries(PRICE_UNITS).map(([key, u]) => {
    const l = u.litres ?? (u.kg / rhoAir) * 1000;
    const cells = cols.map(c => {
      const v = usdPerLitre * l * rates[c.code];
      const isInput = c.code === from.code && u === unit;
      return `<td${isInput ? ' class="is-input"' : ''}>${c.symbol}${fmt(v, dpFor(c, key, v))}</td>`;
    }).join('');
    return `<tr><th scope="row">${u.label}</th>${cells}</tr>`;
  }).join('');
  els.matrix.innerHTML = `<div class="matrix-wrap"><table class="results matrix"><thead>${head}</thead><tbody>${rows}</tbody></table></div>`;

  // Headline: USD and EUR per litre, US gallon and tonne, so a price quoted in
  // one of these can be compared at a glance. The entered price is marked, not repeated.
  const HEAD_UNITS = ['L', 'usg', 'mt'];
  const HEAD_CURS = ['USD', 'EUR'];
  const cell = (code, u) => {
    if (code === from.code && u === els.unit.value) return '<td class="entered">your price</td>';
    const cur = CURRENCIES.find(x => x.code === code);
    const pu = PRICE_UNITS[u];
    const v = usdPerLitre * (pu.litres ?? (pu.kg / rho) * 1000) * rates[code];
    return `<td>${cur.symbol}${fmt(v, dpFor(cur, u, v))}</td>`;
  };
  els.answer.innerHTML = `
    <p class="answer-from">${from.symbol}${fmt(price, Math.max(from.dp, (els.price.value.split('.')[1] || '').length))} ${from.code} ${unit.label} is:</p>
    <table class="answer-grid">
      <thead><tr><th></th>${HEAD_CURS.map(c => `<th scope="col">${c}</th>`).join('')}</tr></thead>
      <tbody>${HEAD_UNITS.map(u => `<tr><th scope="row">${PRICE_UNITS[u].label}</th>${HEAD_CURS.map(c => cell(c, u)).join('')}</tr>`).join('')}</tbody>
    </table>`;
}

function fail(msg) {
  els.error.textContent = msg;
  els.answer.innerHTML = '';
  els.matrix.innerHTML = '';
}

for (const el of [els.price, els.currency, els.unit, els.density]) {
  el.addEventListener('input', calculate);
  el.addEventListener('change', calculate);
}
renderRates();
loadRates();
export const PRICE = true;
