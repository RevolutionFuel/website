"""Build the yacht fuel location pages (country, island, port and cruising area) from Supabase.

Usage:
    python3 scripts/build_locations.py              # read live data with the publishable key
    python3 scripts/build_locations.py --fixture    # use scripts/fixtures/locations.json (offline testing)

Only public data is read. The database's "Public read" rules already leave out anything
hidden (a hidden country hides its islands and ports; a hidden island hides its ports),
so a hidden place simply never reaches this script, and its page disappears on the next build.

Layout (all under yacht-fuel/):
    index.html                                Ports page: full-screen map of every location, search, and a list view by region
    <country>/                                country page
    <country>/<island>/                       island page
    <country>/<island>/<port>/                port on an island
    <country>/<port>/                         port on the mainland, on a shared island, or in a
                                              country that is a single island (e.g. Barbados)
    islands/<island>/                         island shared between countries (e.g. Saint Martin)
    areas/<area>/                             cruising area (e.g. French Riviera)

Search intent: each level targets its own search ("yacht fuel Antigua" -> the Antigua page; Antigua
and Barbuda has its locations only on Antigua, so its country page is the Antigua page). Ports link
up to their city and to their island or country with that wording; a port whose name contains its
parent's name ("Antigua Superyacht Marina") leads its title with its own name rather than
"Yacht Fuel Antigua ..."; and a port that has the same name as its island or country and is its
only port points Google to the parent (canonical).
"""
import datetime
import hashlib
import html
import json
import math
import re
import shutil
import sys
import urllib.parse
import time
import urllib.error
import urllib.request
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from site_chrome import ROOT, SITE_URL, _below, footer, head, header, relink, v  # noqa: E402

OUT = ROOT / "yacht-fuel"
for _a in sys.argv:                      # --out=DIR: build somewhere else (local testing; never commit fixture pages)
    if _a.startswith("--out="):
        OUT = Path(_a[6:]).resolve()
SUPPLY = "product_ids,delivery_methods,tax_types,tax_guidance"
SUPPLY_FIELDS = ("product_ids", "delivery_methods", "tax_types", "tax_guidance")
BRIEFS = ROOT / "scripts" / "briefs"   # local only (git-ignored): tax guidance for writing intros
FIXTURE = ROOT / "scripts" / "fixtures" / "locations.json"
SUPABASE_URL = "https://rcmnlpnahbqfczudrftl.supabase.co"
ENQUIRY = "{P}enquiry.html"
NAV_CURRENT = "Fuel locations"

esc = html.escape

# ---------------------------------------------------------------- data



def dm(v, hemis, width):
    """Degrees and decimal minutes, as on a chart: 38° 11.36′ N, 015° 33.44′ E (H2, 18 Dec 2026)."""
    a = abs(v)
    d = int(a)
    m = round((a - d) * 60, 2)
    if m >= 60:
        d, m = d + 1, 0.0
    return f"{d:0{width}d}\u00b0 {m:05.2f}\u2032 {hemis[0] if v >= 0 else hemis[1]}"

def publishable_key():
    src = (ROOT / "assets" / "js" / "supabase.js").read_text()
    m = re.search(r"sb_publishable_[A-Za-z0-9_-]+", src)
    if not m:
        sys.exit("No publishable key found in assets/js/supabase.js")
    return m.group(0)


def rest(table, select, extra=""):
    key = publishable_key()
    rows, start, page = [], 0, 1000
    while True:
        url = f"{SUPABASE_URL}/rest/v1/{table}?select={select}{extra}"
        req = urllib.request.Request(url, headers={
            "apikey": key, "Authorization": f"Bearer {key}",
            "Range-Unit": "items", "Range": f"{start}-{start + page - 1}"})
        with urllib.request.urlopen(req, timeout=60) as r:
            batch = json.load(r)
        rows += batch
        if len(batch) < page:
            return rows
        start += page


def load(use_fixture):
    if use_fixture:
        return json.loads(FIXTURE.read_text())
    return {
        "countries": rest("countries", "*"),
        "islands": rest("islands", "*"),
        "local_regions": rest("local_regions", "*"),
        "cities": rest("cities", "*"),
        "products": rest("products", "id,public_name,public_visible,canonical_id,category"),
        "ports": rest("ports", "*", "&is_current=eq.true"),
        "old_ports": rest("ports", "id,name,slug", "&is_current=eq.false"),
        "port_contacts": rest("port_contacts", "port_id,phone,email"),
    }


# ---------------------------------------------------------------- helpers

def slugify(s):
    s = s.lower().replace("&", " and ").replace("'", "")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def norm(name):
    """Compare place names loosely: 'Port of Naxos' == 'Naxos', 'Zakinthos' stays itself."""
    n = (name or "").strip().lower()
    n = re.sub(r"^(the |port of |old port of |vieux port |port |marina of )", "", n)
    n = re.sub(r" (port|marina|harbour|harbor)$", "", n)
    return re.sub(r"[^a-z0-9]", "", n)


def nm_between(a, b):
    """Great-circle distance in nautical miles."""
    la1, lo1, la2, lo2 = map(math.radians, (a["latitude"], a["longitude"], b["latitude"], b["longitude"]))
    d = 2 * math.asin(math.sqrt(math.sin((la2 - la1) / 2) ** 2 +
                                math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2))
    return d * 3440.065


def nm_text(d):
    return "under 1 nm" if d < 1 else f"{d:,.0f} nm"


def join_words(items):
    items = list(items)
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + " and " + items[-1]


def plural(n, one, many=None):
    return f"{n} {one if n == 1 else (many or one + 's')}"


TYPE_PLURAL = {"Port": "ports", "Marina": "marinas", "Shipyard": "shipyards",
               "Fuel Dock": "fuel docks", "Anchorage": "anchorages"}
DELIVERY_WORDS = {"Truck": "road tanker", "Barge": "bunker barge", "Pipe": "pipeline"}
PIN = {"Port": "pin-port.svg", "Marina": "pin-marina.svg", "Anchorage": "pin-anchorage.svg",
       "Shipyard": "pin-shipyard.svg", "Fuel Dock": "pin-fuel-dock.svg"}

# World regions for the hub page, by ISO country code.
WORLD_REGIONS = [
    ("Mediterranean", "AL DZ HR CY EG FR GI GR IT MT MC ME MA ES TN TR"),
    ("Northern Europe and the Baltic", "BE DK EE FI DE IS IE LV NL NO PL SE GB GL"),
    ("Atlantic islands", "CV PT BM FK"),
    ("Caribbean", "AI AG AW BS BB BQ VG KY CU CW DM DO GD GP JM MQ PR BL KN LC MF VC SX TT TC VI"),
    ("North America", "US CA MX"),
    ("Central and South America", "AR BZ BR CL CO CR EC GF GY PA SR UY"),
    ("Middle East and Red Sea", "BH DJ OM QA SA AE YE"),
    ("Africa and the Indian Ocean", "KE MV MU NA SC ZA LK IN"),
    ("Asia", "KH CN HK ID JP MY PH SG KR TW TH VN"),
    ("Pacific and Oceania", "AU FJ PF KI MH NC NZ PW PG SB TO VU"),
]
REGION_OF = {code: name for name, codes in WORLD_REGIONS for code in codes.split()}

# Cruising areas that would duplicate another page, or are too vague to be useful.
# A smaller area (e.g. an archipelago such as the Azores) still gets a page once its guide text is written.
AREA_MIN_PORTS = 3

# Products that, once listed on a country, island, cruising area or state, apply at every location
# within it, even a location with its own product list.
CASCADE_PRODUCTS = ("Shell Oils",)


def area_phrase(name):
    """'in Florida', 'on the French Riviera', 'in the Balearic Islands', 'in the Strait of Gibraltar', 'in the Azores'."""
    if re.search(r"riviera", name, re.I):
        return f"on the {name}"
    if re.search(r"(islands|isles|antilles|sea|atlantic|arctic|canal|peninsula)$", name, re.I) \
            or re.match(r"(strait|straits|gulf|bay|sea) of\b", name, re.I) \
            or re.search(r"\b(azores|grenadines|cyclades|dodecanese|sporades|whitsundays|exumas|abacos|hebrides|keys)$", name, re.I):
        return f"in the {name}"
    return f"in {name}"


# ---------------------------------------------------------------- model

