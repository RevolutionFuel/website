// Passage fuel calculator: route from ports and map waypoints, fuel for main
// engines and generators, reserve, quantity to order, cost, speed comparison
// and refuelling stops along the route.
//
// Distances are great-circle legs between the points the user sets. The map (Leaflet, loaded by rf-map.js)
// starts only once half of it is on screen, or someone uses the route boxes or the map, or a plan arrives in a
// link (19 Dec 2026): the page and its calculator work without it, and it no longer slows the page opening.
// Every fuelling location shows on the map under the route: transit hubs as the
// gold round hub marker, the rest as small purple dots.

import { loadPlaces } from './places.js?v=748e127d';
import { VOLUME_UNITS } from './units.js?v=c3e4d58d';
import { savePlan } from './cta.js?v=5346ae4b';
import { markerIcon, createMap, loadLeaflet } from './rf-map.js?v=4c84ef46';

const NM_KM = 1.852;
const EARTH_NM = 3440.065;
// Detour = the extra distance of calling at a port rather than carrying straight on.
// The allowance grows with the length of the route, so on an ocean passage hubs
// such as the Canaries count as "on the way".
const HUB_DETOUR_MIN_NM = 60, HUB_DETOUR_SHARE = 0.10;     // transit hubs
const STOP_DETOUR_MIN_NM = 100, STOP_DETOUR_SHARE = 0.05;  // other ports
const END_EXCLUDE_NM = 15;          // ports this close to the departure or destination are not stops
const NEAR_EQUAL_NM = 20;           // detours within this much of the smallest count as equally short
const hubAllowance = totalNm => Math.max(HUB_DETOUR_MIN_NM, totalNm * HUB_DETOUR_SHARE);
const stopAllowance = totalNm => Math.max(STOP_DETOUR_MIN_NM, totalNm * STOP_DETOUR_SHARE);

const $ = id => document.getElementById(id);
const num = id => { const v = parseFloat($(id).value); return Number.isFinite(v) ? v : 0; };
const fmt = (n, dp = 0) => Number.isFinite(n)
  ? n.toLocaleString('en-GB', { minimumFractionDigits: dp, maximumFractionDigits: dp }) : '–';
const fmt1 = n => (Number.isFinite(n) ? n.toLocaleString('en-GB', { maximumFractionDigits: 1 }) : '–');
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

// ---------- geometry ----------
const rad = d => d * Math.PI / 180;
function distNm(a, b) {   // a, b = [lat, lon]
  const dLat = rad(b[0] - a[0]), dLon = rad(b[1] - a[1]);
  const h = Math.sin(dLat / 2) ** 2 + Math.cos(rad(a[0])) * Math.cos(rad(b[0])) * Math.sin(dLon / 2) ** 2;
  return 2 * EARTH_NM * Math.asin(Math.min(1, Math.sqrt(h)));
}
// Points every ~5 nm along a leg (linear in lat/lon; fine for short spacing).
function sampleLeg(a, b) {
  const n = Math.max(1, Math.ceil(distNm(a, b) / 5));
  return Array.from({ length: n + 1 }, (_, i) => [a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n]);
}

// ---------- state ----------
let ports = [];                      // { name, country, lat, lon }
let lastPlan = null;                 // summary of the current plan, for the enquiry form
const route = { from: null, to: null, waypoints: [] };   // each point: { lat, lon, label }
let map, routeLine, markers = [], stopMarkers = [];

// ---------- places: ports, islands and countries ----------
let places = [];                     // { label, lat, lon, kind, aliases[] } for the From/To lists

// For an island or country, use the port nearest the middle of its ports, so the
// point is a real harbour rather than somewhere inland.
function representative(list) {
  const lat = list.reduce((a, p) => a + p.lat, 0) / list.length;
  const lon = list.reduce((a, p) => a + p.lon, 0) / list.length;
  return list.reduce((best, p) => distNm([lat, lon], [p.lat, p.lon]) < distNm([lat, lon], [best.lat, best.lon]) ? p : best);
}

// The site's own place list (places.js, K6): only public, current locations, as on the location pages.
async function loadPorts() {
  let data;
  try { data = await loadPlaces(); } catch (e) { console.error(e); return; }
  ports = data
    .map(p => ({
      name: p.name, type: p.type, country: p.country, lat: p.lat, lon: p.lon, hub: p.hub,
      island: p.island, islandAliases: p.islandAliases, countryAliases: p.countryAliases,
    }))
    .sort((a, b) => a.name.localeCompare(b.name));

  const group = (key, aliasKey) => {
    const m = new Map();
    for (const p of ports) {
      const k = p[key];
      if (!k) continue;
      if (!m.has(k)) m.set(k, { list: [], aliases: new Set() });
      m.get(k).list.push(p);
      (p[aliasKey] || []).forEach(a => m.get(k).aliases.add(a));
    }
    return m;
  };
  const islandPlaces = [...group('island', 'islandAliases')].map(([name, g]) => {
    const r = representative(g.list);
    return { label: `${name} (island, ${g.list[0].country})`, name, lat: r.lat, lon: r.lon, kind: 'island', via: r.name, aliases: [...g.aliases] };
  });
  const countryPlaces = [...group('country', 'countryAliases')].map(([name, g]) => {
    const r = representative(g.list);
    return { label: `${name} (country)`, name, lat: r.lat, lon: r.lon, kind: 'country', via: r.name, aliases: [...g.aliases] };
  });
  const portPlaces = ports.map(p => ({ label: `${p.name}, ${p.country}`, name: p.name, lat: p.lat, lon: p.lon, kind: 'port', aliases: [] }));

  places = [...portPlaces, ...islandPlaces, ...countryPlaces];
  $('portList').innerHTML = [...countryPlaces, ...islandPlaces, ...portPlaces]
    .sort((a, b) => a.label.localeCompare(b.label))
    .map(p => `<option value="${esc(p.label)}"></option>`).join('');
}

