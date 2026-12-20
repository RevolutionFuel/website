// Current weather for a location's own map: a small panel top right with an icon,
// temperature, conditions, and the wind (an arrow showing where it blows, compass
// direction, speed and gusts in knots, Beaufort force).
//
// Source: MET Norway's Locationforecast (free for commercial use, CC BY 4.0; decided 17 Dec 2026,
// pre-launch list A5, replacing Open-Meteo whose free API is non-commercial only). MET Norway asks
// that browsers don't call it directly, so the page asks the site's own `weather` Edge Function
// (supabase/functions/weather), which identifies itself to MET Norway and caches each answer.

import { esc } from './rf-map.js?v=4c84ef46';

const WEATHER_URL = 'https://rcmnlpnahbqfczudrftl.supabase.co/functions/v1/weather';
const ATTRIBUTION = 'Weather: data from <a href="https://www.met.no/en" target="_blank" rel="noopener">MET Norway</a> '
  + '(<a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener">CC BY 4.0</a>)';

// -> { temp °C, code (our condition key), day (bool), windKn, gustKn, windFrom (degrees), time (UTC, ISO) }
async function fetchCurrent(lat, lon) {
  const r = await fetch(`${WEATHER_URL}?lat=${lat.toFixed(2)}&lon=${lon.toFixed(2)}`);
  if (!r.ok) throw new Error(`weather: ${r.status}`);
  const w = await r.json();
  if (w.error) throw new Error(w.error);
  const sym = w.symbol || 'cloudy';
  return { temp: w.temp, code: sym.replace(/_(day|night|polartwilight)$/, ''), day: !/_night$/.test(sym),
    windKn: w.windKn, gustKn: w.gustKn, windFrom: w.windFrom, time: w.time };
}

// ---------- describing it

// MET Norway symbol codes (without _day / _night) -> words and icon
const CONDITIONS = [
  [['clearsky'], 'Clear', 'clear'], [['fair'], 'Mainly clear', 'clear'], [['partlycloudy'], 'Partly cloudy', 'partly'],
  [['cloudy'], 'Overcast', 'cloud'], [['fog'], 'Fog', 'fog'],
  [['lightrain'], 'Light rain', 'drizzle'], [['rain'], 'Rain', 'rain'], [['heavyrain'], 'Heavy rain', 'rain'],
  [['lightrainshowers', 'rainshowers'], 'Showers', 'showers'], [['heavyrainshowers'], 'Heavy showers', 'showers'],
  [['lightsleet', 'sleet', 'heavysleet', 'lightsleetshowers', 'sleetshowers', 'heavysleetshowers'], 'Sleet', 'snow'],
  [['lightsnow', 'snow', 'heavysnow'], 'Snow', 'snow'], [['lightsnowshowers', 'snowshowers', 'heavysnowshowers'], 'Snow showers', 'snow'],
];
const condition = code => {
  if (/thunder/.test(code)) return { text: 'Thunderstorm', icon: 'thunder' };
  const c = CONDITIONS.find(([codes]) => codes.includes(code));
  return c ? { text: c[1], icon: c[2] } : { text: 'Weather', icon: 'cloud' };
};

const POINTS = ['N', 'NNE', 'NE', 'ENE', 'E', 'ESE', 'SE', 'SSE', 'S', 'SSW', 'SW', 'WSW', 'W', 'WNW', 'NW', 'NNW'];
const compass = deg => POINTS[Math.round(((deg % 360) + 360) % 360 / 22.5) % 16];
// Beaufort force from knots (upper limits of forces 0-11)
const BEAUFORT = [1, 3, 6, 10, 16, 21, 27, 33, 40, 47, 55, 63];
const beaufort = kn => { const i = BEAUFORT.findIndex(max => kn <= max); return i < 0 ? 12 : i; };

// ---------- icons (drawn in brand colours; 48 x 48)

const SUN = '<circle cx="24" cy="24" r="8" fill="#F7BF4A"/><g stroke="#F7BF4A" stroke-width="2.6" stroke-linecap="round">'
  + [0, 45, 90, 135, 180, 225, 270, 315].map(a => `<line x1="24" y1="9" x2="24" y2="12.5" transform="rotate(${a} 24 24)"/>`).join('') + '</g>';
const MOON = '<path d="M28 11a13 13 0 1 0 9 22A11 11 0 0 1 28 11z" style="fill:var(--rf-purple-300,#B8A9FE)"/>';
const CLOUD = (y = 0, fill = '#DFDEE7') =>
  `<path transform="translate(0 ${y})" d="M15 36h20a8 8 0 0 0 .5-16A11 11 0 0 0 14.8 22.6 7 7 0 0 0 15 36z" fill="${fill}" stroke="#A4A3AC" stroke-width="1.2"/>`;
const DROPS = n => '<g stroke="#0476BE" stroke-width="2.4" stroke-linecap="round">'
  + [17, 24, 31].slice(0, n).map((x, i) => `<line x1="${x}" y1="${39 + (i % 2) * 2}" x2="${x - 2}" y2="${44 + (i % 2) * 2}"/>`).join('') + '</g>';
