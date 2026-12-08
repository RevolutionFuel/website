#!/usr/bin/env python3
"""Find the official website, phone and email for each location, for a person to check.

For each location without a website it looks for
  * OpenStreetMap features near the location's coordinates (marinas, harbours, ports, shipyards,
    piers, fuel docks) that carry a website tag, and
  * Wikidata items near the location (ports, harbours, marinas, shipyards) with an official website,
then opens the best candidate's home page and its contact page and reads the phone numbers and email
addresses published there (tel: and mailto: links, and addresses on the site's own domain).

Writes tools/website-candidates/candidates.json and candidates.txt (one line per location).
Nothing is written to the database: a person checks the candidates first.

Runs in GitHub Actions (the workflow "Find location websites").

    python3 scripts/website_candidates.py --which=missing --offset=0 --limit=150
"""
import html
import json
import math
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_locations import rest  # noqa: E402
from site_chrome import ROOT  # noqa: E402

OUT = ROOT / "tools" / "website-candidates"
UA = "Mozilla/5.0 (compatible; RevolutionFuelWebsite/1.0; +https://revolutionfuel.github.io/website/)"
OVERPASS = ["https://maps.mail.ru/osm/tools/overpass/api/interpreter", "https://overpass-api.de/api/interpreter",
            "https://overpass.kumi.systems/api/interpreter"]
WIKIDATA = "https://query.wikidata.org/sparql"
MARINE = re.compile(r"marina|harbou?r|port|puerto|porto|porti|haven|hafen|havn|hamn|quay|quai|pier|wharf|jetty|dock|"
                    r"yacht|shipyard|boatyard|werft|cantier|astillero|estaleiro|chantier|capitaner|capitainerie|"
                    r"nautic|náutic|nautique|club de mar|fuel", re.I)
SKIP_HOSTS = re.compile(r"facebook|instagram|twitter|x\.com|linkedin|youtube|tripadvisor|booking\.com|google|"
                        r"wikipedia|wikimedia|marinetraffic|navily|noonsite|yelp|foursquare", re.I)


def get(url, data=None, timeout=15, accept=None):
    headers = {"User-Agent": UA}
    if accept:
        headers["Accept"] = accept
    req = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read(1_500_000)
        return r.geturl(), raw.decode(r.headers.get_content_charset() or "utf-8", "replace")


def dist_m(a, b, c, d):
    r = 6371000
    p1, p2 = math.radians(a), math.radians(c)
    dp, dl = p2 - p1, math.radians(d - b)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return int(2 * r * math.asin(math.sqrt(h)))


def osm(p, radius):
    q = f"""[out:json][timeout:25];
(nwr(around:{radius},{p['latitude']},{p['longitude']})[~"^(website|contact:website|url)$"~"."];);
out tags center;"""
    for url in OVERPASS:
        try:
            _, body = get(url + "?" + urllib.parse.urlencode({"data": q}), timeout=30)
            els = json.loads(body).get("elements", [])
            break
        except Exception as e:                             # noqa: BLE001
            print(f"  overpass {url[:30]}: {str(e)[:100]}", flush=True)
            time.sleep(3)
    else:
        return []
    out = []
    for e in els:
        t = e.get("tags", {})
        web = t.get("website") or t.get("contact:website") or t.get("url")
        kind = " ".join(f"{k}={v}" for k, v in t.items() if k in (
            "leisure", "harbour", "seamark:type", "landuse", "industrial", "man_made", "amenity", "waterway", "office",
            "aeroway", "tourism", "shop"))
        name = t.get("name:en") or t.get("name") or ""
        marine_kind = re.search(r"leisure=marina|harbour=|seamark:type=harbour|landuse=port|industrial=(shipyard|port)|"
                                r"man_made=(pier|quay)|waterway=fuel|office=(harbour|port)", kind)
        if not web or re.search(r"aeroway|bicycle|parking|restaurant|cafe|bar\b|hotel|shop=", kind) \
                or not (marine_kind or (MARINE.search(name) and norm_words(name) & norm_words(p["name"]))):
            continue
        c = e.get("center") or e
        d = dist_m(p["latitude"], p["longitude"], c.get("lat", p["latitude"]), c.get("lon", p["longitude"]))
        out.append({"src": "osm", "name": name, "kind": kind, "url": web, "dist": d,
                    "phone": t.get("phone") or t.get("contact:phone"), "email": t.get("email") or t.get("contact:email")})
    return out