// Match what was typed: the full label, then a port, island or country name, then an alias.
function findPlace(text) {
  const t = text.trim().toLowerCase();
  if (!t) return null;
  const by = f => places.find(f);
  return by(p => p.label.toLowerCase() === t)
      || by(p => p.kind === 'port' && p.name.toLowerCase() === t)
      || by(p => p.kind === 'island' && p.name.toLowerCase() === t)
      || by(p => p.kind === 'country' && p.name.toLowerCase() === t)
      || by(p => p.aliases.some(a => a.toLowerCase() === t)) || null;
}


// ---------- automatic sea gates ----------
// Straight lines between ports can cross land. For the commonest case, leaving or
// entering the Mediterranean, route through the Strait of Gibraltar, or through the
// Suez Canal for anywhere east of Suez. Only used when the user has set no waypoints.
const MED_BASIN = [   // [lon, lat]: Mediterranean and Black Sea, west edge at the Strait of Gibraltar
  [-5.7, 30.0], [-5.7, 36.3], [-4.0, 37.0], [-1.0, 39.0], [0.5, 41.5], [2.5, 42.8], [3.0, 43.6], [5.0, 44.0],
  [8.0, 44.7], [12.0, 46.0], [14.0, 46.0], [20.0, 44.0], [27.0, 44.5], [28.0, 47.5], [42.0, 47.5], [42.0, 40.0],
  [36.5, 36.0], [36.5, 30.0],
];
const GATES = {
  gibraltar: [{ lat: 35.97, lon: -5.6, label: 'Strait of Gibraltar' }],
  suez: [{ lat: 31.27, lon: 32.31, label: 'Port Said (Suez Canal north)' }, { lat: 29.93, lon: 32.56, label: 'Suez (Suez Canal south)' }],
};
function inPolygon(lat, lon, poly) {
  let inside = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, yi] = poly[i], [xj, yj] = poly[j];
    if ((yi > lat) !== (yj > lat) && lon < (xj - xi) * (lat - yi) / (yj - yi) + xi) inside = !inside;
  }
  return inside;
}
const inMed = p => inPolygon(p.lat, p.lon, MED_BASIN);
const eastOfSuez = p => p.lon > 32.5 && p.lat < 30;
const inRedSea = p => p.lat >= 12.5 && p.lat < 30 && p.lon >= 32.5 && p.lon <= 43.5;
const inGulf = p => p.lat >= 24 && p.lat <= 30.5 && p.lon >= 47.5 && p.lon <= 56.4;
const BAB_EL_MANDEB = { lat: 12.6, lon: 43.35, label: 'Bab-el-Mandeb (Red Sea south)' };
const HORMUZ = { lat: 26.55, lon: 56.45, label: 'Strait of Hormuz' };
function autoGates() {
  if (!route.from || !route.to || route.waypoints.length) return [];
  const a = inMed(route.from), b = inMed(route.to);
  if (a === b) return [];
  const outside = a ? route.to : route.from;
  let gate;
  if (eastOfSuez(outside)) {
    gate = [...GATES.suez];
    if (!inRedSea(outside)) gate.push(BAB_EL_MANDEB);
    if (inGulf(outside)) gate.push(HORMUZ);
  } else {
    gate = [...GATES.gibraltar];
  }
  gate = gate.map(g => ({ ...g, auto: true }));
  return a ? gate : gate.reverse();
}

// ---------- sea routing (background worker) ----------
// Each leg between the user's points is routed through water. Until a result
// arrives, or if routing is unavailable, the straight-line route (with the
// automatic Gibraltar / Suez gates) is used.
let worker = null, routingFailed = false, reqId = 0;
const sea = { key: '', path: null, pending: '' };
try {
  worker = new Worker(new URL('./sea-route-worker.js?v=0327560c', import.meta.url), { type: 'module' });
  worker.onmessage = e => {
    const { id, paths, error } = e.data;
    if (id !== reqId) return;                       // a newer request is on its way
    sea.pending = '';
    if (error || !paths) { routingFailed = true; console.error(error); update(false); return; }
    const user = userPoints();
    const path = [];
    paths.forEach((p, i) => {
      const leg = p || [[user[i].lat, user[i].lon], [user[i + 1].lat, user[i + 1].lon]];
      path.push(...(i ? leg.slice(1) : leg));
    });
    sea.key = routeKey(user);
    sea.path = path.map(([lat, lon]) => ({ lat, lon }));
    sea.missing = paths.some(p => !p);
    update(true);
  };
  worker.onerror = e => { routingFailed = true; console.error(e); };
} catch (e) { routingFailed = true; }

