// Cinematic finish for the front-page globe (home-intro.js).
//
//   Grade      Mapbox's own adjustments to the satellite image (saturation, contrast, hue,
//              brightness), plus a soft purple tint over it (a soft-light CSS layer)
//   Space      space colour, faint stars and the atmosphere rim (Mapbox fog)
//   Vignette   darkened corners (CSS gradient)
//   Grain      faint film grain (CSS noise texture, optionally moving)
//   Hub glow   the gold transit-hub pins pulse with a soft gold glow; other pins twinkle
//   Lens glow  a sun flare off the globe's edge, with a horizontal streak and ghosts (CSS)
//
// TRIAL (5 Dec 2026): a "Tune" panel (bottom left of the front page) adjusts all of this
// live; its settings are kept in this browser and "Copy settings" gives the values to bake
// into FX below. Visitors never see the panel (John, 19 Dec 2026): it, and the "Replay intro" button, show only
// with ?dev in the address, and saved tuning is only used then too.
export const TUNE_PANEL = /[?&]dev(=|&|$)/.test(location.search);

// John's settings from the Tune panel, 5 Dec 2026
export const FX = {
  grade: { on: true, saturation: 0.05, contrast: 0.35, hue: 2, brightness: 1, tint: 0.28 },
  space: { on: true, spaceColor: '#4c339e', stars: 0.09, haze: '#bad2eb', rim: '#855b00', rimWidth: 0.045 },
  vignette: { on: true, strength: 1, size: 58 },
  grain: { on: false, amount: 0.23, moving: true },
  hubs: { on: true, glow: 0.7, speed: 1, twinkle: 0.25 },
  flare: { on: true, x: 87, y: 18, size: 260, intensity: 0.7, streak: true, ghosts: false, drift: true },
};

const KEY = 'rf-globe-fx-2';
const deep = o => JSON.parse(JSON.stringify(o));
let fx = deep(FX);
if (TUNE_PANEL) {
  try { const saved = JSON.parse(localStorage.getItem(KEY) || 'null'); if (saved) for (const k in fx) Object.assign(fx[k], saved[k] || {}); } catch (e) { /* no storage */ }
}
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(fx)); } catch (e) { /* no storage */ } };

let map = null;
const backdrop = document.querySelector('.hi-backdrop');

// ---------------------------------------------------------------- CSS layers

const layer = document.createElement('div');
layer.className = 'hi-fx';
layer.innerHTML = `<div class="fx-tint"></div><div class="fx-vignette"></div>
  <div class="fx-flare"><i class="fl-halo"></i><i class="fl-core"></i><i class="fl-streak"></i></div>
  <div class="fx-ghosts"><i></i><i></i><i></i></div>
  <div class="fx-grain"></div>`;
backdrop?.querySelector('.hi-mask')?.after(layer);
const ghosts = [...layer.querySelectorAll('.fx-ghosts i')];

function applyCss() {
  const s = layer.style, g = fx.grade, v = fx.vignette, n = fx.grain, f = fx.flare;
  s.setProperty('--tint', g.on ? g.tint : 0);
  s.setProperty('--vig', v.on ? v.strength : 0);
  s.setProperty('--vig-size', v.size + '%');
  s.setProperty('--grain', n.on ? n.amount : 0);
  layer.classList.toggle('grain-moving', n.on && n.moving);
  s.setProperty('--fl-on', f.on ? 1 : 0);
  s.setProperty('--fl-x', f.x + '%');
  s.setProperty('--fl-y', f.y + '%');
  s.setProperty('--fl-size', f.size + 'px');
  s.setProperty('--fl-i', f.intensity);
  layer.classList.toggle('fl-streak-on', f.streak);
  layer.classList.toggle('fl-drift', f.drift);
  // ghosts sit on the line from the flare through the centre of the screen, as in a real lens
  ghosts.forEach((el, i) => {
    const k = [0.55, 1.25, 1.6][i], sz = [0.22, 0.12, 0.34][i];
    el.style.left = (f.x + (50 - f.x) * k) + '%';
    el.style.top = (f.y + (50 - f.y) * k) + '%';
    el.style.width = el.style.height = (f.size * sz) + 'px';
    el.style.opacity = f.on && f.ghosts ? 1 : 0;
  });
}
applyCss();

// ---------------------------------------------------------------- Mapbox