const ICONS = {
  clear: day => day ? SUN : MOON,
  partly: day => `<g transform="translate(-6 -6) scale(.85)">${day ? SUN : MOON}</g>${CLOUD(4)}`,
  cloud: () => CLOUD(0, '#C7C6CF'),
  fog: () => `${CLOUD(-4)}<g stroke="#A4A3AC" stroke-width="2.4" stroke-linecap="round"><line x1="10" y1="38" x2="38" y2="38"/><line x1="14" y1="43" x2="34" y2="43"/></g>`,
  drizzle: () => `${CLOUD(-4)}${DROPS(2)}`,
  rain: () => `${CLOUD(-4, '#A4A3AC')}${DROPS(3)}`,
  showers: day => `<g transform="translate(-6 -8) scale(.8)">${day ? SUN : MOON}</g>${CLOUD(-2)}${DROPS(2)}`,
  snow: () => `${CLOUD(-4)}<g fill="#5AABF0">${[17, 24, 31].map((x, i) => `<circle cx="${x}" cy="${41 + (i % 2) * 3}" r="2"/>`).join('')}</g>`,
  thunder: () => `${CLOUD(-4, '#83828A')}<path d="M25 33l-5 8h5l-3 7 9-10h-5l3-5z" fill="#F7BF4A" stroke="#7F5609" stroke-width=".8"/>`,
};
const iconSvg = (name, day) => `<svg viewBox="0 0 48 48" width="44" height="44" aria-hidden="true">${ICONS[name](day)}</svg>`;

// Arrow pointing the way the wind blows (it is reported as the direction it comes from).
const windArrow = from => `<svg class="wx-arrow" viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" style="transform: rotate(${(from + 180) % 360}deg)">`
  + '<path d="M12 2l6 9h-4.2v11h-3.6V11H6z" style="fill:var(--rf-purple-900,#1F064F)"/></svg>';

const fmtTime = t => (t || '').slice(11, 16);   // UTC hour from MET Norway

function panelHtml(w) {
  const c = condition(w.code);
  const kn = Math.round(w.windKn), gust = Math.round(w.gustKn);
  const wind = kn < 1 ? 'Calm' : `${compass(w.windFrom)} ${kn} kn`;
  return `<div class="wx-main">${iconSvg(c.icon, w.day)}<div><div class="wx-temp">${Math.round(w.temp)}&deg;C</div>`
    + `<div class="wx-cond">${esc(c.text)}</div></div></div>`
    + `<div class="wx-wind">${kn < 1 ? '' : windArrow(w.windFrom)}<div><strong>${wind}</strong>`
    + (gust > kn + 2 ? `<span> gusts ${gust} kn</span>` : '') + `<div class="wx-force">Force ${beaufort(w.windKn)} &middot; ${fmtTime(w.time)} UTC</div></div></div>`;
}

// A Leaflet control, top right, with the current weather at lat, lon. Hides itself if
// the weather can't be fetched.
// One request per place per page, shared by the panel over the map picture and the live map's panel.
const asked = new Map();
const current = (lat, lon) => {
  const k = `${lat.toFixed(2)},${lon.toFixed(2)}`;
  if (!asked.has(k)) asked.set(k, fetchCurrent(lat, lon).catch(e => { asked.delete(k); throw e; }));
  return asked.get(k);
};

// The panel on its own: fills itself in when the weather arrives, and calls done(ok) either way.
export function weatherPanel(lat, lon, done = () => {}) {
  const el = document.createElement('div');
  el.className = 'rf-weather loading';
  el.setAttribute('aria-label', 'Current weather');
  el.innerHTML = '<span class="wx-wait">Weather&hellip;</span>';
  current(lat, lon).then(w => {
    el.classList.remove('loading');
    el.innerHTML = panelHtml(w);
    el.title = `Current weather, ${condition(w.code).text.toLowerCase()}, wind from ${compass(w.windFrom)}`;
    done(true);
  }).catch(() => done(false));
  return el;
}
export const WEATHER_CREDIT = ATTRIBUTION;

// The panel over the picture of the map (location-map.js), before the live map has started: top right,
// in the same place as on the live map.
export function addPictureWeather(container, lat, lon, onCredit = () => {}) {
  const box = document.createElement('div');
  box.className = 'leaflet-top leaflet-right map-pic-ctl';
  const el = weatherPanel(lat, lon, ok => { if (!ok) return box.remove(); onCredit(ATTRIBUTION); clearKey(container, el); });
  box.append(el);
  container.append(box);
  return box;
}

export function addWeather(map, lat, lon) {
  const ctl = L.control({ position: 'topright' });
  ctl.onAdd = () => {
    const el = weatherPanel(lat, lon, ok => {
      if (!ok) return ctl.remove();
      map.attributionControl.addAttribution(ATTRIBUTION);
      clearKey(map.getContainer(), el);
    });
    el.classList.add('leaflet-control');
    L.DomEvent.disableClickPropagation(el);
    return el;
  };
  ctl.addTo(map);
  return ctl;
}

// On a narrow phone the map key (top left) can reach under the weather (top right):
// if they would overlap, the weather moves down below the key (pre-launch list D1).
function clearKey(container, el) {
  const key = container.closest('.loc-hero')?.querySelector(':scope > .map-key');
  if (!key) return;
  const fit = () => {
    el.style.marginTop = '';
    const k = key.getBoundingClientRect(), w = el.getBoundingClientRect();
    if (k.width && k.right > w.left - 6 && k.bottom > w.top - 6 && k.top < w.bottom) {
      el.style.marginTop = `${Math.ceil(parseFloat(getComputedStyle(el).marginTop) + k.bottom - w.top + 8)}px`;
    }
  };
  fit();
  window.addEventListener('resize', fit);
}
