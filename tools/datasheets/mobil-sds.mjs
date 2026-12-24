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
  if (!grade || grade === 'grade' || norm(grade) === norm(series)) return [series];
  if (/^mobil/i.test(grade)) return [grade];
  const stem = series.replace(/\s+Series$/i, '');
  const famFirst = stem.split(' ').slice(fam.split(' ').length).includes(grade.split(' ')[0]) || /^[A-Z]?\d{3}$/.test(grade) && /\d00\b|\b12\b|M\d0/.test(stem);
  return [...new Set(famFirst ? [`${fam} ${grade}`, `${stem} ${grade}`] : [`${stem} ${grade}`, `${fam} ${grade}`])];
}

// UK sheets come under several distributors; ExxonMobil's own come first
const MAKERS = [/exxonmobil marine/i, /exxonmobil petroleum/i, /esso/i, /exxonmobil/i];

async function rowsOnPage(page) {
  return page.$$eval('tr', (rows) => rows.filter((r) => r.cells.length >= 5 && /SDS/.test(r.cells[3]?.innerText || '')).map((r) => {
    const on = r.querySelector('img[onclick]')?.getAttribute('onclick') || '';
    const m = on.match(/window\.open\('([^']+\.PDF)'/i);
    return { mat: r.cells[1].innerText.trim(), maker: r.cells[2].innerText.trim(), form: r.cells[3].innerText.trim(), lang: r.cells[4].innerText.trim(), url: m ? m[1] : null };
  }));
}

async function search(page, name, full = name) {
  const t = Date.now(), lap = (w) => process.env.DEBUG_SDS && console.log(`    ${w} ${Date.now() - t} ms`);
  await page.goto(START, { waitUntil: 'domcontentloaded', timeout: 60000 });
  await page.waitForSelector('#tst_advancedsearch_1', { timeout: 60000 });
  lap('form');
  await page.$eval('#tst_advancedsearch_1', (el, v) => { el.value = v; }, name);
  await page.$eval('#tst_advancedsearch_4', (el) => { el.value = 'ExxonMobil'; });      // manufacturer: fewer pages
  await Promise.all([page.waitForNavigation({ waitUntil: 'domcontentloaded', timeout: 20000 }).catch(() => {}), page.click('#MainContent_BtnDoSearch')]);
  for (let k = 0; k < 40; k++) {                 // then the grid: its count line, or "no records"
    const ready = await page.evaluate(() => /items?\s+in\s+\d+\s+pages?|No\s+records/i.test(document.body?.innerText || '')).catch(() => false);
    if (ready) break;
    await sleep(500);
  }
  lap('results');
  await sleep(300);
  const all = await rowsOnPage(page);
  const pages = await page.$$eval('.rgNumPart a', (as) => as.map((a) => a.textContent.trim())).catch(() => []);
  for (const n of pages.slice(1)) {
    const cur = await page.$eval('.rgCurrentPage', (e) => e.textContent.trim()).catch(() => '');
    const ok = await page.evaluate((n) => { const a = [...document.querySelectorAll('.rgNumPart a')].find((x) => x.textContent.trim() === n); if (a) a.click(); return !!a; }, n);
    if (!ok) break;
    for (let k = 0; k < 40; k++) {
      const now = await page.evaluate(() => (document.querySelector('.rgCurrentPage')?.textContent || '').trim()).catch(() => cur);
      if (now && now !== cur) break;
      await sleep(400);
    }
    await sleep(600);
    all.push(...await rowsOnPage(page));
  }
  lap(`read ${all.length} rows`);
  // the same product, allowing for 'Oil' and the trademark wording (Mobil DTE Heavy = MOBIL DTE OIL HEAVY);
  // never the (MSC) or other variants with extra words
  const toks = (x) => norm(x).split(' ').filter((w) => !['oil', 'series'].includes(w));
  const same = (m) => { const a = toks(m), b = toks(full); return a.length === b.length && a.every((w, i) => w === b[i]); };
  const english = (r) => /English \(United Kingdom\)/.test(r.lang);
  let uk = all.filter((r) => r.url && /EM - GB SDS/.test(r.form) && english(r) && same(r.mat));
  if (!uk.length) uk = all.filter((r) => r.url && /EM - EU SDS - Ireland/.test(r.form) && english(r) && same(r.mat));   // Irish English edition
  for (const re of MAKERS) {
    const hit = uk.find((r) => re.test(r.maker));
    if (hit) return hit.url;
  }
  return uk[0]?.url || null;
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
    const cands = candidates(series, g);
    const named = cands[0].replace(/^Mobil DTE (Light|Medium|Heavy|Extra)/i, 'Mobil DTE Oil $1');     // the Oil Named series
    const short = cands[0].replace(/^(Mobil\s+)?(Mobilgard|Mobilgear|Mobil|Delvac|DTE)\s+/i, '');    // contains-search on the distinctive part
    for (const c of [...new Set([...cands, named, short])]) {
      const t0 = Date.now();
      try { url = await search(page, c, c === short ? cands[0] : c); } catch (e) { url = null; console.log(`  ${c}: ${e.name}`); }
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
