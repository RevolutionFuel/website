// First-view styles inside each page (E6, 18 Dec 2026).
//
// A browser shows no text until it has every stylesheet in the page head, and site.css is one
// file for the whole site (about 30 KB compressed). This step runs last in the build: for every
// page it puts the style rules that match the page's own HTML in a <style> in the head, and
// changes the two stylesheet links (colour tokens and site.css) so they load without holding up
// the first view. Elements added later by scripts (map pins, menus, popups) take their styles
// from site.css, which has arrived by then.
//
//   cd tools/critical-css && npm ci && node inline.mjs            every page
//   node inline.mjs about/index.html yacht-fuel/greece/            only these (files or folders)
//
// It can run again on a page it has already done: it first puts the page back as the
// builders wrote it, so the inlined rules always match the current site.css.

import Beasties from 'beasties';
import { readFileSync, writeFileSync, readdirSync, statSync } from 'node:fs';
import { join, dirname, resolve, relative, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const SKIP = new Set(['.git', 'node_modules', 'brand', 'tools', 'scripts', 'assets', 'supabase', 'dist']);   // dist: the published copy assemble.sh makes (gitignored)
// The front page opens on black with the logo animation, which waits for the full stylesheet so it
// isn't restyled mid-animation (a stutter); it gains nothing from this, so it is left as it is.
const LEAVE = new Set([join(ROOT, 'index.html')]);
const START = '<!--rf-critical-->';
const END = '<!--/rf-critical-->';
// Rules always inlined, for parts of the first view that scripts change straight away.
// The front page's opening sets classes on <html> and <body> before anything shows (intro,
// free-scroll, has-rail; later hdr-live, globe-on), and the forms build their step bar (.progress).
const ALWAYS = [/^\.site-header/, /^\.site-menu/, /^html/, /^body/, /^:root/,
  /\.(intro|free-scroll|has-rail|hdr-live|globe-on)\b/, /\.progress\b/,
  // the fuel converter fills in its results table as the page opens
  /\.results\b/, /\.answer\b/, /\.visually-hidden\b/, /^(table|thead|tbody|tr|th|td)\b/];

const cssCache = new Map();
function readCss(file) {
  if (!cssCache.has(file)) cssCache.set(file, readFileSync(file, 'utf8'));
  return cssCache.get(file);
}

class PageBeasties extends Beasties {
  constructor(page) {
    super({
      path: ROOT, publicPath: '', preload: 'media', noscriptFallback: true, inlineFonts: true,
      preloadFonts: false, pruneSource: false, mergeStylesheets: true, compress: true,
      keyframes: 'critical', reduceInlineStyles: false, logLevel: 'silent', allowRules: ALWAYS,
    });
    this.page = page;
  }
  // Links are relative to the page ("../../assets/css/site.css?v=…"): read them from the repo.
  async getCssAsset(href) {
    if (/^(https?:)?\/\//.test(href)) return undefined;
    const file = resolve(dirname(this.page), href.split(/[?#]/)[0]);
    if (!file.startsWith(ROOT + sep)) return undefined;
    try { return readCss(file); } catch { return undefined; }
  }
}

// Undo an earlier run: drop the inlined block and give the links back their normal form.
function restore(html) {
  const a = html.indexOf(START), b = html.indexOf(END);
  if (a < 0 || b < 0) return html;
  const saved = html.slice(a, b).match(/<!--rf-links (.*?)-->/s);
  const links = saved ? Buffer.from(saved[1], 'base64').toString('utf8') : '';
  let out = html.slice(0, a) + links + html.slice(b + END.length);
  out = out.replace(/<noscript><link rel="stylesheet"[^>]*><\/noscript>/g, '');
  return out;
}

async function inlinePage(file) {
  const before = readFileSync(file, 'utf8');
  const original = restore(before);
  if (LEAVE.has(file)) { if (original !== before) { writeFileSync(file, original); return 'changed'; } return 'skip'; }
  const head = original.match(/<head>([\s\S]*?)<\/head>/);
  if (!head) return 'skip';
  // the stylesheet links the builders write (site_chrome.py), kept so a later run can undo this
  const links = head[1].match(/\s*<link rel="stylesheet" href="[^"]*(?:colour-tokens|css\/site\.css)[^"]*">/g);
  if (!links || !links.some(l => l.includes('css/site.css'))) return 'skip';
  // Beasties rewrites every stylesheet link; mark where the first one was
  let html = original;
  const first = html.indexOf(links[0]);
  html = html.slice(0, first) + START + `<!--rf-links ${Buffer.from(links.join(''), 'utf8').toString('base64')}-->`
    + html.slice(first);
  let done = (await new PageBeasties(file).process(html)).replace(' data-beasties-container', '');
  // close the block after the last rewritten stylesheet link (+ its noscript fallback)
  const re = /<link rel="stylesheet" href="[^"]*css\/site\.css[^"]*"[^>]*>(?:<noscript>.*?<\/noscript>)?/s;
  const m = done.match(re);
  if (!m) throw new Error(`${file}: site.css link not found after inlining`);
  const at = done.indexOf(m[0]) + m[0].length;
  done = done.slice(0, at) + END + done.slice(at);
  if (done !== before) { writeFileSync(file, done); return 'changed'; }
  return 'same';
}

function* pages(dir) {
  for (const name of readdirSync(dir)) {
    if (SKIP.has(name) && dir === ROOT) continue;
    if (name === 'node_modules' || name === '.git') continue;
    const p = join(dir, name);
    const st = statSync(p);
    if (st.isDirectory()) yield* pages(p);
    else if (name.endsWith('.html')) yield p;
  }
}

const args = process.argv.slice(2);
const files = args.length
  ? args.flatMap(a => { const p = resolve(ROOT, a); return statSync(p).isDirectory() ? [...pages(p)] : [p]; })
  : [...pages(ROOT)];
const count = { changed: 0, same: 0, skip: 0 };
let t = Date.now();
for (const f of files) {
  try { count[await inlinePage(f)]++; }
  catch (e) { console.error(`${relative(ROOT, f)}: ${e.message}`); process.exitCode = 1; }
}
console.log(`first-view styles: ${count.changed} pages changed, ${count.same} unchanged, ${count.skip} without site.css (${((Date.now() - t) / 1000).toFixed(1)} s)`);
