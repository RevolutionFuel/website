// Sea routing over a water/land grid built from Natural Earth (see
// scripts/sea-grid). Finds the shortest path through water between two points,
// keeping a little off the coast, then straightens it into a few long legs.
//
// Pure functions, usable from a Web Worker or the page:
//   const grid = decodeGrid(arrayBuffer);
//   const path = seaRoute(grid, [lat, lon], [lat, lon]);   // [[lat, lon], ...] or null

const COAST_PENALTY = 1.6;   // cost multiplier for water cells touching land
const SNAP_RADIUS = 40;      // cells searched to move a port onto open water (~4° at most)
const HEURISTIC_WEIGHT = 1.15; // >1 trades a little optimality for much faster long searches
const MAX_EXPANSIONS = 6e6;

export function decodeGrid(buf) {
  const dv = new DataView(buf);
  const W = dv.getUint16(0, true), H = dv.getUint16(2, true), res = dv.getFloat32(4, true);
  const runs = new Uint16Array(buf, 8);
  const land = new Uint8Array(W * H);
  let i = 0;
  for (let r = 0; r < H; r++) {
    const n = runs[i++];
    let c = 0, v = 0;
    for (let k = 0; k < n; k++) {
      const len = runs[i + k];
      if (v) land.fill(1, r * W + c, r * W + c + len);
      c += len; v ^= 1;
    }
    i += n;
  }
  // Coastal cells: water next to land (8 neighbours, wrapping east-west).
  const coast = new Uint8Array(W * H);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const idx = y * W + x;
    if (land[idx]) continue;
    for (let dy = -1; dy <= 1 && !coast[idx]; dy++) for (let dx = -1; dx <= 1; dx++) {
      const yy = y + dy; if (yy < 0 || yy >= H) continue;
      if (land[yy * W + ((x + dx + W) % W)]) { coast[idx] = 1; break; }
    }
  }
  // Label connected water areas; routes only use the largest (the world ocean),
  // so ports are never snapped into an enclosed lake or harbour pocket.
  const comp = new Int32Array(W * H).fill(-1);
  const sizes = [];
  const queue = new Int32Array(W * H);
  for (let start = 0; start < W * H; start++) {
    if (land[start] || comp[start] !== -1) continue;
    const id = sizes.length;
    let head = 0, tail = 0, size = 0;
    queue[tail++] = start; comp[start] = id;
    while (head < tail) {
      const cur = queue[head++]; size++;
      const x = cur % W, y = (cur - x) / W;
      const nb = [y > 0 ? cur - W : -1, y < H - 1 ? cur + W : -1, y * W + (x + 1) % W, y * W + (x - 1 + W) % W];
      for (const n of nb) if (n >= 0 && !land[n] && comp[n] === -1) { comp[n] = id; queue[tail++] = n; }
    }
    sizes.push(size);
  }
  const ocean = sizes.indexOf(Math.max(...sizes));
  return { W, H, res, land, coast, comp, ocean };
}

const cellOf = (g, lat, lon) => [
  ((Math.floor((lon + 180) / g.res) % g.W) + g.W) % g.W,
  Math.min(g.H - 1, Math.max(0, Math.floor((90 - lat) / g.res))),
];
const centre = (g, x, y) => [90 - (y + 0.5) * g.res, -180 + (x + 0.5) * g.res];

// Nearest water cell, searching outwards in rings.
function snap(g, lat, lon) {
  const [x0, y0] = cellOf(g, lat, lon);
  const ok = (x, y) => g.comp[y * g.W + x] === g.ocean;
  if (ok(x0, y0)) return [x0, y0];
  for (let r = 1; r <= SNAP_RADIUS; r++) {
    let best = null, bd = Infinity;
    for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) {
      if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue;
      const y = y0 + dy; if (y < 0 || y >= g.H) continue;
      const x = (x0 + dx + g.W) % g.W;
      if (ok(x, y)) { const d = dx * dx + dy * dy; if (d < bd) { bd = d; best = [x, y]; } }
    }
    if (best) return best;
  }
  return null;
}