class Site:
    def __init__(self, data):
        self.countries = {c["id"]: c for c in data["countries"]}
        self.islands = {i["id"]: i for i in data["islands"]}
        self.areas = {r["id"]: r for r in data["local_regions"]}
        self.cities = {c["id"]: c for c in data.get("cities", []) if c.get("country_id") in self.countries}
        self.products = {p["id"]: p for p in data["products"]}
        self.contacts = {c["port_id"]: c for c in data.get("port_contacts") or []}
        self.cascade_ids = {pid for pid, p in self.products.items() if p.get("public_name") in CASCADE_PRODUCTS}
        self.old_ports = {p["id"]: p for p in data.get("old_ports", [])}
        self.ports = [p for p in data["ports"] if p["country_id"] in self.countries]
        for p in self.ports:
            p["name"] = p["name"].strip()
            p["slug"] = p.get("slug") or slugify(p["name"])

        self.by_country = defaultdict(list)
        self.by_island = defaultdict(list)
        self.by_area = defaultdict(list)
        self.by_city = defaultdict(list)
        for p in self.ports:
            if p.get("city_id") in self.cities and self.cities[p["city_id"]]["country_id"] == p["country_id"]:
                self.by_city[p["city_id"]].append(p)
            else:
                p["city_id"] = None
            self.by_country[p["country_id"]].append(p)
            if p.get("island_id") in self.islands:
                self.by_island[p["island_id"]].append(p)
            else:
                p["island_id"] = None
            if p.get("local_region_id") in self.areas:
                self.by_area[p["local_region_id"]].append(p)
        for lst in (*self.by_country.values(), *self.by_island.values(), *self.by_area.values(), *self.by_city.values()):
            lst.sort(key=lambda p: p["name"].lower())

        self.issues = []          # notes for the data clean-up report
        self.plan_paths()

    # -- which islands get their own page, and where everything lives
    def plan_paths(self):
        self.country_path = {cid: f"{c['slug']}/" for cid, c in self.countries.items() if self.by_country[cid]}

        # A country that is one island with the same name gets one page (no separate island page).
        # So does a country whose locations are all on one island that the country is also known by
        # (Antigua in Antigua and Barbuda): the country page becomes that island's page, so a search for
        # "yacht fuel Antigua" has one strong page instead of two that compete.
        self.merged_island = {}
        self.alias_merged = {}                      # country id -> island id
        for cid in self.country_path:
            c = self.countries[cid]
            isl = {p["island_id"] for p in self.by_country[cid]}
            if len(isl) == 1 and None not in isl:
                iid = next(iter(isl))
                i = self.islands[iid]
                if i.get("country_id") != cid:
                    continue
                if norm(i["name"]) == norm(c["name"]):
                    self.merged_island[iid] = cid
                elif {norm(a) for a in [i["name"]] + (i.get("aliases") or [])} & {norm(a) for a in c.get("aliases") or []}:
                    self.merged_island[iid] = cid
                    self.alias_merged[cid] = iid
                    if not (c.get("seo_name") or "").strip():
                        c["seo_name"] = i["name"]      # titles, headings and links say "Antigua"
                    for f in ("intro_text", "guide_text", "visitor_text", "text_reviewed_at"):
                        if (i.get(f) or "") and not (f == "intro_text" and (c.get(f) or "").strip()):
                            c[f] = i[f]               # the island's own yachting text; a country intro wins

        self.island_path = {}
        for iid, ports in self.by_island.items():
            if iid in self.merged_island:
                self.island_path[iid] = self.country_path[self.merged_island[iid]]
            elif self.islands[iid].get("country_id") is None:      # shared between countries
                self.island_path[iid] = f"islands/{self.islands[iid]['slug']}/"
            else:
                cid = self.islands[iid]["country_id"]
                if cid not in self.country_path:
                    continue
                self.island_path[iid] = self.country_path[cid] + self.islands[iid]["slug"] + "/"

        # Towns and cities with two or more locations get a page (yacht-fuel/italy/genoa/), and their
        # locations sit under it (yacht-fuel/italy/genoa/genova-marina/). The ports row that stands for the
        # town itself (cities.town_port_id, e.g. the old "Genoa" entry) has no page of its own: it is the city page.
        self.city_path = {}
        taken = set(self.country_path.values()) | set(self.island_path.values())
        for cid, ports in self.by_city.items():
            city = self.cities[cid]
            if len(ports) < 2 or city["country_id"] not in self.country_path:
                continue
            iid = city.get("island_id")
            nested = iid and iid in self.island_path and iid not in self.merged_island \
                and self.islands[iid].get("country_id") == city["country_id"]
            base = self.island_path[iid] if nested else self.country_path[city["country_id"]]
            path = base + (city.get("slug") or slugify(city["name"])) + "/"
            if path in taken:
                self.issues.append(f"Address clash for city '{city['name']}' ({path}); added a suffix.")
                path = path[:-1] + "-city/"
            taken.add(path)
            self.city_path[cid] = path
        self.town_rows = {c["town_port_id"]: cid for cid, c in self.cities.items()
                          if c.get("town_port_id") and cid in self.city_path}

        self.port_path = {}
        for p in self.ports:
            if p["id"] in self.town_rows:
                self.port_path[p["id"]] = self.city_path[self.town_rows[p["id"]]]
                continue
            iid = p["island_id"]
            nested = iid and iid not in self.merged_island and self.islands[iid].get("country_id") == p["country_id"]
            base = self.island_path[iid] if nested else self.country_path[p["country_id"]]
            if p.get("city_id") in self.city_path:
                base = self.city_path[p["city_id"]]
            path = base + p["slug"] + "/"
            n = 2
            while path in taken:                              # never collide with another page
                self.issues.append(f"Address clash for '{p['name']}' ({path}); added a suffix.")
                path = base + f"{p['slug']}-{n}/"
                n += 1
            taken.add(path)
            self.port_path[p["id"]] = path

        self.area_path = {}
        names = {norm(c["name"]) for c in self.countries.values()} | {norm(i["name"]) for i in self.islands.values()} \
            | {norm(p["name"]) for p in self.ports}
        # US states (cruising areas whose locations are all in the United States) always get a page,
        # under the country: yacht-fuel/united-states/florida/. People search "yacht fuel Florida".
        self.state_areas = set()
        used = set(self.country_path.values()) | set(self.island_path.values()) | set(self.port_path.values())
        for aid, ports in self.by_area.items():
            cids = {p["country_id"] for p in ports}
            if len(cids) != 1:
                continue
            cid = next(iter(cids))
            if (self.countries[cid].get("iso2") or "") != "US" or cid not in self.country_path:
                continue
            slug = self.areas[aid]["slug"]
            path = self.country_path[cid] + slug + "/"
            if path in used:                                  # e.g. New York the port and New York the state
                path = self.country_path[cid] + slug + "-state/"
            used.add(path)
            self.area_path[aid] = path
            self.state_areas.add(aid)
        for aid, ports in self.by_area.items():
            a = self.areas[aid]
            if aid in self.state_areas:
                continue
            if len(ports) < AREA_MIN_PORTS and not (a.get("guide_text") or "").strip():
                continue
            if norm(a["name"]) in names:
                continue                                      # e.g. "Corsica" is already an island page
            self.area_path[aid] = f"areas/{a['slug']}/"

    # -- parent page a port links up to, and whether Google should treat that parent as the main page
    def port_parent(self, p):
        if p.get("city_id") in self.city_path:
            c = self.cities[p["city_id"]]
            return ("city", c["id"], c["name"], self.city_path[c["id"]], self.city_ports(c["id"]))
        iid = p["island_id"]
        if iid and iid in self.island_path and iid not in self.merged_island \
                and self.islands[iid].get("country_id") == p["country_id"]:
            return ("island", iid, self.islands[iid]["name"], self.island_path[iid], self.by_island[iid])
        c = self.countries[p["country_id"]]
        return ("country", c["id"], c["name"], self.country_path[c["id"]], self.by_country[c["id"]])

    def city_ports(self, cid):
        """A city's locations, without the row that stands for the town itself."""
        return [p for p in self.by_city[cid] if p["id"] not in self.town_rows]

    def city_of(self, p):
        return self.cities[p["city_id"]] if p.get("city_id") in self.city_path else None

    def canonical_for_port(self, p):
        kind, _id, name, path, siblings = self.port_parent(p)
        if len(siblings) == 1 and norm(p["name"]) == norm(name):
            return path
        return None

    def link_path(self, p, here=None):
        """Where a link to a port goes: a port merged into its island or country page (canonical_for_port,
        e.g. Phuket port into Phuket) is linked by that page, so links agree with the canonical (20 Dec 2026),
        except on that page itself, whose list still leads to the port's own page."""
        c = self.canonical_for_port(p)
        return c if c and c != here else self.port_path[p["id"]]

    # ---- supply information: products, delivery methods, tax status (and tax guidance text)
    # Precedence: port > island > cruising area > country. A blank value is inherited from the next level.
    @staticmethod
    def _filled(entity, field):
        if not entity:
            return None
        val = entity.get(field)
        if isinstance(val, str):
            return val if val.strip() else None
        return val if val else None

    def fallback(self, country):
        """A country can inherit from another (countries.fallback_country_id), e.g. Monaco from France."""
        return self.countries.get((country or {}).get("fallback_country_id"))

    def chain_for_port(self, p):
        c = self.countries.get(p["country_id"])
        return [p, self.islands.get(p.get("island_id")), self.areas.get(p.get("local_region_id")), c, self.fallback(c)]

    def resolve(self, chain, field):
        for e in chain:
            v = self._filled(e, field)
            if v is not None:
                return v
        return None

    def supply_for_port(self, p):
        chain = self.chain_for_port(p)
        out = {f: self.resolve(chain, f) for f in SUPPLY_FIELDS}
        prods = list(out["product_ids"] or [])
        for e in chain[1:]:                           # island, cruising area, country, fallback country
            for pid in (e or {}).get("product_ids") or []:
                if pid in self.cascade_ids and pid not in prods:
                    prods.append(pid)
        out["product_ids"] = prods or None
        return out

    def supply_for_group(self, entity, parent_country, ports):
        """Island, cruising area or country page: its own entry, else its country's,
        plus anything that applies at the locations within it."""
        out = {}
        # An island whose locations all sit in one cruising area inherits from that area first
        # (island > cruising area > country), e.g. Tenerife takes the Canary Islands' tax status.
        area_ids = {p.get("local_region_id") for p in ports}
        area = self.areas.get(next(iter(area_ids))) if len(area_ids) == 1 and entity is not parent_country \
            and entity not in self.areas.values() else None
        for f in SUPPLY_FIELDS:
            v = self._filled(entity, f)
            if v is None and area is not None:
                v = self._filled(area, f)
            if v is None and parent_country is not None:
                v = self._filled(parent_country, f)
            if v is None and parent_country is not None:
                v = self._filled(self.fallback(parent_country), f)
            if f != "tax_guidance":
                # Also show anything set at the locations within the page (e.g. St Maarten is
                # pipeline, but Dock Maarten also has road tanker), so the page lists all of it.
                merged = list(v or [])
                for p in ports:
                    for item in self.supply_for_port(p)[f] or []:
                        if item not in merged:
                            merged.append(item)
                v = merged or None
            out[f] = v
        return out

    def product_names(self, ids):
        names = []
        for pid in ids or []:
            prod = self.products.get(pid)
            if not prod:
                continue
            if not prod.get("public_visible") and prod.get("canonical_id"):
                prod = self.products.get(prod["canonical_id"], prod)
            n = prod.get("public_name")
            if n and n not in names:
                names.append(n)
        return names

    def nearest(self, p, n=6, within=None):
        pool = within if within is not None else self.ports
        others = [(nm_between(p, q), q) for q in pool if q["id"] != p["id"]
                  and q.get("latitude") is not None and p.get("latitude") is not None]
        others.sort(key=lambda t: t[0])
        out, seen = [], set()
        for d, q in others:
            if (q["name"].lower(), round(d)) in seen:
                continue
            seen.add((q["name"].lower(), round(d)))
            out.append((d, q))
            if len(out) == n:
                break
        return out

    def hubs_near(self, places, n=3):
        hubs = [q for q in self.ports if q.get("transit_hub")]
        if not places or not hubs:
            return []
        lat = sum(p["latitude"] for p in places) / len(places)
        lon = sum(p["longitude"] for p in places) / len(places)
        centre = {"latitude": lat, "longitude": lon}
        ids = {p["id"] for p in places}
        ranked = sorted(((nm_between(centre, h), h) for h in hubs if h["id"] not in ids), key=lambda t: t[0])
        return ranked[:n]


# ---------------------------------------------------------------- rendering

def unrepeat_h2(doc):
    """A section heading in the location text that repeats the page heading ("Yacht fuel in Messina"
    twice) becomes "Superyacht bunkering in Messina" (or "Fuel delivery in Messina" if the page
    already has that heading): a second search phrase instead of a repeat (pre-launch list B6)."""
    m = re.search(r"<h1[^>]*>(.*?)</h1>", doc, re.S)
    if not m:
        return doc
    h1 = re.sub(r"<[^>]+>", "", m.group(1)).strip()
    if not h1.startswith("Yacht fuel "):
        return doc
    rest = h1[len("Yacht fuel "):]
    h2s = {re.sub(r"<[^>]+>", "", t).strip().lower() for t in re.findall(r"<h2[^>]*>(.*?)</h2>", doc, re.S)}
    new = next((c for c in (f"Superyacht bunkering {rest}", f"Fuel delivery {rest}") if c.lower() not in h2s), None)
    if not new:
        return doc
    return re.sub(r"(<h2[^>]*>)\s*" + re.escape(h1) + r"\s*(</h2>)", lambda g: g.group(1) + new + g.group(2), doc, count=1)


