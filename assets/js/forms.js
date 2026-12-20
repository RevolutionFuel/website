// Step-by-step forms: the fuel enquiry (enquiry/) and the credit account
// application (credit-application/). The markup comes from scripts/forms.py,
// which explains the data-* attributes used here.
//
// On sending, the visitor's answers go first, then what the site adds (enquiry
// only): the page the form was opened from, the location pages viewed and the
// latest passage plan from the fuel calculator (see cta.js). These are always sent
// (John, 19 Dec 2026: no opt-out at the review step).

import { loadPlaces as sitePlaces } from './places.js?v=748e127d';
import { getVisits, getLaunch, getPlan, clearPlan } from './cta.js?v=5346ae4b';

const ROOT = new URL('../../', import.meta.url);   // the site root, for links written below

const ENDPOINT = 'https://rcmnlpnahbqfczudrftl.supabase.co/functions/v1/submit-enquiry';   // the submit-enquiry Edge Function
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const FALLBACK_EMAIL = 'fuel@revolutionfuel.com';
// First name, but a name that starts with a title keeps it whole ("Captain Smith"), as in the emails.
const TITLES = /^(captain|capt|chief|mr|mrs|ms|miss|mx|dr|sir|dame|lady|lord|madam|madame)\.?$/i;
function greetName(name = '') {
  const w = name.trim().split(/\s+/).filter(Boolean);
  return w.length && TITLES.test(w[0]) ? (w.length > 1 ? w.join(' ') : '') : (w[0] || '');
}
const $ = id => document.getElementById(id);
const form = $('rfForm');
const kind = form.dataset.kind;
const isEnquiry = kind === 'enquiry';
const steps = [...form.querySelectorAll('fieldset.step')];
const DRAFT = `rf.draft.${kind}`;
const started = Date.now();
let current = 0, furthest = 0;

// ---------- helpers ----------
const groupOf = name => [...form.querySelectorAll(`[name="${name}"]`)];
const isChoice = el => el.type === 'checkbox' || el.type === 'radio';
const hiddenByCondition = el => !!el.closest('[data-show-if][hidden]');
const fmtDate = v => {
  const d = new Date(`${v}T12:00:00`);
  return isNaN(+d) ? v : d.toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short', year: 'numeric' });
};
const ago = t => {
  const h = (Date.now() - t) / 36e5;
  return h < 1 ? 'in the last hour' : h < 24 ? 'today' : h < 48 ? 'yesterday' : `${Math.round(h / 24)} days ago`;
};
const UNIT_TEXT = { L: 'Litres', m3: 'Cubic metres (m³)', usg: 'US gallons', ig: 'Imperial gallons' };

// ---------- conditional blocks ----------
function applyConditions() {
  form.querySelectorAll('[data-show-if]').forEach(el => {
    const [name, value] = el.dataset.showIf.split('=');
    el.hidden = !groupOf(name).some(c => (isChoice(c) ? c.checked && c.value === value : c.value === value));
  });
}

// ---------- steps ----------
const progress = $('progress');
progress.innerHTML = steps.map((s, i) =>
  `<li><button type="button" data-goto="${i}"><span class="n">${i + 1}</span><span class="t">${esc(s.dataset.title)}</span></button></li>`).join('');

function show(i, focus = true) {
  current = i;
  furthest = Math.max(furthest, i);
  steps.forEach((s, j) => { s.hidden = j !== i; });
  progress.querySelectorAll('li').forEach((li, j) => {
    li.className = j === i ? 'current' : j < furthest || j < i ? 'done' : '';
    li.querySelector('button').disabled = j > furthest;
    li.querySelector('button').toggleAttribute('aria-current', j === i);
  });
  const last = i === steps.length - 1;
  $('backBtn').hidden = i === 0;
  $('nextBtn').hidden = last;
  $('sendBtn').hidden = !last;
  if (steps[i].hasAttribute('data-review')) renderReview();
  if (focus) {
    const top = form.getBoundingClientRect().top;
    if (top < 0) form.scrollIntoView({ block: 'start' });
    steps[i].querySelector('legend')?.setAttribute('tabindex', '-1');
    steps[i].querySelector('legend')?.focus({ preventScroll: true });
  }
}

const ctx_plan_sent = (payload) => !!payload?.context?.plan;

