"""Draws the three delivery scenes for the Yacht Fuel Guide's "How fuel reaches the yacht" figure (20 Dec 2026):
fuel dock or pipeline, road tanker, bunker barge. Flat vector, brand colours only, no text in the pictures (the
words are real HTML beside them). Writes assets/img/guide/delivery-*.svg.  Run: python3 tools/delivery-scenes/scenes.py
"""
import math
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "assets" / "img" / "guide"

P9, P7, P6, P4, P1, P05 = "#1F064F", "#493689", "#624AB2", "#9A83F4", "#EAE6FE", "#F6F4FF"
GOLD, GOLD7 = "#F7BF4A", "#7F5609"
SKY, WATER, WAVE, WAVE_D = "#F0F8FF", "#B8DAFA", "#8DC4F5", "#0476BE"
N2, N3, N4, WHITE = "#DFDEE7", "#C7C6CF", "#A4A3AC", "#FFFFFF"
W, H = 340, 210

def yacht(dx=0, dy=0):
    """A generic modern motor yacht, bow to the right, waterline at y=122 (before the offset)."""
    g = f'<g transform="translate({dx} {dy})">'
    # mast and domes behind the top deck
    g += f'<path d="M150 47V26M141 33H160" stroke="{P9}" stroke-width="1.6" stroke-linecap="round" fill="none"/>'
    g += f'<circle cx="135" cy="41" r="5" fill="{WHITE}" stroke="{N3}"/><circle cx="165" cy="41" r="5" fill="{WHITE}" stroke="{N3}"/>'
    # top deck, upper deck, main deck
    for pts, win in (
        ("M118 58V46H182Q194 48 199 58Z", "M127 49.5H177Q185 50.5 189 55H127Z"),
        ("M96 74V58H207Q222 60 231 74Z", "M106 62H202Q213 63 219 70H106Z"),
        ("M70 94V74H231Q252 76 263 94Z", "M84 79.5H227Q240 81 247 88H84Z"),
    ):
        g += f'<path d="{pts}" fill="{WHITE}" stroke="{N3}" stroke-width="1"/><path d="{win}" fill="{P9}"/>'
    # rails on the aft decks
    g += f'<path d="M70 74H58M96 58H86" stroke="{N3}" stroke-width="1.2"/>'
    # hull
    g += f'<path d="M36 95L301 89Q293 108 270 123L64 123Q46 122 40 112Z" fill="{WHITE}" stroke="{N3}" stroke-width="1"/>'
    g += f'<path d="M40 101L297 95" stroke="{P7}" stroke-width="2.2"/>'
    g += "".join(f'<rect x="{x}" y="105" width="7" height="3.2" rx="1.6" fill="{P9}"/>' for x in (118, 132, 146, 160, 174))
    # swim platform
    g += f'<path d="M30 112H46" stroke="{N3}" stroke-width="3" stroke-linecap="round"/>'
    return g + "</g>"

MANIFOLD = (236, 107)          # the yacht's fuel connection, on the hull

def manifold(dx=0, dy=0):
    x, y = MANIFOLD[0] + dx, MANIFOLD[1] + dy
    return f'<circle cx="{x}" cy="{y}" r="4" fill="{WHITE}" stroke="{P9}" stroke-width="1.6"/><circle cx="{x}" cy="{y}" r="1.4" fill="{P9}"/>'

def cubic(p0, p1, p2, p3, t):
    u = 1 - t
    return tuple(u ** 3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t ** 3 * d for a, b, c, d in zip(p0, p1, p2, p3))

