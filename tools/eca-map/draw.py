"""Draws the sulphur emission control area map as a self-contained SVG in brand colours (20 Dec 2026).
Lambert conformal conic centred on the North Atlantic; Hawaii in an inset. Inter is embedded as a subset."""
import base64, io, json, math, subprocess, sys
import numpy as np
from rasterio import features
from rasterio.transform import from_origin
from shapely.geometry import shape, Polygon, MultiPolygon, box, mapping
from shapely.ops import unary_union, transform as shp_transform

z = np.load('zones.npz'); zone = z['zone']
RES, LON0, LAT1 = 0.05, -180.0, 86.0
T = from_origin(LON0, LAT1, RES, RES)

# brand colours (tokens)
C = dict(sea='#F0F8FF', land='#DFDEE7', coast='#C7C6CF', now='#493689', y27='#9A83F4', y28='#F7BF4A',
         ink='#1F064F', grey='#62626E', white='#FFFFFF')

# ---- projection: equirectangular, true to scale at 45N (upright and familiar)
K = math.cos(math.radians(45))
FL0, FL1, FA0, FA1 = -131.0, 41.0, 12.2, 83.6
WIDTH = 1200
S = WIDTH / ((FL1 - FL0) * K)
MAPH = int(round((FA1 - FA0) * S))
HEIGHT = MAPH + 92
def to_svg(lo, la):
    return (np.asarray(lo) - FL0) * K * S, (FA1 - np.asarray(la)) * S

def proj_geom(g, f=to_svg):
    return shp_transform(lambda lo, la, zz=None: f(np.asarray(lo), np.asarray(la)), g)

def path(g, prec=1):
    out = []
    polys = [g] if isinstance(g, Polygon) else list(getattr(g, 'geoms', []))
    for p in polys:
        if p.is_empty: continue
        for ring in [p.exterior, *p.interiors]:
            c = np.asarray(ring.coords)
            if len(c) < 3: continue
            out.append('M' + ' '.join(f'{x:.{prec}f},{y:.{prec}f}' for x, y in c[:-1]) + 'Z')
    return ''.join(out)

frame = box(-0.5, -0.5, WIDTH + 0.5, MAPH + 0.5)

def clean(g, tol):
    g = g.buffer(0)
    g = g.simplify(tol, preserve_topology=True)
    return g.intersection(frame)

# ---- land (Natural Earth 1:50m via world-atlas, public domain)
land_geo = json.load(open('land-50m.geojson'))
ll_parts = []
for f in land_geo['features']:
    g = f['geometry']
    for p in (g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]):
        rings = []
        for r in p:
            xs = [x for x, _ in r]
            rings.append(r if max(xs) - min(xs) < 180 else [(x + 360 if x < -100 else x, y) for x, y in r])
        ll_parts.append(Polygon(rings[0], rings[1:]).buffer(0))
land_ll = unary_union([p for p in ll_parts if p.bounds[1] < 86]).intersection(box(-179, 8, 60, 86))

def lonlat_zone(v, smooth=0.06):
    shp = [shape(g) for g, val in features.shapes(zone.astype(np.uint8), mask=(zone == v), transform=T) if val == v]
    g = unary_union(shp)
    return g.buffer(smooth).buffer(-smooth)

zones_ll = {v: lonlat_zone(v) for v in (1, 2, 3)}

def svg_layer(g_ll, tol, f=to_svg, clipbox=frame):
    g = proj_geom(g_ll.intersection(box(-179, 8, 60, 86)), f).buffer(0)
    return g.simplify(tol, preserve_topology=True).intersection(clipbox)

land = svg_layer(land_ll, 0.35)
zsvg = {v: svg_layer(g, 0.45) for v, g in zones_ll.items()}