// Checks a browser can't make by itself (audit, 20 Dec 2026): dates in order, a quantity above zero when one is
// given (blank is fine), and a phone number when Phone or WhatsApp is the chosen way to reach the visitor.
function crossChecks(step) {
  const f = (n) => step.querySelector(`[name="${n}"]`);
  const fail = (el, msg) => { el.setCustomValidity(msg); el.reportValidity(); el.focus(); el.addEventListener('input', () => el.setCustomValidity(''), { once: true }); return false; };
  const from = f('dateFrom'), to = f('dateTo');
  if (from && to && from.value && to.value && to.value < from.value) return fail(to, 'The latest date can’t be before the delivery date.');
  const q = f('quantity');
  if (q && q.value.trim() !== '' && !(Number(q.value) > 0)) return fail(q, 'Please enter a quantity above zero, or leave it blank if you’re not sure.');
  const phone = f('phone'), pref = [...step.querySelectorAll('[name="prefer"]:checked')].map(i => i.value);
  if (phone && !phone.value.trim() && pref.some(v => v === 'Phone' || v === 'WhatsApp'))
    return fail(phone, `Please give a phone number, with the country code, so we can reach you by ${pref.includes('WhatsApp') ? 'WhatsApp' : 'phone'}.`);
  return true;
}

function validateStep(i) {
  const step = steps[i];
  step.querySelectorAll('.choices .field-error').forEach(e => e.remove());
  for (const el of step.querySelectorAll('input, select, textarea')) {
    if (hiddenByCondition(el) || el.closest('.hp') || isChoice(el) && el.closest('.choices')) continue;
    if (!el.checkValidity()) { el.reportValidity(); el.focus(); return false; }
  }
  for (const g of step.querySelectorAll('.choices[data-required]')) {
    if (hiddenByCondition(g) || g.querySelector('input:checked')) continue;
    g.insertAdjacentHTML('beforeend', '<p class="field-error" role="alert">Please choose at least one.</p>');
    g.querySelector('input').focus();
    return false;
  }
  return crossChecks(step);
}

$('nextBtn').addEventListener('click', () => { if (validateStep(current)) show(current + 1); });
$('backBtn').addEventListener('click', () => show(current - 1));
progress.addEventListener('click', e => {
  const b = e.target.closest('[data-goto]');
  if (!b) return;
  const to = +b.dataset.goto;
  if (to <= current || [...Array(to - current).keys()].every(k => validateStep(current + k))) show(to);
});

// ---------- reading the answers ----------
function valueOf(el) {
  if (el.classList.contains('choices')) {
    return [...el.querySelectorAll('input:checked')].map(c => c.value).join(', ');
  }
  if (isChoice(el)) return el.checked ? el.value : '';
  if (el.tagName === 'SELECT') return el.value ? el.selectedOptions[0].textContent.trim() : '';
  let v = el.value.trim();
  if (!v) return '';
  if (el.type === 'date') v = fmtDate(v);
  if (el.type === 'number' && Number.isFinite(+v)) v = (+v).toLocaleString('en-GB', { maximumFractionDigits: 3 });
  if (el.dataset.unit) {
    const u = form.querySelector(`[name="${el.dataset.unit}"]`);
    // "4,000 litres", not "4,000 Litres"; "US gallons" keeps its capitals
    if (u?.value) v += ` ${u.selectedOptions[0].textContent.trim().replace(/^[A-Z](?![A-Z])/, c => c.toLowerCase())}`;
  }
  return v;
}

function collect() {
  const sections = [];
  for (const step of steps) {
    if (step.hasAttribute('data-review')) continue;
    const fields = [];
    for (const el of step.querySelectorAll('[data-label]')) {
      if (hiddenByCondition(el) || el.hasAttribute('data-nosend')) continue;
      const value = valueOf(el);
      if (value) fields.push({ label: el.dataset.label, value });
    }
    if (fields.length) sections.push({ title: step.dataset.title, fields });
  }
  if (creditSaved?.refs?.length) {
    sections.push({ title: 'From the website', fields: [{ label: 'Related enquiries', value: creditSaved.refs.join(', ') }] });
  }
  const contact = {};
  form.querySelectorAll('[data-contact]').forEach(el => { contact[el.dataset.contact] = valueOf(el); });
  return { sections, contact };
}

