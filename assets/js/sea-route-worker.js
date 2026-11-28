// Background worker for sea routing, so the page stays responsive.
// Message in:  { id, legs: [[[lat, lon], [lat, lon]], ...] }
// Message out: { id, paths: [[[lat, lon], ...] | null, ...] }  or  { id, error }
import { decodeGrid, seaRoute } from './sea-route.js?v=ee00382e';

let gridPromise = null;
function grid() {
  if (!gridPromise) {
    gridPromise = fetch(new URL('../data/sea-grid.bin?v=9a6764a4', import.meta.url))
      .then(r => { if (!r.ok) throw new Error('sea grid ' + r.status); return r.arrayBuffer(); })
      .then(decodeGrid);
  }
  return gridPromise;
}

self.onmessage = async e => {
  const { id, legs } = e.data;
  try {
    const g = await grid();
    const paths = legs.map(([a, b]) => seaRoute(g, a, b));
    self.postMessage({ id, paths });
  } catch (err) {
    self.postMessage({ id, error: String(err) });
  }
};