const routeKey = pts => JSON.stringify(pts.map(p => [+p.lat.toFixed(4), +p.lon.toFixed(4)]));
function requestSeaRoute() {
  const user = userPoints();
  const key = routeKey(user);
  if (!worker || routingFailed || user.length < 2 || key === sea.key || key === sea.pending) return;
  sea.pending = key;
  reqId++;
  worker.postMessage({ id: reqId, legs: user.slice(1).map((p, i) => [[user[i].lat, user[i].lon], [p.lat, p.lon]]) });
}
const seaReady = () => sea.path && sea.key === routeKey(userPoints());

// ---------- map ----------
function initMap() {
  // The site's shared map: the brand-coloured base map with OpenSeaMap sea marks, OpenStreetMap as the
  // fallback, and the credits behind the site-wide SHOW_MAP_CREDITS switch (rf-map.js).
  map = createMap(document.getElementById('map'), { freeZoom: true, locate: false, maxZoom: 12 }).setView([38, 5], 4);
  map.on('click', e => {
    route.waypoints.push({ lat: e.latlng.lat, lon: e.latlng.lng, label: 'Waypoint' });
    update(true);
  });
}

function pin(color) {
  return L.divIcon({ className: 'rf-pin', html: `<span style="background:${color}"></span>`, iconSize: [16, 16], iconAnchor: [8, 8] });
}

// Every fuelling location, under the route: transit hubs as gold round hub markers
// (22 px; 28 px when they are on the route), other locations as small purple dots.
// They sit in their own pane below the route line and the user's pins. Clicking one
// adds a waypoint exactly at that location, named after it.
const HUB_SCALE = 22 / 28;
let hubMarkers = new Map();
function drawLocations() {
  if (!map || !ports.length) return;
  map.createPane('locations').style.zIndex = 350;       // below the route line (400) and pins (600)
  const css = getComputedStyle(document.documentElement);
  const purple = css.getPropertyValue('--rf-purple-900').trim() || '#1F064F';
  const dots = L.layerGroup().addTo(map);
  const addStop = p => () => {
    route.waypoints.push({ lat: p.lat, lon: p.lon, label: `${p.name}, ${p.country}` });
    update(true);
  };
  for (const p of ports) {
    if (p.hub) {
      const m = L.marker([p.lat, p.lon], { icon: markerIcon('hubGold', p.type, HUB_SCALE), title: p.name, alt: p.name,
        zIndexOffset: -1000, keyboard: false })
        .bindTooltip(`${esc(p.name)}, ${esc(p.country)} (transit hub): click to add as a waypoint`)
        .on('click', addStop(p)).addTo(map);
      hubMarkers.set(p, m);
    } else {
      L.circleMarker([p.lat, p.lon], { pane: 'locations', radius: 3.5, color: '#fff', weight: 1, fillColor: purple,
        fillOpacity: 1, bubblingMouseEvents: false })
        .bindTooltip(`${esc(p.name)}, ${esc(p.country)}: click to add as a waypoint`)
        .on('click', addStop(p)).addTo(dots);
    }
  }
}
// Transit hubs on the current route show at full size, above the others.
function highlightHubs(onRoute) {
  const on = new Set(onRoute.map(h => h.name + '|' + h.country));
  for (const [p, m] of hubMarkers) {
    const hit = on.has(p.name + '|' + p.country);
    m.setIcon(markerIcon('hubGold', p.type, hit ? 1 : HUB_SCALE));
    m.setZIndexOffset(hit ? 500 : -1000);
  }
}

// The points the user set: departure, their waypoints, destination.
function userPoints() {
  return [route.from, ...route.waypoints, route.to].filter(Boolean);
}
// The line the yacht follows: the sea route when ready, otherwise straight legs
// with the automatic Mediterranean gates.
function points() {
  if (seaReady()) return sea.path;
  return [route.from, ...route.waypoints, ...autoGates(), route.to].filter(Boolean);
}

