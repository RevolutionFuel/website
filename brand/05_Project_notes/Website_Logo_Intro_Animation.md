# Website — Logo Intro Animation (front page)

Written in the "Revolution trade system" project; handed over to the website project on 28 November 2026 together with the files it describes (see the package README). Status at handover: **logo intro settled with John's tuned settings; hero mock-up with the globe video reviewed by John and his colleagues; scroll-into-header phase not started.**

**Update 6 Dec 2026:** the front page now runs the **Fill Lab** version of the intro (see "Fill Lab — new direction" below), with an **Adjust intro** button on the dev site for live tuning. The front page had already moved from the globe video to a live Mapbox globe, with the scroll-into-header move built (`assets/js/home-intro.js`, `globe-path.js`, `globe-fx.js`); the hero-video sections further down are kept for history.

## The brief (John's words, condensed)

Horizontal lockup — propeller left, "Revolution" over "Fuel" on the right — same style as the Trade System header. The front page starts **black**; a large white logo appears in the centre.

- **Lettering**: "Revolution" and "Fuel" fade in white, left to right, in a *flash-animated* style (snappy, per-letter), explicitly *not* a plain linear-gradient wipe. (Superseded on 6 Dec: see the Fill Lab.)
- **Propeller**: a white *outline* of the blades draws on, starting at the centre and following each blade's anticlockwise edge until fully outlined; then the shape becomes solid white by a soft gradient growing out from the centre; once solid, the outline animates *away* in the same manner it arrived.
- The propeller spins **anticlockwise the whole time**.
- **Hero video (19 Sep)**: the front page uses a video as the hero, logo superimposed; the video should start about 5 s in so the logo comes first; on a computer the logo should be about a third of the screen wide, centred (not full screen). The video **is designed to loop perfectly** — no dip or fade at the loop point. (Since replaced by the live Mapbox globe.)
- **Scroll phase**: on scroll, the logo pans up and scales down into the header at its normal size. (Built: `home-intro.js`.)

## Where it lives

- **The live front page (dev site)**: `assets/js/logo-intro.js` (the engine), run by `assets/js/home-intro.js`; markup in `scripts/home_page.py`; styles in `assets/css/site.css` (`.hi-logo`, `.hi-prop`, `.hi-haze`). The dev-only adjuster is `assets/js/logo-tuner.js`.
- Artifact **"Revolution Fuel Intro — Fill Lab"** — the new direction (6 Dec 2026), full screen on black with the Tune panel. https://claude.ai/artifact/BmcjCKrCcc4XAHLvNPGZcG — also in the repo as `brand/04_Animated_logo/revolution-fuel-intro_fill-lab.html`.
- Artifact **"Revolution Fuel Intro"** (favicon 🌀) — the original logo animation alone, full screen, with a **Tune** panel. https://claude.ai/artifact/EhpTQiWVK4yVnNdFboR5o6
- Artifact **"Revolution Fuel Hero"** (favicon 🌍) — the earlier front-page mock-up with the globe video. https://claude.ai/artifact/JQ1hnCQKjoxpHbGNfqWqS9
- Files: `revolution-fuel-intro_with-tuner.html`, `revolution-fuel-hero.html` + `hero.mp4`, `Revolution_Fuel_hero_preview_single-file.html` (video embedded as base64, ≈10 MB, for emailing only) and `revolution-fuel-intro_fill-lab.html`, all in `brand/04_Animated_logo/`.

## Fill Lab — new direction (6 Dec 2026, live on the dev site)

John's changes plus a set of finishing effects. Every effect can be switched off in the adjuster, and a master **Finishing effects** switch compares the whole thing against the plain version.

### Timing: one clock (6 Dec 2026, afternoon)

John asked for the timing to be made coherent ("apply some number theory"). Everything now keeps time with the propeller:

