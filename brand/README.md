# Revolution Fuel — logo, brand and animated-logo handover

Prepared 28 November 2026 for the new website project (revolutionfuel.com). This package collects everything produced on the logo and brand in the "Revolution trade system" project between 17 September and 29 September 2026, so the website project can carry it on without needing that conversation history.

## What's in the package

| Folder | Contents |
|---|---|
| `01_Original_logo_files/` | The designer's original EPS files — **see the note in that folder: these need to be dropped in by John**, the copies attached to the earlier conversation are no longer available to Claude. |
| `02_Vector_logo_set_rebuilt/` | Clean SVGs rebuilt from the original EPS artwork: horizontal lockup, propeller mark alone, stacked wordmark alone — each in purple, white and black — plus a 512 app icon (square and rounded), favicon PNGs and a `.ico`. PNG exports in `png/`. |
| `03_Brand_pack/` | The agreed colour palette (`Brand_Colour_Palette_and_Map_Pins.md`) with CSS and JSON colour tokens, and the map marker pack for delivery-location types (standard pins, transit hub pins and round markers, five artworks each) as SVG with 1x/2x/3x PNGs. |
| `04_Animated_logo/` | The animated logo: the logo-only intro page with its tuning panel, the front-page hero mock-up (page + `hero.mp4`), the single-file preview that was sent to colleagues, the extracted vector data (`logo-data.js`) and the agreed animation settings (`animation-settings.json`). |
| `05_Project_notes/` | The two project documents that record the decisions: the animated-logo build notes and the palette/pins notes. Worth adding to the website project's knowledge as they are. |

## Hosted versions (claude.ai artifacts, John's account)

These are account-level, so a Claude session in the website project can open and read them directly, and John can share them from the page's Share menu:

- **Revolution Fuel Intro** — the logo animation alone, with the Tune panel: https://claude.ai/artifact/EhpTQiWVK4yVnNdFboR5o6
- **Revolution Fuel Hero** — the front-page mock-up with the globe video (the video is published alongside it as `hero.mp4`): https://claude.ai/artifact/JQ1hnCQKjoxpHbGNfqWqS9

## The logo

The mark is a five-blade propeller; the wordmark is "Revolution" (bold) over "Fuel" (light). The horizontal lockup — propeller left, stacked words right — is the primary form and is the one used in the trade system header and in the animation. The designer's set also included vertical lockups and a 512×512 icon (white propeller on a purple square); those files are listed in `01_Original_logo_files/README.md`.

**Logo geometry** (from the EPS, in lockup units — viewBox `0 0 636 173`): propeller occupies x 0.7–166.1, y 0–172; hub (rotation centre) at (85.45, 85.14); blade-tip radius ≈ 88; the lettering runs from x 207.5 to 635.2. The propeller is *not* perfectly five-fold symmetric (≈92 % overlap under a 72° turn), which is why the animation only ever comes to rest on a full 360° turn.

**Colour — settled.** **Decision (28 Nov 2026, John):** Revolution Purple is `#1F064F` everywhere. The rebuilt logo files, favicons, animated logo and tokens have been recoloured from the EPS value `#1B004F` to match. The designer's original EPS files still contain `#1B004F`.

**Provenance of the rebuilt SVGs.** The EPS files (Apple Quartz exports) were converted with Ghostscript → pdftocairo and each glyph and the propeller extracted as a single path (coordinates rounded to 0.01 units, which is far below anything visible). They are faithful working files, not the designer's masters — for print or anything high-stakes, use the originals from `01_Original_logo_files/`. The Port map pin in the brand pack uses an older *traced* copy of the propeller taken from a PDF; the exact path in `02_Vector_logo_set_rebuilt/RevolutionFuel_mark_*.svg` (or `PROP_D` in `logo-data.js`) is better and could replace it.

**Gold-propeller variant (added 28 Nov 2026).** `RevolutionFuel_lockup-horizontal_white_gold-propeller.svg` (+ PNG in `png/`): the white lockup with the propeller in Revolution Gold `#F7BF4A`, for use on Revolution Purple. This is the logo used in the website header and footer.

## The animated logo

Agreed brief: the front page opens black; the propeller spins anticlockwise throughout; a thin white outline draws on from the hub along each blade's anticlockwise edge; the shape then fills solid white from the centre outwards; once solid, the outline drains away the way it came. The letters come in one after another, Revolution then Fuel, each with a quick fade, a small pop and a faint bloom ("flash" style, not a gradient wipe). After the intro the propeller keeps spinning.

**Settings** (`04_Animated_logo/animation-settings.json`, also baked into the HTML files; seconds):