function drawRoute(fit) {
  if (!map) return;                 // drawn when the map starts
  markers.forEach(m => m.remove()); markers = [];
  routeLine?.remove();
  const line = points();
  const pts = seaReady() ? userPoints() : line;
  const css = getComputedStyle(document.documentElement);
  const purple = css.getPropertyValue('--rf-purple-900').trim() || '#1F064F';
  const gold = css.getPropertyValue('--rf-gold-300').trim() || '#F7BF4A';
  pts.forEach((p, i) => {
    const isEnd = p === route.from || p === route.to;
    if (p.auto) {
      markers.push(L.circleMarker([p.lat, p.lon], { radius: 5, color: purple, weight: 2, fillColor: '#fff', fillOpacity: 1 })
        .bindTooltip(`Automatic waypoint: ${p.label}`).addTo(map));
      return;
    }
    const m = L.marker([p.lat, p.lon], { icon: pin(isEnd ? purple : gold), draggable: !isEnd, title: p.label }).addTo(map);
    if (!isEnd) {
      const wi = route.waypoints.indexOf(p);
      m.bindPopup(`Waypoint ${wi + 1}${p.label && p.label !== 'Waypoint' ? `: ${esc(p.label)}` : ''}<br><button type="button" class="btn-link" data-remove="${wi}">Remove</button>`);
      m.on('dragend', e => { p.lat = e.target.getLatLng().lat; p.lon = e.target.getLatLng().lng; update(false); });
    } else {
      m.bindTooltip(p.label);
    }
    markers.push(m);
  });
  if (line.length > 1) {
    routeLine = L.polyline(line.map(p => [p.lat, p.lon]), seaReady()
      ? { color: purple, weight: 3 }
      : { color: purple, weight: 3, dashArray: '6 6', opacity: 0.6 }).addTo(map);
    if (fit) map.fitBounds(routeLine.getBounds(), { padding: [30, 30], animate: false });
  } else if (pts.length === 1 && fit) {
    map.setView([pts[0].lat, pts[0].lon], 7, { animate: false });
  }
}

// ---------- calculation ----------
function routeDistance() {
  const pts = points();
  let nm = 0;
  for (let i = 1; i < pts.length; i++) nm += distNm([pts[i - 1].lat, pts[i - 1].lon], [pts[i].lat, pts[i].lon]);
  return nm;
}

// Every port near the route, with how far along the route it sits and how far off it.
let candCache = { key: '', list: [] };
function routeCandidates() {
  const pts = points();
  const key = JSON.stringify(pts.map(p => [p.lat, p.lon]));
  if (candCache.key === key) return candCache.list;
  const list = [];
  if (pts.length >= 2) {
    const samples = [];
    let along = 0;
    for (let i = 1; i < pts.length; i++) {
      const a = [pts[i - 1].lat, pts[i - 1].lon], b = [pts[i].lat, pts[i].lon];
      const sm = sampleLeg(a, b), legNm = distNm(a, b);
      sm.forEach((p, j) => samples.push({ p, along: along + legNm * j / (sm.length - 1) }));
      along += legNm;
    }
    const ends = [pts[0], pts[pts.length - 1]].map(p => [p.lat, p.lon]);
    const totalNm = along;
    const limit = Math.max(hubAllowance(totalNm), stopAllowance(totalNm));
    for (const port of ports) {
      const pp = [port.lat, port.lon];
      if (ends.some(e => distNm(e, pp) < END_EXCLUDE_NM)) continue;
      // True detour: the extra distance via the port on the closest leg of the route.
      let detour = Infinity;
      for (let i = 1; i < pts.length; i++) {
        const a = [pts[i - 1].lat, pts[i - 1].lon], b = [pts[i].lat, pts[i].lon];
        detour = Math.min(detour, distNm(a, pp) + distNm(pp, b) - distNm(a, b));
      }
      if (detour > limit) continue;
      let off = Infinity, at = 0;
      for (const sp of samples) { const d = distNm(sp.p, pp); if (d < off) { off = d; at = sp.along; } }
      list.push({ ...port, detour: Math.max(0, detour), along: at });
    }
    list.sort((x, y) => x.along - y.along);
  }
  candCache = { key, list };
  return list;
}

// Plan stops leg by leg: from each departure point, look for a port towards the
// end of the yacht's range. A transit hub there wins; otherwise the port with the
// shortest detour, preferring the one furthest along among near-equal detours.
// Atlantic crossings: when both are in reach, fuel in the Canaries heading west
// (the trade wind route) and in the Azores heading east (the return route).
const CANARIES = p => p.lat > 27 && p.lat < 29.6 && p.lon > -18.5 && p.lon < -13;
const AZORES = p => p.lat > 36.5 && p.lat < 40 && p.lon > -31.5 && p.lon < -24.5;
function atlanticPreference() {
  const pts = points();
  if (pts.length < 2) return null;
  const a = pts[0].lon, b = pts[pts.length - 1].lon;
  if (a > -25 && b < -45) return { prefer: CANARIES, avoid: AZORES };   // westbound
  if (a < -45 && b > -25) return { prefer: AZORES, avoid: CANARIES };   // eastbound
  return null;
}

function planStops(cands, rangeNm, totalNm) {
  const stops = [];
  const atl = atlanticPreference();
  const hubMax = hubAllowance(totalNm), stopMax = stopAllowance(totalNm);
  cands = cands.filter(c => c.detour <= (c.hub ? hubMax : stopMax));
  let cur = 0, gap = null;
  for (let guard = 0; guard < 30 && totalNm - cur > rangeNm; guard++) {
    let reach = cands.filter(c => c.along > cur + 1 && c.along <= cur + rangeNm);
    if (atl && reach.some(atl.prefer)) reach = reach.filter(c => !atl.avoid(c));
    if (!reach.length) { gap = { from: cur, to: cur + rangeNm }; break; }
    const furthest = list => list.reduce((x, y) => (y.along > x.along ? y : x));
    const late = reach.filter(c => c.along >= cur + rangeNm * 0.5);
    let pick;
    if (!late.length) {
      // Nothing in the second half of the range: go as far as possible.
      pick = furthest(reach);
    } else {
      const hubs = late.filter(c => c.hub);
      if (hubs.length) {
        pick = furthest(hubs);
      } else {
        const minDetour = Math.min(...late.map(c => c.detour));
        pick = furthest(late.filter(c => c.detour <= minDetour + NEAR_EQUAL_NM));
      }
    }
    stops.push({ ...pick, legNm: pick.along - cur });
    cur = pick.along;
  }
  return { stops, gap };
}

