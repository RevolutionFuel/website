// Current weather for a location's own map: a small panel top right with an icon,
// temperature, conditions, and the wind (an arrow showing where it blows, compass
// direction, speed and gusts in knots, Beaufort force).
//
// Source: Open-Meteo (https://open-meteo.com), current conditions, no key needed.
// Its free API is for non-commercial use only: before the site launches, either take
// an Open-Meteo API plan (add the key in FORECAST_URL) or switch to MET Norway through
// a small caching proxy. Only fetchCurrent() needs changing for that.

import { esc } from './rf-map.js?v=7ee99304';

const FORECAST_URL = 'https://api.open-meteo.com/v1/forecast';
const ATTRIBUTION = 'Weather &copy; <a href="https://open-meteo.com/" target="_blank" rel="noopener">Open-Meteo</a> (CC BY 4.0)';

// -> { temp °C, code (WMO), day (bool), windKn, gustKn, windFrom (degrees), time (local, "YYYY-MM-DDTHH:MM") }
async function fetchCurrent(lat, lon) {
  const q = new URLSearchParams({
    latitude: lat.toFixed(4), longitude: lon.toFixed(4),
    current: 'temperature_2m,weather_code,is_day,wind_speed_10m,wind_direction_10m,wind_gusts_10m',
    wind_speed_unit: 'kn', timezone: 'auto',
  });
  const r = await fetch(`${FORECAST_URL}?${q}`);
  if (!r.ok) throw new Error(`weather: ${r.status}`);
  const c = (await r.json()).current;
  return { temp: c.temperature_2m, code: c.weather_code, day: !!c.is_day, windKn: c.wind_speed_10m,
    gustKn: c.wind_gusts_10m, windFrom: c.wind_direction_10m, time: c.time };
}

// ---------- describing it

// WMO weather codes -> words and icon
const CONDITIONS = [
  [[0], 'Clear', 'clear'], [[1], 'Mainly clear', 'clear'], [[2], 'Partly cloudy', 'partly'], [[3], 'Overcast', 'cloud'],
  [[45, 48], 'Fog', 'fog'], [[51, 53, 55, 56, 57], 'Drizzle', 'drizzle'], [[61, 63, 66], 'Rain', 'rain'],
  [[65, 67], 'Heavy rain', 'rain'], [[71, 73, 75, 77], 'Snow', 'snow'], [[80, 81], 'Showers', 'showers'],
  [[82], 'Heavy showers', 'showers'], [[85, 86], 'Snow showers', 'snow'], [[95], 'Thunderstorm', 'thunder'],
  [[96, 99], 'Thunderstorm with hail', 'thunder'],
];
const condition = code => {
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
const MOON = '<path d="M28 11a13 13 0 1 0 9 22A11 11 0 0 1 28 11z" fill="#B8A9FE"/>';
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
  + '<path d="M12 2l6 9h-4.2v11h-3.6V11H6z" fill="#1F064F"/></svg>';

const fmtTime = t => (t || '').slice(11, 16);

function panelHtml(w) {
  const c = condition(w.code);
  const kn = Math.round(w.windKn), gust = Math.round(w.gustKn);
  const wind = kn < 1 ? 'Calm' : `${compass(w.windFrom)} ${kn} kn`;
  return `<div class="wx-main">${iconSvg(c.icon, w.day)}<div><div class="wx-temp">${Math.round(w.temp)}&deg;C</div>`
    + `<div class="wx-cond">${esc(c.text)}</div></div></div>`
    + `<div class="wx-wind">${kn < 1 ? '' : windArrow(w.windFrom)}<div><strong>${wind}</strong>`
    + (gust > kn + 2 ? `<span> gusts ${gust} kn</span>` : '') + `<div class="wx-force">Force ${beaufort(w.windKn)} &middot; ${fmtTime(w.time)} local</div></div></div>`;
}

// A Leaflet control, top right, with the current weather at lat, lon. Hides itself if
// the weather can't be fetched.
export function addWeather(map, lat, lon) {
  const ctl = L.control({ position: 'topright' });
  ctl.onAdd = () => {
    const el = L.DomUtil.create('div', 'rf-weather loading');
    el.setAttribute('aria-label', 'Current weather');
    el.innerHTML = '<span class="wx-wait">Weather&hellip;</span>';
    L.DomEvent.disableClickPropagation(el);
    fetchCurrent(lat, lon).then(w => {
      el.classList.remove('loading');
      el.innerHTML = panelHtml(w);
      el.title = `Current weather, ${condition(w.code).text.toLowerCase()}, wind from ${compass(w.windFrom)}`;
      map.attributionControl.addAttribution(ATTRIBUTION);
    }).catch(() => ctl.remove());
    return el;
  };
  ctl.addTo(map);
  return ctl;
}
