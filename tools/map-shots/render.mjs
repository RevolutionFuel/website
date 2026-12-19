// Map pictures for the location pages (19 Dec 2026).
//
// Each country, island, city, area and port page opens with a picture of its map instead of the live map,
// so the page paints at once and the heavy map libraries only run when someone shows interest
// (assets/js/location-map.js). This script makes those pictures: it serves the built site locally, opens
// each page with ?mapshot (the map starts at once with nothing over it, and reports when every tile has
// drawn), and photographs the map at a phone size and a desktop size, saving WebP files in assets/img/maps/.
// scripts/map_pictures.py then writes the pictures into the pages.
//
// A picture is only made again when something it shows has changed: assets/img/maps/manifest.json keeps, for
// each picture, the map's bounds and a key made from the pins inside them, the page's heading card and map
// key (which decide the view), the page's settings and VERSION below. Bump VERSION to remake every picture
// (e.g. after a change to the map's look, the pins, or the map's starting view).
//
//   node tools/map-shots/render.mjs --check              how many pages need pictures (GitHub output: stale, shards)
//   node tools/map-shots/render.mjs [--shard 2/8] [--limit N] [--only yacht-fuel/gibraltar/]
//                                                        make the pictures (this shard's share of them)
//   node tools/map-shots/render.mjs --merge              fold the shards' results into manifest.json, drop
//                                                        pictures of pages that no longer exist
//
// Run from the repository root, after the location pages have been built.
import { createServer } from 'node:http';
import { createHash } from 'node:crypto';
import { readFile, writeFile, mkdir, readdir, rm, rename, appendFile } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { join, extname, dirname } from 'node:path';

const VERSION = 'map-pictures-1';
const ROOT = process.cwd();
const OUT = 'assets/img/maps';
const MANIFEST = join(OUT, 'manifest.json');
const FRAGMENTS = 'tools/map-shots/out';
const TILE_CACHE = '.cache/map-tiles';

