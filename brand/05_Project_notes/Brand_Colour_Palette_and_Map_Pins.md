# Brand Colour Palette & Map Pins

**Agreed:** 29 September 2026 (John)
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

## 4. Map pins for delivery location types — FINAL (29 Sep 2026)

One pin per `ports.location_type` (SVGs in `map-pins/`, PNGs at 1x/2x/3x of a 36 px-wide pin in `map-pins/png/`):

| Type | File | Artwork |
|---|---|---|
| Port | `pin-port.svg` | Revolution Fuel propeller mark (from the logo, no wordmark) |
| Marina | `pin-marina.svg` | Motor yacht alongside a dock |
| Anchorage | `pin-anchorage.svg` | Anchor |
| Shipyard | `pin-shipyard.svg` | Tower crane lifting a motor yacht (compact version: short jib, narrow base) |
| Fuel Dock | `pin-fuel-dock.svg` | Fuel pump meter cabinet (no nozzle/pistol) |

**Styling — all palette colours:**
- Teardrop pin; body Purple 900 `#1F064F` with a faint radial sheen from Purple 800 `#341D6D` top-left
- Artwork in gold, vertical shading Gold 200 `#FBDBA1` → Gold 300 `#F7BF4A` → Gold 500 `#C48F26`
- Thin outline Gold 300 `#F7BF4A` (1.5 units on a 48-wide pin)
- Drop shadow tinted Purple 900 at 40% (`feDropShadow` dy 1.5, blur 1.2)
- Each icon is scaled to fill the round head as much as possible: fitted by its minimum enclosing circle at 90% of the head radius, not by its bounding box
- Pin viewBox `0 0 48 62`, head centre (24, 24), radius 22.5, tip at (24, 60.5); anchor point is the tip

**How they're built:**
- Artwork is an SVG mask over a gold gradient rect, so cut-outs (windows, display panels) are true holes and the gradient runs across the whole head in pin coordinates
- Each standalone SVG file prefixes its ids (`rf-port-…`, `rf-marina-…`) so all five can be inlined on one page without clashing
- The Port pin's propeller was traced to a vector path from an embedded PDF logo; the exact EPS-derived path is now available in the rebuilt logo set and could replace it

**Suggested, not yet agreed:** selected state (≈25% larger with a soft gold glow); cluster badge for busy areas (purple circle, gold count, same outline).

## 5. Where they're used in the trade system

- **Pins: LIVE on the Data › Ports Map view** (commit `e320525`, 29 Sep 2026), 32px wide. In `index.html` the artwork lives in `PORT_PIN_ART`; gradients/shadow/masks are injected once as a hidden sprite (`#rfPinDefs`, ids `rfpin-…`) by `ensurePortPinDefs()`, and each marker is a small SVG from `portPinSvg()` referencing them. Type → artwork via `PORT_PIN_TYPE_KEYS`; unknown/blank types fall back to the Port pin.
- Not yet used on the port **detail** page map, which still shows the older yacht marker (`YACHT_MARKER_SVG`).
- **Palette: not applied in the trade system.** It still uses its own tokens (`--ink #0F2A3F`, `--teal #0F5C6E`, `--amber #D98A2C`, `--brand-purple #1F064F`, etc.).