def wikidata(p, km):
    q = f"""SELECT ?item ?itemLabel ?web ?dist WHERE {{
  SERVICE wikibase:around {{ ?item wdt:P625 ?loc . bd:serviceParam wikibase:center "Point({p['longitude']} {p['latitude']})"^^geo:wktLiteral .
    bd:serviceParam wikibase:radius "{km}" . bd:serviceParam wikibase:distance ?dist . }}
  ?item wdt:P856 ?web ; wdt:P31 ?cls .
  VALUES ?cls {{ wd:Q44782 wd:Q721207 wd:Q283202 wd:Q190928 }}
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en,es,fr,it,pt,de,nl". }}
}} ORDER BY ?dist LIMIT 8"""
    try:
        _, body = get(WIKIDATA + "?" + urllib.parse.urlencode({"query": q, "format": "json"}), timeout=40,
                      accept="application/sparql-results+json")
        rows = json.loads(body)["results"]["bindings"]
    except Exception as e:                                 # noqa: BLE001
        print(f"  wikidata: {str(e)[:100]}", flush=True)
        return []
    return [{"src": "wikidata", "name": r["itemLabel"]["value"], "kind": r["item"]["value"].rsplit("/", 1)[-1],
             "url": r["web"]["value"], "dist": int(float(r["dist"]["value"]) * 1000), "phone": None, "email": None}
            for r in rows]


def norm_words(s):
    return {w for w in re.findall(r"[a-zà-ÿ]{3,}", (s or "").lower()) if w not in
            {"port", "marina", "harbour", "harbor", "the", "and", "yacht", "club", "puerto", "porto", "fuel", "dock"}}


def score(c, p):
    s = 0
    pw, cw = norm_words(p["name"]), norm_words(c["name"]) | norm_words(c["url"])
    s += 6 * len(pw & cw)
    s += 4 if re.search(r"marina|harbou?r|port|yacht|shipyard", c["kind"] + " " + c["name"], re.I) else 0
    s -= c["dist"] // 400
    s += 2 if c["src"] == "wikidata" else 0
    if SKIP_HOSTS.search(c["url"]):
        s -= 50
    return s


TEL = re.compile(r'href=["\']tel:([^"\']+)', re.I)
MAIL = re.compile(r'href=["\']mailto:([^"\'?]+)', re.I)
EMAIL_TXT = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
CONTACT_LINK = re.compile(r'href=["\']([^"\']*(?:contact|kontakt|contacto|contatti|contato|nous-joindre|get-in-touch)[^"\']*)["\']', re.I)


def read_site(url):
    """Phone numbers and emails from the home page and the first contact page."""
    found = {"final_url": None, "phones": [], "emails": [], "contact_page": None, "error": None}
    if not re.match(r"https?://", url):
        url = "https://" + url
    try:
        final, body = get(url)
    except Exception as e:                                  # noqa: BLE001
        found["error"] = str(e)[:120]
        return found
    found["final_url"] = final
    host = urllib.parse.urlparse(final).netloc.lower().removeprefix("www.")
    pages = [body]
    m = CONTACT_LINK.search(body)
    if m:
        cp = urllib.parse.urljoin(final, html.unescape(m.group(1)))
        if urllib.parse.urlparse(cp).netloc.lower().removeprefix("www.") == host:
            try:
                found["contact_page"], b2 = get(cp)
                pages.append(b2)
            except Exception:                              # noqa: BLE001
                pass
    phones, emails = [], []
    for b in pages:
        phones += [urllib.parse.unquote(x).strip() for x in TEL.findall(b)]
        emails += [urllib.parse.unquote(x).strip() for x in MAIL.findall(b)]
        emails += [e for e in EMAIL_TXT.findall(b) if host.split(".", 1)[-1] in e.lower()]
    clean = lambda xs: list(dict.fromkeys(x for x in xs if x and len(x) < 60))  # noqa: E731
    found["phones"] = clean(phones)[:4]
    found["emails"] = [e for e in clean(emails) if not re.search(r"\.(png|jpe?g|gif|webp|svg)$|sentry|example|wixpress", e, re.I)][:4]
    return found