- **One turn = one bar of five beats**, one beat per blade. At 2.4 s per turn a beat is 0.48 s (125 bpm). All timings are stored in beats (`DEFAULTS` in `assets/js/logo-intro.js`), so the **tempo** setting speeds up or slows down the whole intro with every relationship kept.
- **The propeller is exactly in its logo position on every bar line**, and a whole blade (72°) on from it on every beat: in keep-spinning mode it starts turned back by w·T/2 (the angle the spin-up "loses" against full speed), so after the spin-up its angle is exactly −360° × t / turn.
- **Four bars:** Draw (beats 0–5: outline draws in, Revolution opens from beat 1, the propeller spins up; all three finish together on the bar line, with the hub flare) · Fill (5–10: fill and outline out over 4 beats, Fuel lands on beat 7 after a ⅔-beat drop, gold beats 8–10, logo complete on the bar line at 4.8 s) · Shine (10–15: light pass beats 10–12.5, the camera push settles on the bar line at 7.2 s) · World (the globe).
- **The globe**: Mapbox starts loading at beat 12.5, after the light pass; the globe enters on the first bar line from beat 15 (7.2 s) once Mapbox is ready (the warm-up uses the time left before it), so it comes in exactly when the propeller is in its logo position, and fades in over three bars. The "Scroll" hint arrives on that bar line. The globe's camera loop is now 20 turns (48 s; 16 turns, 38.4 s, until 11 Dec, when John slowed it), the hub glows pulse once per turn (widest on the bar lines) and the pins twinkle once per turn, the Scroll arrow bobs once per turn, and the lens flare drifts there and back in 20 turns: the whole front page repeats exactly every 20 turns. The camera has its own clock that never jumps: a late frame moves it on by at most 1/40 s and it eases back into time over about half a second. The tile cache holds the whole turn (320 tiles, 160 on phones), and the warm-up visits 24 views, coarse to fine, in up to 1.2 s.
- The Fuel spring and the logo's jolt share one period (½ beat); Fuel's impact flash lasts one beat.

**John's changes (6 Dec, morning; timings since moved onto the beat grid above):**
- The propeller fill **fades in evenly** (no longer a sweep from the hub), over exactly the window in which the outline draws out. The draw-out starts almost as soon as the draw-in finishes (1.9 s, a deliberate 0.1 s overlap).
- **"Revolution"** fades in as one soft-edged gradient opening from the **middle of the word outwards** (not letter by letter), paced with the outline, starting 0.5 s after the outline.
- **"Fuel" stamps in** as one word, 0.5 s after Revolution completes: it drops from 1.6× size, faint while large, and lands.