def page(path, title, desc, body, crumbs, canonical=None, extra_ld=None, hero="", kind=None, body_attrs=""):
    """hero: the map banner under the site header (see hero_block); it carries the breadcrumbs.
    kind: Country, Island, Cruising area or the port's location type; the page is then tagged
    for the call-to-action module (assets/js/cta.js), which records the visit for enquiries."""
    depth = path.count("/") + 1          # every page is yacht-fuel/<path>index.html
    prefix = "../" * depth
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": name,
         **({"item": SITE_URL + "yacht-fuel/" + href} if href is not None else {})}
        for i, (name, href) in enumerate(crumbs)]}]
    if extra_ld:
        ld.append(extra_ld)
    shown = crumbs[:-1] if hero and len(crumbs) > 1 and "loc-hero-card" in hero else crumbs
    crumb_html = " &rsaquo; ".join(
        f'<a href="{prefix}yacht-fuel/{href}">{esc(name)}</a>' if href is not None and i < len(crumbs) - 1
        else f'<span aria-current="page">{esc(name)}</span>'
        for i, (name, href) in enumerate(shown))
    # Key facts (hero_block): one copy in the header card for phones, one at the top of the side
    # column for wide screens (site.css .loc-facts-narrow / .loc-facts-wide).
    wide = re.search(r"<!--facts-->(.*?)<!--/facts-->", hero or "", re.S)
    if wide:
        hero = hero.replace(wide.group(0), "")
        if '<aside class="loc-side">' in body:
            body = body.replace('<aside class="loc-side">', '<aside class="loc-side">\n' + wide.group(1), 1)
        else:                                          # no side column: the card's copy shows on every screen
            hero = hero.replace("loc-facts loc-facts-narrow", "loc-facts")
    # every page names its own address as canonical; a port page that stands for its parent names the parent
    canon = ""      # the canonical link comes from head(): the page's own address, or its parent's
    if kind:
        tag = {"name": crumbs[-1][0], "parents": ", ".join(n for n, _ in reversed(crumbs[1:-1])), "kind": kind}
        canon += f'\n  <meta name="rf-location" content="{esc(json.dumps(tag, ensure_ascii=False), quote=True)}">'
    photo_m = re.search(r'src="(?:\{P\}|(?:\.\./)*)(assets/img/(?:locations|own)/[^"?]+)', body + (hero or ""))
    photo = photo_m.group(1) if photo_m else None    # the page's own photo for link previews (B2)
    doc = f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
{head(prefix, esc(title), esc(desc), "yacht-fuel/" + (canonical if canonical is not None else path), image=photo)}{canon}
  <script type="application/ld+json">{json.dumps(ld if len(ld) > 1 else ld[0], ensure_ascii=False)}</script>