function rasterLayers() {
  return map.getStyle().layers.filter(l => l.type === 'raster').map(l => l.id);
}
function applyMap() {
  if (!map || !map.isStyleLoaded()) return;
  const g = fx.grade, sp = fx.space;
  for (const id of rasterLayers()) {
    map.setPaintProperty(id, 'raster-saturation', g.on ? g.saturation : 0);
    map.setPaintProperty(id, 'raster-contrast', g.on ? g.contrast : 0);
    map.setPaintProperty(id, 'raster-hue-rotate', g.on ? g.hue : 0);
    map.setPaintProperty(id, 'raster-brightness-max', g.on ? g.brightness : 1);
  }
  map.setFog(sp.on
    ? { 'range': [0.8, 8], 'color': sp.haze, 'high-color': sp.rim, 'horizon-blend': sp.rimWidth, 'space-color': getComputedStyle(document.documentElement).getPropertyValue('--rf-globe-space').trim() || sp.spaceColor, 'star-intensity': sp.stars }
    : { 'range': [0.8, 8], 'color': 'rgba(186, 210, 235, 0.9)', 'high-color': '#245bde', 'horizon-blend': 0.03, 'space-color': '#000000', 'star-intensity': 0 });
  if (map.getLayer('rf-hub-glow')) map.setLayoutProperty('rf-hub-glow', 'visibility', fx.hubs.on ? 'visible' : 'none');
  if (!fx.hubs.on && map.getLayer('rf-pins-loc')) map.setPaintProperty('rf-pins-loc', 'icon-opacity', 1);
}

// Called by home-intro.js once the style and pins are in.
export function fxMap(m) {
  map = m;
  if (!map.getLayer('rf-hub-glow') && map.getSource('rf-locations')) {
    map.addLayer({
      id: 'rf-hub-glow', type: 'circle', source: 'rf-locations', filter: ['==', ['get', 'hub'], 1],
      paint: { 'circle-color': getComputedStyle(document.documentElement).getPropertyValue('--rf-gold-300').trim() || '#F7BF4A', 'circle-radius': 18, 'circle-blur': 1, 'circle-opacity': 0.5, 'circle-pitch-alignment': 'viewport' }
    }, map.getLayer('rf-pins-hub') ? 'rf-pins-hub' : undefined);
  }
  applyMap();
}

// Called every frame while the globe is drawing: g = seconds since the globe entered (on a bar line),
// bar = one propeller turn. The hubs pulse once per turn (at speed 1), widest on each bar line.
let lastTwinkle = 0;
export function fxTick(now, g = now / 1000, bar = 2.4) {
  if (!map || !fx.hubs.on) return;
  const h = fx.hubs, t = g / bar * h.speed;             // in turns
  const pulse = 0.5 + 0.5 * Math.cos(t * 2 * Math.PI);
  if (map.getLayer('rf-hub-glow')) {
    map.setPaintProperty('rf-hub-glow', 'circle-radius', 14 + 12 * pulse);
    map.setPaintProperty('rf-hub-glow', 'circle-opacity', h.glow * (0.35 + 0.4 * (1 - pulse)));
  }
  // twinkle: each ordinary pin dims and brightens on its own phase (set ~8 times a second)
  if (h.twinkle > 0 && now - lastTwinkle > 120 && map.getLayer('rf-pins-loc')) {
    lastTwinkle = now;
    const phase = t % 1;                                 // each pin twinkles once per turn, on its own phase
    map.setPaintProperty('rf-pins-loc', 'icon-opacity',
      ['-', 1, ['*', h.twinkle, ['abs', ['-', ['*', 2, ['%', ['+', ['%', ['*', ['abs', ['get', 'lat']], 7.31], 1], phase], 1]], 1]]]]);
  }
}

// ---------------------------------------------------------------- Tune panel (TRIAL)

