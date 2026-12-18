#!/usr/bin/env node
// Records the front page's animated logo (assets/js/logo-intro.js) as a video, frame by frame, so phones can play
// it instead of drawing it live (John, 18 Dec 2026: the live drawing stuttered on his phone; Bombardier's opening
// is pre-made video). The animation is not redrawn by hand: each frame is the real logo, put at that moment with
// logo.seek(t) and captured with a transparent background.
//
// Output in assets/video/: transparent WebM for most browsers, and "stacked alpha" H.264 for Safari and iPhones
// (see the encoding step below), each at two sizes. assets/js/logo-video.js picks one.
//
// Run after changing the logo animation (logo-intro.js DEFAULTS) or its markup (scripts/home_page.py):
//   python3 -m http.server 8770 &           (from the folder that holds the website folder)
//   cd tools/logo-video && npm install puppeteer-core && node record.js http://localhost:8770/website/
// Needs Google Chrome (CHROME=/path/to/chrome) and ffmpeg.
const puppeteer = require('puppeteer-core');
const { execFileSync } = require('child_process');
const fs = require('fs');
const path = require('path');

const URL_BASE = process.argv[2] || 'http://localhost:8770/website/';
const ROOT = path.resolve(__dirname, '../..');
const OUT_DIR = path.join(ROOT, 'assets/video');
const FPS = 60;
const PPU = 2;                       // pixels per logo unit (the lockup is 636 × 173 units)
const X0 = -30, Y0 = -26;            // the captured area, in logo units: room for the glows and Fuel's drop
const W = 696, H = 224;              // → 1392 × 448 px
const FRAMES = path.join(__dirname, 'frames');

(async () => {
 if (!process.argv.includes('--encode-only')) {        // --encode-only: re-encode frames kept by an earlier --keep-frames run
  fs.rmSync(FRAMES, { recursive: true, force: true });
  fs.mkdirSync(FRAMES, { recursive: true });
  const browser = await puppeteer.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const page = await browser.newPage();
  await page.setViewport({ width: W * PPU, height: H * PPU, deviceScaleFactor: 1 });
  await page.setRequestInterception(true);
  page.on('request', r => {
    const u = r.url();
    if (/\/assets\/js\/home-intro\.js/.test(u))      // only the logo: expose it and run nothing else
      return r.respond({ status: 200, contentType: 'text/javascript',
        body: "import * as logo from './logo-intro.js'; window.__logo = logo; window.__ready = true;" });
    if (/\.m?js(\?|$)/.test(u) && !/logo-intro\.js/.test(u)) return r.abort();   // no other scripts
    if (!u.startsWith(new URL(URL_BASE).origin)) return r.abort();                   // nothing from elsewhere
    r.continue();
  });
  await page.goto(URL_BASE, { waitUntil: 'load' });
  await page.waitForFunction('window.__ready === true');
  await page.addStyleTag({ content: `
    html, body { background: transparent !important; }
    body > *:not(.hi-logo) { display: none !important; }
    .hi-logo { display: block !important; position: fixed !important; left: ${-X0 * PPU}px !important; top: ${-Y0 * PPU}px !important;
               transform: none !important; opacity: 1 !important; }
    .hi-haze { display: none !important; }                 /* the haze stays a live CSS layer */
    #introLogo { width: ${636 * PPU}px !important; }` });
  const total = await page.evaluate(() => {
    const L = window.__logo;
    // the outline a little heavier than on a laptop screen at this scale, as it is drawn on phones (minLinePx)
    L.cfg.strokeWidth = 1.5; L.cfg.gap = 1.5;
    L.refresh();
    return L.totalDuration();
  });
  const n = Math.round(total * FPS) + 1;
  console.log(`Logo animation ${total.toFixed(2)} s: ${n} frames at ${FPS} fps`);
  for (let i = 0; i < n; i++) {
    await page.evaluate(t => window.__logo.seek(t), i / FPS);
    await page.screenshot({ path: path.join(FRAMES, `f${String(i).padStart(4, '0')}.png`), omitBackground: true,
                            clip: { x: 0, y: 0, width: W * PPU, height: H * PPU } });
    if (i % 60 === 0) process.stdout.write(`${i} `);
  }
  console.log();
  await browser.close();
 }

  // Encode four files: transparent WebM (VP9 with alpha) for Chrome, Edge, Firefox and Android, played as an
  // ordinary video; and "stacked alpha" H.264 for Safari and every iPhone browser, which can't play transparent
  // WebM: the colour picture on top (premultiplied: black where transparent, which compresses far better), its alpha as grey below, put back together by logo-video.js with WebGL.
  // Each at full size (1392 px wide, laptops and big screens) and phone size (1044 px).
  fs.mkdirSync(OUT_DIR, { recursive: true });
  const IN = ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(FRAMES, 'f%04d.png')];
  const COLOUR = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv'];
  for (const [suffix, w] of [['', W * PPU], ['-sm', Math.round(W * PPU * 0.75 / 2) * 2]]) {
    const h = Math.round(w * H / W / 2) * 2, size = `${w}x${h}`;
    const webm = path.join(OUT_DIR, `logo-intro${suffix}.webm`), mp4 = path.join(OUT_DIR, `logo-intro-stacked${suffix}.mp4`);
    execFileSync('ffmpeg', [...IN, '-vf', `scale=${size}:flags=lanczos,format=rgba,premultiply=inplace=1,unpremultiply=inplace=1,scale=out_color_matrix=bt709:out_range=tv,format=yuva420p`, '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p',
      '-b:v', '0', '-crf', '52', '-row-mt', '1', '-deadline', 'good', '-cpu-used', '1', '-auto-alt-ref', '0', ...COLOUR, '-an', webm], { stdio: 'inherit' });
    execFileSync('ffmpeg', [...IN, '-filter_complex',
      `[0:v]scale=${size}:flags=lanczos,format=rgba,premultiply=inplace=1,format=rgba,split[a][b];[a]format=rgb24[c];[b]format=rgba,alphaextract,format=gray[al];[c][al]vstack,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]`,
      '-map', '[v]', '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'veryslow', '-crf', '27', '-tune', 'animation', ...COLOUR,
      '-movflags', '+faststart', '-an', mp4], { stdio: 'inherit' });
    for (const f of [webm, mp4]) console.log('Wrote', path.relative(ROOT, f), Math.round(fs.statSync(f).size / 1024), 'KB');
  }
  if (!process.argv.includes('--keep-frames')) fs.rmSync(FRAMES, { recursive: true, force: true });
})();