</head>
<body{body_attrs}>
{header(prefix, NAV_CURRENT)}
{hero.replace("{CRUMBS}", crumb_html).replace("{P}", prefix) if hero else ""}  <main class="loc{' with-hero' if hero else ''}"{'' if hero else ' id="main" tabindex="-1"'}>
{"" if hero else f'    <nav class="crumbs" aria-label="Breadcrumb">{crumb_html}</nav>'}
{body.replace("{P}", prefix)}
  </main>
{footer(prefix)}
</body>
</html>
"""
    doc = unrepeat_h2(doc)
    out = OUT / path / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(relink(doc, f"yacht-fuel/{path}index.html"), encoding="utf-8")   # page addresses (B3)


def link(path, text):
    return f'<a href="{{P}}yacht-fuel/{path}">{esc(text)}</a>'


def port_row(site, p, show_place=False, in_city=False, here=None):
    pin = PIN.get(p["location_type"], PIN["Port"])
    hub = ' <span class="hub-badge">Transit hub</span>' if p.get("transit_hub") else ""
    place = ""
    if show_place:
        bits = [p.get("city")] if p.get("city") and norm(p["city"]) != norm(p["name"]) else []
        place = f'<span class="loc-where">{esc(", ".join(bits))}</span>' if bits else ""
    elif p.get("city") and norm(p["city"]) != norm(p["name"]) and not in_city:
        place = f'<span class="loc-where">{esc(p["city"])}</span>'
    if p["id"] in site.town_rows:
        city = site.cities[site.town_rows[p["id"]]]
        n = len(site.city_ports(city["id"]))
        return (f'<li><img src="{{P}}brand/03_Brand_pack/map-pins/{pin}" alt="" width="18" height="24">'
                f'{link(site.port_path[p["id"]], city["name"])}{hub}'
                f'<span class="loc-type">City</span><span class="loc-where">{plural(n, "location")}</span></li>')
    return (f'<li><img src="{{P}}brand/03_Brand_pack/map-pins/{pin}" alt="" width="18" height="24">'
            f'{link(site.link_path(p, here), p["name"])}{hub}'
            f'<span class="loc-type">{esc(p["location_type"])}</span>{place}</li>')


def type_summary(ports):
    counts = defaultdict(int)
    for p in ports:
        counts[p["location_type"]] += 1
    order = ["Port", "Marina", "Fuel Dock", "Shipyard", "Anchorage"]
    return join_words(plural(counts[t], t.lower(), TYPE_PLURAL[t]) for t in order if counts[t])


DELIVERY_LABEL = {"Truck": "Road tanker", "Barge": "Bunker barge", "Pipe": "Pipeline"}


def supply_rows(site, sup):
    """(label, [items]) for products, delivery methods and tax status."""
    rows = []
    prods = site.product_names(sup.get("product_ids"))
    if prods:
        rows.append(("Products available", prods))
    methods = [DELIVERY_LABEL.get(m, m) for m in (sup.get("delivery_methods") or [])]
    if methods:
        rows.append(("Delivery methods", methods))
    taxes = [sentence_case(t) for t in (sup.get("tax_types") or [])]
    if taxes:
        rows.append(("Tax status", taxes))
    return rows


def sentence_case(text):
    """'Duty and VAT Paid' -> 'Duty and VAT paid': labels in sentence case like the rest of the site (K11, 20 Dec 2026).
    Words in capitals (VAT) stay as they are."""
    words = text.split()
    return " ".join(words[:1] + [w if len(w) > 1 and w.isupper() else w.lower() for w in words[1:]])


def sname(entity):
    """The name used in titles, headings and search descriptions: seo_name if set (e.g. 'St Maarten (SXM)')."""
    return (entity.get("seo_name") or "").strip() or entity["name"]


THE_RE = re.compile(r"^(United |USA|Isle of |Netherlands|Bahamas|Maldives|Philippines|Seychelles|Gambia|Caribbean Netherlands)"
                    r"|(Islands|Isles|Emirates|Republic|Antilles)$")


def the_name(name):
    """'the United Kingdom', 'the Bahamas', 'the British Virgin Islands (BVI)'; 'St Vincent and the Grenadines' unchanged."""
    base = re.sub(r"\s*\(.*\)$", "", name)
    if re.match(r"^(St |Saint |the )", base, re.I) or not THE_RE.search(base):
        return name
    return "the " + name


def kind_label(text):
    """Small label above the heading saying what the page is: 'Island in Greece', 'Port on Mykonos, Greece'."""
    return f'    <p class="loc-kind">{esc(text)}</p>'


def short_products(site, ids):
    """Short product names (MGO, AGO, ULSD) for titles and descriptions."""
    out = []
    for pid in ids or []:
        prod = site.products.get(pid)
        if not prod:
            continue
        if not prod.get("public_visible") and prod.get("canonical_id"):
            prod = site.products.get(prod["canonical_id"], prod)
        if not prod.get("public_visible"):
            continue
        if prod.get("category", "Fuel") != "Fuel":
            continue                                      # titles and descriptions name fuels only (not e.g. Shell Oils)
        pub = prod.get("public_name") or ""
        m = re.search(r"\(([A-Z][A-Za-z0-9-]*)", pub)   # "Marine gas oil (MGO)" -> MGO
        n = m.group(1) if m else (prod.get("short_name") or pub)
        if n and n not in out:
            out.append(n)
    return out


def tax_phrase(sup):
    """'duty-free' / 'tax-free' when any tax status offers it, for search snippets."""
    for t in sup.get("tax_types") or []:
        tl = t.lower()
        if "duty free" in tl or "duty and vat free" in tl:
            return "duty-free"
        if "tax free" in tl:
            return "tax-free"
    for t in sup.get("tax_types") or []:
        if "vat free" in t.lower():
            return "VAT-free"
    return ""


DESC_FIT = 160     # Google cuts descriptions at about 155-160 characters (pre-launch list B10)
AVIATION = re.compile(r"^(Jet|Avgas)", re.I)   # delivered and taxed differently from the main engine fuel


def tidy_list(text):
    """Drop a repeated part from a comma-separated place: 'Galway, Ireland, Ireland' -> 'Galway, Ireland',
    'Road Town, Tortola, Tortola, British Virgin Islands (BVI)' -> one Tortola (sweep, 19 Dec 2026)."""
    if " | " in text:                         # a title: tidy each part between the bars
        return " | ".join(tidy_list(t) for t in text.split(" | "))
    seen, out = set(), []
    for part in text.split(", "):
        k = part.strip().lower()
        if k and k not in seen:
            seen.add(k)
            out.append(part)
    return ", ".join(out)


def seo_desc(site, sup, name, n_ports=None, in_phrase=None):
    """Meta description that works in the main search phrasings: yacht fuel, superyacht fuel,
    yacht bunkers / bunkering, marine diesel, and duty-free or tax-free fuel where it applies.
    The tax status and delivery methods describe the main engine fuel (location page brief), so
    aviation fuel is named apart from them, and other products (lubricants) not at all."""
    prods = short_products(site, sup.get("product_ids"))
    main = [p for p in prods if not AVIATION.match(p)]
    air = [p for p in prods if AVIATION.match(p)]
    methods = [DELIVERY_LABEL.get(m, m).lower() for m in (sup.get("delivery_methods") or [])]
    tax = tax_phrase(sup)
    what = join_words(main) if main else "marine gas oil and diesel"
    first = f"Yacht fuel and superyacht bunkers {tidy_list(in_phrase or 'in ' + the_name(name))}"
    first += f": {tax} {what}" if tax else f": {what}"
    if methods:
        first += " by " + join_words(methods)
    also = f"; {join_words(air)} also available" if air else ""
    where = f" at {plural(n_ports, 'location')}" if n_ports and n_ports > 1 else ""
    return fit_desc([
        f"{first}{also}. Revolution Fuel arranges yacht bunkering and refuelling{where}, with clear prices and delivery details.",
        f"{first}{also}. Revolution Fuel arranges yacht bunkering{where}, with clear prices.",
        f"{first}{also}. Prices and delivery from Revolution Fuel.",
        f"{first}. Prices and delivery from Revolution Fuel.",
        f"{first}."])


def fit_desc(candidates):
    return next((d for d in candidates if len(d) <= DESC_FIT), min(candidates, key=len))


TITLE_FIT = 65     # Google shows about the first 60 characters of a title (pre-launch list B8)


def fit_title(candidates):
    """The first title that fits TITLE_FIT characters, or the shortest if none does."""
    return next((t for t in candidates if len(t) <= TITLE_FIT), min(candidates, key=len))


def seo_title(name, sup=None):
    tax = tax_phrase(sup or {})
    tax_cap = tax[0].upper() + tax[1:] if tax else ""
    return fit_title([t for t in (
        f"Yacht Fuel {name} | {tax_cap + ' ' if tax else ''}Superyacht Fuel Bunkers | Revolution Fuel",
        f"Yacht Fuel {name} | {tax_cap} Fuel Bunkers | Revolution Fuel" if tax else None,
        f"Yacht Fuel {name} | Revolution Fuel",
        f"Yacht Fuel {name}") if t])


# Products in the key facts: a short label on the chip, the full name (without the abbreviation) when
# hovered, and a link to the product's specifications, or to its section of the products page where it
# has none (John, 17 Dec 2026). Keyed by products.public_name; others show their full public name.
PRODUCT_CHIPS = {
    "Marine gas oil (MGO)": ("MGO", "Marine gas oil", "tools/mgo-specifications.html"),
    "Ultra-low sulphur diesel (ULSD)": ("ULSD", "Ultra-low sulphur diesel", "tools/ulsd-specifications.html"),
    "Automotive gas oil (AGO EN 590)": ("AGO EN 590", "Automotive gas oil", "tools/ago-en590-specifications.html"),
    "Automotive diesel oil (ADO)": ("ADO", "Automotive diesel oil", "products.html#fuels"),
    "Jet A-1": ("Jet A-1", "Jet A-1 aviation fuel", "products.html#aviation"),
    "Shell Oils": ("Shell Oils", "Shell lubricants", "products.html#lubricants"),
}


# Delivery methods and tax statuses link to their section of the Yacht Fuel Guide (K14, 20 Dec 2026), the way the
# product chips link to their specifications. Keyed by the label as shown (DELIVERY_LABEL, sentence_case);
# "Government set prices" has no section of its own, so it stays plain.
GUIDE_DELIVERY = "guide/07-worldwide-yacht-bunkering.html"
GUIDE_TAX = "guide/06-yacht-fuel-taxes-duties-and-exemptions-worldwide.html"
_RELIEF = (GUIDE_TAX + "#61-vessel-classification-and-duty-free-eligibility",
           "Who can buy duty-free or VAT-free fuel: Yacht Fuel Guide, section 6.1")
_PAID = (GUIDE_TAX, "How fuel duty and VAT apply to yachts: Yacht Fuel Guide, chapter 6")
GUIDE_CHIPS = {
    "Road tanker": (GUIDE_DELIVERY + "#road-tanker", "Deliveries by road tanker: Yacht Fuel Guide, section 7.2"),
    "Bunker barge": (GUIDE_DELIVERY + "#bunker-barge", "Deliveries by bunker barge: Yacht Fuel Guide, section 7.2"),
    "Pipeline": (GUIDE_DELIVERY + "#fuel-dock-or-pipeline", "Deliveries by pipeline or at a fuel dock: Yacht Fuel Guide, section 7.2"),
    "Duty free": _RELIEF, "Tax free": _RELIEF, "Duty and VAT free": _RELIEF,
    "Duty paid and VAT free": _RELIEF, "Duty free and VAT paid": _RELIEF,
    "Duty paid": _PAID, "Duty and VAT paid": _PAID, "Tax paid": _PAID,
}


def chips(items):
    def chip(x):
        if x in PRODUCT_CHIPS:
            short, full, href = PRODUCT_CHIPS[x]
            return (f'<li><a class="chip-link" href="{{P}}{href}" title="{esc(full, quote=True)}">'
                    f'{esc(short)}</a></li>')
        if x in GUIDE_CHIPS:
            href, title = GUIDE_CHIPS[x]
            return f'<li><a class="chip-link" href="{{P}}{href}" title="{esc(title, quote=True)}">{esc(x)}</a></li>'
        return f"<li>{esc(x)}</li>"
    return '<ul class="chips">' + "".join(chip(x) for x in items) + "</ul>"


def supply_box(site, sup):
    """Products, delivery methods and tax status. The tax guidance text is deliberately not shown."""
    rows = supply_rows(site, sup)
    if not rows:
        return ""
    body = "".join(f'<div><dt>{k}</dt><dd>{chips(v)}</dd></div>' for k, v in rows)
    return f'    <dl class="supply">{body}</dl>'


def md(text, prefix_links=True):
    """Small Markdown subset for editorial text: paragraphs, ## / ### headings, - lists,
    **bold**, *italic* and [links](url). Relative links are treated as site paths."""
    def inline(t):
        # Curly apostrophes, as on the hand-built pages (pre-launch list C9): "Grenada’s", "yachts’"
        t = "".join(part if part.startswith("](") else
                    re.sub(r"(?<=\w)'(?=\w)|(?<=s)'(?=[\s.,;:)]|$)", "\u2019", part)
                    for part in re.split(r"(\]\([^)\s]+\))", t))      # not inside link addresses
        t = esc(t)
        t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
        t = re.sub(r"(?<!\*)\*(?!\s)(.+?)(?<!\s)\*", r"<em>\1</em>", t)

        def lnk(m):
            label, url = m.group(1), m.group(2)
            if not re.match(r"(https?:|mailto:|tel:)", url):
                url = "{P}" + url.lstrip("/")
            ext = ' rel="noopener" target="_blank"' if url.startswith("http") else ""
            return f'<a href="{url}"{ext}>{label}</a>'
        return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lnk, t)

    out, para, items = [], [], []

    def flush():
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para.clear()
        if items:
            out.append("<ul>" + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>")
            items.clear()
    for line in (text or "").replace("\r", "").split("\n"):
        st = line.strip()
        if not st:
            flush()
        elif st.startswith("### "):
            flush(); out.append(f"<h3>{inline(st[4:])}</h3>")
        elif st.startswith("## "):
            flush(); out.append(f"<h2>{inline(st[3:])}</h2>")
        elif st.startswith(("- ", "* ")):
            if para:
                flush()
            items.append(st[2:])
        else:
            if items:
                flush()
            para.append(st)
    flush()
    return "\n".join(out)


def reviewed(entity):
    d = entity.get("text_reviewed_at")
    if not d:
        return ""
    try:
        when = datetime.date.fromisoformat(str(d)[:10]).strftime("%B %Y")
    except ValueError:
        return ""
    return f'<p class="reviewed">Information reviewed {when}.</p>'


PHOTO_DIR = ROOT / "assets" / "img" / "locations"
OWN_PHOTO_DIR = ROOT / "assets" / "img" / "own"
COMMONS_UA = "RevolutionFuelWebsite/1.0 (https://revolutionfuel.github.io/website/)"
USED_PHOTOS = set()


_last_commons = [0.0]


def commons_get(src):
    """Download from Wikimedia Commons politely: at most one request a second, and wait and retry when
    Commons says we are going too fast (HTTP 429), as it does when many new photos arrive at once."""
    for attempt in range(5):
        wait = _last_commons[0] + 1.0 - time.time()
        if wait > 0:
            time.sleep(wait)
        _last_commons[0] = time.time()
        try:
            req = urllib.request.Request(src, headers={"User-Agent": COMMONS_UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503) or attempt == 4:
                raise
            delay = e.headers.get("Retry-After")
            time.sleep(min(int(delay) if delay and delay.isdigit() else 10 * (attempt + 1), 60))


def local_photo(p):
    """The location's photo as a file in assets/img/locations/, downloaded once (1600 px wide) from
    Wikimedia Commons. Returns the path relative to the site root, or None."""
    url = (p.get("photo_file_url") or "").strip()
    if not url or not p.get("photo_public", True):
        return None
    if url.startswith("own:"):                      # Revolution Fuel's own photo, kept in assets/img/own/
        f = OWN_PHOTO_DIR / url[4:].strip()
        return f.relative_to(ROOT).as_posix() if f.is_file() else None
    name = urllib.parse.unquote(url.split("?")[0].rsplit("/", 1)[-1])
    dest = PHOTO_DIR / f"{p['slug']}-{hashlib.sha1(url.encode()).hexdigest()[:8]}.jpg"
    if not dest.exists():
        src = "https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(name) + "?width=1600"
        try:
            data = commons_get(src)
            if len(data) < 10000:
                return None
            PHOTO_DIR.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
        except Exception as e:                       # noqa: BLE001  (offline build: no photo this time)
            print(f"Photo not downloaded for {p['name']}: {e}")
            return None
    USED_PHOTOS.add(dest.name)
    return dest.relative_to(ROOT).as_posix()


def remove_unused_photos():
    """Photos replaced or switched off in the database are deleted from assets/img/locations/."""
    if PHOTO_DIR.exists():
        for f in PHOTO_DIR.glob("*.jpg"):
            if f.name not in USED_PHOTOS:
                f.unlink()


def photo_block(p, alt):
    rel = local_photo(p)
    if not rel:
        return ""
    alt = tidy_list(alt)                      # "Cruise Pier, Bodrum, Bodrum, Turkey" -> one Bodrum
    if (p.get("photo_file_url") or "").startswith("own:"):
        return (f'    <figure class="loc-photo"><img src="{{P}}{rel}" alt="{esc(alt, quote=True)}" loading="lazy" width="1600">'
                f'<figcaption>Photo: {esc(p.get("photo_credit") or "Revolution Fuel")}</figcaption></figure>')
    credit = esc(p.get("photo_credit") or "Unknown author")
    lic = esc(p.get("photo_licence") or "")
    lic_url = re.sub(r"^http://creativecommons\.org/", "https://creativecommons.org/", p.get("photo_licence_url") or "")   # Commons gives some as http://
    lic_html = f'<a href="{esc(lic_url, quote=True)}" rel="license noopener">{lic}</a>' if lic_url else lic
    page = p.get("photo_page_url")
    via = f'<a href="{esc(page, quote=True)}" rel="noopener">Wikimedia Commons</a>' if page else "Wikimedia Commons"
    return (f'    <figure class="loc-photo"><img src="{{P}}{rel}" alt="{esc(alt, quote=True)}" loading="lazy" width="1600">'
            f'<figcaption>Photo: {credit}, {lic_html}, via {via}</figcaption></figure>')


def links_block(site, p):
    """Official website and, where marked public, the contact details. Fuel docks are never linked."""
    bits = []
    web = (p.get("website_url") or "").strip()
    if web and p.get("website_public", True) and p.get("location_type") != "Fuel Dock":
        host = re.sub(r"^www\.", "", urllib.parse.urlparse(web).netloc) or web
        bits.append(f'Official website: <a href="{esc(web, quote=True)}" rel="noopener" target="_blank">{esc(host)}</a>')
    con = site.contacts.get(p["id"]) if p.get("location_type") != "Fuel Dock" else None
    if con and con.get("phone"):
        bits.append(f'Tel: <a href="tel:{esc(re.sub(r"[^0-9+]", "", con["phone"]), quote=True)}">{esc(con["phone"])}</a>')
    if con and con.get("email"):
        bits.append(f'Email: <a href="mailto:{esc(con["email"], quote=True)}">{esc(con["email"])}</a>')
    return f'    <p class="loc-links">{" &middot; ".join(bits)}</p>' if bits else ""


def intro_block(entity, fallback_html):
    """Opening section: the entry's own text if written, otherwise the generated summary."""
    if (entity.get("intro_text") or "").strip():
        return f'    <div class="intro-text lead">{md(entity["intro_text"])}</div>'
    return fallback_html


def guide_block(entity):
    if not (entity.get("guide_text") or "").strip():
        return ""
    return f'    <section class="loc-section guide-text">{md(entity["guide_text"])}{reviewed(entity)}</section>'


