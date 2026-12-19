// Development aid: the "Adjust intro" button and panel on the front page of the dev site.
//
// It adjusts the animated logo (assets/js/logo-intro.js) live, keeps the adjustments on this browser
// (dropped automatically if the built-in settings change), and copies them as settings to paste back.
// home-intro.js downloads it only when the address has ?dev in it (19 Dec 2026), and waits for it
// before the first frame, so saved adjustments are in place. Visitors never download it.
import * as logo from './logo-intro.js?v=c8309431';

// Only with ?dev in the address, on any host (John, 19 Dec 2026): visitors never see "Adjust intro".
const DEV = /[?&]dev(=|&|$)/.test(location.search);
const KEY = 'rf-logo-intro-adjustments';


function hash(s){ let h = 2166136261; for (let i = 0; i < s.length; i++){ h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return (h >>> 0).toString(36); }
const BASE = hash(JSON.stringify(logo.DEFAULTS));
function merge(base, over){
  for (const k in over){
    if (!(k in base)) continue;
    if (over[k] && typeof over[k] === 'object' && base[k] && typeof base[k] === 'object') merge(base[k], over[k]);
    else if (typeof over[k] === typeof base[k]) base[k] = over[k];
  }
  return base;
}
function load(){
  try {
    const s = JSON.parse(localStorage.getItem(KEY) || 'null');
    if (s && s.base === BASE && s.cfg) return merge(JSON.parse(JSON.stringify(logo.DEFAULTS)), s.cfg);
    if (s) localStorage.removeItem(KEY);       // made against older built-in settings: no longer applies
  } catch (e) { /* storage unavailable: adjustments last until the page is closed */ }
  return null;
}
function save(){ try { localStorage.setItem(KEY, JSON.stringify({ base: BASE, cfg: logo.cfg })); } catch (e) {} }
function forget(){ try { localStorage.removeItem(KEY); } catch (e) {} }
const differs = () => JSON.stringify(logo.cfg) !== JSON.stringify(logo.DEFAULTS);

const get = (o, k) => k.split('.').reduce((a, b) => a[b], o);
const set = (o, k, v) => { const ks = k.split('.'); const last = ks.pop(); ks.reduce((a, b) => a[b], o)[last] = v; };

const CSS = `
/* same look as the globe's trial buttons (.fx-toggle in site.css), which it sits beside when they are there */
.lt-btn{display:inline-flex;align-items:center;gap:6px;background:rgb(31 6 79/.92);color:#F7BF4A;border:1px solid #F7BF4A;border-radius:999px;
  padding:6px 12px;font:700 12px/1.35 system-ui,sans-serif;cursor:pointer}
.lt-btn.lt-alone{position:fixed;left:12px;bottom:calc(12px + env(safe-area-inset-bottom,0px));z-index:2000}
.lt-btn:focus-visible{outline:2px solid #fff;outline-offset:2px}
.lt-btn[aria-expanded="true"]{background:#F7BF4A;color:#1F064F}
.lt-dot{width:7px;height:7px;border-radius:50%;background:currentColor;box-shadow:0 0 0 2px rgb(31 6 79/.92)}
.lt-panel{position:fixed;right:16px;bottom:calc(16px + env(safe-area-inset-bottom,0px));z-index:2101;width:min(390px,calc(100vw - 32px));
  max-height:calc(100vh - 96px);max-height:calc(100dvh - 96px);overflow:auto;overscroll-behavior:contain;box-sizing:border-box;
  background:#0e0a1a;color:#e6e1f2;border:1px solid #2b2244;border-radius:14px;padding:14px 16px 16px;
  font:12.5px/1.35 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;box-shadow:0 18px 50px rgb(0 0 0/.6);text-align:left}
.lt-panel *{box-sizing:border-box}
.lt-panel [hidden]{display:none!important}
.lt-head{display:flex;align-items:center;gap:10px;margin-bottom:8px}
.lt-head strong{font-size:13px;letter-spacing:.02em}
.lt-clock{margin-left:auto;font-variant-numeric:tabular-nums;color:#9a92b3}
.lt-x{background:none;border:0;color:#9a92b3;font-size:20px;line-height:1;cursor:pointer;padding:2px 6px}
.lt-x:hover{color:#e6e1f2}
.lt-transport{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:6px}
.lt-transport button{background:#1F064F;color:#fff;border:1px solid #3b2380;border-radius:8px;padding:7px 11px;font:600 12px system-ui,sans-serif;cursor:pointer}
.lt-transport button:hover{background:#341D6D}
.lt-panel select{background:#171129;color:#e6e1f2;border:1px solid #2b2244;border-radius:6px;padding:4px 6px;font-size:12px;max-width:200px}
.lt-transport input[type=range]{flex:1 1 120px;min-width:0;accent-color:#9A83F4}
.lt-panel :focus-visible{outline:2px solid #9A83F4;outline-offset:2px}
.lt-note{color:#9a92b3;font-size:11.5px;margin:4px 0 8px}
.lt-note b{color:#F7BF4A;font-weight:600}
.lt-panel details{border-top:1px solid #2b2244;padding:4px 0}
.lt-panel summary{cursor:pointer;list-style:none;padding:8px 0 6px;font-size:11px;text-transform:uppercase;letter-spacing:.08em;color:#9a92b3;display:flex;align-items:center;gap:8px}
.lt-panel summary::-webkit-details-marker{display:none}
.lt-panel summary::before{content:"";width:6px;height:6px;border-right:1.5px solid currentColor;border-bottom:1.5px solid currentColor;transform:rotate(-45deg)}
.lt-panel details[open]>summary::before{transform:rotate(45deg)}
.lt-panel summary:hover{color:#e6e1f2}
.lt-panel h5{margin:10px 0 2px;font-size:12px;font-weight:600;color:#e6e1f2}
.lt-knob{display:grid;grid-template-columns:1fr 84px 86px;gap:8px;align-items:center;padding:3px 0}
.lt-knob.lt-tempo{padding:6px 0 4px;font-weight:600}
.lt-ruler{display:grid;grid-template-columns:repeat(4,1fr);gap:4px;margin:4px 0 2px}
.lt-ruler .lt-bar{display:grid;grid-template-columns:repeat(5,1fr);gap:2px;position:relative;padding-top:13px}
.lt-ruler .lt-bar::before{content:attr(data-name);position:absolute;left:0;top:0;font-size:10px;letter-spacing:.06em;text-transform:uppercase;color:#9a92b3}
.lt-ruler i{display:block;height:8px;border-radius:2px;background:#241b3d}
.lt-ruler i:first-child{background:#3a2d63}
.lt-ruler i.on{background:#6c58c9}
.lt-ruler i.now{background:#F7BF4A}
.lt-knob input[type=range]{width:100%;min-width:0;accent-color:#9A83F4;margin:0}
.lt-knob output{text-align:right;font-variant-numeric:tabular-nums;color:#9a92b3;white-space:nowrap}
.lt-pick{display:grid;grid-template-columns:1fr auto;gap:8px;align-items:center;padding:3px 0}
.lt-tick{display:flex;gap:8px;align-items:center;padding:4px 0;cursor:pointer}
.lt-tick input{width:16px;height:16px;margin:0;accent-color:#9A83F4}
.lt-tick.lt-master{padding:8px 10px;margin:4px 0 6px;background:#171129;border:1px solid #2b2244;border-radius:8px;font-weight:600}
.lt-panel.lt-plain .lt-pol{opacity:.45}
.lt-perf{font-variant-numeric:tabular-nums;background:#0a0714;border:1px solid #2b2244;border-radius:8px;padding:8px 10px;margin:6px 0;line-height:1.5}
.lt-foot{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-top:12px}
.lt-foot button{background:#171129;color:#e6e1f2;border:1px solid #2b2244;border-radius:8px;padding:7px 11px;font:600 12px system-ui,sans-serif;cursor:pointer}
.lt-panel textarea{width:100%;margin-top:8px;height:140px;background:#0a0714;color:#e6e1f2;border:1px solid #2b2244;border-radius:8px;
  font:11px/1.4 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;padding:8px;resize:vertical}
@media (max-width:600px){
  .lt-panel{left:8px;right:8px;width:auto;bottom:calc(56px + env(safe-area-inset-bottom,0px));max-height:65vh;max-height:65dvh}
}`;

const knob = (key, label, attrs, cls = '') =>
  `<label class="lt-knob ${cls}"><span>${label}</span><input type="range" data-key="${key}" ${attrs}><output></output></label>`;
const tick = (key, label, cls = 'lt-pol') => `<label class="lt-tick ${cls}"><input type="checkbox" data-key="${key}"> ${label}</label>`;
const pick = (key, label, options, cls = '') =>
  `<label class="lt-pick ${cls}"><span>${label}</span><select data-key="${key}">${options.map(([v, t]) => `<option value="${v}">${t}</option>`).join('')}</select></label>`;

const PANEL = `
  <div class="lt-head"><strong>Adjust the intro</strong><span class="lt-clock" data-ref="clock">0.00 s</span>
    <button class="lt-x" type="button" data-ref="close" aria-label="Close the adjuster">×</button></div>
  <div class="lt-transport">
    <button type="button" data-ref="replay">Replay</button>
    <button type="button" data-ref="pp">Pause</button>
    <select data-ref="speed" aria-label="Playback speed"><option value="1">1×</option><option value="0.5">½×</option><option value="0.25">¼×</option></select>
    <input data-ref="scrub" type="range" min="0" max="6" step="0.01" value="0" aria-label="Scrub the logo animation">
  </div>
  <div class="lt-ruler" data-ref="ruler" aria-hidden="true"></div>
  <p class="lt-note" data-ref="note"></p>
  ${knob('turn', 'Tempo: seconds per propeller turn', 'data-unit="s" min="1.6" max="4" step="0.05"', 'lt-tempo')}
  <label class="lt-tick lt-master"><input type="checkbox" data-key="polish"> Finishing effects (untick to compare with the plain version)</label>
  <details open><summary>Timing, in beats</summary>
    <p class="lt-note">One propeller turn is one bar of five beats, one per blade. Big moments land on bar lines (0, 5, 10, 15), where the propeller is exactly in its logo position.</p>
    <h5>Bar 1 · Draw</h5>
    ${knob('outlineIn.start', 'Outline draws in — from beat', 'data-unit="b" min="0" max="10" step="0.5"')}
    ${knob('outlineIn.dur', 'Outline draws in — beats', 'data-unit="b" min="1" max="10" step="0.5"')}
    ${knob('rev.start', 'Revolution opens — from beat', 'data-unit="b" min="0" max="10" step="0.5"', 'lt-cs-only')}
    ${knob('rev.dur', 'Revolution opens — beats', 'data-unit="b" min="1" max="10" step="0.5"', 'lt-cs-only')}
    ${knob('spinUp', 'Propeller spin-up — beats (0 = off)', 'data-unit="b" min="0" max="10" step="0.5"', 'lt-pol')}
    <h5>Bar 2 · Fill</h5>
    ${knob('outlineOut.start', 'Fill and outline out — from beat', 'data-unit="b" min="0" max="12" step="0.5"')}
    ${knob('outlineOut.dur', 'Fill and outline out — beats', 'data-unit="b" min="1" max="10" step="0.5"')}
    ${knob('fill.start', 'Fill (own timing) — from beat', 'data-unit="b" min="0" max="12" step="0.5"', 'lt-own-only')}
    ${knob('fill.dur', 'Fill (own timing) — beats', 'data-unit="b" min="1" max="10" step="0.5"', 'lt-own-only')}
    ${knob('stamp.land', 'Fuel lands on beat', 'data-unit="b" min="2" max="15" step="0.5"', 'lt-cs-only')}
    ${knob('stamp.drop', 'Fuel drop — beats', 'data-unit="b" min="0.2" max="2" step="0.05"', 'lt-cs-only')}
    ${knob('gold.start', 'Gold warm-up — from beat', 'data-unit="b" min="0" max="15" step="0.5"', 'lt-pol')}
    ${knob('gold.dur', 'Gold warm-up — beats', 'data-unit="b" min="0.5" max="10" step="0.5"', 'lt-pol')}
    ${knob('haze.start', 'Purple haze — from beat', 'data-unit="b" min="0" max="15" step="0.5"', 'lt-pol')}
    ${knob('haze.dur', 'Purple haze — beats', 'data-unit="b" min="0.5" max="15" step="0.5"', 'lt-pol')}
    <h5>Bar 3 · Shine</h5>
    ${knob('glint.start', 'Light pass — from beat', 'data-unit="b" min="0" max="20" step="0.5"', 'lt-pol')}
    ${knob('glint.dur', 'Light pass — beats', 'data-unit="b" min="0.5" max="8" step="0.5"', 'lt-pol')}
    ${knob('push.dur', 'Camera push-in — beats', 'data-unit="b" min="2" max="25" step="0.5"', 'lt-pol')}
    <h5>Bar 4 · World</h5>
    <p class="lt-note">The globe settings take effect on the next Replay, which reloads the page.</p>
    ${knob('globe.load', 'Globe starts loading — at beat', 'data-unit="b" min="0" max="25" step="0.5"')}
    ${knob('globe.at', 'Globe enters — first bar line from beat', 'data-unit="b" min="0" max="30" step="5"')}
    ${knob('globe.fade', 'Globe fade-in — beats', 'data-unit="b" min="5" max="30" step="5"')}
    ${knob('tag.delay', 'Tagline — beats after the globe enters', 'data-unit="b" min="0" max="15" step="0.5"')}
    ${knob('tag.step', 'Tagline — beats between words', 'data-unit="b" min="0.25" max="3" step="0.25"')}
    ${knob('tag.dur', 'Tagline — each word comes in over', 'data-unit="b" min="0.25" max="4" step="0.25"')}
  </details>
  <details><summary>Look</summary>
    <h5 class="lt-pol">Camera</h5>
    ${tick('push.on', 'Slow push-in on the whole logo')}
    ${knob('push.from', 'Starting size', 'data-pct="1" min="0.85" max="1" step="0.005"', 'lt-pol')}
    <h5 class="lt-pol">Propeller</h5>
    ${tick('blur.on', 'Motion blur')}
    ${knob('blur.shutter', 'Blur amount', 'data-unit="s" min="0.005" max="0.12" step="0.005"', 'lt-pol')}
    ${knob('blur.ghosts', 'Blur copies (smoothness)', 'min="4" max="24" step="1"', 'lt-pol')}
    ${tick('spark.on', 'Bright leading point on the outline')}
    ${knob('spark.strength', 'Brightness', 'min="0.2" max="2" step="0.05"', 'lt-pol')}
    ${knob('spark.tail', 'Glowing tail length', 'min="4" max="80" step="1"', 'lt-pol')}
    ${knob('spark.flare', 'Flare at the hub (0 = off)', 'min="0" max="1.5" step="0.05"', 'lt-pol')}
    ${tick('gold.on', 'Warms to Revolution Gold')}
    <h5 class="lt-cs-only">Lettering</h5>
    ${knob('rev.feather', 'Revolution — soft edge', 'min="0.05" max="1.5" step="0.05"', 'lt-cs-only')}
    ${knob('stamp.scale', 'Fuel — starting size', 'data-unit="×" min="1" max="3" step="0.05"', 'lt-cs-only')}
    ${knob('stamp.flash', 'Fuel — impact flash', 'min="0" max="2" step="0.05"', 'lt-cs-only')}
    ${knob('stamp.overshoot', 'Fuel — overshoot (0 = off)', 'data-pct="1" min="0" max="0.1" step="0.005"', 'lt-cs-only lt-pol')}
    ${knob('stamp.bounce', 'Fuel — spring, beats per bounce', 'data-unit="b" min="0.25" max="1.5" step="0.05"', 'lt-cs-only lt-pol')}
    ${knob('stamp.jolt', 'Jolt through the logo (0 = off)', 'data-unit="%" min="0" max="2" step="0.05"', 'lt-cs-only lt-pol')}
    <h5 class="lt-pol">Light pass and haze</h5>
    ${tick('glint.on', 'One light pass over the finished logo')}
    ${knob('glint.width', 'Band width', 'min="8" max="120" step="1"', 'lt-pol')}
    ${knob('glint.strength', 'Glow strength', 'min="0" max="1.5" step="0.05"', 'lt-pol')}
    ${knob('glint.dim', 'Logo dips while it passes', 'data-pct="1" min="0" max="0.4" step="0.01"', 'lt-pol')}
    ${knob('glint.angle', 'Slant', 'data-unit="°" min="-45" max="45" step="1"', 'lt-pol')}
    ${knob('haze.strength', 'Purple haze (0 = off)', 'min="0" max="1.5" step="0.05"', 'lt-pol')}
  </details>
  <details><summary>Propeller and fill style</summary>
    ${pick('fillStyle', 'Fill style', [['fade', 'fade in evenly'], ['radial', 'sweep out from centre']])}
    ${pick('fillTiming', 'Fill timing', [['outlineOut', 'same as outline drawing out'], ['own', 'own start and length']])}
    ${pick('fadeEase', 'Fade curve', [['easeInOut', 'ease in and out'], ['linear', 'steady (linear)'], ['easeIn', 'slow start'], ['easeOut', 'slow finish']], 'lt-fade-only')}
    ${knob('strokeWidth', 'Outline thickness', 'min="1" max="5" step="0.1"')}
    ${knob('gap', 'Gap between fill and outline', 'min="0" max="4" step="0.1"')}
    ${pick('drawEdge', "Outline leaves the hub along the blade's", [['anticlockwise', 'anticlockwise edge'], ['clockwise', 'clockwise edge']])}
    ${pick('afterIntro', 'After the intro', [['spin', 'keep spinning'], ['settle', 'settle to rest']])}
    ${knob('settle', 'Settle — roughly how many beats', 'data-unit="b" min="1" max="10" step="0.5"', 'lt-settle-only')}
  </details>
  <details><summary>Lettering style</summary>
    ${pick('textMode', 'Lettering style', [['centreStamp', 'Revolution opens from centre, Fuel stamps in'], ['original', 'original (letter by letter)']])}
    ${knob('text.start', 'Letters — from beat', 'data-unit="b" min="0" max="15" step="0.5"', 'lt-orig-only')}
    ${knob('text.spread', 'Sweep across — beats', 'data-unit="b" min="0.5" max="8" step="0.5"', 'lt-orig-only')}
    ${knob('text.flash', "Each letter's flash — beats", 'data-unit="b" min="0.25" max="3" step="0.125"', 'lt-orig-only')}
    ${knob('text.pop', 'Pop size', 'min="0" max="0.6" step="0.02"', 'lt-orig-only')}
    ${knob('text.bloom', 'Bloom strength', 'min="0" max="1.5" step="0.05"', 'lt-orig-only')}
    ${pick('textOrder', 'Order', [['wave', 'left → right, both lines'], ['sequential', 'Revolution, then Fuel']], 'lt-orig-only')}
  </details>
  <details data-ref="perfSec"><summary>Performance</summary>
    ${knob('minLinePx', 'Thinnest outline on screen', 'data-unit="px" min="0.5" max="2" step="0.1"')}
    <div class="lt-perf" data-ref="perf">Replay the intro to measure.</div>
  </details>
  <div class="lt-foot">
    <button type="button" data-ref="show">Show settings</button>
    <button type="button" data-ref="copy">Copy settings</button>
    <button type="button" data-ref="reset">Reset to defaults</button>
  </div>
  <textarea data-ref="out" hidden readonly aria-label="Current settings as JSON"></textarea>`;

function init(){
  const saved = load();
  if (saved) logo.setCfg(saved);

  const style = document.createElement('style'); style.textContent = CSS; document.head.appendChild(style);
  const btn = document.createElement('button');
  btn.type = 'button'; btn.className = 'lt-btn'; btn.setAttribute('aria-expanded', 'false'); btn.setAttribute('aria-controls', 'ltPanel');
  btn.innerHTML = '<span>Adjust intro</span><span class="lt-dot" hidden title="Using your adjustments"></span>';
  const panel = document.createElement('aside');
  panel.id = 'ltPanel'; panel.className = 'lt-panel'; panel.hidden = true; panel.setAttribute('aria-label', 'Adjust the intro animation');
  panel.innerHTML = PANEL;
  document.body.appendChild(panel);
  // the button joins the globe's trial buttons (bottom left) once the page's scripts have all run
  let placed = false;
  const place = () => {
    if (placed) return; placed = true;
    const bar = document.querySelector('.fx-bar');
    if (bar) bar.appendChild(btn); else { btn.classList.add('lt-alone'); document.body.appendChild(btn); }
  };
  // (it's loaded on demand by home-intro.js, so the page may already have finished loading by now)
  if (document.readyState === 'complete') setTimeout(place, 0);
  else { document.addEventListener('DOMContentLoaded', place, { once: true }); addEventListener('load', place, { once: true }); }
  // the front page turns scrolling and arrow keys into its opening move: keep those inside the panel
  for (const ev of ['keydown', 'wheel', 'touchstart', 'touchmove']) panel.addEventListener(ev, e => e.stopPropagation(), { passive: true });
  panel.addEventListener('keydown', e => { if (e.key === 'Escape') open(false); });

  const ref = k => panel.querySelector(`[data-ref="${k}"]`);
  const clock = ref('clock'), scrub = ref('scrub'), pp = ref('pp'), note = ref('note'), out = ref('out'), perfOut = ref('perf');
  const dot = btn.querySelector('.lt-dot');
  const knobs = [...panel.querySelectorAll('[data-key]')];
  let scrubbing = false, raf = 0;

  const fmt = (k, v) => {
    if (k.dataset.pct) return (v * 100).toFixed(1).replace(/\.0$/, '') + '%';
    const u = k.dataset.unit || '';
    if (u === 'b') return String(Math.round(v * 100) / 100) + ' · ' + logo.sec(v).toFixed(2) + ' s';   // beats, and that in seconds
    const st = k.getAttribute('step') || '1', d = st.includes('.') ? st.split('.')[1].length : 0;
    return (+v).toFixed(d) + (u === 's' || u === 'px' ? ' ' + u : u);
  };
  function syncKnobs(){
    for (const k of knobs){
      const v = get(logo.cfg, k.dataset.key);
      if (k.type === 'checkbox') k.checked = !!v; else k.value = v;
      const o = k.parentElement.querySelector('output');
      if (o) o.value = fmt(k, v);
    }
    const cfg = logo.cfg;
    const vis = (sel, on) => { for (const el of panel.querySelectorAll(sel)) el.hidden = !on; };
    vis('.lt-own-only', cfg.fillTiming === 'own');
    vis('.lt-fade-only', cfg.fillStyle === 'fade');
    vis('.lt-cs-only', cfg.textMode === 'centreStamp');
    vis('.lt-orig-only', cfg.textMode !== 'centreStamp');
    vis('.lt-settle-only', cfg.afterIntro === 'settle');
    panel.classList.toggle('lt-plain', !cfg.polish);
    const custom = differs();
    dot.hidden = !custom;
    note.innerHTML = custom
      ? '<b>Using your adjustments.</b> Kept on this browser only, so visitors still see the built-in settings. Copy settings and send them to Claude to make them the defaults.'
      : 'Changes apply straight away and are kept on this browser only. Copy settings and send them to Claude to make them the defaults.';
  }
  // the beat ruler: four bars of five beats, lit up to the current beat
  const cells = [];
  for (const name of ['Draw', 'Fill', 'Shine', 'World']){
    const bar = document.createElement('div'); bar.className = 'lt-bar'; bar.dataset.name = name;
    for (let k = 0; k < 5; k++){ const c = document.createElement('i'); bar.appendChild(c); cells.push(c); }
    ref('ruler').appendChild(bar);
  }
  let lastBeat = -2;
  function syncTransport(){
    const b = Math.floor(logo.time() / logo.beat() + 1e-6);
    if (b !== lastBeat){ lastBeat = b; cells.forEach((c, i) => { c.classList.toggle('on', i < b); c.classList.toggle('now', i === b); }); }
    clock.textContent = logo.time().toFixed(2) + ' s · beat ' + Math.min(b, 99);
    scrub.max = logo.totalDuration().toFixed(2);
    if (!scrubbing) scrub.value = Math.min(logo.time(), +scrub.max);
    pp.textContent = logo.isPlaying() ? 'Pause' : 'Play';
  }
  function loop(){ syncTransport(); raf = requestAnimationFrame(loop); }
  function open(on){
    panel.hidden = !on; btn.setAttribute('aria-expanded', String(on));
    cancelAnimationFrame(raf);
    if (on){ syncKnobs(); loop(); }
  }
  btn.addEventListener('click', () => open(panel.hidden));
  ref('close').addEventListener('click', () => open(false));

  // replay: in place while the opening is on screen; once the visitor has moved on, reload at the top
  const globeAtLoad = JSON.stringify([logo.cfg.globe, logo.cfg.turn]);
  ref('replay').addEventListener('click', () => {
    if (scrollY > 2 || JSON.stringify([logo.cfg.globe, logo.cfg.turn]) !== globeAtLoad){
      save();
      try { history.scrollRestoration = 'manual'; } catch (e) {}
      scrollTo(0, 0);
      location.reload();
      return;
    }
    logo.replay();
  });
  pp.addEventListener('click', () => { logo.isPlaying() ? logo.pause() : logo.play(); syncTransport(); });
  ref('speed').addEventListener('change', e => logo.setSpeed(+e.target.value));
  scrub.addEventListener('pointerdown', () => { scrubbing = true; logo.pause(); });
  scrub.addEventListener('input', () => { scrubbing = true; logo.pause(); logo.seek(+scrub.value); });
  scrub.addEventListener('change', () => { scrubbing = false; logo.seek(+scrub.value); });
  scrub.addEventListener('pointerup', () => { scrubbing = false; });

  for (const k of knobs){
    k.addEventListener(k.type === 'checkbox' ? 'change' : 'input', () => {
      const v = k.type === 'checkbox' ? k.checked : k.type === 'range' ? +k.value : k.value;
      set(logo.cfg, k.dataset.key, v);
      if (k.dataset.key === 'drawEdge') logo.rebuild();
      logo.refresh();
      if (differs()) save(); else forget();
      syncKnobs();
      if (!out.hidden) out.value = JSON.stringify(logo.cfg, null, 2);
    });
  }
  ref('show').addEventListener('click', () => { out.hidden = !out.hidden; out.value = JSON.stringify(logo.cfg, null, 2); });
  ref('copy').addEventListener('click', async e => {
    const b = e.currentTarget, txt = JSON.stringify(logo.cfg, null, 2);
    try { await navigator.clipboard.writeText(txt); b.textContent = 'Copied'; }
    catch (err){ out.hidden = false; out.value = txt; out.select(); b.textContent = 'Select and copy below'; }
    setTimeout(() => { b.textContent = 'Copy settings'; }, 1800);
  });
  ref('reset').addEventListener('click', () => {
    logo.setCfg(logo.DEFAULTS); forget(); logo.refresh(); syncKnobs();
    if (!out.hidden) out.value = JSON.stringify(logo.cfg, null, 2);
    if (scrollY <= 2) logo.replay();
  });

  // performance readout, while the panel is open on that section
  setInterval(() => {
    if (panel.hidden || !ref('perfSec').open) return;
    const iv = logo.perf.iv.slice().sort((a, b) => a - b), rt = logo.perf.rt;
    if (iv.length < 20){ perfOut.textContent = 'Replay the intro to measure.'; return; }
    const med = iv[iv.length >> 1], mean = iv.reduce((a, b) => a + b, 0) / iv.length;
    const slow = iv.filter(v => v > med * 1.6).length, worst = iv[iv.length - 1];
    const rtm = rt.length ? rt.reduce((a, b) => a + b, 0) / rt.length : 0, pr = logo.profile();
    perfOut.textContent = '';
    const line = s => { const d = document.createElement('div'); d.textContent = s; perfOut.appendChild(d); };
    line(`${(1000 / mean).toFixed(0)} fps average · ${slow} slow frame${slow === 1 ? '' : 's'} · worst ${worst.toFixed(0)} ms`);
    line(`Script ${rtm.toFixed(2)} ms per frame drawn · ${pr.lite ? 'phone / low-power profile' : 'full profile'} · ${pr.ghosts} blur copies`);
    line(`Outline drawn at ${pr.linePx.toFixed(1)} px on this screen`);
    if (logo.steady()) line('Propeller spin running on the graphics card (no script, no redrawing)');
  }, 300);

  syncKnobs();
}

if (DEV && document.body.classList.contains('intro')) init();