function update(fit) {
  requestSeaRoute();
  drawRoute(fit);
  calculate();
}

function calculate() {
  highlightHubs([]);
  const unit = VOLUME_UNITS[$('unit').value];
  const u = unit.word;
  const toL = v => v * unit.litres, fromL = l => l / unit.litres;
  const density = num('density') || 845;

  const routeNm = routeDistance();
  const override = num('distanceOverride');
  const nm = override > 0 ? override : routeNm;
  const gatesUsed = autoGates();
  const routedNow = seaReady();
  $('routeDistance').textContent = points().length > 1
    ? `Route distance: ${fmt(routeNm)} nm (${fmt(routeNm * NM_KM)} km), ` + (routedNow
      ? `along a sea route around land${sea.missing ? ' (one leg could not be routed and is measured straight)' : ''}. Add waypoints to change the route.`
      : (sea.pending ? 'measured point to point while the sea route is worked out…' : 'measured point to point') +
        (gatesUsed.length ? `, via the ${gatesUsed.some(g => /Suez/.test(g.label)) ? 'Suez Canal' : 'Strait of Gibraltar'}.` : '.'))
    : 'Choose a departure and destination port, or click the map to add points.';

  const speed = num('speed');
  const mainLph = toL(num('mainBurn'));
  const genUnderwayLph = toL(num('genUnderway'));
  const portDays = num('portDays'), portGenLph = toL(num('portGenBurn')), portGenHours = num('portGenHours');
  const onBoardL = toL(num('onBoard')), capacityL = toL(num('capacity'));
  const reservePct = num('reserve');
  const price = num('price'), cur = $('currency').value;

  const out = $('results');
  if (!(nm > 0) || !(speed > 0)) {
    lastPlan = null;
    out.innerHTML = '<p class="hint">Results appear once there is a distance and a cruising speed.</p>';
    $('speedTable').innerHTML = ''; $('stops').innerHTML = '';
    return;
  }

  // More fuel aboard than the tanks hold can't be right (audit, 20 Dec 2026): ask for the figures to be checked
  // rather than offer a plan that doesn't add up.
  if (capacityL > 0 && onBoardL > capacityL) {
    lastPlan = null;
    out.innerHTML = `<p class="warning"><strong>Please check the tank figures.</strong> The fuel on board (${fmt(fromL(onBoardL))} ${u}) is more than the usable tank capacity (${fmt(fromL(capacityL))} ${u}).</p>`;
    $('speedTable').innerHTML = ''; $('stops').innerHTML = '';
    return;
  }

  const hours = nm / speed;
  const mainL = hours * mainLph;
  const genUnderL = hours * genUnderwayLph;
  const portL = portDays * portGenHours * portGenLph;
  const needL = mainL + genUnderL + portL;
  const reserveL = needL * reservePct / 100;
  const totalL = needL + reserveL;
  const fits = !(capacityL > 0) || totalL <= capacityL;
  const shortL = capacityL > 0 ? totalL - capacityL : 0;
  // Never order more than the tanks can take: if the passage needs more, fill up
  // now and take the rest at a stop along the way.
  const orderL = fits ? Math.max(0, totalL - onBoardL) : Math.max(0, capacityL - onBoardL);

  const d = Math.floor(hours / 24), h = Math.floor(hours % 24), m = Math.round((hours * 60) % 60);
  const time = `${d ? d + ' d ' : ''}${h} h ${m} min`;
  const tonnes = l => l / 1000 * (density - 1.1) / 1000;   // weight in air, as the converters (audit, 20 Dec 2026)
  const row = (label, l, cls = '') => `<tr class="${cls}"><th scope="row">${label}</th><td>${fmt(fromL(l))} ${u}</td><td>${fmt(tonnes(l), 2)} t</td></tr>`;

  out.innerHTML = `
    <div class="answer">
      ${fits ? 'Order' : 'Fill the tanks: order'} <strong>${fmt(fromL(orderL))} ${u}</strong> (${fmt(tonnes(orderL), 2)} t)
      ${price > 0 ? `<br><small>Estimated cost ${cur}${fmt(fromL(orderL) * price, 2)}</small>` : ''}
    </div>
    ${fits ? '' : `<p class="warning"><strong>More than the tanks hold.</strong> The passage needs ${fmt(fromL(shortL))} ${u} more than the usable tank capacity, so take that at a refuelling stop along the way. Ports along the route are listed below.</p>`}
    <table class="results calc-table">
      <tbody>
        <tr><th scope="row">Distance</th><td colspan="2">${fmt(nm)} nm (${fmt(nm * NM_KM)} km)${override > 0 ? ' <span class="hint">entered</span>' : ''}</td></tr>
        <tr><th scope="row">Time underway at ${fmt(speed, 1)} kn</th><td colspan="2">${time}</td></tr>
        ${row('Main engines', mainL)}
        ${row('Generators underway', genUnderL)}
        ${portDays > 0 ? row(`Generators in port or at anchor (${fmt(portDays, 1)} days)`, portL) : ''}
        ${row('Fuel needed', needL, 'sub')}
        ${row(`Reserve (${fmt(reservePct)}%)`, reserveL)}
        ${row('Total including reserve', totalL, 'sub')}
        ${row('Already on board', onBoardL)}
        ${row(fits ? 'To order' : 'To order now (fills the tanks)', orderL, 'total')}
        ${fits ? '' : row('Still needed at a refuelling stop', shortL)}
      </tbody>
    </table>`;

  lastPlan = {
    from: route.from?.name || '', to: route.to?.name || '', nm, speed, time, unit: u,
    order: fromL(orderL), orderT: tonnes(orderL), total: fromL(totalL), onBoard: fromL(onBoardL),
    capacity: capacityL > 0 ? fromL(capacityL) : null, reservePct, fits, short: fits ? 0 : fromL(shortL),
    density, price, cur, routed: seaReady(), stops: [],
  };

  // Speed comparison (cube law estimate for main engines; generators by time).
  const speeds = [-4, -2, 0, 2, 4].map(dv => speed + dv).filter(v => v > 0);
  $('speedTable').innerHTML = `
    <table class="results calc-table">
      <thead><tr><th>Speed</th><th>Time</th><th>Fuel for the passage</th><th>vs ${fmt(speed, 1)} kn</th></tr></thead>
      <tbody>${speeds.map(v => {
        const hrs = nm / v;
        const l = hrs * mainLph * (v / speed) ** 3 + hrs * genUnderwayLph + portL;
        const diff = l - needL;
        const dd = Math.floor(hrs / 24), hh = Math.round(hrs % 24);
        return `<tr${v === speed ? ' class="sub"' : ''}><th scope="row">${fmt(v, 1)} kn</th><td>${dd ? dd + ' d ' : ''}${hh} h</td><td>${fmt(fromL(l))} ${u}</td><td>${v === speed ? '–' : (diff > 0 ? '+' : '') + fmt(fromL(diff)) + ' ' + u}</td></tr>`;
      }).join('')}</tbody>
    </table>`;

  // Refuelling stops: planned around the yacht's range, plus key transit hubs on the route.
  stopMarkers.forEach(mk => mk.remove()); stopMarkers = [];
  const cands = routeCandidates();
  const hubsOnRoute = cands.filter(c => c.hub && c.detour <= hubAllowance(routeNm));
  const fuelPerNm = (mainLph + genUnderwayLph) / speed;
  const rangeNm = capacityL > 0 && fuelPerNm > 0 ? (capacityL / (1 + reservePct / 100)) / fuelPerNm : 0;
  const css = getComputedStyle(document.documentElement);
  const purple = css.getPropertyValue('--rf-purple-900').trim() || '#1F064F';
  const detour = c => c.detour < 5 ? 'on the route' : `about ${fmt(c.detour)} nm extra`;
  const hubTag = c => (c.hub ? ' <span class="tag">Transit hub</span>' : '');

  let html = '';
  if (points().length < 2 && !(override > 0)) {
    html = '';
  } else if (override > 0 && points().length < 2) {
    html = '<p class="hint">Choose the departure and destination to see refuelling stops along the route.</p>';
  } else if (!(rangeNm > 0)) {
    html = '<p class="hint">Enter the usable tank capacity to plan refuelling stops around the yacht&rsquo;s range.</p>';
  } else if (fits) {
    html = `<p>No refuelling stop needed: on full tanks, keeping a ${fmt(reservePct)}% reserve, the range is about <strong>${fmt(rangeNm)} nm</strong>.</p>`;
  } else {
    const { stops, gap } = planStops(cands, rangeNm, routeNm);
    if (lastPlan) lastPlan.stops = stops.map(st => `${st.name}, ${st.country} (${fmt(st.along)} nm along)`);
    html = `<p>On full tanks, keeping a ${fmt(reservePct)}% reserve, the range is about <strong>${fmt(rangeNm)} nm</strong>. Suggested stops, each chosen towards the end of a leg:</p>`;
    if (stops.length) {
      html += `<ol class="stop-list planned">${stops.map(st =>
        `<li><strong>${esc(st.name)}</strong>, ${esc(st.country)}${hubTag(st)}<br><span class="hint">${fmt(st.along)} nm along the route · ${fmt(st.legNm)} nm from the previous point · ${detour(st)}</span></li>`).join('')}</ol>`;
      const last = stops[stops.length - 1];
      if (!gap) html += `<p class="hint">Then ${fmt(routeNm - last.along)} nm to the destination.</p>`;
    }
    if (gap) {
      html += `<p class="warning">No port in our network is within range between ${fmt(gap.from)} and ${fmt(gap.to)} nm along the route. Add waypoints to follow a route with fuel stops, or check the range figures.</p>`;
    }
    if (map) stops.forEach((st, i) => stopMarkers.push(
      L.marker([st.lat, st.lon], { icon: L.divIcon({ className: 'rf-stop', html: `<span>${i + 1}</span>`, iconSize: [22, 22], iconAnchor: [11, 11] }) })
        .bindTooltip(`Stop ${i + 1}: ${st.name}, ${st.country}`).addTo(map)));
  }
  if (hubsOnRoute.length) {
    html += `<h3>Key transit ports on this route</h3><ul class="stop-list">${hubsOnRoute.map(h =>
      `<li><strong>${esc(h.name)}</strong>, ${esc(h.country)} <span class="hint">${fmt(h.along)} nm along · ${detour(h)}</span></li>`).join('')}</ul>`;
  }
  highlightHubs(hubsOnRoute);
  $('stops').innerHTML = html;
  storePlan();
}

