// Build the sea routing grid used by the fuel calculator.
//
// Source: Natural Earth 1:10m land (public domain), via the world-atlas package.
//   cd scripts/sea-grid && npm install && node build_sea_grid.mjs
// Writes assets/data/sea-grid.bin: a run-length-encoded water/land grid.
//
// File format (little-endian):
//   Uint16 width, Uint16 height, Float32 cell size (degrees)
//   then for each row (north to south): Uint16 run count, then run lengths,
//   alternating water, land, water... starting with water (a run may be 0).
// Cell (x, y) covers lon -180 + x*res .. +res, lat 90 - y*res .. -res.

import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { feature } from 'topojson-client';

const here = dirname(fileURLToPath(import.meta.url));
const OUT = resolve(here, '../../assets/data/sea-grid.bin');
const RES = 0.1;
const W = Math.round(360 / RES), H = Math.round(180 / RES);

const topo = JSON.parse(readFileSync(resolve(here, 'node_modules/world-atlas/land-10m.json'), 'utf8'));
const land = feature(topo, topo.objects.land);

// Collect every ring (outer rings and holes) as [lon, lat] arrays.
const rings = [];
for (const f of land.features ?? [land]) {
  const g = f.geometry;
  const polys = g.type === 'Polygon' ? [g.coordinates] : g.coordinates;
  for (const poly of polys) for (const ring of poly) rings.push(ring);
}

// Rasterise ring by ring with an even-odd scanline fill, toggling cells so holes
// (lakes) cancel out. Rings that cross the 180° meridian (Fiji, eastern Russia)
// are first unwrapped to continuous longitudes; otherwise their +180/-180 jump
// would read as an edge right round the world and fill whole rows with land.
const grid = new Uint8Array(W * H);      // 1 = land
let unwrapped = 0;
for (let ring of rings) {
  if (ring.some((p, i) => i && Math.abs(p[0] - ring[i - 1][0]) > 180)) {
    const u = [[ring[0][0], ring[0][1]]];
    for (let i = 1; i < ring.length; i++) {
      let x = ring[i][0];
      const prev = u[i - 1][0];
      while (x - prev > 180) x -= 360;
      while (x - prev < -180) x += 360;
      u.push([x, ring[i][1]]);
    }
    // Only use the unwrapped ring if it closes (rings that circle the pole, like
    // Antarctica's, do not, and are correct as they are).
    if (Math.abs(u[u.length - 1][0] - u[0][0]) < 1) { ring = u; unwrapped++; }
  }
  let minY = Infinity, maxY = -Infinity;
  for (const [, y] of ring) { if (y < minY) minY = y; if (y > maxY) maxY = y; }
  const r0 = Math.max(0, Math.ceil((90 - maxY) / RES - 0.5));
  const r1 = Math.min(H - 1, Math.floor((90 - minY) / RES - 0.5));
  for (let r = r0; r <= r1; r++) {
    const lat = 90 - (r + 0.5) * RES;
    const xs = [];
    for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
      const [x1, y1] = ring[j], [x2, y2] = ring[i];
      if ((y1 > lat) !== (y2 > lat)) xs.push(x1 + (lat - y1) * (x2 - x1) / (y2 - y1));
    }
    xs.sort((p, q) => p - q);
    for (let k = 0; k + 1 < xs.length; k += 2) {
      const c0 = Math.ceil((xs[k] + 180) / RES - 0.5), c1 = Math.floor((xs[k + 1] + 180) / RES - 0.5);
      for (let c = c0; c <= c1; c++) { const cc = ((c % W) + W) % W; grid[r * W + cc] ^= 1; }
    }
  }
}

// Canals and straits narrower than a cell: carve them open. [lat, lon] waypoints.
const PASSAGES = {
  'Suez Canal': [[31.27, 32.31], [30.95, 32.31], [30.6, 32.28], [30.35, 32.38], [30.2, 32.5], [29.93, 32.56]],
  'Panama Canal': [[9.38, -79.92], [9.27, -79.92], [9.17, -79.83], [9.12, -79.7], [9.02, -79.61], [8.95, -79.56], [8.88, -79.52]],
  'Kiel Canal': [[53.95, 8.45], [53.88, 8.75], [53.88, 9.12], [54.05, 9.3], [54.3, 9.68], [54.37, 10.14], [54.45, 10.2]],
  'Bosporus': [[41.25, 29.13], [41.12, 29.07], [41.0, 28.99], [40.95, 28.98]],
  'Dardanelles': [[40.45, 26.72], [40.2, 26.4], [40.03, 26.2], [39.98, 26.15]],
  'Strait of Messina': [[38.3, 15.65], [38.2, 15.62], [38.05, 15.6], [37.95, 15.55]],
  'Corinth Canal': [[37.96, 22.94], [37.947, 22.958], [37.918, 23.013], [37.9, 23.03]],
  'Strait of Gibraltar': [[35.97, -5.9], [35.97, -5.6], [36.02, -5.3]],
  'Øresund': [[56.1, 12.6], [56.03, 12.62], [55.7, 12.65], [55.55, 12.8]],
  'Strait of Bonifacio': [[41.35, 9.0], [41.33, 9.2], [41.3, 9.4]],
  'Chesapeake and Delaware Canal': [[39.56, -75.57], [39.53, -75.75], [39.53, -75.85]],
  'Cape Cod Canal': [[41.77, -70.5], [41.74, -70.6], [41.71, -70.64]],
};
let carved = 0;
const cellOf = (lat, lon) => [Math.floor((lon + 180) / RES), Math.floor((90 - lat) / RES)];
for (const pts of Object.values(PASSAGES)) {
  for (let i = 1; i < pts.length; i++) {
    const [a, b] = [pts[i - 1], pts[i]];
    const steps = Math.ceil(Math.max(Math.abs(b[0] - a[0]), Math.abs(b[1] - a[1])) / (RES / 4)) + 1;
    let prev = null;
    const open = (x, y) => { if (grid[y * W + x]) { grid[y * W + x] = 0; carved++; } };
    for (let s = 0; s <= steps; s++) {
      const [x, y] = cellOf(a[0] + (b[0] - a[0]) * s / steps, a[1] + (b[1] - a[1]) * s / steps);
      open(x, y);
      // Keep the channel edge-connected: a diagonal step also opens one side cell.
      if (prev && prev[0] !== x && prev[1] !== y) open(prev[0], y);
      prev = [x, y];
    }
  }
}

// Run-length encode.
const out = [];
for (let r = 0; r < H; r++) {
  const runs = [];
  let val = 0, len = 0;
  for (let c = 0; c < W; c++) {
    const v = grid[r * W + c];
    if (v === val) len++;
    else { runs.push(len); val = v; len = 1; }
  }
  runs.push(len);
  out.push(runs.length, ...runs);
}
const header = Buffer.alloc(8);
header.writeUInt16LE(W, 0); header.writeUInt16LE(H, 2); header.writeFloatLE(RES, 4);
const body = Buffer.from(new Uint16Array(out).buffer);
mkdirSync(dirname(OUT), { recursive: true });
writeFileSync(OUT, Buffer.concat([header, body]));

const landCells = grid.reduce((a, v) => a + v, 0);
console.log(`unwrapped ${unwrapped} rings crossing 180°; grid ${W}x${H} at ${RES} deg, land ${(100 * landCells / grid.length).toFixed(1)}%, carved ${carved} cells, file ${((8 + body.length) / 1024).toFixed(0)} KB`);