// Binary heap of [f, idx].
class Heap {
  constructor() { this.f = []; this.i = []; }
  get size() { return this.f.length; }
  push(f, i) {
    const F = this.f, I = this.i; let n = F.length; F.push(f); I.push(i);
    while (n > 0) { const p = (n - 1) >> 1; if (F[p] <= f) break; F[n] = F[p]; I[n] = I[p]; n = p; }
    F[n] = f; I[n] = i;
  }
  pop() {
    const F = this.f, I = this.i, top = I[0], lf = F.pop(), li = I.pop(), len = F.length;
    if (len) {
      let n = 0;
      for (;;) {
        let c = 2 * n + 1; if (c >= len) break;
        if (c + 1 < len && F[c + 1] < F[c]) c++;
        if (F[c] >= lf) break;
        F[n] = F[c]; I[n] = I[c]; n = c;
      }
      F[n] = lf; I[n] = li;
    }
    return top;
  }
}

let scratch = null;   // reused between searches: g-scores and parents

// A* in cell units; horizontal step cost scales with cos(latitude).
function astar(g, s, t) {
  const { W, H, land, coast } = g, N = W * H;
  if (!scratch || scratch.N !== N) scratch = { N, gs: new Float32Array(N), par: new Int32Array(N), stamp: new Uint32Array(N), done: new Uint32Array(N), gen: 0 };
  const S = scratch; S.gen++;
  const cosLat = y => Math.max(0.05, Math.cos((90 - (y + 0.5) * g.res) * Math.PI / 180));
  const start = s[1] * W + s[0], goal = t[1] * W + t[0];
  const [tx, ty] = t;
  const h = (x, y) => {
    let dx = Math.abs(x - tx); dx = Math.min(dx, W - dx);
    const c = Math.min(cosLat(y), cosLat(ty));
    const ax = dx * c, ay = Math.abs(y - ty);
    return Math.max(ax, ay) + (Math.SQRT2 - 1) * Math.min(ax, ay);
  };
  const open = new Heap();
  S.gs[start] = 0; S.par[start] = -1; S.stamp[start] = S.gen;
  open.push(HEURISTIC_WEIGHT * h(s[0], s[1]), start);
  let expanded = 0;
  while (open.size) {
    const cur = open.pop();
    if (S.done[cur] === S.gen) continue;   // already settled: this heap entry is stale
    S.done[cur] = S.gen;
    if (cur === goal) break;
    if (++expanded > MAX_EXPANSIONS) return null;
    const cx = cur % W, cy = (cur - cx) / W;
    const gc = S.gs[cur];
    for (let dy = -1; dy <= 1; dy++) {
      const ny = cy + dy; if (ny < 0 || ny >= H) continue;
      for (let dx = -1; dx <= 1; dx++) {
        if (!dx && !dy) continue;
        const nx = (cx + dx + W) % W, ni = ny * W + nx;
        if (land[ni]) continue;
        if (dx && dy && (land[cy * W + nx] || land[ny * W + cx])) continue;   // no corner cutting
        const c = cosLat(cy + dy / 2);
        let step = dx && dy ? Math.hypot(c, 1) : (dx ? c : 1);
        if (coast[ni]) step *= COAST_PENALTY;
        const ng = Math.fround(gc + step);   // match Float32 storage, or equal costs look like improvements forever
        if (S.done[ni] !== S.gen && (S.stamp[ni] !== S.gen || ng < S.gs[ni])) {
          S.stamp[ni] = S.gen; S.gs[ni] = ng; S.par[ni] = cur;
          open.push(ng + HEURISTIC_WEIGHT * h(nx, ny), ni);
        }
      }
    }
  }
  if (S.stamp[goal] !== S.gen) return null;
  const cells = [];
  for (let c = goal; c !== -1; c = S.par[c]) cells.push(c);
  return cells.reverse();
}

// True if a straight leg between two cells stays in open water. Cells touching
// the coast also count as blocked (except next to the leg's own ends), because a
// thin headland can sit inside a cell whose centre is at sea.
const END_ALLOWANCE = 2;   // cells at each end of a leg that may be coastal
function clear(g, a, b) {
  const { W, land, coast } = g;
  const [x0, y0] = a; const [x1, y1] = b;
  let dx = x1 - x0; if (Math.abs(dx) > W / 2) dx -= Math.sign(dx) * W;
  const dy = y1 - y0, span = Math.max(Math.abs(dx), Math.abs(dy)), n = span * 4;
  for (let i = 1; i < n; i++) {
    const fx = x0 + dx * i / n, fy = y0 + dy * i / n;
    const x = ((Math.round(fx) % W) + W) % W, y = Math.round(fy);
    const idx = y * W + x;
    if (land[idx]) return false;
    const fromEnd = Math.min(i, n - i) / 4;   // distance from the nearer end, in cells
    if (coast[idx] && fromEnd > END_ALLOWANCE) return false;
  }
  return true;
}