def visitor_block(entity):
    if not (entity.get("visitor_text") or "").strip():
        return ""
    return f'    <section class="loc-section visitor-text">{md(entity["visitor_text"])}</section>'


def columns(cta, lead, side, body, end):
    """Page body under the map: the call to action first, full width; then two columns on wide screens:
    the text on the left, and on the right, in a narrower column, the photo and the lists (the page's
    fuelling locations, nearby locations, nearest transit hubs, links up). Every location page follows this
    (site.css .loc-cols). One column on phones (lead, then the side column, then the rest); then the
    closing call to action."""
    lead, side, body = [x for x in lead if x], [x for x in side if x], [x for x in body if x]
    # One link to the Yacht Fuel Guide on every location page (19 Dec 2026, John): tells search engines which
    # page is the site's authority on "yacht fuel".
    guide = '    <p class="loc-more loc-guide">Learn more about yacht fuel in our <a href="{P}guide/">Yacht Fuel Guide</a>.</p>'
    if not side:
        return [cta, *lead, *body, guide, end]
    side = [*side, guide]
    return [cta, '    <div class="loc-cols">', '    <div class="loc-lead">', *lead, '    </div>',
            '    <aside class="loc-side">', *side, '    </aside>',
            '    <div class="loc-body">', *body, '    </div>', '    </div>', end]


def end_actions(entity, where, dest=None):
    """Second call to action at the foot of the page, only when the page is long enough to need it."""
    long = any((entity.get(k) or "").strip() for k in ("guide_text", "visitor_text"))
    return actions(where, True, dest) if long else ""


def plan_href(dest):
    """The voyage planner, with the place filled in as the destination when there is one (K13, 20 Dec 2026).
    dest is written as the planner lists it: 'Club de Mar, Spain', 'Spain (country)', or an island's name."""
    return "{P}tools/fuel-calculator.html" + (f"?to={urllib.parse.quote(dest)}" if dest else "")


def actions(where, end=False, dest=None):
    """Call-to-action panel (site-wide module: the enquiry form records which page it was opened from).
    where: the place as it reads in a sentence, with its preposition: 'in the Bahamas', 'on the French Riviera',
    'at Genova Marina' (19 Dec 2026: it read 'Need fuel in French Riviera?')."""
    if end:
        return f"""    <section class="cta-panel cta-end">
      <p class="cta-title">Arranging fuel {esc(where)}?</p>
      <div class="btn-row">
        <a class="btn btn-gold" href="{ENQUIRY}">Make a fuel enquiry</a>
        <a class="btn btn-outline" href="{plan_href(dest)}">Plan a passage</a>
      </div>
    </section>"""
    return f"""    <section class="cta-panel">
      <div>
        <p class="cta-title">Need fuel {esc(where)}?</p>
        <p>Tell us the yacht, the dates and roughly how much, and we will come back with prices and delivery options.</p>
      </div>
      <div class="btn-row">
        <a class="btn btn-gold" href="{ENQUIRY}">Make a fuel enquiry</a>
        <a class="btn btn-outline" href="{plan_href(dest)}">Plan a passage</a>
      </div>
    </section>"""


def hubs_block(site, places, title="Nearest transit hubs", here=None):
    near = site.hubs_near(places)
    if not near:
        return ""
    items = "".join(f'<li>{link(site.link_path(h, here), h["name"])} <span class="loc-dist">{nm_text(d)}</span></li>'
                    for d, h in near)
    return f'    <section class="loc-section"><h2>{title}</h2><ul class="loc-list compact">{items}</ul></section>\n'


# ---------------------------------------------------------------- maps

TYPE_ORDER = ["Port", "Marina", "Anchorage", "Shipyard", "Fuel Dock"]
MAP_DATA = "map-data.json"
PIN_DIR = "{P}brand/03_Brand_pack/map-pins/"


def map_data(site):
    """Every location with a position, for the maps on the location pages (assets/js/location-map.js).
    Each location lists the pages it belongs to (its country, island and cruising area pages),
    so a country, island or area map can tell its own locations from the rest."""
    keys, key_index = [], {}

    def key(path):
        if path not in key_index:
            key_index[path] = len(keys)
            keys.append(path)
        return key_index[path]

    rows = []
    for p in site.ports:
        if p.get("latitude") is None or p.get("longitude") is None:
            continue
        groups = {site.country_path[p["country_id"]]}
        iid = p.get("island_id")
        if iid in site.island_path:
            groups.add(site.island_path[iid])
        if p.get("local_region_id") in site.area_path:
            groups.add(site.area_path[p["local_region_id"]])
        if p.get("city_id") in site.city_path:
            groups.add(site.city_path[p["city_id"]])
        isl = site.islands[iid]["name"] if iid and iid not in site.merged_island else None
        c = site.countries[p["country_id"]]["name"]
        state = site.areas[p["local_region_id"]]["name"] if p.get("local_region_id") in site.state_areas else None
        city = site.city_of(p)
        town = city["name"] if city and p["id"] not in site.town_rows else None
        place = ", ".join(x for x in (town or isl, state or c) if x and norm(x) != norm(p["name"])) or c
        t = p["location_type"] if p["location_type"] in TYPE_ORDER else "Port"
        rows.append([p["name"], round(float(p["latitude"]), 5), round(float(p["longitude"]), 5),
                     TYPE_ORDER.index(t), 1 if p.get("transit_hub") else 0, site.port_path[p["id"]], place,
                     sorted(key(g) for g in groups)])
    return json.dumps({"t": TYPE_ORDER, "k": keys, "p": rows}, ensure_ascii=False, separators=(",", ":"))


PLACES = "places.json"


def places_data(site):
    """Every public location with its country and island, for the voyage planner's From/To lists and the
    enquiry form's location suggestions (assets/js/places.js), so neither has to ask the database from each
    visitor's browser (K6, 20 Dec 2026). Database names and aliases, as the planner used before.
    {"t": types, "c": [[country, [aliases]]], "i": [[island, country index, [aliases]]],
     "p": [[name, lat, lon, type index, hub, country index, island index or -1]]}"""
    cidx, iidx, countries, islands, rows = {}, {}, [], [], []
    for p in sorted(site.ports, key=lambda p: p["name"]):
        if p.get("latitude") is None or p.get("longitude") is None:
            continue
        cid = p["country_id"]
        if cid not in cidx:
            cidx[cid] = len(countries)
            countries.append([site.countries[cid]["name"], list(site.countries[cid].get("aliases") or [])])
        ii, iid = -1, p.get("island_id")
        if iid and iid in site.islands:
            if iid not in iidx:
                iidx[iid] = len(islands)
                islands.append([site.islands[iid]["name"], cidx[cid], list(site.islands[iid].get("aliases") or [])])
            ii = iidx[iid]
        t = p["location_type"] if p["location_type"] in TYPE_ORDER else "Port"
        rows.append([p["name"], round(float(p["latitude"]), 5), round(float(p["longitude"]), 5),
                     TYPE_ORDER.index(t), 1 if p.get("transit_hub") else 0, cidx[cid], ii])
    return json.dumps({"t": TYPE_ORDER, "c": countries, "i": islands, "p": rows}, ensure_ascii=False, separators=(",", ":"))


def map_key_item(file, label, cls, short=None):
    """short: a shorter label for phones."""
    text = f'<span class="k-long">{label}</span><span class="k-short">{short}</span>' if short else label
    # the pin's own size, so the browser keeps its space before it loads (site.css sets the height, width: auto)
    w, h = _pin_size(file)
    return f'<li><img class="{cls}" src="{PIN_DIR}{file}" alt="" width="{w}" height="{h}">{text}</li>'


_PIN_SIZES = {}
def _pin_size(file):
    if file not in _PIN_SIZES:
        svg = (Path(__file__).resolve().parent.parent / "brand/03_Brand_pack/map-pins" / file).read_text(encoding="utf-8")[:400]
        m = re.search(r'<svg[^>]*\swidth="([\d.]+)"[^>]*\sheight="([\d.]+)"', svg)
        _PIN_SIZES[file] = (m.group(1), m.group(2)) if m else ("48", "62")
    return _PIN_SIZES[file]


def hero_block(focus, key, label, kind, title, facts, key_items, data_version, note="", pin=None):
    """The page header: a full-width map (drawn by assets/js/location-map.js) with its key over the top
    left, and a white card overlapping the map's bottom edge with the breadcrumbs, what the place is,
    the heading (with the location's own pin on port pages) and a line about it.
    The key facts go in the card on phones and at the top of the side column on wide screens (page())."""
    cfg = esc(json.dumps({"focus": focus, "key": key}), quote=True)
    rows = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in facts)
    facts_html = f'<dl class="loc-facts-list">{rows}</dl>' if rows else ""
    pin_html = f'<img class="loc-h1-pin" src="{PIN_DIR}{pin}" alt="" width="30" height="39">' if pin else ""
    # the card comes before the map's (empty) box in the code, so search engines read the heading first; CSS shows the map first
    return (f'  <section id="main" tabindex="-1" class="loc-hero loc-hero-card" aria-label="{esc(label, quote=True)}">\n'
            f'    <div class="loc-hero-inner">\n'
            f'      <div class="loc-card">\n'
            f'        <nav class="crumbs" aria-label="Breadcrumb">{{CRUMBS}}</nav>\n'
            f'        <p class="loc-kind">{esc(kind)}</p>\n'
            f'        <h1>{pin_html}<span>{esc(title)}</span></h1>\n'
            f'        <div class="loc-rule" aria-hidden="true"></div>\n'
            + (f'        <p class="loc-note">{note}</p>\n' if note else "")
            + (f'        <div class="loc-facts loc-facts-narrow">{facts_html}</div>\n' if facts_html else "")
            + f'      </div>\n'
            f'    </div>\n'
            + (f'    <ul class="map-key">{"".join(key_items)}</ul>\n' if key_items else "")
            + f'    <div class="loc-map" data-map="{cfg}" data-src="{{P}}yacht-fuel/{MAP_DATA}{data_version}"></div>\n'
            f'    <script type="module" src="{{P}}assets/js/location-map.js{v("assets/js/location-map.js")}"></script>\n'
            + (f'<!--facts-->    <section class="loc-facts loc-facts-wide" aria-label="Key details">{facts_html}</section>\n<!--/facts-->'
               if facts_html else "")
            + f'  </section>\n')


def supply_facts(site, sup):
    return [(k, chips(val)) for k, val in supply_rows(site, sup)]


def aka(entity):
    """'Also known as Genova', from the entity's aliases."""
    names = [a for a in (entity.get("aliases") or []) if a and norm(a) != norm(entity["name"])
             and norm(a) != norm(entity.get("seo_name") or "")]
    return f"Also known as {esc(join_words(names))}." if names else ""