def hose(p0, p1, p2, p3):
    """A hose (light purple, dark edge) with gold arrowheads along it pointing towards the yacht (p3)."""
    d = f"M{p0[0]} {p0[1]}C{p1[0]} {p1[1]} {p2[0]} {p2[1]} {p3[0]} {p3[1]}"
    s = f'<path d="{d}" stroke="{P7}" stroke-width="7" fill="none" stroke-linecap="round"/>'
    s += f'<path d="{d}" stroke="{P4}" stroke-width="4.4" fill="none" stroke-linecap="round"/>'
    for t in (0.28, 0.55, 0.82):
        x, y = cubic(p0, p1, p2, p3, t)
        x2, y2 = cubic(p0, p1, p2, p3, t + 0.01)
        a = math.atan2(y2 - y, x2 - x)
        pts = [(9, 0), (-5, -6), (-5, 6)]
        poly = " ".join(f"{x + px * math.cos(a) - py * math.sin(a):.1f},{y + px * math.sin(a) + py * math.cos(a):.1f}" for px, py in pts)
        s += f'<polygon points="{poly}" fill="{GOLD}" stroke="{GOLD7}" stroke-width="0.8" stroke-linejoin="round"/>'
    return s

def waves(rows, colour=WAVE):
    out = ""
    for x, y, w in rows:
        out += f'<path d="M{x} {y}q{w / 4} -2.5 {w / 2} 0t{w / 2} 0" stroke="{colour}" stroke-width="1.4" fill="none" stroke-linecap="round"/>'
    return out

def quay_scene():
    """Sky, harbour water, the yacht alongside, the quay in front with bollards and mooring lines."""
    s = f'<rect width="{W}" height="{H}" fill="{SKY}"/>'
    s += f'<rect y="110" width="{W}" height="40" fill="{WATER}"/>'
    s += waves([(14, 132, 22), (300, 128, 24), (96, 136, 18), (196, 134, 20)])
    s += yacht()
    # quay: edge face, then the top, with paving joints
    s += f'<rect y="142" width="{W}" height="68" fill="{N2}"/><rect y="142" width="{W}" height="7" fill="{N3}"/>'
    s += "".join(f'<path d="M{x} 149L{x - 14} 210" stroke="{N3}" stroke-width="1"/>' for x in (60, 150, 240, 330))
    for bx in (54, 286):
        s += f'<rect x="{bx - 4}" y="136" width="8" height="8" rx="2" fill="{P9}"/><rect x="{bx - 6}" y="134" width="12" height="3" rx="1.5" fill="{P9}"/>'
    s += f'<path d="M48 104L54 136M290 99L286 136" stroke="{P9}" stroke-width="1.2"/>'
    return s

def dock():
    s = quay_scene()
    # pipeline along the quay into the fuel point
    s += f'<rect x="0" y="178" width="140" height="9" fill="{P7}"/>'
    s += "".join(f'<rect x="{x}" y="175" width="5" height="15" rx="1" fill="{P9}"/>' for x in (24, 72, 118))
    # fuel point cabinet
    s += f'<rect x="136" y="150" width="46" height="46" rx="4" fill="{WHITE}" stroke="{P9}" stroke-width="1.6"/>'
    s += f'<rect x="144" y="157" width="22" height="10" rx="1.5" fill="{P9}"/><rect x="146" y="159" width="9" height="2.4" fill="{P4}"/>'
    s += f'<path d="M144 174H170M144 180H164M144 186H170" stroke="{N3}" stroke-width="2" stroke-linecap="round"/>'
    s += f'<rect x="174" y="160" width="4" height="14" rx="2" fill="{P7}"/>'
    s += f'<rect x="134" y="194" width="50" height="4" rx="1" fill="{N3}"/>'
    s += hose((182, 166), (214, 166), (236, 140), MANIFOLD) + manifold()
    return s

