// Shared TradingView widget embeds (free widgets; data stays inside TradingView's frames).
export const SYMBOL = 'TVC:UKOIL';
const GAUGE_SYMBOL = 'FX:UKOIL';   // TVC:UKOIL isn't licensed for the rating widget
const css = getComputedStyle(document.documentElement);
const PURPLE = css.getPropertyValue('--rf-purple').trim() || '#1F064F';
const GOLD = css.getPropertyValue('--rf-gold-300').trim() || '#F7BF4A';
const FONT = getComputedStyle(document.body).fontFamily;
const TITLE_ROW = 40;         // px of the symbol-overview header holding the symbol name
const TITLE_ROW_LARGE = 50;   // same, on the large chart (taller header)
const GAUGE_TITLE_ROW = 50;   // px of the gauge header ("Technical Analysis for …")
const GAUGE_TAG_ROW = 40;     // px below that holding the gauge's symbol tag
const LOGO_ROW = 40;          // px along the foot of the symbol overview holding the TradingView logo

// Range key -> [widget date range, bar interval]
const RANGES = {
  '1D': ['1d', '15'], '5D': ['5d', '30'], '1M': ['1m', '60'], '12M': ['12m', '1D'], 'ALL': ['all', '1M'],
};

function rgba(hex, a) {
  const n = parseInt(hex.replace('#', ''), 16);
  return `rgba(${(n >> 16) & 255}, ${(n >> 8) & 255}, ${n & 255}, ${a})`;
}

function mount(host, file, config, crop = 0, cropBottom = 0) {
  host.innerHTML = '';
  const box = document.createElement('div');
  if (crop || cropBottom) {
    // Hide the widget's title row by sliding the frame up inside a clipped box
    // (and, with cropBottom, the strip along its foot that holds the TradingView logo).
    host.style.overflow = 'hidden';
    host.style.height = `${config.height - crop - cropBottom}px`;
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
// dark: drawn over a dark background (the front-page hero), with a gold line.
// compact: the small layout (no time scale or price scale) at any height.
// hideLogo: draw the widget taller and clip off its foot, where TradingView puts its logo
// (front page, for now; see the note in assets/js/home.js).
// font: the widget's text (the front page sets Arial, so it lays out the same on every system).
export function overview(host, key, height, { dark = false, compact = false, hideLogo = false, font = FONT } = {}) {
  const [range, interval] = RANGES[key];
  const small = compact || height < 200;
  const line = dark ? GOLD : PURPLE;
  mount(host, 'embed-widget-symbol-overview.js', {
    symbols: [['Brent crude oil', `${SYMBOL}|${key}`]],
    dateRanges: [`${range}|${interval}`],
    hideDateRanges: true, hideMarketStatus: small, hideSymbolLogo: true,
    chartOnly: false, noTimeScale: small, scalePosition: small ? 'no' : 'right',
    width: '100%', height, locale: 'en', colorTheme: dark ? 'dark' : 'light', isTransparent: true,
    chartType: 'area', lineWidth: 2, lineColor: line,
    topColor: rgba(line, dark ? 0.3 : 0.22), bottomColor: rgba(line, 0),
    gridLineColor: dark ? 'rgba(255, 255, 255, 0.06)' : rgba(PURPLE, 0.06), fontFamily: font, fontSize: '11',
    changeMode: 'price-and-percent', showVolume: false, showMA: false, valuesTracking: '1',
  }, small ? TITLE_ROW : TITLE_ROW_LARGE, hideLogo ? LOGO_ROW : 0);
}

// Daily technical rating gauge.
// hideLogo: also crop the symbol tag under the header (the TradingView logo is in the header).
// show: px to keep below the cropped top, clipping the rest (the front page keeps only the dial).
// Draw it tall enough (about 360 px) that the widget doesn't scroll inside its frame.
export function gauge(host, height, { dark = false, hideLogo = false, show = 0 } = {}) {
  const top = GAUGE_TITLE_ROW + (hideLogo ? GAUGE_TAG_ROW : 0);
  mount(host, 'embed-widget-technical-analysis.js', {
    interval: '1D', width: '100%', height, isTransparent: true, symbol: GAUGE_SYMBOL,
    showIntervalTabs: false, displayMode: 'single', locale: 'en', colorTheme: dark ? 'dark' : 'light',
  }, top, show ? height - top - show : 0);
}