**Finishing effects (John asked for all of them):**
- Slow camera push-in on the whole logo, 95.5 % → 100 % over 6 s.
- Propeller **spins up from rest** over 1.8 s; spin **2.4 s per turn** (John's 17 Sep value; the previous live engine had 1.6 s, probably copied from the 1.6 s text sweep).
- **Motion blur**: 16 softened copies (8 on phones and low-power devices) spread across the arc the propeller turns in 0.035 s, only on the solid fill (copies of the thin outline looked like stepped echo lines); a zoom blur on "Fuel" as it drops.
- **Bright leading point** (brightness 0.2, John 6 Dec) and tapered glowing tail on the outline as it draws in; a soft flare at the hub where the five tips meet.
- **Fuel landing**: 3 % overshoot and spring back, 0.4 % jolt through the whole logo, short flash.
- **One light pass** across the finished logo (slanted band, 1.2 s, soft halo; the rest of the logo dips 6 % while it passes — 12 % made the gold look muddy).
- Propeller **warms to Revolution Gold** (#F7BF4A) as the logo completes (it then lands on the header's gold-propeller lockup); faint **purple haze** behind (purple-500 → 900).

Total (beat grid): logo complete 4.8 s, light pass ends 6.0 s, globe from 7.2 s.

**Built-in settings (`DEFAULTS` in `assets/js/logo-intro.js`; timings in beats):**

```json
{"turn": 2.4, "outlineIn": {"start": 0, "dur": 5}, "outlineOut": {"start": 5, "dur": 4}, "fill": {"start": 5, "dur": 4},
 "fillStyle": "fade", "fillTiming": "outlineOut", "fadeEase": "easeInOut", "strokeWidth": 1, "gap": 1,
 "drawEdge": "anticlockwise", "afterIntro": "spin", "settle": 5, "textMode": "centreStamp",
 "rev": {"start": 1, "dur": 4, "feather": 0.5},
 "stamp": {"land": 7, "drop": 0.67, "scale": 1.6, "flash": 0.6, "overshoot": 0.03, "bounce": 0.5, "jolt": 0.4},
 "text": {"start": 7.5, "spread": 3.5, "flash": 0.625, "pop": 0.25, "bloom": 0.2}, "textOrder": "sequential",
 "polish": true, "spinUp": 5, "push": {"on": true, "from": 0.955, "dur": 15}, "blur": {"on": true, "shutter": 0.035, "ghosts": 16},
 "spark": {"on": true, "strength": 0.2, "tail": 30, "flare": 0.5}, "gold": {"on": true, "start": 8, "dur": 2},
 "haze": {"strength": 0.5, "start": 7, "dur": 5},
 "glint": {"on": true, "start": 10, "dur": 2.5, "width": 36, "strength": 0.8, "dim": 0.06, "angle": 22},
 "tag": {"delay": 5, "step": 1, "dur": 1.5}, "globe": {"load": 2.5, "at": 5, "fade": 10}, "minLinePx": 1}
```

**How the engine works now:**
- **Two layers** in the same 636 × 173 lockup space: the propeller (`.hi-prop`, its own GPU layer, turned with a CSS `rotate()` about the hub, transform-origin following the camera) and the lettering (`#introLogo`). The haze is a CSS radial-gradient layer (`.hi-haze`). Turning the propeller never redraws it.
- **Spin on the graphics card**: the script spins the propeller up from rest; as soon as it is at full speed (1.8 s) the rotation is handed to a Web Animation started at the timestamp of the last frame drawn (seamless). From then on the spin needs no script, so it stays smooth while Mapbox starts. Pausing or scrubbing in the adjuster takes it back without the propeller moving. Once the whole animation has finished, the logo is no longer redrawn at all.
- **Mapbox** starts after the light pass (its start-up work would make the light pass stutter) and the globe enters on a bar line: see "Timing: one clock".
- The light pass copies only the finished art of each layer (`propFill`, `word`); the propeller layer's band is counter-rotated so it stays fixed on screen.
- Attributes are written only when their value changes; the logo's clock advances by real frame time but at most 50 ms per frame (a stall pauses rather than jumps) and starts on the first frame actually drawn (a background tab still gets the whole intro); the outline is never drawn thinner than 1 px on screen (phones); mask and filter regions are kept tight to the art (this alone took the light pass from 18 to 41 fps in a software-rendering test of the lab).
- Reduced motion: no opening (as before); the engine's `finish()` draws the finished logo upright with no blur.
- Checked in headless Chromium without a GPU (a worst case): the front page holds 60 fps through the intro at the site's logo size, the same as the previous engine; the lab, at full-screen size, 50–60 fps (40 during the light pass), steady state 60 fps.

**Adjusting it on the dev site:** the **Adjust intro** button sits with the globe's trial buttons (bottom left of the front page). It opens the same controls as the lab: replay (in place at the top of the page; once scrolled away it reloads at the top), pause, ½× and ¼× speed, scrub, every setting, **Copy settings**, **Reset to defaults**, and a performance readout. Adjustments apply straight away and are kept in that browser only (`localStorage`, key `rf-logo-intro-adjustments`); a gold dot on the button shows when they are in use, and they are dropped automatically when the built-in settings change. Visitors always see the built-in settings. The adjuster only switches itself on on `*.github.io` and local test servers; **remove `assets/js/logo-tuner.js` from the front page's scripts in `scripts/build_pages.py` before launch.**

**Open questions:** keep the gold propeller and the haze (the haze now sits over the globe as it fades in); spin speed 2.4 s vs 1.6 s; how the light pass and haze look over the Mapbox globe on real devices (Safari in particular).

## Brand assets received

EPS files (Apple Quartz-generated): horizontal lockup purple/white, `rev-fuel_horizontal-lockup`, `rev-fuel-wordmark_horizontal`, and a "Your power" tagline (light "Your" + bold "power", same type pairing as the wordmark — unused so far). Converted with Ghostscript → pdftocairo. Logo fill colour in the EPS **#1B004F**; settled on 28 Nov 2026 as the palette value **#1F064F**, and the working files were recoloured to match. Lockup viewBox 636×173; propeller occupies x 0–167, letters from x 207.

**Hero video** `RevoHeroWeb4.mp4` (19 Sep 2026, exported from DaVinci Resolve): 30 s, 24 fps, H.264 + AAC, **720×1280 portrait**, 17.1 MB. A night-side globe with city lights and location pins, day side blue upper-right, rotating from Europe/Med → Middle East → Americas → back to Europe; cut to loop seamlessly. The picture is letterboxed inside the portrait frame (space above, black below). Re-encoded muted with libx264 CRF 19 → 7.3 MB (`hero.mp4`) for the artifact (15 MB per-file limit) and for embedding. Note: the headless Chromium used for checks cannot decode H.264, so page logic (delayed start, data-URI playback, native loop) was verified with a VP9 stand-in.

## John's chosen intro settings (17–19 Sep) — superseded

Tuned 17 Sep; on 19 Sep he changed the sweep to 1.6 s and the pop to 0.25. Replaced on 6 Dec by the Fill Lab settings above.

```json
{
  "spinPeriod": 2.4,
  "outlineIn":  { "start": 0,    "dur": 2 },
  "fill":       { "start": 2.1,  "dur": 3 },
  "outlineOut": { "start": 4.1,  "dur": 2 },
  "strokeWidth": 1,
  "gap": 1,
  "drawEdge": "anticlockwise",
  "afterIntro": "spin",
  "settleDur": 2.2,
  "text": { "start": 3.65, "spread": 1.6, "flash": 0.3, "pop": 0.25, "bloom": 0.2 },
  "textOrder": "sequential"
}
```

Character: slow and deliberate. Propeller **keeps spinning** after the intro.

## How the hero page was built (globe video mock-up, historical)

Same logo engine as the intro, plus a `<video muted loop playsinline preload="auto">` layer with `object-fit: cover; object-position: 50% 38%` (portrait source cropped to the middle band on a landscape screen — 38 % keeps the globe's curved limb in frame; phones use 50 %), a radial scrim (darker behind the logo, ≈0.42 → 0.10 at the edges) plus a drop shadow on the logo for legibility over the blue day side, and `videoDelay: 5.0`. The rAF loop started the video at `videoDelay` and faded it in over 1.6 s; looping was the browser's native `loop`. Logo width `min(34vw, 720px)`; 78vw on phones (the live front page keeps these sizes).

## How the original logo engine was built

Single self-contained HTML, no libraries. Inline SVG of the lockup with each of the 14 letters as its own path (defined once in `<defs>`, used twice: a blurred "bloom" copy behind a sharp copy). The propeller outline was split at the five hub notches into five per-blade paths (both directions of travel are embedded; `drawEdge` picks which). Hub centre (85.45, 85.14) is the rotation origin; blade-tip radius ≈ 88.

Everything is driven by one JS `render(t)` function (pure function of time and config), so scrubbing, replaying and screenshots are exact.

Spin: `afterIntro: 'settle'` eases the propeller to rest **exactly on its normal orientation** (cubic ease-out with no speed jump; the spin rate is nudged by a few % so a whole number of turns lands — the Fill Lab engine keeps this, spin-up included). `'spin'` (John's choice) keeps it turning forever. Blades are only ≈92 % identical under 72° rotation, so landing on a 72° multiple is *not* a substitute for a full turn.

**Outline visible over the solid fill**: a white outline on a white fill would vanish, so the outline is layered under the fill as an outline plus a wider "rim" stroke, with an SVG mask cutting a transparent gap (`gap`) between fill and rim. The gap is a mask, not a black stroke, so it works over the globe.

## Interpretation choices (John has accepted these by tuning on top of them)

1. "Anticlockwise edge" = the outline leaves the hub along the edge on each blade's anticlockwise side, goes round the tip and returns.
2. Letters: John chose *Revolution, then Fuel* (sequential) over the left-to-right wavefront. (Replaced on 6 Dec by the centre-out Revolution fade and the Fuel stamp.)
3. After the intro: John chose *keep spinning*.
4. "Flash" = per-letter pop + bloom, no light-sweep. (The 6 Dec light pass is a single sweep over the finished logo, at John's request.)

## Performance and SEO (discussed with John, 19 Sep)

- A long black opening delays Largest Contentful Paint; the front page needs real HTML text (heading, sentences, links) for indexing — the hero text is ordinary page content below the first screen. Re-check in PageSpeed Insights on the real host.

## To do next

- John to fine-tune with **Adjust intro** on the dev site and send the settings (Copy settings) to make them the built-in defaults.
- Decide behaviour on return visits (play every time vs. once per session).
- Before launch: remove `assets/js/logo-tuner.js` from the front page's scripts (and the globe's trial panel, `TUNE_PANEL` in `globe-fx.js`).

**Globe entrance moved earlier (6 Dec evening, John):** Mapbox now starts loading at beat 7.5 (just after Fuel lands); the globe enters on the first bar line from beat 10 (4.8 s, as the logo completes) once Mapbox is ready, and fades in over five bars (12 s). If Mapbox isn't ready by 4.8 s it waits for the next bar line (7.2 s). The Scroll hint stays on the bar line after the last logo effect (7.2 s). Mapbox's start-up now overlaps the gold warm-up and light pass; if that stutters on any device, move "Globe starts loading" back to beat 12.5.

**Tagline (6 Dec evening, John):** the hero's h1 ("Worldwide superyacht fuel and bunkering", five words, so one bar) now comes in under the logo during the opening: a bar after the globe enters, one word per beat, each rising in over a beat and a half (`tag` in the settings; adjuster section Bar 4). It sits on one line about as wide as the logo. The Scroll hint now arrives on the beat the tagline is complete. On the first scroll each word flies, one just after another, to its own place in the h1 (which may wrap differently on each screen), then hands over to the real heading, measured to within half a pixel. The h1 stays ordinary page content for search engines; the flying copy is `.hi-tag` (aria-hidden), built from the h1's text by `home-intro.js`. Fix along the way: `home-sections.js` now refits the hero text when the market strip fills in, instead of only once the hero is reached, so the hero text no longer shrinks just after the move lands.

**Tagline landing (6 Dec, John):** first fix ("doesn't land smoothly, does a weird jump"): the words reached the heading's final spot early while the real heading was still scrolling up into them during the cross-fade. John then chose this behaviour: the tagline goes **straight to its final place** and waits there, and the rest of the hero text rises up under it. It moves as one block, reflowing from its single line into the heading's lines around its own centre (words never slide over each other). It moves across first (60% of the move) so it stays clear of the logo flying to the header, and rises into place by 85% of the move. The real heading stays hidden during the move and swaps in, in exactly the same place (within half a pixel), on the move's final frame. Checked at 390, 1280, 1440 and 1920 px wide. Settings: `TAG_PX`, `TAG_PE` in `home-intro.js`.

**Header (10 Dec, John):** on the front page the header's logo stays in the middle over the hero; moving on to the next section it slides to the left, where it sits on every other page, and the hero heading flies up word by word into the tagline beside it, changing from the heading's look to the tagline's (white to gold, large to small capitals) over the same 0.9 s as the slide. Back up to the hero it plays in reverse. Each word lands within 0.1 px of the real tagline, which then takes over. Tablets and phones (860 px wide and below) have no tagline in the header, so there only the logo moves (and on phones it is already on the left). Code: "the header" in `home-sections.js`, `.hdr-docked` / `.hdr-tag` / `.hdr-fly` in `site.css`. With reduced motion the header simply switches once the sections cover the hero. **Other pages:** the header now stays at the top of the screen, slides away while scrolling down and comes back on any scroll up (`assets/js/site-header.js`, loaded through `cta.js` so every page has it, location pages included, without a rebuild). Sticky panels (the guide's contents, the planner's results, the glossary card) sit below it while it shows.

**Hero heading styled as the tagline (10 Dec, John):** the hero heading is now the header tagline enlarged: Revolution Gold (`--rf-gold-300`), capitals, weight 600, letter-spacing 0.04em, line height 1.3, and the same width in proportion (13rem at 0.78rem, i.e. 16.7em), so it breaks into the same two lines, "Worldwide Superyacht / Fuel and Bunkering", at every screen size (1.2rem on phones up to 1.85rem). The tagline under the intro logo takes the same look. With the two now alike, the heading flies up into the header as one block (`FLY_LAG = 0` in `home-sections.js`; raise it to stagger the words again).

**Globe entrance earlier and quicker (11 Dec 2026, John):** Mapbox starts loading at beat 2.5 (1.2 s); the globe enters on the first bar line from beat 5 (2.4 s) once Mapbox is ready, otherwise on the next one (4.8 s), and fades in over two bars (4.8 s, was 12 s). The tagline still follows a bar after the globe enters. Mapbox's start-up now overlaps the logo's fill bar; if that stutters on any device, move "Globe starts loading" later.