# ---- Hawaii inset (equirectangular, its own scale), bottom left
IX, IY, IW, IH = 14, MAPH - 178, 200, 164
HLO0, HLO1, HLA0, HLA1 = -164.6, -150.4, 14.8, 25.6
hs = min((IW - 12) / ((HLO1 - HLO0) * math.cos(math.radians(20.5))), (IH - 28) / (HLA1 - HLA0))
def hw(lo, la):
    return IX + 6 + (np.asarray(lo) - HLO0) * math.cos(math.radians(20.5)) * hs, IY + 22 + (HLA1 - np.asarray(la)) * hs
ibox = box(IX, IY, IX + IW, IY + IH)
hland = svg_layer(land_ll.intersection(box(HLO0, HLA0, HLO1, HLA1)), 0.2, hw, ibox)
hzone = svg_layer(zones_ll[1].intersection(box(HLO0, HLA0, HLO1, HLA1)), 0.25, hw, ibox)
# keep the inset clear of the main map underneath
land = land.difference(ibox.buffer(3)); zsvg = {v: g.difference(ibox.buffer(3)) for v, g in zsvg.items()}

# ---- labels (lon, lat, text, style)
labels = [
    (-62.0, 35.5, 'North American', 'ink', 'middle', 0),
    (-121.2, 41.0, 'North American', 'ink', 'middle', -76),
    (-90.5, 26.4, 'Gulf of Mexico', 'white-s', 'middle', 0),
    (-61.6, 18.0, 'US Caribbean', 'ink', 'start', 0),
    (-98.0, 77.4, 'Canadian Arctic', 'ink', 'middle', 0),
    (-86.0, 59.6, 'Hudson Bay', 'ink-s', 'middle', 0),
    (16.5, 73.2, 'Norwegian Sea', 'ink', 'middle', 0),
    (22.6, 54.4, 'Baltic', 'ink-s', 'middle', 0),
    (3.3, 56.1, 'North Sea', 'white-xs', 'middle', 0),
    (17.5, 33.9, 'Mediterranean Sea', 'white', 'middle', 0),
    (-25.0, 47.5, 'North-East Atlantic', 'ink', 'middle', 0),
    (-41.0, 73.0, 'Greenland', 'land', 'middle', 0),
    (-18.8, 64.9, 'Iceland', 'land-s', 'middle', 0),
]

def esc(t): return t.replace('&', '&amp;')
txt = []
for lo, la, t, sty, anchor, rot in labels:
    x, y = to_svg(lo, la); x, y = float(x), float(y)
    small = sty.endswith('-s'); base = sty.split('-')[0]
    size = 12.5 if sty.endswith('-xs') else 15 if small else 18
    tr = f' transform="rotate({rot} {x:.0f} {y:.0f})"' if rot else ''
    if base == 'land':
        txt.append(f'<text x="{x:.0f}" y="{y:.0f}" text-anchor="{anchor}" class="l lg" font-size="{size}"{tr}>{esc(t)}</text>'); continue
    fill = C['white'] if base == 'white' else C['ink']
    halo = '' if base == 'white' else ' paint-order="stroke" stroke="#F0F8FF" stroke-width="3" stroke-linejoin="round"'
    txt.append(f'<text x="{x:.0f}" y="{y:.0f}" text-anchor="{anchor}" class="l" font-size="{size}" fill="{fill}"{halo}{tr}>{esc(t)}</text>')

# ---- legend strip under the map
LY = MAPH + 34
legend = [('now', '0.10%: in force'), ('y27', '0.10% from 1 March 2027'), ('y28', '0.10% from 1 September 2028'), ('sea', '0.50% elsewhere')]
leg = [f'<rect x="0" y="{MAPH}" width="{WIDTH}" height="{HEIGHT - MAPH}" fill="#FFFFFF"/>',
       f'<line x1="0" y1="{MAPH}" x2="{WIDTH}" y2="{MAPH}" stroke="{C["coast"]}"/>',
       f'<text x="16" y="{LY + 5}" class="h">Sulphur limit:</text>']