def group_hero(site, key, kind, title, phrase, ports, sup, data_version, note=""):
    """Country, island and cruising area pages. phrase: where the page is about, as it reads in a
    sentence ('in Greece', 'on the French Riviera')."""
    items = [map_key_item("pin-port.svg", f"Fuelling locations {esc(phrase)}", "k-pin", "Locations")]
    if any(p.get("transit_hub") for p in ports):
        items.append(map_key_item("pin-hub-port.svg", f"Transit hubs {esc(phrase)}", "k-hub-pin", "Hubs"))
    items += [map_key_item("round-hub-other-port.svg", "Other transit hubs", "k-hub-round", "Other hubs"),
              map_key_item("round-other-port.svg", "Other fuelling locations", "k-other", "Others")]
    kind = re.split(r" (?:in|on|shared by) ", kind)[0]
    return hero_block("group", key, f"Map of yacht fuelling locations {phrase}", kind, title,
                      supply_facts(site, sup), items, data_version, note)


def port_hero(site, p, kind, title, facts, note, data_version):
    own = PIN.get(p["location_type"], PIN["Port"])
    items = [map_key_item(own, esc(p["name"]), "k-own"),
             map_key_item("round-hub-other-port.svg", "Transit hubs", "k-hub-round", "Hubs"),
             map_key_item("round-other-port.svg", "Other fuelling locations", "k-other", "Others")]
    has_map = p.get("latitude") is not None
    return hero_block("port" if has_map else "none", site.port_path[p["id"]],
                      f"Map of {p['name']} and nearby yacht fuelling locations", kind, title, facts, items if has_map else [],
                      data_version, note, pin=own)