// ---------- wiring ----------
function setEnd(which) {
  const p = findPlace($(which).value);
  route[which] = p ? { lat: p.lat, lon: p.lon, label: p.kind === 'port' ? p.label : `${p.label}: distance to ${p.via}`, name: p.kind === 'port' ? p.label : p.name } : null;
  $(which + 'Note').textContent = p && p.kind !== 'port'
    ? `Distance measured to ${p.via}. Choose a port for a more exact figure.`
    : ($(which).value.trim() && !p ? 'Not found: choose a port, island or country from the list.' : '');
  update(true);
}

document.addEventListener('click', e => {
  const r = e.target.closest('[data-remove]');
  if (r) { route.waypoints.splice(+r.dataset.remove, 1); map.closePopup(); update(false); }
});
$('from').addEventListener('change', () => setEnd('from'));
$('to').addEventListener('change', () => setEnd('to'));
$('clearWaypoints').addEventListener('click', () => { route.waypoints = []; update(false); });
$('print').addEventListener('click', () => window.print());
// ---------- the plan, for the enquiry form ----------
// The latest plan is kept in this browser (assets/js/cta.js); the enquiry form
// adds it to the email after the visitor's own details.
function planUrl() {
  const q = new URLSearchParams();
  if ($('from').value.trim()) q.set('from', $('from').value.trim());
  if ($('to').value.trim()) q.set('to', $('to').value.trim());
  if (route.waypoints.length) q.set('wp', route.waypoints.map(w => `${w.lat.toFixed(3)},${w.lon.toFixed(3)}`).join(';'));
  for (const [k, id] of URL_FIELDS) { const v = $(id).value; if (v !== '') q.set(k, v); }
  return location.origin + location.pathname + '?' + q.toString();
}
function storePlan() {
  const p = lastPlan;
  if (!p || !(p.from || p.to)) return;
  const unitCode = $('unit').value;
  const f = [
    ['Route', `${p.from || '–'} to ${p.to || '–'}${route.waypoints.length ? ` (via ${route.waypoints.length} waypoint${route.waypoints.length > 1 ? 's' : ''})` : ''}`],
    ['Distance', `${fmt(p.nm)} nm${p.routed ? ' (sea route)' : ''}, about ${p.time} at ${fmt(p.speed, 1)} knots`],
    ['Main engines', `${fmt1(num('mainBurn'), 1)} ${p.unit} per hour`],
    ['Generators underway', `${fmt1(num('genUnderway'), 1)} ${p.unit} per hour`],
    num('portDays') > 0 ? ['Time in port or at anchor', `${fmt1(num('portDays'), 1)} days, generators ${fmt1(num('portGenHours'), 1)} h/day at ${fmt1(num('portGenBurn'), 1)} ${p.unit} per hour`] : null,
    ['Fuel needed incl. reserve', `${fmt(p.total)} ${p.unit} (${fmt(p.reservePct)}% reserve)`],
    ['Fuel on board', `${fmt(p.onBoard)} ${p.unit}`],
    p.capacity ? ['Usable tank capacity', `${fmt(p.capacity)} ${p.unit}`] : null,
    ['Quantity to order', `${fmt(p.order)} ${p.unit} (about ${fmt(p.orderT, 2)} t in air at ${fmt(p.density)} kg/m³)`],
    p.fits ? null : ['Still needed at a refuelling stop', `${fmt(p.short)} ${p.unit}`],
    p.stops.length ? ['Suggested refuelling stops', p.stops.join('; ')] : null,
    p.price > 0 ? ['Price used for the estimate', `${p.cur}${fmt(p.price, 2)} per ${p.unit.replace(/s$/, '')}`] : null,
  ].filter(Boolean).map(([label, value]) => ({ label, value }));
  savePlan({
    title: 'Passage plan from the fuel calculator',
    summary: `${p.from || 'Departure'} to ${p.to || 'destination'}: order ${fmt(p.order)} ${p.unit}`,
    url: planUrl(), fields: f,
    prefill: {
      location: p.from || '', quantity: Math.round(p.order), unit: unitCode,
      capacity: p.capacity ? Math.round(p.capacity) : '', onBoard: Math.round(p.onBoard) || '',
    },
  });
}