// ---------- what the site adds (enquiry only) ----------
const launch = isEnquiry ? getLaunch() : null;
let creditSaved = null;               // set at start-up on the credit form (see readCredit)
const plan = isEnquiry ? getPlan() : null;
const fromPlanner = launch?.source === 'planner';
const visits = isEnquiry ? getVisits() : [];
const placeText = v => [v.name, ...(v.parents || '').split(', ').filter(x => x && x !== v.name)].join(', ');

// Always sent with an enquiry (sending the form implies agreement): the page it
// was opened from, the locations viewed, and the passage plan when the form was
// opened from the calculator or the plan was made in the last 48 hours.
function context() {
  const ctx = {};
  if (launch) ctx.launchedFrom = { title: launch.title, url: launch.url, location: launch.location };
  if (visits.length) {
    ctx.locations = visits.map(v => ({ name: v.name, parents: placeText(v).slice(v.name.length + 2), url: v.url, views: v.views, lastSeen: v.lastSeen }));
  }
  if (plan && (fromPlanner || Date.now() - plan.savedAt < 48 * 36e5)) ctx.plan = { title: plan.title, url: plan.url, fields: plan.fields };
  return ctx;
}

function renderReview() {
  const { sections } = collect();
  $('review').innerHTML = sections.map(s => `<h3>${esc(s.title)}</h3><dl>${
    s.fields.map(f => `<dt>${esc(f.label)}</dt><dd>${esc(f.value)}</dd>`).join('')}</dl>`).join('')
    || '<p class="hint">Nothing entered yet.</p>';
}

// ---------- draft: kept in this tab until sent ----------
function saveDraft() {
  const d = {};
  for (const el of form.elements) {
    if (!el.name || ['consent', 'website'].includes(el.name)) continue;
    if (isChoice(el)) { if (el.checked) (d[el.name] ||= []).push(el.value); }
    else if (el.value) d[el.name] = el.value;
  }
  try { sessionStorage.setItem(DRAFT, JSON.stringify(d)); } catch { /* ignore */ }
}
const draftKeys = new Set();          // fields restored from the tab's draft
function loadDraft() {
  let d;
  try { d = JSON.parse(sessionStorage.getItem(DRAFT)); } catch { d = null; }
  if (!d) return false;
  Object.keys(d).forEach(k => draftKeys.add(k));
  for (const el of form.elements) {
    if (!el.name || !(el.name in d)) continue;
    if (isChoice(el)) el.checked = [].concat(d[el.name]).includes(el.value);
    else el.value = d[el.name];
  }
  return true;
}
const setIfEmpty = (name, v) => {
  const el = form.querySelector(`[name="${name}"]`);
  if (el && !el.value && v !== '' && v != null) el.value = v;
};

// Fill in what the site already knows: the location page the form was opened from,
// or the passage plan when it was opened from the calculator.
function prefill() {
  if (!isEnquiry) return;
  const banner = $('contextBanner');
  const bits = [];
  if (fromPlanner && plan?.prefill) {
    const p = plan.prefill;
    setIfEmpty('location', p.location);
    if (!form.querySelector('[name="quantity"]').value && p.quantity > 0) {
      form.querySelector('[name="quantity"]').value = p.quantity;
      const unit = form.querySelector('[name="qtyUnit"]');
      const t = UNIT_TEXT[p.unit];
      if (t) unit.value = [...unit.options].find(o => o.textContent === t)?.value || unit.value;
    }
    bits.push(`Your passage plan (${esc(plan.summary)}) will be added to this enquiry. We have filled in the departure port and quantity: change them if the fuel is needed somewhere else.`);
  } else if (new URLSearchParams(location.search).get('location')) {
    // a place searched for with no match on the site (the directory's "make a fuel enquiry" link)
    const where = new URLSearchParams(location.search).get('location').slice(0, 120);
    setIfEmpty('location', where);
    bits.push(`Enquiry for <strong>${esc(where)}</strong>. You can change the location below.`);
  } else if (launch?.locationName) {
    const where = launch.location ? placeText({ name: launch.locationName, parents: launch.location.split(', ').slice(1).join(', ') }) : launch.locationName;
    setIfEmpty('location', where);
    bits.push(`Enquiry for <strong>${esc(where)}</strong>. You can change the location below.`);
  }
  if (bits.length) { banner.innerHTML = bits.map(b => `<p>${b}</p>`).join(''); banner.hidden = false; }
}

