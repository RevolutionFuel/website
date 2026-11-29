// Shared TradingView widget embeds (free widgets; data stays inside TradingView's frames).
export const SYMBOL = 'TVC:UKOIL';
const GAUGE_SYMBOL = 'FX:UKOIL';   // TVC:UKOIL isn't licensed for the rating widget
const css = getComputedStyle(document.documentElement);
const PURPLE = css.getPropertyValue('--rf-purple').trim() || '#1F064F';
const FONT = getComputedStyle(document.body).fontFamily;
const TITLE_ROW = 40;         // px of the symbol-overview header holding the symbol name
const TITLE_ROW_LARGE = 50;   // same, on the large chart (taller header)
const GAUGE_TITLE_ROW = 50;   // px of the gauge header ("Technical Analysis for …")

// Range key -> [widget date range, bar interval]
const RANGES = {
  '1D': ['1d', '15'], '5D': ['5d', '30'], '1M': ['1m', '60'], '12M': ['12m', '1D'], 'ALL': ['all', '1M'],
};

function rgba(hex, a) {
  const n = parseInt(hex.replace('#', ''), 16);
  return `rgba(${(n >> 16) & 255}, ${(n >> 8) & 255}, ${n & 255}, ${a})`;
}

function mount(host, file, config, crop = 0) {
  host.innerHTML = '';
  const box = document.createElement('div');
  if (crop) {
    // Hide the widget's title row by sliding the frame up inside a clipped box.
    host.style.overflow = 'hidden';
    host.style.height = `${config.height - crop}px`;
    box.style.marginTop = `-${crop}px`;
  }
  box.className = 'tradingview-widget-container';
  const inner = document.createElement('div');
  inner.className = 'tradingview-widget-container__widget';
  box.appendChild(inner);
  const s = document.createElement('script');
  s.src = `https://s3.tradingview.com/external-embedding/${file}`;
  s.async = true;
  s.textContent = JSON.stringify(config);
  box.appendChild(s);
  host.appendChild(box);
}

// Price, change over the range and an area chart.
export function overview(host, key, height) {
  const [range, interval] = RANGES[key];
  const small = height < 200;
  mount(host, 'embed-widget-symbol-overview.js', {
    symbols: [['Brent crude oil', `${SYMBOL}|${key}`]],
    dateRanges: [`${range}|${interval}`],
    hideDateRanges: true, hideMarketStatus: small, hideSymbolLogo: true,
    chartOnly: false, noTimeScale: small, scalePosition: small ? 'no' : 'right',
    width: '100%', height, locale: 'en', colorTheme: 'light', isTransparent: true,
    chartType: 'area', lineWidth: 2, lineColor: PURPLE,
    topColor: rgba(PURPLE, 0.22), bottomColor: rgba(PURPLE, 0),
    gridLineColor: rgba(PURPLE, 0.06), fontFamily: FONT, fontSize: '11',
    changeMode: 'price-and-percent', showVolume: false, showMA: false, valuesTracking: '1',
  }, small ? TITLE_ROW : TITLE_ROW_LARGE);
}

// Daily technical rating gauge.
export function gauge(host, height) {
  mount(host, 'embed-widget-technical-analysis.js', {
    interval: '1D', width: '100%', height, isTransparent: true, symbol: GAUGE_SYMBOL,
    showIntervalTabs: false, displayMode: 'single', locale: 'en', colorTheme: 'light',
  }, GAUGE_TITLE_ROW);
}