// ---------- the yacht's figures, kept for next time ----------
// Consumption, tank and preference figures are saved in this browser as they are
// typed, and filled in again on the next visit. "Forget my figures" clears them.
const SAVED = 'rf.calc.yacht';
const YACHT_FIELDS = ['unit', 'density', 'speed', 'mainBurn', 'genUnderway', 'portGenHours', 'portGenBurn', 'capacity', 'reserve', 'currency'];
const URL_FIELDS = [['speed', 'speed'], ['dist', 'distanceOverride'], ['unit', 'unit'], ['dens', 'density'], ['main', 'mainBurn'],
  ['gen', 'genUnderway'], ['pd', 'portDays'], ['pgh', 'portGenHours'], ['pgb', 'portGenBurn'], ['onb', 'onBoard'],
  ['cap', 'capacity'], ['res', 'reserve'], ['price', 'price'], ['cur', 'currency']];
function saveFigures() {
  const o = {};
  for (const id of YACHT_FIELDS) o[id] = $(id).value;
  try { localStorage.setItem(SAVED, JSON.stringify(o)); } catch { /* private browsing */ }
  showSaved(true);
}
function showSaved(on) {
  $('savedNote').hidden = !on;
  if (on) $('forgotNote').hidden = true;
}
function setUnitLabels() {
  document.querySelectorAll('[data-unit]').forEach(l => { l.textContent = VOLUME_UNITS[$('unit').value].word; });
}
// Fill fields from saved figures, then from a shared plan link (which wins).
function restore() {
  let saved = null;
  try { saved = JSON.parse(localStorage.getItem(SAVED)); } catch { /* ignore */ }
  if (saved) for (const id of YACHT_FIELDS) if (saved[id] != null && saved[id] !== '') $(id).value = saved[id];
  showSaved(!!saved);
  const q = new URLSearchParams(location.search);
  for (const [k, id] of URL_FIELDS) if (q.has(k)) $(id).value = q.get(k);
  if (q.has('from')) $('from').value = q.get('from');
  if (q.has('to')) $('to').value = q.get('to');
  if (q.has('wp')) {
    route.waypoints = q.get('wp').split(';').map(s => s.split(',').map(Number))
      .filter(([lat, lon]) => Number.isFinite(lat) && Number.isFinite(lon) && Math.abs(lat) <= 90)
      .map(([lat, lon]) => ({ lat, lon, label: 'Waypoint' }));
  }
  if (!VOLUME_UNITS[$('unit').value]) $('unit').value = 'L';
  setUnitLabels();
  return q.has('from') || q.has('to');
}
$('forgetFigures').addEventListener('click', () => {
  try { localStorage.removeItem(SAVED); } catch { /* ignore */ }
  showSaved(false);
  $('forgotNote').hidden = false;
});

