// Site-wide call-to-action module, loaded on every page from the shared footer.
//
// * Location pages carry <meta name="rf-location">. Each visit is recorded in this
//   browser (localStorage), so an enquiry can tell the desk which ports and areas
//   the visitor looked at. Nothing leaves the browser until the visitor sends a
//   form, and the form lets them leave it out.
// * When an enquiry or credit link is clicked, the page it was clicked on is noted,
//   so the email says where the visitor launched the form from.
// * The fuel calculator stores its latest passage plan here too (savePlan).
//
// Storage keys: rf.visits, rf.launch, rf.plan. All are first-party, never sent
// anywhere except inside a form the visitor submits.

import { headroom } from './site-header.js?v=798ef88b';
headroom();                               // the header slides away on scrolling down, back on scrolling up
import { siteMenu } from './site-menu.js?v=3fb5c700';
siteMenu();                               // the menu's location search, focus and closing (site-menu.js)
// "Try a colour" preview: only with ?colours in the address, or while its panel is open (colour-preview.js)
if (/[?&]colours(=|&|$)/.test(location.search) || document.documentElement.dataset.rfColours === 'panel') import('./colour-preview.js?v=1f3a5e20').catch(() => {});

// Office colour (John, 20 Dec 2026): visitors from the office's address see the site in the "Ocean" colour, everyone
// else in the brand purple. Only on the Cloudflare hosts, which answer /cdn-cgi/trace with the visitor's address
// (same site, no outside service). Checked once a day per browser, after the page has loaded, so it never slows a
// page; the result is kept in localStorage ('rf-ip-colours') and the script in every page's head applies it before
// the page first paints. The address is held only as its SHA-256, so it isn't published in the code.
const OFFICE_IP_SHA256 = '6f8a3452d7a8e1eab2d3c5266dd9da6ca7c2f6f4762b50e32b3f90461a6f505f';
const OFFICE_COLOURS = { main: '#063B5C', accent: '#F7BF4A', greys: true };
if (/(^|\.)revolutionfuel\.com$/.test(location.hostname) && window.crypto?.subtle) {
  const later = (f) => (window.requestIdleCallback ? requestIdleCallback(f, { timeout: 5000 }) : setTimeout(f, 1500));
  const run = () => later(() => officeColours().catch(() => {}));
  document.readyState === 'complete' ? run() : addEventListener('load', run, { once: true });
}
async function officeColours() {
  const KEY = 'rf-ip-colours';
  let had = null;
  try { had = JSON.parse(localStorage.getItem(KEY) || 'null'); } catch { /* storage blocked: nothing to remember */ }
  if (had && Date.now() - had.t < 864e5) return;                    // checked in the last day
  const trace = await fetch('/cdn-cgi/trace', { cache: 'no-store' }).then((r) => (r.ok ? r.text() : ''));
  const ip = /^ip=(.+)$/m.exec(trace)?.[1]?.trim();
  if (!ip) return;
  const digest = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(ip));
  const office = [...new Uint8Array(digest)].map((b) => b.toString(16).padStart(2, '0')).join('') === OFFICE_IP_SHA256;
  const root = document.documentElement, preview = root.dataset.rfColours;   // a ?colours preview takes precedence
  if (office) {
    const { variables } = await import('./colour-scale.js?v=08b05a0b');
    const v = variables(OFFICE_COLOURS);
    localStorage.setItem(KEY, JSON.stringify({ t: Date.now(), v }));
    if (!preview && !had?.v) {
      for (const [k, val] of Object.entries(v)) root.style.setProperty(k, val);
      document.querySelector('meta[name="theme-color"]')?.setAttribute('content', v['--rf-purple-900']);
    }
  } else {
    localStorage.setItem(KEY, JSON.stringify({ t: Date.now() }));
    if (had?.v && !preview) for (const k of Object.keys(had.v)) root.style.removeProperty(k);
  }
}

const VISITS = 'rf.visits', LAUNCH = 'rf.launch', PLAN = 'rf.plan';
const MAX_VISITS = 25;                    // kept in the browser
const SEND_VISITS = 12;                   // included in an enquiry ("within reason")
const VISIT_DAYS = 90, PLAN_DAYS = 30, LAUNCH_HOURS = 6;
const DAY = 864e5;

const read = (k, store = localStorage) => { try { return JSON.parse(store.getItem(k)) ?? null; } catch { return null; } };
const write = (k, v, store = localStorage) => { try { store.setItem(k, JSON.stringify(v)); } catch { /* private mode, full */ } };
const forget = k => { try { localStorage.removeItem(k); } catch { /* ignore */ } };

// The current page's location, from its meta tag: { name, parents, kind }.
export function pageLocation() {
  const m = document.querySelector('meta[name="rf-location"]');
  if (!m) return null;
  try { return JSON.parse(m.content); } catch { return null; }
}
const cleanUrl = () => location.origin + location.pathname;

function recordVisit() {
  const loc = pageLocation();
  if (!loc?.name) return;
  const now = new Date().toISOString();
  const url = cleanUrl();
  let visits = (read(VISITS) || []).filter(v => v && Date.now() - Date.parse(v.lastSeen) < VISIT_DAYS * DAY);
  const i = visits.findIndex(v => v.url === url);
  const prev = i >= 0 ? visits.splice(i, 1)[0] : null;
  // Don't count a reload within a few minutes as another visit.
  const repeat = prev && Date.now() - Date.parse(prev.lastSeen) < 5 * 60e3;
  visits.unshift({ ...loc, url, firstSeen: prev?.firstSeen || now, lastSeen: now, views: (prev?.views || 0) + (repeat ? 0 : 1) });
  write(VISITS, visits.slice(0, MAX_VISITS));
}

// Location pages viewed, most recent first, up to the number sent with a form.
export function getVisits() {
  return (read(VISITS) || []).filter(v => v && Date.now() - Date.parse(v.lastSeen) < VISIT_DAYS * DAY).slice(0, SEND_VISITS);
}
export const clearVisits = () => forget(VISITS);

// Where the visitor clicked through to a form.
function recordLaunch(a) {
  const loc = pageLocation();
  const title = (document.querySelector('h1')?.textContent || document.title).trim().replace(/\s+/g, ' ');
  write(LAUNCH, {
    title, url: cleanUrl() + location.hash, at: Date.now(),
    location: loc ? [loc.name, loc.parents].filter(Boolean).join(', ') : '',
    locationName: loc?.name || a.dataset.location || '',
    source: a.dataset.source || '',
  });
}
export function getLaunch() {
  const l = read(LAUNCH);
  return l && Date.now() - l.at < LAUNCH_HOURS * 36e5 ? l : null;
}

// Passage plan from the fuel calculator: { fields: [{label, value}], summary, url, prefill, savedAt }.
export function savePlan(plan) { if (plan) write(PLAN, { ...plan, savedAt: Date.now() }); }
export function getPlan() {
  const p = read(PLAN);
  return p && Date.now() - p.savedAt < PLAN_DAYS * DAY ? p : null;
}
export const clearPlan = () => forget(PLAN);

const isFormLink = a => /(?:^|\/)(enquiry|credit-application)(?:\.html|\/)(?:[?#]|$)/.test(a.getAttribute('href') || '');

recordVisit();
document.addEventListener('click', e => {
  const a = e.target.closest('a[href]');
  if (a && isFormLink(a) && !/(enquiry|credit-application)(\.html|\/(index\.html)?)$/.test(location.pathname)) recordLaunch(a);
}, true);
