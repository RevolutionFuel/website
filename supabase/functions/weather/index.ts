// Current weather for a location page's map, from MET Norway's Locationforecast
// (https://api.met.no, free for commercial use, CC BY 4.0: credit "MET Norway").
//
// Why a proxy: MET Norway asks that browsers don't call its API directly, that every
// client identifies itself with a User-Agent, and that a response isn't asked for
// again before its Expires time. This function does all three, and keeps a copy of
// each answer in memory until it expires.
//
//   GET /functions/v1/weather?lat=36.14&lon=-5.35
//   -> { temp, symbol, windKn, gustKn, windFrom, time }   (time: UTC, ISO 8601)
//
// Public (no JWT): it returns only public weather. Origins are limited to the site.
// Positions are rounded to 2 decimals (about 1 km), so nearby pages share answers.

const UA = "RevolutionFuelWebsite/1.0 https://www.revolutionfuel.com fuel@revolutionfuel.com";
const MET = "https://api.met.no/weatherapi/locationforecast/2.0/complete";
const ORIGINS = [
  "https://revolutionfuel.github.io",
  "https://www.revolutionfuel.com",
  "https://revolutionfuel.com",
  "https://website.revolutionfuel.com",   // Cloudflare test address (19 Dec 2026)
  "http://localhost:8000",
];
const MS_TO_KN = 1.943844;

type Entry = { body: string; expires: number; lastModified: string | null };
const cache = new Map<string, Entry>();

function cors(origin: string | null) {
  return {
    "Access-Control-Allow-Origin": origin && ORIGINS.includes(origin) ? origin : ORIGINS[0],
    "Vary": "Origin",
  };
}

function summarise(json: any): string {
  const now = Date.now();
  const series: any[] = json?.properties?.timeseries ?? [];
  // the latest hour that has started (the first entry may be a little in the past)
  const cur = series.filter((t) => Date.parse(t.time) <= now).pop() ?? series[0];
  if (!cur) throw new Error("no timeseries");
  const d = cur.data.instant.details;
  const symbol = cur.data.next_1_hours?.summary?.symbol_code ?? cur.data.next_6_hours?.summary?.symbol_code ?? null;
  return JSON.stringify({
    temp: d.air_temperature,
    symbol,
    windKn: d.wind_speed * MS_TO_KN,
    gustKn: (d.wind_speed_of_gust ?? d.wind_speed) * MS_TO_KN,
    windFrom: d.wind_from_direction,
    time: cur.time,
  });
}

Deno.serve(async (req) => {
  const origin = req.headers.get("origin");
  const headers = { ...cors(origin), "Content-Type": "application/json" };
  if (req.method === "OPTIONS") return new Response(null, { headers });
  if (req.method !== "GET") return new Response('{"error":"GET only"}', { status: 405, headers });
  if (origin && !ORIGINS.includes(origin)) return new Response('{"error":"Origin not allowed"}', { status: 403, headers });

  const u = new URL(req.url);
  const lat = Number(u.searchParams.get("lat")), lon = Number(u.searchParams.get("lon"));
  if (!Number.isFinite(lat) || !Number.isFinite(lon) || Math.abs(lat) > 90 || Math.abs(lon) > 180) {
    return new Response('{"error":"lat and lon needed"}', { status: 400, headers });
  }
  const key = `${lat.toFixed(2)},${lon.toFixed(2)}`;
  const hit = cache.get(key);
  const maxAge = (e: Entry) => Math.max(60, Math.min(1800, Math.round((e.expires - Date.now()) / 1000)));
  if (hit && hit.expires > Date.now()) {
    return new Response(hit.body, { headers: { ...headers, "Cache-Control": `public, max-age=${maxAge(hit)}` } });
  }

  try {
    const [la, lo] = key.split(",");
    const h: Record<string, string> = { "User-Agent": UA };
    if (hit?.lastModified) h["If-Modified-Since"] = hit.lastModified;
    const r = await fetch(`${MET}?lat=${la}&lon=${lo}`, { headers: h });
    const expires = Date.parse(r.headers.get("expires") ?? "") || Date.now() + 30 * 60e3;
    let entry: Entry;
    if (r.status === 304 && hit) entry = { ...hit, expires };
    else if (r.ok) entry = { body: summarise(await r.json()), expires, lastModified: r.headers.get("last-modified") };
    else throw new Error(`MET ${r.status}`);
    cache.set(key, entry);
    if (cache.size > 2000) cache.delete(cache.keys().next().value!);
    return new Response(entry.body, { headers: { ...headers, "Cache-Control": `public, max-age=${maxAge(entry)}` } });
  } catch (e) {
    if (hit) return new Response(hit.body, { headers: { ...headers, "Cache-Control": "public, max-age=300" } });
    return new Response(JSON.stringify({ error: String(e) }), { status: 502, headers });
  }
});