def truck(x, y, faded=False):
    """A road fuel tanker, cab to the left, wheels on y+44. No markings."""
    o = ' opacity="0.38"' if faded else ""
    g = f'<g transform="translate({x} {y})"{o}>'
    g += f'<rect x="0" y="36" width="150" height="6" rx="2" fill="{P9}"/>'                           # chassis
    g += f'<path d="M2 36V12Q2 6 8 6H30L38 18V36Z" fill="{WHITE}" stroke="{P9}" stroke-width="1.6"/>'  # cab
    g += f'<path d="M9 11H28L33 19H9Z" fill="{P9}"/>'
    g += f'<rect x="4" y="27" width="6" height="3" rx="1" fill="{GOLD}"/>'                             # lamp
    g += f'<rect x="44" y="4" width="104" height="32" rx="15" fill="{P7}"/>'                           # tank
    g += f'<path d="M58 9H134" stroke="{P4}" stroke-width="2.4" stroke-linecap="round"/>'
    g += "".join(f'<path d="M{cx} 4V36" stroke="{P9}" stroke-width="1.2" opacity="0.6"/>' for cx in (78, 112))
    g += f'<rect x="64" y="0" width="10" height="5" rx="1.5" fill="{P9}"/><rect x="98" y="0" width="10" height="5" rx="1.5" fill="{P9}"/>'
    for wx in (20, 104, 128):
        g += f'<circle cx="{wx}" cy="44" r="8" fill="{P9}"/><circle cx="{wx}" cy="44" r="3" fill="{N3}"/>'
    return g + "</g>"

def tanker():
    s = quay_scene()
    s += truck(-96, 150, faded=True)            # a second tanker waiting
    s += truck(70, 148)
    s += hose((218, 168), (232, 166), (240, 140), MANIFOLD) + manifold()
    return s

def barge():
    s = f'<rect width="{W}" height="{H}" fill="{SKY}"/>'
    s += f'<rect y="110" width="{W}" height="{H - 110}" fill="{WATER}"/>'
    s += waves([(10, 128, 22), (300, 124, 22), (12, 192, 24), (150, 200, 22), (270, 196, 20), (60, 140, 16)])
    s += yacht()
    for fx in (112, 160, 208):          # fenders over the yacht's side, where the barge lies
        s += f'<path d="M{fx} 99V108" stroke="{P9}" stroke-width="1"/><rect x="{fx - 3.5}" y="107" width="7" height="14" rx="3.5" fill="{P9}"/>'
    # anchor chain from the bow down into the water, and the anchor on the bottom
    chain = ""
    for i in range(14):
        t = i / 13
        cx, cy = 295 + 26 * t, 99 + 92 * t
        chain += f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="1.6" ry="3" transform="rotate(-16 {cx:.1f} {cy:.1f})" fill="none" stroke="{P9}" stroke-width="1.2"/>'
    s += chain
    s += f'<g transform="translate(323 196)" stroke="{P9}" stroke-width="2" fill="none" stroke-linecap="round"><path d="M0 -8V6M-7 1Q0 9 7 1M-4 -6H4"/></g>'
    # bunker barge alongside, on the near side: dark hull, deck tanks, wheelhouse aft
    s += f'<path d="M30 150H252L244 176H40Z" fill="{P9}"/>'
    s += f'<path d="M30 150H252" stroke="{P7}" stroke-width="3"/>'
    s += f'<path d="M44 176H244" stroke="{WAVE_D}" stroke-width="1.4" opacity="0.5"/>'
    s += f'<rect x="40" y="118" width="40" height="32" rx="3" fill="{WHITE}" stroke="{P9}" stroke-width="1.6"/>'
    s += f'<rect x="46" y="124" width="28" height="8" rx="1.5" fill="{P9}"/><rect x="56" y="108" width="4" height="10" fill="{P9}"/>'
    for tx in (92, 140, 188):
        s += f'<rect x="{tx}" y="131" width="42" height="19" rx="7" fill="{P7}"/><path d="M{tx + 8} 136H{tx + 34}" stroke="{P4}" stroke-width="2" stroke-linecap="round"/>'
    s += waves([(36, 182, 26), (120, 184, 30), (210, 182, 26)], WHITE)
    s += hose((206, 131), (210, 116), (226, 112), MANIFOLD) + manifold()
    return s

def svg(body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W * 2}" height="{H * 2}">'
            f'<title>{title}</title>{body}</svg>\n')

OUT.mkdir(parents=True, exist_ok=True)
for name, body, title in (("delivery-fuel-dock", dock(), "Fuel dock or pipeline"),
                          ("delivery-road-tanker", tanker(), "Road tanker"),
                          ("delivery-bunker-barge", barge(), "Bunker barge")):
    (OUT / f"{name}.svg").write_text(svg(body, title))
    print(name, len(svg(body, title)), "bytes")
