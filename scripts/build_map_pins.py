"""Build the map marker pack from the five standard pins.

Source: brand/03_Brand_pack/map-pins/pin-{type}.svg (the agreed standard pins).
Writes, into the same folder:
  pin-hub-{type}.svg      transit hub pin: gold body, purple artwork, double rule
  round-hub-{type}.svg    transit hub, round: the same as a disc (gold; not used on the maps since 1 Dec 2026)
  round-hub-other-{type}.svg  other transit hub, round: purple disc, gold artwork, purple-gold-purple
                          double rule (other transit hubs on a location's own map)
  round-other-{type}.svg  other location, round: purple disc, white artwork, white rim
  (both purple since 17 Dec 2026, so they stand out on the Ocean Blue sea of the base map)
  round-{type}.svg        standard pin as a disc
and PNGs at 1x/2x/3x of each design's map size into png/ (needs rsvg-convert).

Sizes and usage: brand/03_Brand_pack/Brand_Colour_Palette_and_Map_Pins.md, section 4.

    python3 scripts/build_map_pins.py [--no-png]
"""
import pathlib
import re
import subprocess
import sys

PINS = pathlib.Path(__file__).resolve().parent.parent / "brand/03_Brand_pack/map-pins"
TYPES = ["port", "marina", "anchorage", "shipyard", "fuel-dock"]

TEAR = "M24 60.5 C21 53 8 44 3.38 33 A22.5 22.5 0 1 1 44.62 33 C40 44 27 53 24 60.5 Z"
DISC = "M24 1.5 A22.5 22.5 0 1 1 23.99 1.5 Z"     # head circle: centre (24, 24), r 22.5

GOLD_BODY = ('<stop offset="0" stop-color="#FEEED2"/><stop offset="0.35" stop-color="#FBDBA1"/>'
             '<stop offset="0.7" stop-color="#F7BF4A"/><stop offset="1" stop-color="#DFA839"/>')
PURPLE_INK = ('<stop offset="0" stop-color="#493689"/><stop offset="0.45" stop-color="#1F064F"/>'
              '<stop offset="1" stop-color="#1F064F"/>')
# double rule, drawn under the body (widest first); the body adds the inner purple outline
RINGS = [("#1F064F", 8.5), ("#F7BF4A", 5.5)]

# PNG map sizes at 1x: (file stem, png stem, width, height)
PNG_SIZES = [
    ("pin-{t}", "pin-{t}", 32, 32 * 62 / 48),
    ("pin-{t}", "pin-{t}-large", 40, 40 * 62 / 48),
    ("pin-hub-{t}", "pin-hub-{t}", 40 * 56 / 48, 40 * 70 / 48),
    ("round-hub-{t}", "round-hub-{t}", 28 * 56 / 53.5, 28 * 56 / 53.5),   # 28 px across the outer ring
    ("round-hub-other-{t}", "round-hub-other-{t}", 28 * 56 / 53.5, 28 * 56 / 53.5),
    ("round-other-{t}", "round-other-{t}", 20, 20),
    ("round-{t}", "round-{t}", 32, 32),
]


def source(t):
    svg = (PINS / f"pin-{t}.svg").read_text()
    key = re.search(r'id="rf-([a-z-]+)-gold"', svg).group(1)
    name = re.search(r"<title>(.*?)</title>", svg).group(1)
    mask = re.search(r"(<mask .*?</mask>)", svg, re.S).group(1)
    return svg, key, name, mask


def doc(size, label, defs, body):
    w, h = size
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="{label}">\n<title>{label}</title>\n<defs>\n{defs}\n</defs>\n{body}\n</svg>\n')


def shadow(p, opacity, dy=1.2, blur=1):
    return (f'<filter id="{p}-shadow" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="0" '
            f'dy="{dy}" stdDeviation="{blur}" flood-color="#1F064F" flood-opacity="{opacity}"/></filter>')


