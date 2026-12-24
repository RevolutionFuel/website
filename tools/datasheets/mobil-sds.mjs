// Mobil safety data sheets (John, 24 Dec 2026; hosting covered by the publishers' written permission).
// ExxonMobil publishes its SDSs through Sphera's public search (msds.exxonmobil.com -> public.spheracloud.net),
// one sheet per grade and country. For every Mobil series in products/datasheets.json this finds each grade's
// UK sheet ("EM - GB SDS", English (United Kingdom)), saves it as assets/docs/products/<series>-sds[-<grade>].pdf
// and records it in datasheets.json (docs.sds for a one-grade series, sds_grades for the others).
// Run by the "Product data sheets" workflow after scripts/product_datasheets.py:
//   node tools/datasheets/mobil-sds.mjs            (npm i puppeteer first)
// Prints only counts and product names; no data or secrets.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import puppeteer from 'puppeteer';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '../..');
const INDEX = path.join(ROOT, 'products/datasheets.json');
const SERIES = JSON.parse(fs.readFileSync(path.join(ROOT, 'tools/datasheets/mobil-series.json'), 'utf8')).series;
const DOCS = path.join(ROOT, 'assets/docs/products');
const START = 'https://www.msds.exxonmobil.com/psims/psims.aspx';
const FAMILIES = ['Mobil Delvac', 'Mobil DTE', 'Mobilgard', 'Mobilgear'];
const slug = (s) => s.normalize('NFKD').replace(/[^\x00-\x7f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
const norm = (s) => s.toLowerCase().replace(/[™®]/g, '').replace(/[^a-z0-9]+/g, ' ').trim();
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// The names a grade is published under: 'ADL 30' in the Mobilgard ADL Series is 'Mobilgard ADL 30';
// '68' in the Mobilgear 600 XP Series is 'Mobilgear 600 XP 68'; '732' in the Mobil DTE 700 Series is 'Mobil DTE 732'.
function candidates(series, grade) {
  const fam = FAMILIES.find((f) => series.startsWith(f)) || series.split(' ')[0];
  if (grade === 'grade') return [series];
  if (/^mobil/i.test(grade)) return [grade];
  const stem = series.replace(/\s+Series$/i, '');
  return [...new Set([`${stem} ${grade}`, `${fam} ${grade}`])];
}

async function search(page, name) {
  await page.goto(START, { waitUntil: 'domcontentloaded', timeout: 60000 });
  await page.waitForSelector('#tst_advancedsearch_1', { timeout: 60000 });
  await page.$eval('#tst_advancedsearch_1', (el, v) => { el.value = v; }, name);
  await page.click('#MainContent_BtnDoSearch');
  // the results come back by postback or AJAX: wait for result rows (or the grid's empty message), not a navigation
  await page.waitForFunction(() => document.querySelector('tr.rgRow, tr.rgAltRow, tr.rgNoRecords') || /No records|0 items/i.test(document.body.innerText),
    { timeout: 45000, polling: 500 }).catch(() => {});
  for (let p = 0; p < 8; p++) {
    await sleep(800);
    const hit = await page.$$eval('tr', (rows, want) => {
      for (const r of rows) {
        const t = r.innerText;
        if (!/EM - GB SDS/.test(t) || !/English \(United Kingdom\)/.test(t)) continue;
        const mat = r.querySelector('td:nth-child(2)')?.innerText?.trim() || '';
        const on = r.querySelector('img[onclick]')?.getAttribute('onclick') || '';
        const m = on.match(/window\.open\('([^']+\.PDF)'/i);
        if (m && mat.toLowerCase().replace(/[™®]/g, '').replace(/[^a-z0-9]+/g, ' ').trim() === want) return m[1];
      }
      return null;
    }, norm(name));
    if (hit) return hit;
    const next = await page.$('input.rgPageNext');
    if (!next) return null;
    const disabled = await page.evaluate((el) => el.disabled || /rgPageNextDisabled/.test(el.className) || el.getAttribute('onclick') === 'return false;', next);
    const cur = await page.$eval('.rgCurrentPage', (e) => e.textContent).catch(() => '');
    if (disabled) return null;
    await next.click();
    await page.waitForFunction((c) => (document.querySelector('.rgCurrentPage')?.textContent || '') !== c, { timeout: 30000, polling: 400 }, cur).catch(() => {});
    const now = await page.$eval('.rgCurrentPage', (e) => e.textContent).catch(() => '');
    if (now === cur) return null;                                   // last page
  }
  return null;
}

const index = JSON.parse(fs.readFileSync(INDEX, 'utf8'));
const browser = await puppeteer.launch({ args: ['--no-sandbox'] });
console.log('browser started');
const page = await browser.newPage();
await page.setUserAgent('Mozilla/5.0 (compatible; RevolutionFuelWebsite/1.0; +https://www.revolutionfuel.com/; data sheets for products we supply)');
const only = (process.env.ONLY || '').split(',').map((x) => x.trim()).filter(Boolean);
const found = [], missing = [];
for (const series of Object.keys(SERIES)) {
  const key = slug(series), entry = index[key];
  if (!entry || (only.length && !only.includes(key))) continue;
  const grades = Object.keys(entry.grades || {}).length ? Object.keys(entry.grades) : ['grade'];
  const single = grades.length === 1;
  const sdsGrades = {};
  for (const g of grades) {
    let url = null, name = null;
    for (const c of candidates(series, g)) {
      const t0 = Date.now();
      try { url = await search(page, c); } catch (e) { url = null; console.log(`  ${c}: ${e.name}`); }
      console.log(`${url ? 'found' : 'no UK sheet'}: ${c} (${Math.round((Date.now() - t0) / 1000)} s)`);
      if (url) { name = c; break; }
    }
    if (!url) { missing.push(`${series}${single ? '' : ' / ' + g}`); continue; }
    const res = await fetch(url);
    const buf = Buffer.from(await res.arrayBuffer());
    if (!buf.subarray(0, 4).toString().startsWith('%PDF')) { missing.push(`${series}${single ? '' : ' / ' + g} (not a PDF)`); continue; }
    const file = `${key}-sds${single ? '' : '-' + slug(g.replace(new RegExp('^' + series.split(' ')[0], 'i'), ''))}.pdf`;
    fs.writeFileSync(path.join(DOCS, file), buf);
    const doc = { file: `assets/docs/products/${file}`, sha: crypto.createHash('sha256').update(buf).digest('hex').slice(0, 16), bytes: buf.length, checked: new Date().toISOString().slice(0, 10), name };
    if (single) entry.docs.sds = doc; else sdsGrades[g] = doc;
    found.push(name);
  }
  if (!single && Object.keys(sdsGrades).length) entry.sds_grades = sdsGrades;
}
await browser.close();
fs.writeFileSync(INDEX, JSON.stringify(index, null, 1).replace(/\n?$/, '\n'));
const rep = path.join(ROOT, 'tools/datasheets/report.md');
fs.appendFileSync(rep, `\n## Mobil safety data sheets (UK)\n\n- Found: ${found.length}\n- Not found: ${missing.length}\n` + missing.map((m) => `- ${m}\n`).join(''));
console.log(`Mobil SDS: ${found.length} found, ${missing.length} not found`);
