"""Approximate sulphur emission control areas (SOx ECAs) on a 0.05-degree grid, for the guide's map (20 Dec 2026).

Simplified on purpose: a national 200-nautical-mile zone is taken as the sea within 200 nm whose nearest coast belongs
to that country (which approximates median lines with neighbours); the Mediterranean, Baltic and North Sea areas are
the whole sea basins with the MARPOL boundary lines (Gibraltar, the Dardanelles, the Skaw, 62N, 4W, 5W, 48.5N).
Writes zones.npz (zone id per cell) for draw.py.
"""
import json
import numpy as np
from scipy.spatial import cKDTree
from scipy import ndimage
from rasterio import features
from rasterio.transform import from_origin
from shapely.geometry import shape

RES = 0.05
LON0, LON1, LAT0, LAT1 = -180.0, 50.0, 5.0, 86.0
W, H = int((LON1 - LON0) / RES), int((LAT1 - LAT0) / RES)
T = from_origin(LON0, LAT1, RES, RES)
lon = LON0 + (np.arange(W) + 0.5) * RES
lat = LAT1 - (np.arange(H) + 0.5) * RES
LON, LAT = np.meshgrid(lon, lat)

land_geo = json.load(open('countries-50m.geojson'))
def unwrap(ring):
    xs = [x for x, _ in ring]
    if max(xs) - min(xs) < 180: return ring
    return [(x + 360 if x < -100 else x, y) for x, y in ring]   # across the date line: continue east past 180
def parts(g):
    for p in (g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]):
        yield {'type': 'Polygon', 'coordinates': [unwrap(r) for r in p]}
land = features.rasterize(((pp, 1) for f in land_geo['features'] if f['geometry'] for pp in parts(f['geometry'])),
                          out_shape=(H, W), transform=T, all_touched=False).astype(bool)
sea = ~land

# coast points, labelled by country, densified to about 4 km
names, pts = [], []
def ring_points(coords, name):
    c = np.asarray(coords)
    for (x0, y0), (x1, y1) in zip(c[:-1], c[1:]):
        if abs(x1 - x0) > 180: continue          # the date-line seam is not coast
        n = max(1, int(np.hypot(x1 - x0, y1 - y0) / 0.04))
        for t in np.linspace(0, 1, n, endpoint=False):
            pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)); names.append(name)
for f in land_geo['features']:
    g = f['geometry']
    if not g: continue
    polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
    for p in polys:
        for r in p: ring_points(r, f['properties']['name'])
pts = np.array(pts); names = np.array(names)
print('coast points', len(pts))

def xyz(lo, la):
    lo, la = np.radians(lo), np.radians(la)
    return np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1)

tree = cKDTree(xyz(pts[:, 0], pts[:, 1]))
cells = xyz(LON[sea], LAT[sea])
d, idx = tree.query(cells, workers=-1)
dist_km = 2 * np.arcsin(np.clip(d / 2, 0, 1)) * 6371.0
NM200 = 370.4
near_name = names[idx]; near_lon = pts[idx, 0]; near_lat = pts[idx, 1]
clat = LAT[sea]; clon = LON[sea]
within = dist_km <= NM200

def grid(mask_on_sea):
    g = np.zeros((H, W), bool); g[sea] = mask_on_sea; return g

def basin(seed, allowed):
    lab, _ = ndimage.label(sea & allowed)
    r, c = int((LAT1 - seed[1]) / RES), int((seed[0] - LON0) / RES)
    assert lab[r, c] > 0, seed
    return lab == lab[r, c]

# Mediterranean (in force since 1 May 2025): east of Gibraltar, Marmara and the Black Sea left out
med = basin((18.0, 35.0), (LON >= -5.6) & (LON <= 37) & (LAT >= 29) & (LAT <= 46.5) & ~((LON > 26.2) & (LAT > 40.0)))
# Baltic (2006): south and east of the Skaw line
baltic = basin((19.0, 58.0), (LON >= 9.5) & (LON <= 31) & (LAT >= 53) & (LAT <= 66.5) & ~((LAT > 57.747) & (LON < 12.0)))
# North Sea and English Channel (2007)
ns_allowed = (((LON >= -4) & (LAT <= 62) & (LAT >= 50.6) & (LON <= 13)) |
              ((LON >= -5) & (LON <= 1.6) & (LAT >= 48.5) & (LAT <= 51.0)) |
              ((LON >= 1.0) & (LON <= 2.6) & (LAT >= 50.4) & (LAT <= 51.6))) & ~baltic
northsea = basin((3.0, 56.0), ns_allowed)

# North American (2012): US and Canadian coasts below 60N (not Hudson Bay), the main Hawaiian islands, St Pierre
usa = near_name == 'United States of America'
alaska = usa & (near_lon < -141) & (near_lat > 50)
hawaii = usa & (near_lat < 25) & (near_lon < -150)
canada = near_name == 'Canada'
hudson = (clon > -96) & (clon < -64) & (clat > 51) & (clat < 64) & (clon < -76) | ((clon > -71) & (clon < -64) & (clat > 57.5) & (clat < 60.5))
can_arctic = canada & ((clat >= 60) | hudson)
na = within & (((usa & ~alaska) | (canada & ~can_arctic) | (near_name == 'St. Pierre and Miquelon')))
usc = within & np.isin(near_name, ['Puerto Rico', 'U.S. Virgin Is.'])
now = grid(na | usc) | med | baltic | northsea

# from 1 March 2027: Canadian Arctic, Norwegian Sea (Norway's zone north of 62N, not Svalbard or Jan Mayen)
norw = within & (near_name == 'Norway') & (near_lat < 74) & (near_lon > 0) & (clat >= 62)
y2027 = grid((within & can_arctic) | norw) & ~now

# from 1 September 2028: North-East Atlantic
pt_main = (near_name == 'Portugal') & (near_lon > -10.5) & (near_lat > 36)
es_main = (near_name == 'Spain') & (near_lat > 35.5) & (near_lon > -10.5)
fr_main = (near_name == 'France') & (near_lon > -6) & (near_lon < 9.8) & (near_lat > 41) & (near_lat < 52)
uk_main = (near_name == 'United Kingdom') & (near_lon > -9) & (near_lon < 2.5) & (near_lat > 49) & (near_lat < 61.5)
nea = within & (pt_main | es_main | fr_main | uk_main | np.isin(near_name, ['Ireland', 'Iceland', 'Faeroe Is.', 'Greenland', 'Isle of Man', 'Jersey', 'Guernsey']))
y2028 = grid(nea) & ~now & ~y2027 & ~med

zone = np.zeros((H, W), np.uint8)
zone[now] = 1; zone[y2027] = 2; zone[y2028] = 3
np.savez_compressed('zones.npz', zone=zone, land=land)
print({k: int((zone == v).sum()) for k, v in (('now', 1), ('2027', 2), ('2028', 3))})
