# Brand Colour Palette & Map Pins

**Agreed:** 29 September 2026 (John); map marker pack 30 November 2026
**Design canvas:** "Design" artifact (claude.ai) — artboards *Colour palette* and *Pins v3: purple and gold* (now the final pins)

---

## 1. Brand colours

| Role | Name | Hex | RGB | Source |
|---|---|---|---|---|
| Primary | Revolution Purple | `#1F064F` | 31 6 79 | Sampled from the logo (PDF/document variant) |
| Accent | Revolution Gold | `#F7BF4A` | 247 191 74 | Sampled from the logo (gold/white header variant) |
| Secondary | Ocean Blue | `#0093EB` | 0 147 235 | Sampled from the swatch John supplied. Name is a placeholder |

> **Decision (28 Nov 2026, John):** Revolution Purple is `#1F064F` everywhere. The rebuilt logo files, favicons, animated logo and tokens have been recoloured from the EPS value `#1B004F` to match. The designer's original EPS files still contain `#1B004F`.

## 2. Scales (50 = lightest, 900 = darkest)

The brand colour is pinned exactly at one step in each scale (marked ★). Built in OKLCH so the same step number has a similar lightness across all four scales.

| Step | Purple | Gold | Blue | Neutral |
|---|---|---|---|---|
| 50 | `#F6F4FF` | `#FFF8ED` | `#F0F8FF` | `#FAF9FF` |
| 100 | `#EAE6FE` | `#FEEED2` | `#DCEEFE` | `#EFEFF8` |
| 200 | `#D4CDFE` | `#FBDBA1` | `#B8DAFA` | `#DFDEE7` |
| 300 | `#B8A9FE` | ★ `#F7BF4A` | `#8DC4F5` | `#C7C6CF` |
| 400 | `#9A83F4` | `#DFA839` | `#5AABF0` | `#A4A3AC` |
| 500 | `#7E64D7` | `#C48F26` | ★ `#0093EB` | `#83828A` |
| 600 | `#624AB2` | `#A37104` | `#0476BE` | `#62626E` |
| 700 | `#493689` | `#7F5609` | `#0A5C93` | `#474652` |
| 800 | `#341D6D` | `#5D3C03` | `#00436F` | `#2D2C37` |
| 900 | ★ `#1F064F` | `#3C2400` | `#022B49` | `#181721` |

Neutral is a grey with a faint purple tint, for backgrounds, borders and body text.

## 3. Text pairings (WCAG contrast)

4.5:1 is needed for normal text; 3:1 for large text (≈24px, or 19px bold).

| Pairing | Ratio | Use |
|---|---|---|
| Gold 300 on Purple 900 | 10.5 : 1 | Any size — the map-pin combination |
| White on Purple 900 | 17.5 : 1 | Any size |
| Purple 900 on Gold 300 | 10.5 : 1 | Any size |
| Purple 900 on Blue 500 | 5.3 : 1 | Any size |
| White on Blue 600 | 4.8 : 1 | Any size — use this for buttons/labels on blue |
| White on Blue 500 | 3.3 : 1 | **Large text only** |
| Gold 300 on white | 1.7 : 1 | **Never for text** — use Gold 700 (`#7F5609`, 6.5 : 1) for gold-coloured text on white |

## 4. Map pins for delivery location types

**Standard pins: FINAL (29 Sep 2026). Full marker pack (hub pins and round markers): agreed 30 Nov 2026 (John).**

Each design comes in five artworks, one per `ports.location_type`. SVGs are in `map-pins/`; PNGs at 1x/2x/3x of each design's map size are in `map-pins/png/`, with `contact-sheet.png` showing the whole set. Unknown or blank types fall back to the Port artwork.

| Type | Artwork | File key |
|---|---|---|
| Port | Revolution Fuel propeller mark (from the logo, no wordmark) | `port` |
| Marina | Motor yacht alongside a dock | `marina` |
| Anchorage | Anchor | `anchorage` |
| Shipyard | Tower crane lifting a motor yacht (compact version: short jib, narrow base) | `shipyard` |
| Fuel Dock | Fuel pump meter cabinet (no nozzle/pistol) | `fuel-dock` |

### 4.1 The designs and where they are used

`transit_hub` is a yes/no flag on `ports`, separate from `location_type`, so every hub design comes in all five artworks.

| Map | Marker | Design | SVG | Map size | Anchor |
|---|---|---|---|---|---|
| Main map (all locations) | Transit hubs | Transit hub pin: gold body, purple artwork, purple-gold-purple double rule | `pin-hub-{type}.svg` | 40 px pin body (image 47 × 58 px) | Tip (23.3, 53.8) |
| Main map (all locations) | All other locations | Standard pin: purple body, gold artwork, gold outline | `pin-{type}.svg` | 32 px (image 32 × 41 px) | Tip (16, 40.3) |
| A location's own map (location pages) | The location the page is about | Standard pin, large: the standard pin drawn bigger | `pin-{type}.svg` | 40 px (image 40 × 52 px) | Tip (20, 50.4) |
| A location's own map | Other transit hubs | Other transit hub, round: purple disc, gold artwork, purple-gold-purple double rule (from 17 Dec 2026, to stand out on the Ocean Blue sea of the new base map; 1–17 Dec: white artwork, purple-white-purple rule) | `round-hub-other-{type}.svg` | 28 px across the outer ring (image 29.3 px square) | Centre |
| A location's own map | Other nearby locations | Other location, round: purple disc, white artwork, white rim (Ocean Blue disc until 17 Dec 2026) | `round-other-{type}.svg` | 20 px | Centre |
| Not yet assigned | — | Standard pin, round: the standard style as a disc | `round-{type}.svg` | 32 px | Centre |
| Not yet assigned | — | Transit hub, round (gold): gold disc, purple artwork, purple-gold-purple double rule; used for other transit hubs until 30 Nov 2026 | `round-hub-{type}.svg` | 28 px across the outer ring | Centre |