x = 150
for k, t in legend:
    leg.append(f'<rect x="{x}" y="{LY - 10}" width="26" height="18" rx="3" fill="{C[k]}" stroke="{C["coast"] if k == "sea" else "none"}"/>')
    leg.append(f'<text x="{x + 34}" y="{LY + 5}" class="t">{esc(t)}</text>')
    x += 34 + len(t) * 8.2 + 34
foot = (f'<text x="16" y="{HEIGHT - 18}" class="f">Sulphur emission control areas under MARPOL Annex VI, December 2026. '
        f'Boundaries simplified: the exact limits are set by coordinates in the regulations.</text>')

used_text = ''.join(l[2] for l in labels) + ''.join(t for _, t in legend) + \
    'Sulphur limit:' + 'Hawaii' + 'Sulphur emission control areas under MARPOL Annex VI, December 2026. Boundaries simplified: the exact limits are set by coordinates in the regulations.0123456789%'

# ---- embed Inter (subset of the glyphs used)
chars = ''.join(sorted(set(used_text + ' .,;-')))
open('chars.txt', 'w').write(chars)
subprocess.run([sys.executable, '-m', 'fontTools.subset', '/home/claude/website/assets/fonts/inter-latin.woff2', f'--text-file=chars.txt',
                '--flavor=woff2', '--output-file=inter-sub.woff2', '--layout-features=kern', '--no-hinting'], check=True)
font64 = base64.b64encode(open('inter-sub.woff2', 'rb').read()).decode()

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" width="{WIDTH}" height="{HEIGHT}" role="img" aria-labelledby="t d">
<title id="t">Sulphur emission control areas for yachts</title>
<desc id="d">Map of the sulphur emission control areas where fuel burned on board must contain no more than 0.10% sulphur. In force: the North American coasts including Hawaii, the US Caribbean, the North Sea and English Channel, the Baltic and the Mediterranean. From 1 March 2027: the Canadian Arctic and the Norwegian Sea. From 1 September 2028: the North-East Atlantic, off Portugal, Spain, France, the UK, Ireland, Iceland, the Faroe Islands and Greenland. Elsewhere the limit is 0.50%.</desc>
<defs><style>@font-face{{font-family:RFInter;src:url(data:font/woff2;base64,{font64}) format("woff2");font-weight:100 900}}
text{{font-family:RFInter,Inter,Arial,sans-serif}}.l{{font-weight:650;letter-spacing:.01em}}.lg{{fill:{C["grey"]};font-weight:500;font-style:italic}}
.h{{font-size:17px;font-weight:700;fill:{C["ink"]}}}.t{{font-size:16px;font-weight:500;fill:{C["ink"]}}}.f{{font-size:14px;fill:{C["grey"]}}}</style></defs>
<rect width="{WIDTH}" height="{HEIGHT}" fill="{C["sea"]}"/>
<path d="{path(zsvg[3])}" fill="{C["y28"]}"/>
<path d="{path(zsvg[2])}" fill="{C["y27"]}"/>
<path d="{path(zsvg[1])}" fill="{C["now"]}"/>
<path d="{path(land)}" fill="{C["land"]}" stroke="{C["coast"]}" stroke-width="0.6" stroke-linejoin="round"/>
<g>
<rect x="{IX}" y="{IY}" width="{IW}" height="{IH}" rx="8" fill="{C["sea"]}" stroke="{C["coast"]}"/>
<path d="{path(hzone)}" fill="{C["now"]}"/>
<path d="{path(hland)}" fill="{C["land"]}" stroke="{C["coast"]}" stroke-width="0.6"/>
<text x="{IX + 10}" y="{IY + 19}" class="t" font-weight="650">Hawaii</text>
</g>
{chr(10).join(txt)}
{chr(10).join(leg)}
{foot}
</svg>'''
open('sulphur-emission-control-areas.svg', 'w').write(svg)
print(WIDTH, HEIGHT, len(svg) // 1024, 'KB')
