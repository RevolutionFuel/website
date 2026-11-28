# Website — Logo Intro Animation (front page)

Written in the "Revolution trade system" project; handed over to the website project on 28 November 2026 together with the files it describes (see the package README). Status at handover: **logo intro settled with John's tuned settings; hero mock-up with the globe video reviewed by John and his colleagues; scroll-into-header phase not started.**

## The brief (John's words, condensed)

Horizontal lockup — propeller left, "Revolution" over "Fuel" on the right — same style as the Trade System header. The front page starts **black**; a large white logo appears in the centre.

- **Lettering**: "Revolution" and "Fuel" fade in white, left to right, in a *flash-animated* style (snappy, per-letter), explicitly *not* a plain linear-gradient wipe.
- **Propeller**: a white *outline* of the blades draws on, starting at the centre and following each blade's anticlockwise edge until fully outlined; then the shape becomes solid white by a soft gradient growing out from the centre; once solid, the outline animates *away* in the same manner it arrived.
- The propeller spins **anticlockwise the whole time**.
- **Hero video (19 Sep)**: the front page uses a video as the hero, logo superimposed; the video should start about 5 s in so the logo comes first; on a computer the logo should be about a third of the screen wide, centred (not full screen). The video **is designed to loop perfectly** — no dip or fade at the loop point.
- **Next phase (not started)**: on scroll, the logo pans up and scales down into the header at its normal size.

## Where it lives

- Artifact **"Revolution Fuel Intro"** (favicon 🌀) — the logo animation alone, full screen, with a **Tune** panel (bottom-right) for adjusting timings live, scrubbing, and a **Show settings** button that prints the settings as JSON. https://claude.ai/artifact/EhpTQiWVK4yVnNdFboR5o6
- Artifact **"Revolution Fuel Hero"** (favicon 🌍) — the front-page mock-up: black opening, logo intro, globe video fades in at 5 s underneath and loops natively, logo stays centred at ~a third width. The video is published alongside the page as `hero.mp4`. Replay button bottom-right (or press R). No tuning panel. https://claude.ai/artifact/JQ1hnCQKjoxpHbGNfqWqS9
- Files: `revolution-fuel-intro_with-tuner.html`, `revolution-fuel-hero.html` + `hero.mp4`, and `Revolution_Fuel_hero_preview_single-file.html` (video embedded as base64, ≈10 MB, for emailing only) — all in `04_Animated_logo/` of the handover package.

## Brand assets received

EPS files (Apple Quartz-generated): horizontal lockup purple/white, `rev-fuel_horizontal-lockup`, `rev-fuel-wordmark_horizontal`, and a "Your power" tagline (light "Your" + bold "power", same type pairing as the wordmark — unused so far). Converted with Ghostscript → pdftocairo. Logo fill colour in the EPS **#1B004F**; settled on 28 Nov 2026 as the palette value **#1F064F**, and the working files were recoloured to match. Lockup viewBox 636×173; propeller occupies x 0–167, letters from x 207.

**Hero video** `RevoHeroWeb4.mp4` (19 Sep 2026, exported from DaVinci Resolve): 30 s, 24 fps, H.264 + AAC, **720×1280 portrait**, 17.1 MB. A night-side globe with city lights and location pins, day side blue upper-right, rotating from Europe/Med → Middle East → Americas → back to Europe; cut to loop seamlessly. The picture is letterboxed inside the portrait frame (space above, black below). Re-encoded muted with libx264 CRF 19 → 7.3 MB (`hero.mp4`) for the artifact (15 MB per-file limit) and for embedding. Note: the headless Chromium used for checks cannot decode H.264, so page logic (delayed start, data-URI playback, native loop) was verified with a VP9 stand-in.

## John's chosen intro settings — the defaults

Tuned 17 Sep; on 19 Sep he changed the sweep to 1.6 s and the pop to 0.25.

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

Character: slow and deliberate (≈6 s to the finished logo). Propeller **keeps spinning** after the intro — this will matter for the header hand-off.

## How the hero page is built