def main():
    which = next((a[8:] for a in sys.argv if a.startswith("--which=")), "missing")
    offset = int(next((a[9:] for a in sys.argv if a.startswith("--offset=")), "0"))
    limit = int(next((a[8:] for a in sys.argv if a.startswith("--limit=")), "1000"))
    ports = rest("ports", "id,name,slug,location_type,latitude,longitude,country_id,website_url,public_visibility",
                 "&is_current=eq.true&order=name")
    countries = {c["id"]: c["name"] for c in rest("countries", "id,name")}
    ports = [p for p in ports if p.get("latitude") is not None]
    if which == "missing":
        ports = [p for p in ports if not p.get("website_url")]
    elif which.startswith("slugs:"):
        want = which[6:].split(",")
        ports = [p for p in ports if p["slug"] in want]
    ports = ports[offset:offset + limit]
    shard = next((a[8:] for a in sys.argv if a.startswith("--shard=")), "")
    if shard:                                       # --shard=k/n: every n-th location, written to its own files
        k, n_sh = (int(x) for x in shard.split("/"))
        ports = ports[k::n_sh]
    suffix = f"-{shard.split('/')[0]}" if shard else ""
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"candidates{suffix}.json"
    old = {r["slug"]: r for r in json.loads(path.read_text())} if path.exists() else {}
    for n, p in enumerate(ports, 1):
        radius = 1500 if p["location_type"] == "Port" else 700
        cands = osm(p, radius) + wikidata(p, 3 if p["location_type"] == "Port" else 1.5)
        for c in cands:
            c["score"] = score(c, p)
        seen, uniq = set(), []
        for c in sorted(cands, key=lambda c: -c["score"]):
            key = urllib.parse.urlparse(c["url"] if "//" in c["url"] else "https://" + c["url"]).netloc.lower().removeprefix("www.")
            if key and key not in seen:
                seen.add(key)
                uniq.append(c)
        uniq = uniq[:4]
        site = read_site(uniq[0]["url"]) if uniq and uniq[0]["score"] > -20 else None
        old[p["slug"]] = {"id": p["id"], "slug": p["slug"], "name": p["name"], "type": p["location_type"],
                          "country": countries.get(p["country_id"], ""), "candidates": uniq, "site": site}
        print(f"{n}/{len(ports)} {p['name']}: {len(uniq)} candidates", flush=True)
        time.sleep(1)
    rows = sorted(old.values(), key=lambda r: (r["country"], r["name"]))
    path.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    lines = []
    for r in rows:
        c = r["candidates"]
        s = r.get("site") or {}
        best = f'{c[0]["url"]} [{c[0]["src"]} {c[0]["dist"]}m "{c[0]["name"][:40]}" s{c[0]["score"]}]' if c else "-"
        alts = " | ".join(x["url"] for x in c[1:3])
        lines.append(f'{r["slug"]} :: {r["type"]} :: {r["name"]}, {r["country"]} :: {best} :: '
                     f'tel {", ".join(s.get("phones") or []) or "-"} :: mail {", ".join(s.get("emails") or []) or "-"}'
                     f'{" :: ERR " + s["error"] if s.get("error") else ""}{" :: alt " + alts if alts else ""}')
    (OUT / f"candidates{suffix}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
