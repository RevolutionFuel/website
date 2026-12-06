# Animated logo — files in this folder

| File | What it is |
|---|---|
| `revolution-fuel-intro_fill-lab.html` | **The current design (6 Dec 2026)**: the Fill Lab — the logo animation full screen on black with John's new timeline and the finishing effects, and the Tune panel (every setting, an on/off switch per effect, ½× and ¼× playback, ← → to step a frame, Copy settings). The front page runs the same engine in `assets/js/logo-intro.js`. |
| `revolution-fuel-intro_with-tuner.html` | The logo animation on its own, full screen on black, with the **Tune** panel (bottom-right): scrub the timeline, replay, adjust every timing, and "Show settings" to print the settings as JSON. Development aid — not for the live site as-is. |
| `revolution-fuel-hero.html` + `hero.mp4` | The front-page hero mock-up: black opening, logo intro centred at about a third of the screen width, globe video starts at 5 s and loops. Keep the two files together. This is the version to build the real page from. |
| `Revolution_Fuel_hero_preview_single-file.html` | Same hero page with the video embedded as base64 — one 10 MB file for emailing to colleagues. Never deploy this version. |
| `logo-data.js` | The vector data extracted from the EPS: `HUB` (rotation centre), `PROP_D` (propeller path), `BLADES_CCW` / `BLADES_CW` (the outline split into five per-blade paths, each starting at the hub, with lengths), `LETTERS` (14 glyph paths with bounding boxes). Lockup coordinate space is `0 0 636 173`. |
| `animation-settings.json` | The agreed settings, identical to the values baked into the HTML files. |

Replay: the Replay button bottom-right, or press **R**. In the intro page, **Space** pauses and plays.

Both pages honour `prefers-reduced-motion` (they jump to the finished logo). The hero page retries video playback on the first tap if autoplay is refused.

Build notes, the layering trick that keeps the outline visible over the white fill, and the open items are in `../README.md` and `../05_Project_notes/Website_Logo_Intro_Animation.md`.