def build(site):
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    search_index = []
    year = datetime.date.today().year
    data = map_data(site)
    (OUT / MAP_DATA).write_text(data, encoding="utf-8")
    dv = "?v=" + hashlib.sha1(data.encode("utf-8")).hexdigest()[:8]
    (OUT / PLACES).write_text(places_data(site), encoding="utf-8")   # the planner's and enquiry form's place list (K6)

    # ---- countries
    for cid, path in site.country_path.items():
        c = site.countries[cid]
        ports = site.by_country[cid]
        merged = next((iid for iid, mc in site.merged_island.items() if mc == cid), None)
        islands = sorted({p["island_id"] for p in ports if p["island_id"] and p["island_id"] in site.island_path
                          and p["island_id"] != merged}, key=lambda i: site.islands[i]["name"])
        mainland = [p for p in ports if not p["island_id"] or p["island_id"] == merged
                    or site.islands[p["island_id"]].get("country_id") is None]
        intro = (f"Revolution Fuel arranges superyacht fuel deliveries at {plural(len(ports), 'location')} in {esc(the_name(sname(c)))}: "
                 f"{type_summary(ports)}.")
        csup = site.supply_for_group(c, c, ports)
        hero = group_hero(site, path, f"Island in {c['name']}" if cid in site.alias_merged else "Island" if merged else "Country",
                          f"Yacht fuel in {the_name(sname(c))}",
                          f"in {c['name']}", ports, csup, dv, aka(c))
        lead = [intro_block(c, f'    <p class="lead">{intro}</p>'),
                "" if (c.get("intro_text") or "").strip() else
                f'    <p>Tell us where and when the yacht needs fuel, and we will come back with the options, prices and delivery arrangements for {esc(c["name"])}.</p>',
                ]
        side = []
        if islands:
            cards = "".join(
                f'<a class="card" href="{{P}}yacht-fuel/{site.island_path[i]}"><h3>{esc(site.islands[i]["name"])}</h3>'
                f'<p>{type_summary(site.by_island[i])}</p></a>' for i in islands)
            lead.append(f'    <section class="loc-section"><h2>Yacht fuel by island</h2><div class="cards">{cards}</div></section>')
        if mainland:
            groups = defaultdict(list)
            for p in mainland:
                aid = p.get("local_region_id")
                groups[site.areas[aid]["name"] if aid in site.areas else ""].append(p)
            label = (f"Yacht fuelling locations in {esc(the_name(c['name']))}" if not islands
                     else ("Mainland" if len(groups) == 1 else "Mainland and coast"))
            parts = [f'    <section class="loc-section"><h2>{label}</h2>']
            for gname in sorted(groups, key=lambda g: (g == "", g)):
                aid = next((a for a, ap in site.area_path.items() if site.areas[a]["name"] == gname), None)
                if len(groups) > 1 and gname:
                    heading = link(site.area_path[aid], gname) if aid else esc(gname)
                    parts.append(f"      <h3>{heading}</h3>")
                elif len(groups) > 1:
                    parts.append("      <h3>Other locations</h3>")
                parts.append('      <ul class="loc-list">' + "".join(port_row(site, p, here=path) for p in groups[gname]) + "</ul>")
            parts.append("    </section>")
            side.append("\n".join(parts))
        side.append(hubs_block(site, ports, here=path))
        side.insert(0, photo_block(c, c["name"]))           # the page's own photo, when one is chosen (18 Dec 2026)
        where = "in " + the_name(c["name"])
        dest = f"{c['name']} (country)"
        body = columns(actions(where, dest=dest), lead, side, [guide_block(c), visitor_block(c)], end_actions(c, where, dest))
        tname = f"{sname(c)} ({c['name']})" if cid in site.alias_merged else sname(c)
        page(path, seo_title(tname, csup), seo_desc(site, csup, sname(c), len(ports)),
             "\n".join(b for b in body if b), [("Yacht fuel worldwide", ""), (c["name"], None)], hero=hero,
             kind="Island" if merged else "Country")
        search_index.append({"n": c["name"], "p": path, "t": "Country", **({"a": " ".join(c.get("aliases") or [])} if c.get("aliases") else {})})

    # ---- islands (not merged into their country)
    for iid, path in site.island_path.items():
        if iid in site.merged_island:
            continue
        i = site.islands[iid]
        ports = site.by_island[iid]
        countries = sorted({p["country_id"] for p in ports}, key=lambda c: site.countries[c]["name"])
        shared = i.get("country_id") is None
        cnames = join_words(site.countries[c]["name"] for c in countries)
        intro = (f"Revolution Fuel arranges superyacht fuel deliveries at {plural(len(ports), 'location')} on "
                 f"{esc(i['name'])}{' (' + esc(cnames) + ')' if shared else ''}: {type_summary(ports)}.")
        isup = site.supply_for_group(i, None if shared else site.countries.get(i["country_id"]), ports)
        # A shared island named like a country (Ireland, Saint Martin) is "the island of ..." so the two
        # pages don't compete for the same search (John, 17 Dec 2026, pre-launch list B4).
        same_as_country = shared and any(c["name"] == sname(i) for c in site.countries.values())
        h1 = f"Yacht fuel on the island of {sname(i)}" if same_as_country else f"Yacht fuel in {the_name(sname(i))}"
        hero = group_hero(site, path, f"Island shared by {cnames}" if shared else f"Island in {site.countries[i['country_id']]['name']}",
                          h1, f"on {i['name']}", ports, isup, dv, aka(i))
        side = [f'    <section class="loc-section"><h2>Yacht fuelling locations in {esc(the_name(i["name"]))}</h2><ul class="loc-list">'
                + "".join(port_row(site, p, here=path) for p in ports) + "</ul></section>", hubs_block(site, ports, here=path)]
        if shared:
            side.append('    <p class="loc-more">' + "Also see: " + ", ".join(
                link(site.country_path[c], f"Yacht fuel in {site.countries[c]['name']}") for c in countries) + ".</p>")
        else:
            c = site.countries[i["country_id"]]
            others = [x for x in sorted({p["island_id"] for p in site.by_country[c["id"]] if p["island_id"]},
                                        key=lambda x: site.islands[x]["name"])
                      if x != iid and x in site.island_path and x not in site.merged_island]
            more = f' Other islands: {", ".join(link(site.island_path[x], site.islands[x]["name"]) for x in others)}.' if others else ""
            side.append(f'    <p class="loc-more">More in {link(site.country_path[c["id"]], "yacht fuel in " + c["name"])}.{more}</p>')
        side.insert(0, photo_block(i, i["name"]))
        where = f"on the island of {i['name']}" if same_as_country else "in " + the_name(i["name"])
        body = columns(actions(where, dest=i["name"]), [intro_block(i, f'    <p class="lead">{intro}</p>')], side,
                       [guide_block(i), visitor_block(i)], end_actions(i, where, i["name"]))
        crumbs = ([("Yacht fuel worldwide", ""), (i["name"], None)] if shared else
                  [("Yacht fuel worldwide", ""), (site.countries[i["country_id"]]["name"], site.country_path[i["country_id"]]),
                   (i["name"], None)])
        tname = f"on the Island of {sname(i)}: {cnames}" if same_as_country else sname(i)
        page(path, seo_title(tname, isup), seo_desc(site, isup, sname(i), len(ports), f"on the island of {sname(i)}" if same_as_country else None),
             "\n".join(b for b in body if b), crumbs, hero=hero, kind="Island")
        search_index.append({"n": i["name"], "p": path, "t": "Island", "c": cnames, **({"a": " ".join(i.get("aliases") or [])} if i.get("aliases") else {})})

    # ---- cities and towns with two or more locations
    for cid, path in site.city_path.items():
        city = site.cities[cid]
        c = site.countries[city["country_id"]]
        listed = site.city_ports(cid)
        allp = site.by_city[cid]
        iid = city.get("island_id")
        isl = site.islands[iid] if iid in site.island_path and iid not in site.merged_island else None
        ent = dict(city)
        for f in SUPPLY_FIELDS:                       # a city inherits from its island (if any), then the country
            ent[f] = (isl or {}).get(f)
        town = next((p for p in allp if p["id"] in site.town_rows), None)
        if town:                                      # the town entry's own settings apply to the city page
            for f in SUPPLY_FIELDS:
                if site._filled(town, f) is not None:
                    ent[f] = town[f]
        csup = site.supply_for_group(ent, c, allp)
        hero = group_hero(site, path, f"City in {the_name(c['name'])}" if not isl else f"City on {isl['name']}, {c['name']}",
                          f"Yacht fuel in {sname(city)}", f"in {city['name']}", allp, csup, dv, aka(city))
        lead = (f"Revolution Fuel arranges superyacht fuel deliveries at {plural(len(listed), 'location')} in "
                f"{esc(city['name'])}: {type_summary(listed)}.")
        up = [link(site.island_path[iid], "yacht fuel on " + isl["name"])] if isl else []
        up.append(link(site.country_path[c["id"]], "yacht fuel in " + the_name(sname(c))))
        anchor = town or (sorted(listed, key=lambda q: q["name"])[0] if listed else None)   # the planner lists ports, not towns
        dest = f"{anchor['name']}, {c['name']}" if anchor else None
        body = columns(
            actions("in " + city["name"], dest=dest),
            [intro_block(city, f'    <p class="lead">{lead}</p>'), links_block(site, town) if town else ""],
            [photo_block(city, f"{city['name']}, {c['name']}") or (photo_block(town, f"{city['name']}, {c['name']}") if town else ""),
             f'    <section class="loc-section"><h2>Yacht fuelling locations in {esc(city["name"])}</h2><ul class="loc-list">'
             + "".join(port_row(site, p, in_city=True, here=path) for p in listed) + "</ul></section>",
             hubs_block(site, allp, here=path),
             f'    <p class="loc-more">More nearby: {" and ".join(up)}.</p>'],
            [guide_block(city), visitor_block(city)],
            end_actions(city, "in " + city["name"], dest))
        crumbs = [("Yacht fuel worldwide", ""), (c["name"], site.country_path[c["id"]])]
        if (town or {}).get("local_region_id") in site.state_areas:
            st = site.areas[town["local_region_id"]]
            crumbs.append((sname(st), site.area_path[st["id"]]))
        if isl:
            crumbs.append((isl["name"], site.island_path[iid]))
        crumbs.append((sname(city), None))
        page(path, seo_title(sname(city), csup), seo_desc(site, csup, sname(city), len(listed)),
             "\n".join(b for b in body if b), crumbs, hero=hero, kind="City")
        search_index.append({"n": city["name"], "p": path, "t": "City", "c": c["name"],
                             **({"a": " ".join(city.get("aliases") or [])} if city.get("aliases") else {})})

    # ---- cruising areas
    for aid, path in site.area_path.items():
        a = site.areas[aid]
        ports = site.by_area[aid]
        countries = sorted({p["country_id"] for p in ports}, key=lambda c: site.countries[c]["name"])
        phrase = area_phrase(sname(a))
        groups = defaultdict(list)
        for p in ports:
            groups[p["country_id"]].append(p)
        lists = "".join(
            (f'<h3>{link(site.country_path[c], site.countries[c]["name"])}</h3>' if len(countries) > 1 else "")
            + '<ul class="loc-list">' + "".join(port_row(site, p, True, here=path) for p in groups[c]) + "</ul>"
            for c in countries)
        asup = site.supply_for_group(a, site.countries[countries[0]] if len(countries) == 1 else None, ports)
        is_state = aid in site.state_areas
        label = "State" if is_state else "Cruising area"
        hero = group_hero(site, path, label + (f" in {the_name(site.countries[countries[0]]['name'])}" if is_state else
                          f" in {site.countries[countries[0]]['name']}" if len(countries) == 1 else ""),
                          f"Yacht fuel {phrase}", area_phrase(a["name"]), ports, asup, dv)
        body = columns(
            actions(phrase),
            [intro_block(a, "") or f'    <p class="lead">Revolution Fuel arranges superyacht fuel deliveries at {plural(len(ports), "location")} '
             f'{esc(phrase)}: {type_summary(ports)}{", in " + esc(join_words(site.countries[c]["name"] for c in countries)) if len(countries) > 1 else ""}.</p>'],
            [photo_block(a, a["name"]),
             f'    <section class="loc-section"><h2>Yacht fuelling locations {esc(phrase)}</h2>{lists}</section>',
             hubs_block(site, ports, here=path)],
            [guide_block(a), visitor_block(a)],
            end_actions(a, phrase))
        page(path, seo_title(sname(a), asup), seo_desc(site, asup, sname(a), len(ports), phrase),
             "\n".join(b for b in body if b),
             [("Yacht fuel worldwide", ""), (site.countries[countries[0]]["name"], site.country_path[countries[0]]), (sname(a), None)]
             if is_state else [("Yacht fuel worldwide", ""), (a["name"], None)], hero=hero, kind=label)
        search_index.append({"n": a["name"], "p": path, "t": label,
                             **({"c": site.countries[countries[0]]["name"]} if is_state else {})})

    # ---- ports
    for p in site.ports:
        if p["id"] in site.town_rows:
            continue                                  # its page is the city page
        path = site.port_path[p["id"]]
        c = site.countries[p["country_id"]]
        city = site.city_of(p)
        kind, pid, pname, ppath, siblings = site.port_parent(p)
        iid = p["island_id"]
        where = [x for x in (p.get("city") if p.get("city") and norm(p["city"]) != norm(p["name"]) else None,
                             site.islands[iid]["name"] if iid and iid not in site.merged_island else None,
                             c["name"]) if x]
        aid = p.get("local_region_id")
        # Facts in the header card: type and location are in the line above the heading.
        facts = []
        former = site.old_ports.get(p.get("previous_name_id"))
        # (city and island are in the breadcrumb, so they aren't repeated here)
        if p.get("latitude") is not None:
            lat, lon = float(p["latitude"]), float(p["longitude"])
            dm_text = f"{dm(lat, 'NS', 2)}, {dm(lon, 'EW', 3)}"            # as a bridge team writes it (H2)
            dec = f'{abs(lat):.4f}&deg;{"N" if lat >= 0 else "S"}, {abs(lon):.4f}&deg;{"E" if lon >= 0 else "W"}'
            facts.append(("Position", f'<span class="pos">{esc(dm_text)}</span><button type="button" class="copy-pos" '
                          f'data-copy="{esc(dm_text.replace(chr(0x2032), chr(39)), quote=True)}" '
                          f'aria-label="Copy position" title="Copy position">'
                          f'<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><rect x="8" y="8" width="12" height="12" rx="2"/>'
                          f'<path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2"/></svg></button>'
                          f'<span class="pos-dec">{dec}</span>'))
        if aid in site.area_path:
            facts.append(("State" if aid in site.state_areas else "Cruising area",
                          link(site.area_path[aid], site.areas[aid]["name"])))
        facts += supply_facts(site, site.supply_for_port(p))
        note = " ".join(x for x in (
            'A key refuelling stop on long passages.' if p.get("transit_hub") else "",
            f'Formerly {esc(former["name"])}.' if former else "", aka(p)) if x)
        near = site.nearest(p)
        near_html = "".join(f'<li>{link(site.link_path(q, path), q["name"])} <span class="loc-dist">{nm_text(d)}</span></li>'
                            for d, q in near)
        type_word = p["location_type"].lower()
        isl_name = site.islands[iid]["name"] if iid and iid not in site.merged_island else None
        state = site.areas[p["local_region_id"]]["name"] if p.get("local_region_id") in site.state_areas else None
        place = ", ".join(x for x in ((city["name"] if city else None) or isl_name, state or sname(c))
                          if x and norm(x) != norm(p["name"])) or c["name"]   # "Miami, Florida", "Genova Marina, Genoa, Italy"
        # "Key West port" when a port has exactly the name of its island or city; not "Nice Port port"
        title_name = sname(p) if p["name"].strip().lower() != pname.strip().lower() else f'{sname(p)} {p["location_type"].lower()}'
        # Heading: what people search for (John, 17 Dec 2026): "Yacht fuel in Messina" when the name is a place,
        # "Yacht fuel at Grand Harbour Marina" / "at Port of Naxos" / "at Lefkada port" when it names a facility.
        facility = re.search(r"\b(marina|port|puerto deportivo|porto turistico|darsena|dique|muelle|molo|banchina|pontile|harbou?r|yacht haven|boat haven|dock|docks|quay|quai|wharf|pier|jetty|shipyard|yard|yacht club|club de mar|club n[aà]utic|club nautico|club náutico|basin|"
                             r"terminal|anchorage|island|marine)\b", title_name, re.I) \
            or p["location_type"] in ("Shipyard", "Fuel Dock")   # "at Pendennis Vilanova", "at MB92, La Ciotat"
        prep = "on the" if re.match(r"river\b", title_name, re.I) else "at" if facility else "in"   # "on the River Thames, Tower Bridge"
        h1_text = f"Yacht fuel {prep} {title_name}"

        # Links up: the page above, and the island or country page as well when the page above is a city.
        if kind == "country":
            pname = the_name(sname(c))                # "yacht fuel in Antigua", "yacht fuel in the Bahamas"
        ups = [(ppath, pname)]
        if kind == "city":
            top = (site.island_path[iid], site.islands[iid]["name"]) if iid and iid in site.island_path \
                and iid not in site.merged_island and site.islands[iid].get("country_id") == p["country_id"] \
                else (site.country_path[c["id"]], the_name(sname(c)))
            ups.append(top)
        kind_line = p['location_type'][0].upper() + p['location_type'][1:].lower() + (" · Transit hub" if p.get("transit_hub") else "")
        hero = port_hero(site, p, kind_line,
                         h1_text, facts, note, dv)
        body = columns(
            actions(f"{prep} {title_name}", dest=f"{p['name']}, {c['name']}"),
            [intro_block(p, f'    <p class="lead">Revolution Fuel arranges yacht fuel deliveries to {esc(p["name"])}, '
                f'{"a " + type_word if type_word != "anchorage" else "an anchorage"} in {esc(place)}. '
                f'For the full picture, including other fuelling locations nearby, see '
                f'{link(ppath, "yacht fuel in " + pname)}.</p>'),
             links_block(site, p)],
            [photo_block(p, f"{p['name']}, {place}"),
             f'    <section class="loc-section"><h2>Nearby yacht fuelling locations</h2><ul class="loc-list compact">{near_html}</ul></section>' if near_html else "",
             (f'    <p class="loc-more">More fuelling locations: {" and ".join(link(h, "yacht fuel in " + n) for h, n in ups)}.</p>'
              if (p.get("intro_text") or "").strip() else "")],
            [guide_block(p), visitor_block(p)],
            end_actions(p, f"{prep} {title_name}", f"{p['name']}, {c['name']}"))
        crumbs = [("Yacht fuel worldwide", ""), (c["name"], site.country_path[c["id"]])]
        if p.get("local_region_id") in site.state_areas:
            st = site.areas[p["local_region_id"]]
            crumbs.append((sname(st), site.area_path[st["id"]]))
        if iid and iid in site.island_path and iid not in site.merged_island \
                and site.islands[iid].get("country_id") == p["country_id"]:
            crumbs.append((site.islands[iid]["name"], site.island_path[iid]))
        if city:
            crumbs.append((sname(city), site.city_path[city["id"]]))
        crumbs.append((p["name"], None))
        place_ld = {"@context": "https://schema.org", "@type": "Place", "name": p["name"],
                    "address": {"@type": "PostalAddress", "addressCountry": c.get("iso2") or c["name"],
                                **({"addressLocality": city["name"] if city else p["city"]} if city or p.get("city") else {})}}
        if p.get("latitude") is not None:
            place_ld["geo"] = {"@type": "GeoCoordinates", "latitude": float(p["latitude"]), "longitude": float(p["longitude"])}
        psup = site.supply_for_port(p)
        # A port named after the place it is in ("Antigua Superyacht Marina") leads with its own name, so
        # its title does not read "Yacht Fuel Antigua ..." and compete with the Antigua page.
        parents = [x for x in [c["name"], sname(c), isl_name, city["name"] if city else None,
                               *(c.get("aliases") or []), *((city or {}).get("aliases") or [])] if x]
        name_first = any(re.search(r"\b" + re.escape(x.lower()) + r"\b", p["name"].lower()) for x in parents) \
            and norm(p["name"]) not in {norm(x) for x in parents}
        # Long titles are shortened, step by step, until they fit (pre-launch list B8): the middle
        # parent goes first (keeping the country), then "Superyacht Bunkers", then the brand.
        country = place.split(", ")[-1]
        short_country = re.sub(r"\s*\([^)]*\)$", "", country)
        if name_first:
            ptitle = fit_title([tidy_list(t) for t in [
                f"{title_name}: Yacht Fuel and Superyacht Bunkers | {place} | Revolution Fuel",
                f"{title_name}: Yacht Fuel and Superyacht Bunkers | {country} | Revolution Fuel",
                f"{title_name}: Yacht Fuel | {country} | Revolution Fuel",
                f"{title_name}: Yacht Fuel | {short_country} | Revolution Fuel",
                f"{title_name}: Yacht Fuel | {short_country}"]])
        else:
            ptitle = fit_title([tidy_list(t) for t in [
                f"Yacht Fuel {title_name}, {place} | Superyacht Bunkers | Revolution Fuel",
                f"Yacht Fuel {title_name}, {country} | Superyacht Bunkers | Revolution Fuel",
                f"Yacht Fuel {title_name}, {country} | Revolution Fuel",
                f"Yacht Fuel {title_name}, {short_country} | Revolution Fuel",
                f"Yacht Fuel {title_name}, {short_country}"]])
        page(path, ptitle,
             seo_desc(site, psup, f"{title_name}, {place}", None, f"{prep} {title_name}, {place}"),
             "\n".join(b for b in body if b), crumbs, canonical=site.canonical_for_port(p), extra_ld=place_ld, hero=hero,
             kind=p["location_type"])
        search_index.append({"n": p["name"], "p": path, "t": p["location_type"], "c": place,
                             **({"a": " ".join(p.get("aliases") or [])} if p.get("aliases") else {})})
        if former:
            search_index.append({"n": former["name"], "p": path, "t": p["location_type"], "c": f"now {p['name']}, {place}"})

    # ---- hub
    by_region = defaultdict(list)
    for cid in site.country_path:
        c = site.countries[cid]
        by_region[REGION_OF.get(c.get("iso2"), "Other")].append(c)
    order = [n for n, _ in WORLD_REGIONS] + ["Other"]
    blocks = []
    for r in order:
        if not by_region.get(r):
            continue
        items = "".join(f'<li>{link(site.country_path[c["id"]], c["name"])} <span class="loc-count">{len(site.by_country[c["id"]])}</span></li>'
                        for c in sorted(by_region[r], key=lambda c: c["name"]))
        blocks.append(f'      <section class="region"><h2>{esc(r)}</h2><ul class="loc-list columns">{items}</ul></section>')
    areas = "".join(f'<li>{link(path, site.areas[aid]["name"])} <span class="loc-count">{len(site.by_area[aid])}</span></li>'
                    for aid, path in sorted(site.area_path.items(), key=lambda t: site.areas[t[0]]["name"])
                    if aid not in site.state_areas)
    states = "".join(f'<li>{link(path, site.areas[aid]["name"])} <span class="loc-count">{len(site.by_area[aid])}</span></li>'
                     for aid, path in sorted(site.area_path.items(), key=lambda t: site.areas[t[0]]["name"])
                     if aid in site.state_areas)
    n_ports, n_countries = len(site.ports), len(site.country_path)
    # the counts every page's claims are rounded from (site_chrome.py reads this file)
    (OUT / "counts.json").write_text(json.dumps({"locations": n_ports, "countries": n_countries}) + "\n", encoding="utf-8")
    loc_claim = _below(n_ports, 50)
    key_items = [map_key_item("pin-hub-port.svg", "Transit hubs", "k-hub-pin"),
                 map_key_item("pin-port.svg", "Fuelling locations", "k-pin")]
    hero = f"""  <section id="main" tabindex="-1" class="loc-hero ports-hero" aria-label="Map of every yacht fuelling location">
    <div class="loc-hero-inner">
      <div class="loc-hero-top">
        <p class="loc-kind">{n_ports:,} locations in {n_countries} countries</p>
        <h1>Yacht fuel worldwide: more than {loc_claim} ports and marinas</h1>
        <div class="ports-search">
          <input id="loc-search" type="search" placeholder="Search ports, marinas, islands and countries" aria-label="Search locations" autocomplete="off">
          <div class="view-switch" role="group" aria-label="View">
            <button type="button" data-view="map" aria-pressed="true">Map</button><button type="button" data-view="list" aria-pressed="false">List</button>
          </div>
        </div>
        <ul id="loc-results" class="loc-list results" hidden></ul>
      </div>
      <div class="loc-hero-bottom">
        <a class="btn btn-gold ports-plan" href="{{P}}tools/fuel-calculator.html">
          <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><circle cx="5" cy="18" r="2.4" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="19" cy="6" r="2.4" fill="none" stroke="currentColor" stroke-width="2"/><path d="M7.2 16.6c3-1.2 1.6-5.4 4.8-6.6 2.2-.8 3.6.2 5-2" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-dasharray="2.2 2.6"/></svg>
          Plan a passage</a>
        <ul class="map-key">{"".join(key_items)}</ul>
      </div>
    </div>
    <div class="loc-map" data-defer data-map="{esc(json.dumps({"focus": "all", "key": ""}), quote=True)}" data-src="{{P}}yacht-fuel/{MAP_DATA}{dv}"></div>
    <script type="module" src="{{P}}assets/js/location-map.js{v("assets/js/location-map.js")}"></script>
    <script type="module" src="{{P}}assets/js/ports-map.js{v("assets/js/ports-map.js")}"></script>
  </section>
"""
    hub = f"""    <div class="ports-lists">
    <p class="lead">Revolution Fuel arranges superyacht fuel deliveries at {n_ports:,} fuelling locations in {n_countries} countries:
    {type_summary(site.ports)}. Search for a place, or browse by region.</p>
    <div class="regions">
{chr(10).join(blocks)}
    </div>
    <section class="loc-section"><h2>Cruising areas</h2><ul class="loc-list columns">{areas}</ul></section>
    {f'<section class="loc-section"><h2>US states</h2><ul class="loc-list columns">{states}</ul></section>' if states else ""}
    </div>"""
    page("", f"Yacht Fuel Worldwide: {loc_claim}+ Ports and Marinas | Revolution Fuel",
         f"Superyacht fuel delivery at {n_ports:,} ports, marinas, fuel docks and shipyards in {n_countries} countries. "
         f"Find yacht fuel by country, island or cruising area.",
         hub, [("Yacht fuel worldwide", None)], hero=hero,
         # the map view is written in, so the first frame has the full-window map layout (ports-map.js switches to
         # the list for visitors who chose it); 19 Dec 2026: set only by the script, the page jumped as it ran
         body_attrs=' data-ports-view="map"')
    (OUT / "search-index.json").write_text(json.dumps(search_index, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    # sitemap of every location page (robots.txt keeps the dev site out of search engines until launch)
    paths = [""] + list(site.country_path.values()) + [p for i, p in site.island_path.items() if i not in site.merged_island] \
        + list(site.area_path.values()) + [site.port_path[p["id"]] for p in site.ports if not site.canonical_for_port(p)]
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{SITE_URL}yacht-fuel/{p}</loc></url>\n" for p in dict.fromkeys(paths))
        + "</urlset>\n", encoding="utf-8")

    # Old names forward to the renamed location's page (only where the old address is free).
    taken = {OUT / x for x in paths}
    for p in site.ports:
        former = site.old_ports.get(p.get("previous_name_id"))
        if not former or not former.get("slug"):
            continue
        new = site.port_path[p["id"]]
        old = new.rsplit("/", 2)[0] + "/" + former["slug"] + "/" if new.count("/") > 1 else former["slug"] + "/"
        if OUT / old in taken or (OUT / old / "index.html").exists():
            continue
        depth = old.count("/")
        target = "../" * depth + new
        (OUT / old).mkdir(parents=True, exist_ok=True)
        (OUT / old / "index.html").write_text(
            f'<!DOCTYPE html>\n<html lang="en-GB"><head><meta charset="utf-8"><meta name="robots" content="noindex">'
            f'<title>{esc(former["name"])} is now {esc(p["name"])}</title><link rel="canonical" href="{SITE_URL}yacht-fuel/{new}">'
            f'<meta http-equiv="refresh" content="0; url={target}"></head><body><p>{esc(former["name"])} is now '
            f'<a href="{target}">{esc(p["name"])}</a>.</p></body></html>\n', encoding="utf-8")

    stats = dict(countries=len(site.country_path),
                 islands=sum(1 for i in site.island_path if i not in site.merged_island),
                 merged_countries=len(site.merged_island), areas=len(site.area_path), ports=len(site.ports),
                 canonical_ports=sum(1 for p in site.ports if site.canonical_for_port(p)), year=year)
    return stats


def report(site):
    """Things in the data worth tidying, written for a person to read."""
    lines = []
    seen = defaultdict(list)
    for p in site.ports:
        seen[(p["country_id"], norm(p["name"]))].append(p)
    for (cid, _), ps in seen.items():
        if len(ps) > 1:
            lines.append(f"- Possible duplicate in {site.countries[cid]['name']}: " + ", ".join(f"'{p['name']}'" for p in ps))
    coords = defaultdict(list)
    for p in site.ports:
        if p.get("latitude") is not None:
            coords[(round(float(p["latitude"]), 3), round(float(p["longitude"]), 3))].append(p)
    for ps in coords.values():
        if len(ps) > 1 and len({norm(p["name"]) for p in ps}) > 1:
            lines.append("- Same position for: " + ", ".join(f"'{p['name']}'" for p in ps))
    # mainland ports sitting close to an island's other ports (possibly missing their island tag)
    for p in site.ports:
        if p["island_id"]:
            continue
        for iid, ips in site.by_island.items():
            if any(q["country_id"] == p["country_id"] for q in ips) and min(nm_between(p, q) for q in ips) < 8:
                lines.append(f"- '{p['name']}' ({site.countries[p['country_id']]['name']}) has no island but is within 8 nm of "
                             f"{site.islands[iid]['name']}'s ports: should it be on {site.islands[iid]['name']}?")
                break
    skipped = [site.areas[a]["name"] for a in site.by_area if a not in site.area_path]
    lines.append("- Cruising areas without a page (fewer than 3 locations, or same name as a country/island/port): "
                 + ", ".join(sorted(skipped)))
    lines += [f"- {x}" for x in site.issues]
    return "\n".join(lines)


def write_briefs(site):
    """Local, git-ignored notes for writing page introductions: the tax guidance that applies to
    each country, island, cruising area and port, after inheritance. Never published."""
    BRIEFS.mkdir(exist_ok=True)
    out = []
    for cid in site.country_path:
        c = site.countries[cid]
        out.append({"type": "country", "name": c["name"], "page": site.country_path[cid],
                    **site.supply_for_group(c, c, site.by_country[cid])})
    for iid, path in site.island_path.items():
        if iid in site.merged_island:
            continue
        i = site.islands[iid]
        out.append({"type": "island", "name": i["name"], "page": path,
                    **site.supply_for_group(i, site.countries.get(i.get("country_id")), site.by_island[iid])})
    for p in site.ports:
        out.append({"type": "port", "name": p["name"], "page": site.port_path[p["id"]], **site.supply_for_port(p)})
    (BRIEFS / "supply.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")


def main():
    data = load("--fixture" in sys.argv)
    site = Site(data)
    if "--briefs" in sys.argv:
        write_briefs(site)
    stats = build(site)
    if "--fixture" not in sys.argv:
        remove_unused_photos()
    rep = report(site)
    (ROOT / "scripts" / "location-data-report.md").write_text(
        "# Location data report\n\nGenerated by scripts/build_locations.py. Items to review in the database.\n\n" + rep + "\n",
        encoding="utf-8")
    print("Built location pages:", stats)


if __name__ == "__main__":
    main()