// Locations for the delivery-location suggestions: the site's own place list (places.js, K6).
async function loadPlaces() {
  const list = $('placeList');
  if (!list) return;
  let data;
  try { data = await sitePlaces(); } catch (e) { console.error(e); return; }
  const labels = new Set();
  for (const p of data) {
    const c = p.country, i = p.island;
    labels.add([p.name, i && i !== p.name ? i : null, c].filter(Boolean).join(', '));
    if (i) labels.add(`${i}, ${c}`);
    if (c) labels.add(c);
  }
  list.innerHTML = [...labels].sort((a, b) => a.localeCompare(b)).map(l => `<option value="${esc(l)}"></option>`).join('');
}

// ---------- sending ----------
function plainText(payload) {
  const lines = [];
  for (const s of payload.sections) { lines.push(`== ${s.title} ==`, ...s.fields.map(f => `${f.label}: ${f.value}`), ''); }
  if (payload.context.launchedFrom) lines.push(`Opened from: ${payload.context.launchedFrom.title} ${payload.context.launchedFrom.url}`, '');
  if (payload.context.plan) lines.push('== Passage plan ==', ...payload.context.plan.fields.map(f => `${f.label}: ${f.value}`));
  return lines.join('\n');
}

form.addEventListener('submit', async e => {
  e.preventDefault();
  if (current < steps.length - 1) { if (validateStep(current)) show(current + 1); return; }
  for (let i = 0; i < steps.length; i++) {
    if (!validateStep(i)) { show(i, false); validateStep(i); return; }
  }
  const { sections, contact } = collect();
  const payload = {
    kind, sections, contact, context: context(),
    website: form.querySelector('[name="website"]').value, elapsedMs: Date.now() - started,
  };
  const btn = $('sendBtn'), err = $('formError');
  err.hidden = true;
  btn.disabled = true;
  btn.textContent = 'Sending…';
  try {
    const res = await fetch(ENDPOINT, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) });
    const out = await res.json().catch(() => ({}));
    if (!res.ok || !out.ok) throw new Error(out.error || `Error ${res.status}`);
    try { sessionStorage.removeItem(DRAFT); } catch { /* ignore */ }
    if (isEnquiry) rememberForCredit(out.reference);
    if (isEnquiry && ctx_plan_sent(payload)) clearPlan();   // a plan goes with one enquiry, not the next (audit, 20 Dec 2026)
    else try { localStorage.removeItem(CREDIT_KEY); } catch { /* ignore */ }
    done(out.reference, contact);
  } catch (ex) {
    const subject = isEnquiry ? `Fuel enquiry: ${[contact.yacht, contact.location].filter(Boolean).join(', ')}` : `Credit application: ${contact.company || ''}`;
    const mail = `mailto:${FALLBACK_EMAIL}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(plainText(payload).slice(0, 1800))}`;
    err.innerHTML = `Sorry, we couldn&rsquo;t send this (${esc(ex.message)}). Your answers are still here. Please try again, or <a href="${mail}">send them by email instead</a>.`;
    err.hidden = false;
    btn.disabled = false;
    btn.textContent = isEnquiry ? 'Send enquiry' : 'Send application';
  }
});

// ---------- credit application: remembered enquiry details ----------
// After an enquiry, the company, yacht and contact details are kept in this
// browser (localStorage, 180 days), so the credit application can be filled in
// from them now or later, once a quote is accepted. The credit form offers
// "Clear these details", and sending the application removes them.
const CREDIT_KEY = 'rf.credit.prefill', CREDIT_DAYS = 180;
function readCredit() {
  try {
    const c = JSON.parse(localStorage.getItem(CREDIT_KEY));
    return c && Date.now() - c.savedAt < CREDIT_DAYS * 864e5 ? c : null;
  } catch { return null; }
}
function rememberForCredit(ref) {
  const val = n => form.querySelector(`[name="${n}"]`)?.value.trim() || '';
  const prev = readCredit() || { data: {}, yachts: [], refs: [] };
  const fresh = {
    name: val('name'), email: val('email'), position: val('role'),
    currency: val('currency'),
    limitCurrency: ['EUR', 'USD', 'GBP'].includes(val('currency')) ? val('currency') : '',
  };
  const data = { ...prev.data };
  for (const [k, v] of Object.entries(fresh)) if (v) data[k] = v;
  const name = val('yachtName');
  const yachts = prev.yachts.filter(y => y.split(',')[0].trim().toLowerCase() !== name.toLowerCase());
  if (name) yachts.push(name);
  const refs = [...new Set([...prev.refs, ref])].slice(-10);
  try { localStorage.setItem(CREDIT_KEY, JSON.stringify({ data, yachts, refs, savedAt: Date.now() })); } catch { /* ignore */ }
}