Same logo engine as the intro (below), plus a `<video muted loop playsinline preload="auto">` layer with `object-fit: cover; object-position: 50% 38%` (portrait source cropped to the middle band on a landscape screen — 38 % keeps the globe's curved limb in frame; phones use 50 %), a radial scrim (darker behind the logo, ≈0.42 → 0.10 at the edges) plus a drop shadow on the logo for legibility over the blue day side, and `videoDelay: 5.0`. The rAF loop starts the video at `videoDelay` and fades it in over 1.6 s; looping is the browser's native `loop` (an earlier dip-to-dark restart was removed at John's request). If autoplay is refused, it retries on the first tap/click. Logo width `min(34vw, 720px)`; 78vw on phones. `prefers-reduced-motion`: finished logo over the video's first frame, no autoplay.

Known limitations of the current video asset: 720 px wide upscaled ~2.7× on a 1920 px screen looks soft, and the portrait crop discards most of the frame on desktop. A landscape 1920×1080 export would fix both.

## How the logo engine is built

Single self-contained HTML, no libraries. Inline SVG of the lockup with each of the 14 letters as its own path (defined once in `<defs>`, used twice: a blurred "bloom" copy behind a sharp copy). The propeller outline was split at the five hub notches into five per-blade paths (both directions of travel are embedded; `drawEdge` picks which). Hub centre (85.45, 85.14) is the rotation origin; blade-tip radius ≈ 88.

Everything is driven by one JS `render(t)` function (pure function of time and config) inside a requestAnimationFrame loop, so scrubbing, replaying and screenshots are exact. `window.intro` (intro page) / `window.hero` (hero page) expose `play/pause/seek/replay/render/cfg`.

Phases: outline draws in via stroke-dasharray from the hub; letters each do a quick fade + scale pop + bloom flash; the fill is a radial gradient growing from the hub (solid core 55 %, feathered edge); the outline drains via the dash continuing in the same direction.

Spin: `afterIntro: 'settle'` eases the propeller to rest **exactly on its normal orientation** (cubic ease-out with no speed jump; the spin rate is nudged by a few % so a whole number of turns lands). `'spin'` (John's current choice) keeps it turning forever. Blades are only ≈92 % identical under 72° rotation, so landing on a 72° multiple is *not* a substitute for a full turn.

**Outline visible over the solid fill**: a white outline on a white fill would vanish, so the outline is layered under the fill as an outline plus a wider "rim" stroke, with an SVG mask cutting a transparent gap (`gap`) between fill and rim. The gap is a mask, not a black stroke, so it works over the video. The rim/cut use a harder-edged radial gradient trailing just behind the fill's front.

## Interpretation choices (John has accepted these by tuning on top of them)

1. "Anticlockwise edge" = the outline leaves the hub along the edge on each blade's anticlockwise side, goes round the tip and returns.
2. Letters: John chose *Revolution, then Fuel* (sequential) over the left-to-right wavefront.
3. After the intro: John chose *keep spinning*.
4. "Flash" = per-letter pop + bloom, no light-sweep.
5. Hero (Claude's choices, still to confirm): radial scrim; 38 % vertical crop position; logo stays centred over the video. (Dip-to-dark loop was rejected — the clip loops perfectly on its own.)

## Performance and SEO (discussed with John, 19 Sep)

- The 7 MB video streamed as a separate file is fine; never deploy the base64 single-file version. The 5 s delay gives the video time to buffer. Offer a smaller encode to phones and a WebM source with MP4 fallback on the real page; skip autoplay for data-saver users.
- A black screen for 5 s puts Largest Contentful Paint at ~5–6 s ("poor"). Options: shorten the delay to ~2 s, or open on a very dark still of the globe instead of pure black. The front page also needs real HTML text (heading, sentences, links) for indexing. Re-check in PageSpeed Insights on the real host.

## To do next

- Scroll phase: pan/scale the `#logo` SVG into the site header. With `afterIntro: 'spin'`, decide whether the header propeller keeps spinning, slows on scroll, or settles as it docks.
- Ask for a landscape (16:9, ≥1920 px) export of the globe video if it will be used on desktop.
- Longer-term plan (John's): globe zooms to a superyacht, pins drop, transitions toward an interactive supply-locations map; page continues on scroll.
- Decide behaviour on return visits (play every time vs. once per session).
- Remove the tuning panel for production.