def hub_pin(t):
    svg, key, name, _ = source(t)
    p = f"rf-hub-{key}"
    s = svg.replace(f"rf-{key}-", f"{p}-")
    s = re.sub(rf'<radialGradient id="{p}-purple".*?</radialGradient>',
               f'<radialGradient id="{p}-body" gradientUnits="userSpaceOnUse" cx="16" cy="12" r="44">{GOLD_BODY}</radialGradient>',
               s, flags=re.S)
    s = re.sub(rf'<linearGradient id="{p}-gold".*?</linearGradient>',
               f'<linearGradient id="{p}-art-fill" gradientUnits="userSpaceOnUse" x1="0" y1="3" x2="0" y2="45">{PURPLE_INK}</linearGradient>',
               s, flags=re.S)
    s = s.replace(f"url(#{p}-purple)", f"url(#{p}-body)").replace(f"url(#{p}-gold)", f"url(#{p}-art-fill)")
    s = s.replace('stroke="#F7BF4A" stroke-width="1.5"', 'stroke="#1F064F" stroke-width="2.5"')
    s = s.replace('flood-opacity="0.4"', 'flood-opacity="0.5"')
    s = s.replace(f"<title>{name}</title>", f"<title>{name} (transit hub)</title>")
    s = s.replace(f'aria-label="{name}"', f'aria-label="{name}, transit hub"')
    # bigger canvas for the rings: the 48 x 62 pin moves 4 units in; tip ends at (28, 64.5)
    s = s.replace('viewBox="0 0 48 62" width="48" height="62"', 'viewBox="0 0 56 70" width="56" height="70"')
    s = s.replace("<g filter=", '<g transform="translate(4 4)" filter=', 1)
    rings = "".join(f'<path d="{TEAR}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"/>' for c, w in RINGS)
    return s.replace(f'<path d="{TEAR}"', rings + f'<path d="{TEAR}"', 1)


def round_hub(t):
    _, key, name, mask = source(t)
    p = f"rf-hubr-{key}"
    defs = "\n".join([
        f'<radialGradient id="{p}-body" gradientUnits="userSpaceOnUse" cx="16" cy="12" r="40">{GOLD_BODY}</radialGradient>',
        f'<linearGradient id="{p}-ink" gradientUnits="userSpaceOnUse" x1="0" y1="3" x2="0" y2="45">{PURPLE_INK}</linearGradient>',
        shadow(p, 0.5), mask.replace(f"rf-{key}-art", f"{p}-art")])
    rings = "".join(f'<path d="{DISC}" fill="none" stroke="{c}" stroke-width="{w}"/>' for c, w in RINGS)
    body = (f'<g transform="translate(4 4)" filter="url(#{p}-shadow)">{rings}'
            f'<path d="{DISC}" fill="url(#{p}-body)" stroke="#1F064F" stroke-width="2.5"/>'
            f'<rect x="3" y="3" width="42" height="42" fill="url(#{p}-ink)" mask="url(#{p}-art)"/></g>')
    return doc((56, 56), f"{name} (transit hub)", defs, body)


def round_hub_other(t):
    """Other transit hubs on a location's own map: purple disc, gold artwork, purple-gold-purple
    double rule (17 Dec 2026, John: purple and gold, to stand out on the Ocean Blue sea; until then
    white artwork and a purple-white-purple rule). Smaller than the place's own pin, and round, so
    they don't read as the place the map is about."""
    _, key, name, mask = source(t)
    p = f"rf-hubo-{key}"
    defs = "\n".join([
        f'<radialGradient id="{p}-body" gradientUnits="userSpaceOnUse" cx="16" cy="12" r="40"><stop offset="0" '
        'stop-color="#493689"/><stop offset="0.45" stop-color="#341D6D"/><stop offset="1" stop-color="#1F064F"/></radialGradient>',
        f'<linearGradient id="{p}-ink" gradientUnits="userSpaceOnUse" x1="0" y1="3" x2="0" y2="45"><stop offset="0" '
        'stop-color="#FEEED2"/><stop offset="0.4" stop-color="#F7BF4A"/><stop offset="1" stop-color="#E3A21F"/></linearGradient>',
        shadow(p, 0.5), mask.replace(f"rf-{key}-art", f"{p}-art")])
    rings = (f'<path d="{DISC}" fill="none" stroke="#1F064F" stroke-width="8.5"/>'
             f'<path d="{DISC}" fill="none" stroke="#F7BF4A" stroke-width="5.5"/>')
    body = (f'<g transform="translate(4 4)" filter="url(#{p}-shadow)">{rings}'
            f'<path d="{DISC}" fill="url(#{p}-body)" stroke="#1F064F" stroke-width="2.5"/>'
            f'<rect x="3" y="3" width="42" height="42" fill="url(#{p}-ink)" mask="url(#{p}-art)"/></g>')
    return doc((56, 56), f"{name} (transit hub)", defs, body)