let currentUnit = $('unit').value;
const VOLUME_INPUTS = ['mainBurn', 'genUnderway', 'portGenBurn', 'onBoard', 'capacity'];
$('unit').addEventListener('change', () => {
  // Convert the figures already entered so the quantities stay the same.
  const factor = VOLUME_UNITS[currentUnit].litres / VOLUME_UNITS[$('unit').value].litres;
  for (const id of VOLUME_INPUTS) {
    const v = parseFloat($(id).value);
    if (Number.isFinite(v)) $(id).value = +(v * factor).toFixed(2);
  }
  const p = parseFloat($('price').value);   // price per unit converts the other way
  if (Number.isFinite(p)) $('price').value = +(p / factor).toFixed(4);
  currentUnit = $('unit').value;
  setUnitLabels();
  saveFigures();
  calculate();
});
document.querySelectorAll('.calc-inputs input, .calc-inputs select').forEach(el => {
  if (['from', 'to', 'unit'].includes(el.id)) return;
  el.addEventListener('input', calculate);
  el.addEventListener('change', calculate);
  if (YACHT_FIELDS.includes(el.id)) el.addEventListener('change', saveFigures);
});

const fromLink = restore();
currentUnit = $('unit').value;
const portsReady = loadPorts();
portsReady.then(() => {
  calculate();
  // a plan from a link, or a place typed (or restored by the browser) before the port list had arrived
  if ($('from').value && (fromLink || !route.from)) setEnd('from');
  if ($('to').value && (fromLink || !route.to)) setEnd('to');
});
calculate();

// The map: started when half of it is on screen, when someone heads for the route boxes or the map, or at once
// for a plan from a link. Then it draws every location and whatever route is already set.
let mapStarting = null;
function startMap() {
  mapStarting ??= loadLeaflet().then(() => {
    initMap();
    return portsReady.then(() => { drawLocations(); drawRoute(true); calculate(); });
  }).catch(e => { mapStarting = null; console.error(e); });
  return mapStarting;
}
const mapBox = document.getElementById('map');
if (fromLink) startMap();
else {
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(es => { if (es.some(e => e.intersectionRatio >= 0.5)) { io.disconnect(); startMap(); } }, { threshold: [0.5] });
    io.observe(mapBox);
  } else startMap();
  for (const t of ['pointerover', 'pointerdown', 'touchstart', 'focusin']) mapBox.addEventListener(t, startMap, { once: true, passive: true });
  for (const id of ['from', 'to']) $(id).addEventListener('focus', startMap, { once: true });
}
