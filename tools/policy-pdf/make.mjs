// Makes the PDF each built policy page links to (policies/<slug>/<file>.pdf).
// Also makes the yacht bunkering checklist's PDF. Run after build_pages.py whenever a policy or the checklist changes:  cd tools/policy-pdf && npm ci && node make.mjs
// Needs Chrome: set CHROME to its path if it isn't /usr/bin/google-chrome. Prints nothing but file names.
import http from 'node:http';
import { readFile, readdir, stat } from 'node:fs/promises';
import path from 'node:path';
import puppeteer from 'puppeteer-core';

const ROOT = path.resolve(import.meta.dirname, '../..');
const TYPES = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.svg': 'image/svg+xml',
  '.woff2': 'font/woff2', '.png': 'image/png', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.json': 'application/json' };
const server = http.createServer(async (req, res) => {
  let p = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  let f = path.join(ROOT, p);
  if (!f.startsWith(ROOT)) { res.writeHead(403); return res.end(); }
  try { if ((await stat(f)).isDirectory()) f = path.join(f, 'index.html');
    res.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream' });
    res.end(await readFile(f));
  } catch { res.writeHead(404); res.end(); }
}).listen(0);
const port = server.address().port;

const slugs = (await readdir(path.join(ROOT, 'policies'), { withFileTypes: true })).filter(d => d.isDirectory()).map(d => d.name);
const browser = await puppeteer.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const page = await browser.newPage();
for (const slug of slugs) {
  await page.goto(`http://localhost:${port}/policies/${slug}/`, { waitUntil: 'networkidle0' });
  await page.emulateMediaType('print');
  const title = await page.$eval('h1', h => h.textContent.trim());
  const href = await page.$eval('.pdf-link a', a => a.getAttribute('href'));
  const out = path.join(ROOT, 'policies', slug, href);
  await page.pdf({ path: out, format: 'A4', printBackground: true, margin: { top: '18mm', bottom: '20mm', left: '18mm', right: '18mm' },
    displayHeaderFooter: true, headerTemplate: '<span></span>',
    footerTemplate: `<div style="font-family:Inter,Arial,sans-serif;font-size:8px;color:#555;width:100%;padding:0 18mm;display:flex;justify-content:space-between"><span>Revolution Fuel (Marine) Limited &middot; ${title}</span><span>Page <span class="pageNumber"></span> of <span class="totalPages"></span></span></div>` });
  console.log(path.relative(ROOT, out));
}
// The yacht bunkering checklist (bunkering-checklist/): the same page printed as a form, its own footer.
{
  await page.goto(`http://localhost:${port}/bunkering-checklist/`, { waitUntil: 'networkidle0' });
  await page.emulateMediaType('print');
  const href = await page.$eval('.cl-intro a[download]', a => a.getAttribute('href'));
  const out = path.join(ROOT, 'bunkering-checklist', href);
  await page.pdf({ path: out, format: 'A4', printBackground: true, margin: { top: '14mm', bottom: '16mm', left: '14mm', right: '14mm' },
    displayHeaderFooter: true, headerTemplate: '<span></span>',
    footerTemplate: `<div style="font-family:Inter,Arial,sans-serif;font-size:7.5px;color:#555;width:100%;padding:0 14mm;display:flex;justify-content:space-between"><span>Revolution Fuel &middot; Yacht fuel bunkering delivery checklist &middot; +44 20 7383 7072 &middot; fuel@revolutionfuel.com</span><span>Page <span class="pageNumber"></span> of <span class="totalPages"></span></span></div>` });
  console.log(path.relative(ROOT, out));
}
// The blank bunker delivery note: the fill-in page (yacht-bunker-delivery-note/) printed empty, so the blank form and the
// on-screen form always match. Unbranded, one A4 page, linked from that page and the checklist.
{
  await page.goto(`http://localhost:${port}/yacht-bunker-delivery-note/`, { waitUntil: 'networkidle0' });
  await page.emulateMediaType('print');
  const out = path.join(ROOT, 'bunkering-checklist', 'yacht-bunker-delivery-note.pdf');
  await page.pdf({ path: out, format: 'A4', printBackground: true, margin: { top: '11mm', bottom: '10mm', left: '13mm', right: '13mm' } });
  const pages = (await readFile(out, 'latin1')).match(/\/Type\s*\/Page[^s]/g).length;
  if (pages !== 1) throw new Error(`The blank delivery note runs to ${pages} pages; it must fit on one.`);
  console.log(path.relative(ROOT, out));
}
await browser.close(); server.close();