- spin: 2.4 s per revolution, anticlockwise
- outline draws in: 0.00 → 2.00; fill from centre: 2.10 → 5.10; outline draws out: 4.10 → 6.10
- lettering: starts 3.65, sweep across 1.6 s, each letter's flash 0.3 s, pop 0.25, bloom 0.2, order sequential
- outline thickness 1, gap between fill and outline 1 (lockup units)
- after the intro: keep spinning (`'settle'` is available — it eases to rest exactly on the normal orientation)

**Hero page** (`revolution-fuel-hero.html` + `hero.mp4`): black opening, the logo intro at `min(34vw, 720px)` wide centred (78 vw on phones), the globe video starts at 5 s and fades in over 1.6 s underneath, native seamless loop, muted. A radial scrim darkens the centre so the white logo reads over the blue day-side of the globe. `object-position: 50% 38%` keeps the globe's curved limb in frame when the portrait video is cropped to a landscape screen.

**How it's built.** One self-contained HTML file, no libraries. The lockup is inline SVG: each letter is a path defined once and used twice (a blurred bloom copy under a sharp copy); the propeller outline is split at the five hub notches into five per-blade paths so the stroke-dasharray draw-on starts at the hub on every blade (both travel directions are included; `drawEdge` picks one). Everything is driven by one `render(t)` function — a pure function of time and settings — inside a requestAnimationFrame loop, so it can be scrubbed, replayed and screenshotted exactly. The outline stays visible over the solid white fill because it is layered as an outline plus a wider rim beneath the fill, with an SVG mask cutting a transparent gap between the two (a mask, not black paint, so it works over video). `window.intro` / `window.hero` expose `play`, `pause`, `seek(t)`, `replay`, `render(t)` and `cfg`.

**Embedding it in the real site.** Take `revolution-fuel-hero.html`: the `<style>`, the `<section class="hero">` and the `<script>` are the three pieces. Keep the video as a separate file (never the base64 single-file version — that exists only for emailing). The page's own weight is ~43 KB; the video streams.

**The video** (`hero.mp4`): John's `RevoHeroWeb4.mp4` (DaVinci Resolve, 19 Sep 2026) re-encoded muted with libx264 CRF 19 → 7.3 MB, 720×1280 **portrait**, 30 s, 24 fps, cut to loop perfectly. The original with audio stays with John. Because it is portrait and only 720 px wide, a landscape 1920×1080 export would look markedly sharper on desktop and show more of the globe; the page needs no changes to accept one.

## Open items for the website project

1. **Scroll phase (not started):** on scroll the logo pans up and scales into the site header at its normal size. With `afterIntro: 'spin'`, decide whether the header propeller keeps spinning, slows as it docks, or settles (`'settle'` lands it exactly on the static orientation, which makes the hand-off to a static header logo seamless).
2. **SEO / Core Web Vitals:** a black screen for 5 s means Largest Contentful Paint lands at ~5–6 s ("poor"). Options discussed with John: shorten the delay to ~2 s, or open on a very dark still of the globe instead of pure black so something paints immediately. Either way the front page needs real HTML text (heading, a sentence or two, links) — the video and animation contribute nothing to indexing. Skip autoplay for data-saver users and show the still. Check in PageSpeed Insights once on the real host.
3. **Mobile variant** of the video (smaller encode) and a WebM source with MP4 fallback, when the real page is built.
4. **Longer-term front-page plan (John's):** the globe zooms to a superyacht, pins drop around it, then transitions toward an interactive map of supply locations; the page continues on scroll. The map pins in `03_Brand_pack/` are for that map (MapTiler: the free plan is non-commercial — the paid Flex plan, ~$30/month, is needed for the live site).
5. ~~Palette purple~~ — settled: `#1F064F` everywhere (28 Nov 2026).
6. The intro page's Tune panel is a development aid; remove it for production (it is clearly marked in the CSS/markup/JS).

## Timeline of the work

- 17 Sep 2026 — logo EPS files received; animated intro built; John tuned the timings in the Tune panel and the values were baked in.
- 19 Sep 2026 — hero video received; front-page mock-up built; loop made native at John's request; sweep 1.6 s and pop 0.25; single-file preview produced for colleagues; size and SEO questions answered (summarised above).
- 29 Sep 2026 — brand colour palette agreed and map pins finalised (in the trade system project; pins live on its Ports Map).
- 30 Nov 2026 — map marker pack agreed: transit hub pins, round transit hubs, round other-location markers and round standard markers added (website project).
- 28 Nov 2026 — this handover package assembled.