def round_other(t):
    _, key, name, mask = source(t)
    p = f"rf-other-{key}"
    mask = mask.replace(f"rf-{key}-art", f"{p}-art")
    # artwork a little smaller so it has room at 20 px
    mask = mask.replace('<svg x="3" y="3" width="42" height="42"', '<svg x="6" y="6" width="36" height="36"')
    defs = "\n".join([
        f'<radialGradient id="{p}-body" gradientUnits="userSpaceOnUse" cx="16" cy="12" r="40"><stop offset="0" '
        'stop-color="#493689"/><stop offset="0.45" stop-color="#341D6D"/><stop offset="1" stop-color="#1F064F"/></radialGradient>',
        f'<linearGradient id="{p}-ink" gradientUnits="userSpaceOnUse" x1="0" y1="6" x2="0" y2="42"><stop offset="0" '
        'stop-color="#FFFFFF"/><stop offset="1" stop-color="#EAE6FE"/></linearGradient>',
        shadow(p, 0.35), mask])
    body = (f'<g filter="url(#{p}-shadow)"><path d="{DISC}" fill="url(#{p}-body)" stroke="#FFFFFF" stroke-width="3"/>'
            f'<rect x="3" y="3" width="42" height="42" fill="url(#{p}-ink)" mask="url(#{p}-art)"/></g>')
    return doc((48, 48), f"{name} (other location)", defs, body)


def round_standard(t):
    svg, key, name, _ = source(t)
    p = f"rf-round-{key}"
    defs = re.search(r"<defs>(.*?)</defs>", svg, re.S).group(1).replace(f"rf-{key}-", f"{p}-")
    defs = defs.replace('x="-30%" y="-20%" width="160%" height="150%"', 'x="-30%" y="-30%" width="160%" height="160%"')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" width="48" height="48" role="img" '
            f'aria-label="{name}">\n<title>{name}</title>\n<defs>{defs}</defs>\n'
            f'<g filter="url(#{p}-shadow)">\n<path d="{DISC}" fill="url(#{p}-purple)" stroke="#F7BF4A" stroke-width="1.5"/>\n'
            f'<rect x="3" y="3" width="42" height="42" fill="url(#{p}-gold)" mask="url(#{p}-art)"/>\n</g>\n</svg>\n')


def main():
    for t in TYPES:
        (PINS / f"pin-hub-{t}.svg").write_text(hub_pin(t))
        (PINS / f"round-hub-{t}.svg").write_text(round_hub(t))
        (PINS / f"round-hub-other-{t}.svg").write_text(round_hub_other(t))
        (PINS / f"round-other-{t}.svg").write_text(round_other(t))
        (PINS / f"round-{t}.svg").write_text(round_standard(t))
    print(f"SVGs written to {PINS}")
    if "--no-png" in sys.argv:
        return
    png = PINS / "png"
    png.mkdir(exist_ok=True)
    for stem, out, w, h in PNG_SIZES:
        for t in TYPES:
            for k in (1, 2, 3):
                subprocess.run(["rsvg-convert", "-w", str(round(w * k)), "-h", str(round(h * k)),
                                str(PINS / f"{stem.format(t=t)}.svg"), "-o", str(png / f"{out.format(t=t)}@{k}x.png")],
                               check=True)
    print(f"PNGs written to {png}")


if __name__ == "__main__":
    main()