// The two sizes. Phone: the width Lighthouse and most phones use, the map 300 px tall (site.css), sharp on
// 2x screens. Desktop: a wide window, the map 460 px tall, at 1.5x so it stays crisp on high-density laptop
// screens; narrower windows show its middle (object-fit: cover), wider ones scale it up a little.
const VIEWS = {
  p: { viewport: { width: 412, height: 823 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, quality: 68 },
  d: { viewport: { width: 1600, height: 900 }, deviceScaleFactor: 1.5, isMobile: false, hasTouch: false, quality: 70 },
};

const args = process.argv.slice(2);
const opt = name => { const i = args.indexOf(name); return i >= 0 ? args[i + 1] : undefined; };
const sha = s => createHash('sha1').update(s).digest('hex');

// ---------- the pages and what decides their picture

async function* walk(dir) {
  for (const e of await readdir(dir, { withFileTypes: true })) {
    const p = join(dir, e.name);
    if (e.isDirectory()) yield* walk(p);
    else if (e.name === 'index.html') yield p;
  }
}
const unesc = s => s.replace(/&quot;/g, '"').replace(/&#x27;/g, "'").replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');

async function pages() {
  const out = [];
  for await (const file of walk('yacht-fuel')) {
    const html = await readFile(file, 'utf8');
    const m = html.match(/<div class="loc-map[^"]*"[^>]*\sdata-map="([^"]+)"/);
    if (!m) continue;
    const cfg = JSON.parse(unesc(m[1]));
    const path = dirname(file).replace(/\\/g, '/') + '/';
    // location pages, and the Ports page's all-locations map (whose picture shows the whole world; the live map
    // then moves to the visitor's part of it)
    if (cfg.focus !== 'group' && cfg.focus !== 'port' && !(cfg.focus === 'all' && path === 'yacht-fuel/')) continue;
    const start = html.indexOf('<section id="main"'), end = html.indexOf('<div class="loc-map', start);
    const layout = sha(html.slice(start, end).replace(/\s+/g, ' '));   // heading card and map key: they set the view
    out.push({ path, cfg, layout });
  }
  return out.sort((a, b) => a.path.localeCompare(b.path));
}

async function places() {
  const d = JSON.parse(await readFile('yacht-fuel/map-data.json', 'utf8'));
  return d.p.map(([name, lat, lon, t, hub, path, place, groups]) => ({ lat, lon, type: d.t[t], hub: !!hub, path, groups: groups.map(g => d.k[g]) }));
}

// What the picture shows: the pins inside its bounds (with a margin for pins standing up from their point),
// drawn the way location-map.js draws them for this page, plus the layout, the settings and VERSION.
function pictureKey(page, view, bounds, all) {
  const [s, w, n, e] = bounds, dy = (n - s) * 0.08, dx = (e - w) * 0.08;
  const pins = all.filter(p => p.lat >= s - dy && p.lat <= n + dy && p.lon >= w - dx && p.lon <= e + dx).map(p => {
    const kind = page.cfg.focus === 'all' ? (p.hub ? 'hubPin' : 'pin') : p.path === page.cfg.key ? 'own' : page.cfg.focus === 'group' && p.groups.includes(page.cfg.key) ? (p.hub ? 'hubPin' : 'pin') : (p.hub ? 'hubRound' : 'other');
    return `${p.lat.toFixed(5)},${p.lon.toFixed(5)},${p.type},${kind}`;
  }).sort();
  return sha(JSON.stringify([VERSION, view, VIEWS[view].viewport, VIEWS[view].deviceScaleFactor, page.cfg, page.layout, pins])).slice(0, 16);
}

async function readManifest() {
  try { return JSON.parse(await readFile(MANIFEST, 'utf8')); } catch { return {}; }
}
const slug = path => path.replace(/^yacht-fuel\//, '').replace(/\/$/, '').replace(/\//g, '--') || 'all-locations';

function stale(list, manifest, all) {
  const jobs = [];
  for (const page of list) {
    const views = Object.keys(VIEWS).filter(v => {
      const m = manifest[page.path]?.[v];
      return !m || !existsSync(join(OUT, m.file)) || m.key !== pictureKey(page, v, m.bounds, all);
    });
    if (views.length) jobs.push({ page, views });
  }
  return jobs;
}

// ---------- serving the site

const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css',
  '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png', '.webp': 'image/webp', '.jpg': 'image/jpeg',
  '.woff2': 'font/woff2', '.bin': 'application/octet-stream', '.ico': 'image/x-icon' };
function serve() {
  const server = createServer(async (req, res) => {
    try {
      let p = decodeURIComponent(new URL(req.url, 'http://x').pathname);
      if (p.includes('..')) throw new Error('bad path');
      if (p.endsWith('/')) p += 'index.html';
      const body = await readFile(join(ROOT, p));
      res.writeHead(200, { 'content-type': TYPES[extname(p)] || 'application/octet-stream' });
      res.end(body);
    } catch { res.writeHead(404); res.end(); }
  });
  return new Promise(r => server.listen(0, '127.0.0.1', () => r(server)));
}

// ---------- tiles: kept on disk for the run, so the phone and desktop pictures of a page (and its neighbours,
// which share many tiles) don't fetch them twice. Kind to the free tile services.

async function cachedTiles(route) {
  const url = route.request().url();
  const file = join(TILE_CACHE, sha(url));
  try {
    const [body, meta] = await Promise.all([readFile(file), readFile(file + '.json', 'utf8')]);
    return route.fulfill({ status: 200, body, headers: JSON.parse(meta) });
  } catch { /* not cached yet */ }
  try {
    const res = await route.fetch();
    const body = await res.body();
    const headers = { 'content-type': res.headers()['content-type'] || 'application/octet-stream', 'access-control-allow-origin': '*' };
    if (res.ok()) { await writeFile(file, body); await writeFile(file + '.json', JSON.stringify(headers)); }
    return route.fulfill({ status: res.status(), body, headers });
  } catch { return route.abort(); }
}

// ---------- making the pictures

async function render() {
  const { chromium } = await import('playwright');
  const sharp = (await import('sharp')).default;
  const all = await places();
  const manifest = await readManifest();
  let jobs = stale(await pages(), manifest, all);
  if (opt('--only')) jobs = jobs.filter(j => j.page.path.startsWith(opt('--only')));
  const shard = opt('--shard');
  if (shard) {
    const [i, n] = shard.split('/').map(Number);
    const size = Math.ceil(jobs.length / n);          // a run of neighbouring pages: they share tiles
    jobs = jobs.slice((i - 1) * size, i * size);
  }
  if (opt('--limit')) jobs = jobs.slice(0, +opt('--limit'));
  console.log(`map pictures: ${jobs.length} pages to photograph`);
  if (!jobs.length) return;

  // a shard keeps its pictures apart (FRAGMENTS/img) for the publishing job to collect; a single run writes them in place
  const IMG = shard ? join(FRAGMENTS, 'img') : OUT;
  await mkdir(IMG, { recursive: true });
  await mkdir(OUT, { recursive: true });
  await mkdir(TILE_CACHE, { recursive: true });
  await mkdir(FRAGMENTS, { recursive: true });
  const server = await serve();
  const base = `http://127.0.0.1:${server.address().port}/`;
  const browser = await chromium.launch({ executablePath: process.env.CHROME_PATH || undefined, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const contexts = {};
  for (const [v, spec] of Object.entries(VIEWS)) {
    const { quality, ...ctx } = spec;
    contexts[v] = await browser.newContext({ ...ctx, reducedMotion: 'reduce' });
    await contexts[v].route(/^https:\/\/(tiles\.openfreemap\.org|tiles\.openseamap\.org)\//, cachedTiles);
    await contexts[v].route(/supabase\.co\//, r => r.abort());       // the weather isn't in the picture
  }

  const results = {};
  let done = 0, failed = 0;
  const t0 = Date.now();
  async function shoot(page, v) {
    const tab = await contexts[v].newPage();
    try {
      await tab.goto(base + page.path + '?mapshot', { waitUntil: 'load', timeout: 60000 });
      await tab.waitForFunction(() => window.__mapshot && window.__mapshot.done, null, { timeout: 60000, polling: 250 });
      const info = await tab.evaluate(() => window.__mapshot);
      // MAPSHOT_ANY=1: keep pictures even without the brand map (for testing the script where tile servers can't be reached)
      if (!process.env.MAPSHOT_ANY && (!info.complete || !info.ocean)) throw new Error(info.ocean ? 'tiles still loading' : 'brand map did not load');
      await tab.waitForTimeout(150);
      const png = await tab.locator('.loc-map').screenshot({ type: 'png', animations: 'disabled' });
      const file = `${slug(page.path)}-${v}.webp`;
      const img = sharp(png);
      const { width, height } = await img.metadata();
      const webp = await img.webp({ quality: VIEWS[v].quality, effort: 5 }).toBuffer();
      await writeFile(join(IMG, file), webp);
      return { file, w: width, h: height, bytes: webp.length, v: sha(webp).slice(0, 8), bounds: info.bounds,
        zoom: info.zoom, self: info.self, key: pictureKey(page, v, info.bounds, all) };
    } finally { await tab.close(); }
  }
  async function one(job) {
    for (const v of job.views) {
      let r = null;
      for (let attempt = 1; attempt <= 2 && !r; attempt++) {
        try { r = await shoot(job.page, v); }
        catch (e) { if (attempt === 2) { failed++; console.log(`  FAILED ${job.page.path} ${v}: ${e.message.split('\n')[0]}`); } }
      }
      if (r) (results[job.page.path] ??= {})[v] = r;
    }
    done++;
    if (done % 20 === 0 || done === jobs.length) {
      const s = (Date.now() - t0) / 1000;
      console.log(`  ${done}/${jobs.length} pages, ${failed} failed, ${s.toFixed(0)} s (${(s / done).toFixed(1)} s a page)`);
    }
  }
  const queue = [...jobs];
  const workers = Array.from({ length: +(opt('--parallel') || 3) }, async () => { while (queue.length) await one(queue.shift()); });
  await Promise.all(workers);
  await browser.close();
  server.close();
  const name = `manifest-${(shard || '1/1').replace('/', '-of-')}.json`;
  await writeFile(join(FRAGMENTS, name), JSON.stringify(results));
  const bytes = Object.values(results).flatMap(r => Object.values(r)).reduce((a, r) => a + r.bytes, 0);
  console.log(`map pictures: ${Object.keys(results).length} pages photographed, ${failed} pictures failed, ${(bytes / 1048576).toFixed(1)} MB`);
  if (!shard) await merge();
  if (failed && failed > jobs.length * 0.2) process.exitCode = 1;     // most failing: something is wrong, say so
}

// ---------- folding results into the manifest

async function merge() {
  const manifest = await readManifest();
  await mkdir(OUT, { recursive: true });
  if (existsSync(FRAGMENTS)) {
    const img = join(FRAGMENTS, 'img');
    if (existsSync(img)) for (const f of await readdir(img)) await rename(join(img, f), join(OUT, f));
    for (const f of (await readdir(FRAGMENTS)).filter(f => f.startsWith('manifest-'))) {
      const part = JSON.parse(await readFile(join(FRAGMENTS, f), 'utf8'));
      for (const [path, views] of Object.entries(part)) manifest[path] = { ...(manifest[path] || {}), ...views };
    }
    await rm(FRAGMENTS, { recursive: true, force: true });
  }
  // pages that no longer exist (or no longer have a picture-first map): their pictures go
  const live = new Set((await pages()).map(p => p.path));
  for (const path of Object.keys(manifest)) {
    if (live.has(path)) continue;
    for (const m of Object.values(manifest[path])) await rm(join(OUT, m.file), { force: true });
    delete manifest[path];
  }
  const sorted = Object.fromEntries(Object.keys(manifest).sort().map(k => [k, manifest[k]]));
  await mkdir(OUT, { recursive: true });
  await writeFile(MANIFEST, JSON.stringify(sorted, null, 1) + '\n');
  console.log(`manifest: ${Object.keys(sorted).length} pages with pictures`);
}

async function check() {
  const jobs = stale(await pages(), await readManifest(), await places());
  const n = jobs.length;
  // about 60 pages a shard, at most 10 shards running side by side
  const shards = n ? Math.min(10, Math.max(1, Math.ceil(n / 60))) : 0;
  console.log(`map pictures: ${n} pages need new pictures${n ? ` (${shards} shard${shards > 1 ? 's' : ''})` : ''}`);
  if (process.env.GITHUB_OUTPUT) {
    await appendFile(process.env.GITHUB_OUTPUT, `stale=${n}\nshards=${JSON.stringify(Array.from({ length: shards }, (_, i) => `${i + 1}/${shards}`))}\n`);
  }
}

if (args.includes('--check')) await check();
else if (args.includes('--merge')) await merge();
else await render();