// Stricter version for points between cell centres: every cell a sample point
// touches (not just the nearest) must pass, so a cut corner keeps a margin
// from the coast instead of grazing it.
function clearStrict(g, a, b) {
  const { W, land, coast } = g;
  const [x0, y0] = a; const [x1, y1] = b;
  let dx = x1 - x0; if (Math.abs(dx) > W / 2) dx -= Math.sign(dx) * W;
  const dy = y1 - y0, span = Math.max(Math.abs(dx), Math.abs(dy), 1e-9), n = Math.ceil(span * 4) + 1;
  for (let i = 1; i < n; i++) {
    const fx = x0 + dx * i / n, fy = y0 + dy * i / n;
    const fromEnd = Math.min(i, n - i) / 4;
    for (const yy of [Math.floor(fy), Math.ceil(fy)]) {
      for (const xr of [Math.floor(fx), Math.ceil(fx)]) {
        const x = ((xr % W) + W) % W, idx = yy * W + x;
        if (land[idx]) return false;
        if (coast[idx] && fromEnd > END_ALLOWANCE) return false;
      }
    }
  }
  return true;
}

// Straighten: keep only the corners needed to stay in water.
function smooth(g, cells) {
  const pts = cells.map(c => [c % g.W, Math.floor(c / g.W)]);
  const out = [pts[0]];
  let i = 0;
  while (i < pts.length - 1) {
    let j = pts.length - 1;
    while (j > i + 1 && !clear(g, pts[i], pts[j])) j--;
    out.push(pts[j]); i = j;
  }
  return out;
}

// Pull the path taut: repeatedly cut each corner as far as possible while the
// short cut stays in open water. The grid search only moves in 8 directions, so
// on open ocean it leaves kinks; this removes them and lets the path bend only
// where land requires it.
function tauten(g, pts) {
  let path = pts.map(p => [p[0], p[1]]);
  for (let pass = 0; pass < 12; pass++) {
    let changed = false;
    const next = [path[0]];
    for (let i = 1; i < path.length - 1; i++) {
      const a = next[next.length - 1], b = path[i], c = path[i + 1];
      // Largest t in (0, 1] such that the cut from b->a at t to b->c at t is clear.
      let lo = 0, hi = 1;
      if (clearStrict(g, a, c)) { changed = true; continue; }           // corner not needed at all
      for (let k = 0; k < 14; k++) {
        const t = (lo + hi) / 2;
        const p = [b[0] + (a[0] - b[0]) * t, b[1] + (a[1] - b[1]) * t];
        const q = [b[0] + (c[0] - b[0]) * t, b[1] + (c[1] - b[1]) * t];
        if (clearStrict(g, p, q)) lo = t; else hi = t;
      }
      if (lo > 0.02) {
        next.push([b[0] + (a[0] - b[0]) * lo, b[1] + (a[1] - b[1]) * lo]);
        next.push([b[0] + (c[0] - b[0]) * lo, b[1] + (c[1] - b[1]) * lo]);
        changed = true;
      } else {
        next.push(b);
      }
    }
    next.push(path[path.length - 1]);
    // Drop corners made redundant by the cuts.
    path = smoothFloat(g, next);
    if (!changed) break;
  }
  return path;
}

// Greedy straightening for points with fractional cell coordinates.
function smoothFloat(g, pts) {
  const out = [pts[0]];
  let i = 0;
  while (i < pts.length - 1) {
    let j = pts.length - 1;
    while (j > i + 1 && !clearStrict(g, pts[i], pts[j])) j--;
    out.push(pts[j]); i = j;
  }
  return out;
}

export function seaRoute(g, from, to) {
  const s = snap(g, from[0], from[1]), t = snap(g, to[0], to[1]);
  if (!s || !t) return null;
  if (s[0] === t[0] && s[1] === t[1]) return [from, to];
  const cells = astar(g, s, t);
  if (!cells) return null;
  const corners = tauten(g, smooth(g, cells)).map(([x, y]) => centre(g, x, y));
  return [from, ...corners.slice(1, -1), to];
}
