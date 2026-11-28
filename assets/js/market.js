// Brent crude oil market page: TradingView widgets (free, delayed/indicative data),
// styled with the brand colour tokens.
const SRC = 'https://s3.tradingview.com/external-embedding/embed-widget-symbol-overview.js';
const SYMBOL = 'TVC:UKOIL';
const css = getComputedStyle(document.documentElement);
const tok = (name, fallback) => (css.getPropertyValue(name).trim() || fallback);
const PURPLE = tok('--rf-purple', '#1F064F');
const FONT = getComputedStyle(document.body).fontFamily;

// Range key -> [widget date range, bar interval]
const RANGES = {
  '1D': ['1d', '15'], '5D': ['5d', '30'], '1M': ['1m', '60'], '12M': ['12m', '1D'], 'ALL': ['all', '1M'],
};

function hexToRgba(hex, a) {
  const h = hex.replace('#', '');
  const n = parseInt(h.length === 3 ? h.split('').map(c => c + c).join('') : h, 16);
  return `rgba(${(n >> 16) & 255}, ${(n >> 8) & 255}, ${n & 255}, ${a})`;
}

function embed(host, key, height) {
  const [range, interval] = RANGES[key];
  host.innerHTML = '';
  const box = document.createElement('div');
  box.className = 'tradingview-widget-container';
  const inner = document.createElement('div');
  inner.className = 'tradingview-widget-container__widget';
  box.appendChild(inner);
  const s = document.createElement('script');
  s.src = SRC; s.async = true;
  s.textContent = JSON.stringify({
    symbols: [['Brent crude oil', `${SYMBOL}|${key}`]],
    dateRanges: [`${range}|${interval}`],
    hideDateRanges: true, hideMarketStatus: false, hideSymbolLogo: true,
    chartOnly: false, noTimeScale: height < 200, scalePosition: height < 200 ? 'no' : 'right',
    width: '100%', height, locale: 'en', colorTheme: 'light', isTransparent: true,
    chartType: 'area', lineWidth: 2, lineColor: PURPLE,
    topColor: hexToRgba(PURPLE, 0.22), bottomColor: hexToRgba(PURPLE, 0),
    gridLineColor: hexToRgba(PURPLE, 0.06), fontFamily: FONT, fontSize: '11',
    changeMode: 'price-and-percent', showVolume: false, showMA: false, valuesTracking: '1',
  });
  box.appendChild(s);
  host.appendChild(box);
}

// Main chart with range buttons.
const chart = document.getElementById('brentChart');
const show = key => embed(chart, key, 420);
document.querySelectorAll('input[name="range"]').forEach(r =>
  r.addEventListener('change', () => r.checked && show(r.value)));
show(document.querySelector('input[name="range"]:checked').value);

// Change tiles.
document.querySelectorAll('[data-tile]').forEach(t => embed(t, t.dataset.tile, 185));

// Technical rating gauge (daily). Our page can't read it, so the key beside it explains it.
const gauge = document.getElementById('brentGauge');
if (gauge) {
  const box = document.createElement('div');
  box.className = 'tradingview-widget-container';
  const inner = document.createElement('div');
  inner.className = 'tradingview-widget-container__widget';
  box.appendChild(inner);
  const s = document.createElement('script');
  s.src = 'https://s3.tradingview.com/external-embedding/embed-widget-technical-analysis.js';
  s.async = true;
  s.textContent = JSON.stringify({
    interval: '1D', width: '100%', height: 400, isTransparent: true, symbol: 'FX:UKOIL', // TVC:UKOIL isn't licensed for this widget
    showIntervalTabs: false, displayMode: 'single', locale: 'en', colorTheme: 'light',
  });
  box.appendChild(s);
  gauge.appendChild(box);
}
