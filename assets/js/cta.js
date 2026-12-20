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
if (/[?&]colours(=|&|$)/.test(location.search) || document.documentElement.dataset.rfColours === 'panel') import('./colour-preview.js?v=2888c882');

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