const CONTROLS = [
  ['grade', 'Colour grade', [['saturation', 'Saturation', -1, 1, 0.01], ['contrast', 'Contrast', -1, 1, 0.01], ['hue', 'Hue shift', -40, 40, 1], ['brightness', 'Highlights', 0.5, 1, 0.01], ['tint', 'Purple tint', 0, 0.6, 0.01]]],
  ['space', 'Space and rim', [['spaceColor', 'Space colour', 'color'], ['stars', 'Stars', 0, 1, 0.01], ['haze', 'Haze colour', 'color'], ['rim', 'Rim colour', 'color'], ['rimWidth', 'Rim width', 0, 0.3, 0.005]]],
  ['vignette', 'Vignette', [['strength', 'Strength', 0, 1, 0.01], ['size', 'Clear centre', 10, 80, 1]]],
  ['grain', 'Film grain', [['amount', 'Amount', 0, 0.5, 0.01], ['moving', 'Moving', 'bool']]],
  ['hubs', 'Hub glow', [['glow', 'Glow', 0, 1, 0.01], ['speed', 'Speed', 0.2, 3, 0.05], ['twinkle', 'Pin twinkle', 0, 0.8, 0.01]]],
  ['flare', 'Lens glow', [['x', 'Across', -10, 110, 1], ['y', 'Down', -10, 110, 1], ['size', 'Size', 60, 700, 5], ['intensity', 'Intensity', 0, 1.5, 0.01], ['streak', 'Streak', 'bool'], ['ghosts', 'Ghosts', 'bool'], ['drift', 'Drift', 'bool']]],
];

function update() { applyCss(); applyMap(); save(); }

function buildPanel() {
  const wrap = document.createElement('div');
  wrap.className = 'fx-panel';
  wrap.innerHTML = `<div class="fx-bar"><button type="button" class="fx-toggle" aria-expanded="false">Tune globe</button><button type="button" class="fx-toggle fx-replay">Replay intro</button></div><div class="fx-body" hidden></div>`;
  // Replay intro: back to the top and reload, so the logo animation plays again from the start
  wrap.querySelector('.fx-replay').addEventListener('click', () => {
    try { history.scrollRestoration = 'manual'; } catch (e) { /* older browsers */ }
    scrollTo(0, 0);
    location.reload();
  });
  const body = wrap.querySelector('.fx-body');
  const btn = wrap.querySelector('.fx-toggle:not(.fx-replay)');
  btn.addEventListener('click', () => { body.hidden = !body.hidden; btn.setAttribute('aria-expanded', String(!body.hidden)); });
  const render = () => {
    body.innerHTML = '<p class="fx-note">Trial panel: settings are kept in this browser only.</p>';
    for (const [group, title, rows] of CONTROLS) {
      const sec = document.createElement('fieldset');
      sec.innerHTML = `<legend><label><input type="checkbox" ${fx[group].on ? 'checked' : ''}> ${title}</label></legend>`;
      sec.querySelector('legend input').addEventListener('change', e => { fx[group].on = e.target.checked; update(); });
      for (const [key, label, a, b, step] of rows) {
        const row = document.createElement('label');
        row.className = 'fx-row';
        const val = fx[group][key];
        if (a === 'color') row.innerHTML = `<span>${label}</span><input type="color" value="${val}">`;
        else if (a === 'bool') row.innerHTML = `<span>${label}</span><input type="checkbox" ${val ? 'checked' : ''}>`;
        else row.innerHTML = `<span>${label}</span><input type="range" min="${a}" max="${b}" step="${step}" value="${val}"><output>${val}</output>`;
        const input = row.querySelector('input'), out = row.querySelector('output');
        input.addEventListener('input', () => {
          fx[group][key] = a === 'color' ? input.value : a === 'bool' ? input.checked : parseFloat(input.value);
          if (out) out.textContent = input.value;
          update();
        });
        sec.appendChild(row);
      }
      body.appendChild(sec);
    }
    const actions = document.createElement('div');
    actions.className = 'fx-actions';
    actions.innerHTML = '<button type="button" data-a="copy">Copy settings</button><button type="button" data-a="reset">Reset</button><button type="button" data-a="none">All off</button>';
    actions.addEventListener('click', async e => {
      const a = e.target.dataset.a;
      if (a === 'copy') {
        const text = JSON.stringify(fx, null, 1);
        try { await navigator.clipboard.writeText(text); e.target.textContent = 'Copied'; } catch (err) { prompt('Settings:', text); }
        setTimeout(() => { e.target.textContent = 'Copy settings'; }, 1500);
        return;
      }
      if (a === 'reset') fx = deep(FX);
      if (a === 'none') for (const k in fx) fx[k].on = false;
      update(); render();
    });
    body.appendChild(actions);
  };
  render();
  document.body.appendChild(wrap);
}
if (TUNE_PANEL && backdrop) buildPanel();
