// Fuel price converter: any currency and unit (per litre, gallon, m³, barrel,
// tonne) into every other, using density for volume ↔ weight and daily
// mid-market reference rates from Frankfurter (api.frankfurter.dev).

import { VOLUME_UNITS } from './units.js';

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

const $ = id => document.getElementById(id);
const els = {
  price: $('price'), currency: $('currency'), unit: $('unit'), density: $('density'),
  answer: $('answer'), matrix: $('matrix'), rates: $('rates'), rateNote: $('rateNote'), error: $('error'),
};

// rates[code] = units of that currency per 1 USD
let rates = { USD: 1 };
let ratesDate = null;

els.currency.innerHTML = CURRENCIES.map(c => `<option value="${c.code}">${c.code} · ${c.name}</option>`).join('');
els.unit.innerHTML = Object.entries(PRICE_UNITS).map(([k, u]) => `<option value="${k}">${u.label}</option>`).join('');
els.currency.value = 'USD';
els.unit.value = 'mt';

const fmt = (n, dp) => Number.isFinite(n)
  ? n.toLocaleString('en-GB', { minimumFractionDigits: dp, maximumFractionDigits: dp }) : '–';

// Decimal places: small unit prices need more precision.
function dpFor(cur, unitKey, value) {
  if (cur.code === 'JPY') return value < 100 ? 2 : 0;
  return value < 10 ? 4 : 2;
}

function renderRates() {
  els.rates.innerHTML = CURRENCIES.filter(c => c.code !== 'USD').map(c => `
    <label>1 USD = <input type="number" step="any" data-code="${c.code}" value="${rates[c.code] ?? ''}"> ${c.code}</label>`).join('');
  els.rates.querySelectorAll('input').forEach(inp => inp.addEventListener('input', () => {
    const v = parseFloat(inp.value);
    if (Number.isFinite(v) && v > 0) { rates[inp.dataset.code] = v; els.rateNote.textContent = 'Using your own rates. Reload the page to restore the reference rates.'; calculate(); }
  }));
}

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
    els.rateNote.innerHTML = `Mid-market reference rates for ${new Date(ratesDate).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' })}, from central bank data via <a href="https://frankfurter.dev" target="_blank" rel="noopener">Frankfurter</a>. Rates update once each working day. You can overwrite them with your own.`;
  } catch (e) {
    console.error(e);
    els.rateNote.textContent = 'Exchange rates could not be loaded. Enter rates below to convert between currencies.';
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

  // Normalise to US dollars per litre at 15 °C.
  const litresPerUnit = unit.litres ?? (unit.kg / rho) * 1000;
  const usdPerLitre = price / rates[from.code] / litresPerUnit;

  const cols = CURRENCIES.filter(c => rates[c.code]);
  const head = `<tr><th></th>${cols.map(c => `<th scope="col">${c.code}</th>`).join('')}</tr>`;
  const rows = Object.entries(PRICE_UNITS).map(([key, u]) => {
    const l = u.litres ?? (u.kg / rho) * 1000;
    const cells = cols.map(c => {
      const v = usdPerLitre * l * rates[c.code];
      const isInput = c.code === from.code && u === unit;
      return `<td${isInput ? ' class="is-input"' : ''}>${c.symbol}${fmt(v, dpFor(c, key, v))}</td>`;
    }).join('');
    return `<tr><th scope="row">${u.label}</th>${cells}</tr>`;
  }).join('');
  els.matrix.innerHTML = `<div class="matrix-wrap"><table class="results matrix"><thead>${head}</thead><tbody>${rows}</tbody></table></div>`;

  // Headline: the common ways a yacht fuel price is quoted, skipping the one entered.
  const QUOTES = [['USD', 'mt'], ['EUR', 'L'], ['GBP', 'L'], ['USD', 'usg']];
  const parts = QUOTES.filter(([c, u]) => !(c === from.code && u === els.unit.value)).slice(0, 2).map(([c, u]) => {
    const cur = CURRENCIES.find(x => x.code === c);
    const pu = PRICE_UNITS[u];
    const v = usdPerLitre * (pu.litres ?? (pu.kg / rho) * 1000) * rates[c];
    return `<strong>${cur.symbol}${fmt(v, dpFor(cur, u, v))} ${pu.label}</strong>`;
  });
  els.answer.innerHTML = `${from.symbol}${fmt(price, dpFor(from, els.unit.value, price))} ${unit.label} =<br>${parts.join('<br>')}`;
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