The Ports page's full-screen map draws the main-map pins at 2/3 of these sizes (transit hub pins 27 px, standard pins 21 px) so the whole world is readable at once; markers are scaled in `assets/js/rf-map.js` (`markerIcon(kind, type, scale)`), not redrawn.

On a location's own map the sizes step down 40 → 28 → 20 px, so the page's own location is always the focus; the teardrop (and, on country, island and area maps, the gold-and-purple main pins) means "this place", and a disc means "another place you could go": purple-and-white for transit hubs, blue for the rest.

PNG names: `pin-{type}`, `pin-{type}-large`, `pin-hub-{type}`, `round-hub-{type}`, `round-hub-other-{type}`, `round-other-{type}`, `round-{type}`, each `@1x`, `@2x`, `@3x`. The standard pin PNGs are now 32 px wide at 1x (previously 36 px).

### 4.2 Styling

**Standard pin and standard round (all palette colours):**
- Teardrop pin; body Purple 900 `#1F064F` with a faint radial sheen from Purple 800 `#341D6D` top-left
- Artwork in gold, vertical shading Gold 200 `#FBDBA1` → Gold 300 `#F7BF4A` → Gold 500 `#C48F26`
- Thin outline Gold 300 `#F7BF4A` (1.5 units on a 48-wide pin)
- Drop shadow tinted Purple 900 at 40% (`feDropShadow` dy 1.5, blur 1.2)
- Each icon is scaled to fill the round head as much as possible: fitted by its minimum enclosing circle at 90% of the head radius, not by its bounding box
- Pin viewBox `0 0 48 62`, head centre (24, 24), radius 22.5, tip at (24, 60.5); anchor point is the tip
- Round version: viewBox `0 0 48 48`, the same head circle, artwork and outline, no tail

**Transit hub pin and transit hub round (inverted colours):**
- Body in gold with a soft light sheen top-left: radial Gold 100 `#FEEED2` → Gold 200 `#FBDBA1` → Gold 300 `#F7BF4A` → Gold 400 `#DFA839`
- Artwork in purple, Purple 700 `#493689` at the top shading to Purple 900 `#1F064F`
- Double rule: Purple 900 outline (2.5 units), Gold 300 band, Purple 900 outer line; 4.25 units of ring outside the body in all
- Drop shadow tinted Purple 900 at 50%
- Pin viewBox `0 0 56 70` (the 48 × 62 pin moved 4 units in to make room for the rings), tip at (28, 64.5); round viewBox `0 0 56 56`, centre (28, 28), outer ring diameter 53.5 units

**Other transit hub, round (purple and gold, from 17 Dec 2026):**
- Body purple: radial Purple 700 `#493689` → Purple 800 `#341D6D` → Purple 900 `#1F064F`
- Artwork gold: `#FEEED2` → Gold `#F7BF4A` → `#E3A21F` from top to bottom
- Double rule: Purple 900 outline (2.5 units), gold band `#F7BF4A`, Purple 900 outer line; same geometry as the gold round hub (viewBox `0 0 56 56`)
- Drop shadow tinted Purple 900 at 50%

**Other location, round (purple and white, from 17 Dec 2026):**
- Body purple: radial Purple 700 `#493689` → Purple 800 `#341D6D` → Purple 900 `#1F064F` (Ocean Blue until 17 Dec 2026, when the base map's sea became Ocean Blue)
- Artwork white, shading to Purple 100 `#EAE6FE`, slightly smaller than in the other designs (fitted to 36 of the 48 units) so it has room at 20 px
- White rim (3 units), drop shadow Purple 900 at 35%
- viewBox `0 0 48 48`

### 4.3 How they are built

- Artwork is an SVG mask over a gold gradient rect, so cut-outs (windows, display panels) are true holes and the gradient runs across the whole head in pin coordinates
- Each standalone SVG file prefixes its ids by design and type (`rf-port-…`, `rf-hub-port-…`, `rf-hubr-port-…`, `rf-hubo-port-…`, `rf-other-port-…`, `rf-round-port-…`), so all 30 can be inlined on one page without clashing
- The Port pin's propeller was traced to a vector path from an embedded PDF logo; the exact EPS-derived path is now available in the rebuilt logo set and could replace it
- Hub and round markers are generated from the standard pin SVGs (same artwork masks), so a change to an artwork carries through to every design
- PNGs are rendered from the SVGs with `rsvg-convert`

**Suggested, not yet agreed:** selected state (a soft gold glow or ring, with no size change, so it does not look like a hub); cluster badge for busy areas (purple circle, gold count, same outline). Hubs should stay out of clusters on the main map so they are visible at world zoom.

## 5. Where they're used in the trade system

- **Pins: LIVE on the Data › Ports Map view** (commit `e320525`, 29 Sep 2026), 32px wide. In `index.html` the artwork lives in `PORT_PIN_ART`; gradients/shadow/masks are injected once as a hidden sprite (`#rfPinDefs`, ids `rfpin-…`) by `ensurePortPinDefs()`, and each marker is a small SVG from `portPinSvg()` referencing them. Type → artwork via `PORT_PIN_TYPE_KEYS`; unknown/blank types fall back to the Port pin.
- Not yet used on the port **detail** page map, which still shows the older yacht marker (`YACHT_MARKER_SVG`).
- **Palette: not applied in the trade system.** It still uses its own tokens (`--ink #0F2A3F`, `--teal #0F5C6E`, `--amber #D98A2C`, `--brand-purple #1F064F`, etc.).