// Credit application: fill in what earlier enquiries told us, where still empty.
function prefillCredit() {
  if (isEnquiry || !creditSaved) return;
  const c = creditSaved;
  for (const [k, v] of Object.entries(c.data)) {
    const el = form.querySelector(`[name="${k}"]`);
    if (!el || !v) continue;
    if (el.tagName === 'SELECT') { if (!draftKeys.has(k) && [...el.options].some(o => o.value === v)) el.value = v; }
    else if (!el.value) el.value = v;
  }
  // The most recent enquiry's yacht is the main one; any others go in "Other yachts".
  const ys = [...c.yachts].reverse();
  setIfEmpty('yachtName', ys[0]);
  setIfEmpty('otherYachts', ys.slice(1).join('\n'));
  setIfEmpty('accName', c.data.name);
  setIfEmpty('accEmail', c.data.email);
  const banner = $('contextBanner');
  banner.innerHTML = `<p>We have filled in the details from your enquir${c.refs.length > 1 ? 'ies' : 'y'} (${esc(c.refs.join(', '))}). Please check them and complete the rest. <button type="button" class="btn-link" id="clearCredit">Clear these details</button></p>`;
  banner.hidden = false;
  $('clearCredit').addEventListener('click', () => {
    try { localStorage.removeItem(CREDIT_KEY); sessionStorage.removeItem(DRAFT); } catch { /* ignore */ }
    creditSaved = null;
    form.reset();
    applyConditions();
    banner.innerHTML = '<p>Cleared: the form is empty and the saved details have been removed from this browser.</p>';
  });
}

function done(ref, contact) {
  const box = $('done');
  // Offer the credit application unless they already have an account.
  const hasAccount = false;   // the enquiry no longer asks about payment, so always offer it
  box.innerHTML = isEnquiry ? `
    <h2>Thank you${greetName(contact.name) ? `, ${esc(greetName(contact.name))}` : ''}</h2>
    <p>Your enquiry is with our fuel desk. Your reference is <strong>${esc(ref)}</strong>.</p>
    <p>We have emailed a copy of your enquiry to <strong>${esc(contact.email)}</strong>, and will reply there with prices and delivery options. If the delivery is urgent, call us on <a href="tel:+442073837072">+44 20 7383 7072</a>.</p>
    ${hasAccount ? '' : `<div class="credit-offer">
      <h3>Optional: apply for a credit account</h3>
      <p>With a credit account the yacht can take fuel without prepaying for each delivery. You don&rsquo;t need one to receive a quote: you can apply now, or later once you have accepted a quote.</p>
      <p>We have kept the company, yacht and contact details from this enquiry in this browser, so the application will be partly filled in whenever you open it.</p>
      <div class="btn-row"><a class="btn btn-gold" href="${new URL('credit-application/', ROOT).href}">Complete a credit application</a><a class="btn btn-outline" href="${ROOT.href}">Not now</a></div>
    </div>`}
    <p class="hint"><a href="${new URL('enquiry/', ROOT).href}">Make another enquiry</a> &middot; <a href="${new URL('voyage-planner/', ROOT).href}">Plan a passage</a></p>` : `
    <h2>Thank you</h2>
    <p>Your credit account application has been sent. Your reference is <strong>${esc(ref)}</strong>.</p>
    <p>We have emailed a copy to <strong>${esc(contact.email)}</strong>. Our accounts team will review it and reply there, and may ask for supporting documents. Meanwhile you can still <a href="${new URL('enquiry/', ROOT).href}">make a fuel enquiry</a>; we will arrange payment for it with you.</p>`;
  form.hidden = true;
  $('contextBanner')?.setAttribute('hidden', '');
  box.hidden = false;
  box.focus();
  box.scrollIntoView({ block: 'start' });
}

// ---------- start ----------
form.addEventListener('input', () => { applyConditions(); saveDraft(); });
form.addEventListener('change', () => { applyConditions(); saveDraft(); });
loadDraft();
if (!isEnquiry) creditSaved = readCredit();
prefill();
prefillCredit();
applyConditions();
show(0, false);
loadPlaces();
