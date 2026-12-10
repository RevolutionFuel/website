#!/usr/bin/env python3
"""Find photos used on Wikipedia articles about each port and transit hub, for a person to choose from.

For each public location of type Port, and each transit hub, it finds Wikipedia articles about the
place: the article titles a person would expect ("Port of X", "X Harbour", "X Marina", "X") and
articles geotagged within 10 km whose titles name the place or a harbour, marina or port. It
collects the photos on those articles, keeps only Wikimedia Commons files with licences that allow
commercial use (public domain, CC0, CC BY, CC BY-SA), landscape JPEGs at least 1200 px wide, and
ranks them: photos of the port itself and with yachts first, the article's lead photo next.

Output, for the photo picker page:
  tools/wiki-photo-candidates/candidates.json  current photo (if any) plus up to 7 new candidates
  --sprites=DIR                                one contact sheet per location (4 x 2 tiles of
                                               400 x 267); tile 1 is the current photo when there is one

Choosing is a separate, manual step. Runs in GitHub Actions ("Find Wikipedia location photos").

    python3 scripts/wiki_photo_candidates.py --sprites=/tmp/sprites
    python3 scripts/wiki_photo_candidates.py --which=slugs:antibes,gibraltar
"""
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_locations import rest  # noqa: E402
from photo_candidates import (ALLOWED, BAD, GOOD, INFO, REJECTED, SHIPPING, SUPERYACHT, UA, YACHT,  # noqa: E402
                              api, pages, strip)
from site_chrome import ROOT  # noqa: E402

OUT = ROOT / "tools" / "wiki-photo-candidates"
NEW_PER_PLACE = 7
WIDE = any(a == "--wide" for a in sys.argv)   # also city glamour shots (skylines, bridges, sunsets) and landmark articles
PORTISH = re.compile(r"\b(port|harbou?r|marina|yacht|quay|wharf|dock|pier|mole|anchorage|bay|cove|lagoon|shipyard|terminal)\b", re.I)
GLAM = re.compile(r"skyline|panorama|bridge|aerial|sunset|sunrise|night|waterfront|promenade|seafront|lighthouse|"
                  r"old port|vieux.port|bay\b|beach|view (of|from)|vista|veduta|vue", re.I)
LANG_BY_COUNTRY = {"France": "fr", "Monaco": "fr", "Italy": "it", "Spain": "es", "Germany": "de", "Portugal": "pt",
                   "Netherlands": "nl", "Greece": "el", "Croatia": "hr", "Turkey": "tr", "Belgium": "nl"}


def _shown():
    """Photos already put in front of John in earlier pickers, per location: not offered again."""
    seen = {}
    for f in (ROOT / "tools" / "photo-candidates" / "candidates.json", OUT / "candidates.json"):
        if f.exists():
            for r in json.loads(f.read_text(encoding="utf-8")):
                seen.setdefault(r["slug"], set()).update(c["title"] for c in r.get("candidates", [])[:8])
    return seen


SHOWN = _shown()


def wapi(lang, params):
    params = {**params, "format": "json", "formatversion": "2"}
    url = f"https://{lang}.wikipedia.org/w/api.php?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except Exception:                                    # noqa: BLE001
            time.sleep(3 * (attempt + 1))
    return {}


def articles(p, country):
    """Wikipedia article titles about the place, as (lang, title, port_specific)."""
    name = re.sub(r"\(.*?\)", "", p["name"]).split(",")[0].strip()
    town = (p.get("city") or "").strip()
    langs = ["en"] + ([LANG_BY_COUNTRY[country]] if country in LANG_BY_COUNTRY else [])
    found = {}
    for lang in langs:
        guesses = [f"Port of {name}", f"{name} Harbour", f"{name} Harbor", f"{name} Marina", f"Port {name}", name]
        if town and town.lower() != name.lower():
            guesses += [town, f"Port of {town}", f"{town} Harbour"]
        if lang == "fr":
            guesses += [f"Port de {name}", f"Port d'{name}", f"Vieux-Port de {name}"]
        if lang == "it":
            guesses += [f"Porto di {name}"]
        if lang == "es":
            guesses += [f"Puerto de {name}"]
        d = wapi(lang, {"action": "query", "titles": "|".join(guesses), "redirects": "1", "prop": "coordinates"})
        for pg in pages(d):
            if pg.get("missing") or pg.get("invalid"):
                continue
            found[(lang, pg["title"])] = bool(PORTISH.search(pg["title"]))
        if p.get("latitude") is not None:
            d = wapi(lang, {"action": "query", "list": "geosearch", "gscoord": f"{p['latitude']}|{p['longitude']}",
                            "gsradius": "10000", "gslimit": "40"})
            for g in (d.get("query") or {}).get("geosearch") or []:
                t = g["title"]
                if PORTISH.search(t) and (name.lower() in t.lower() or g.get("dist", 99999) < 3000):
                    found.setdefault((lang, t), True)
                elif WIDE and re.search(r"bridge|lighthouse|waterfront|promenade|old town|harbou?r|marina|pier|beach", t, re.I):
                    found.setdefault((lang, t), False)          # landmark articles for a city's glamour shot
    return found


def article_images(lang, title):
    d = wapi(lang, {"action": "query", "titles": title, "prop": "images|pageimages", "imlimit": "60",
                    "piprop": "name", "redirects": "1"})
    pg = (pages(d) or [{}])[0]
    lead = pg.get("pageimage")
    files = [i["title"] for i in pg.get("images") or []]
    # file titles come back in the wiki's own language ("Fichier:", "Datei:"); normalise to File:
    files = ["File:" + f.split(":", 1)[1] for f in files]
    return files, ("File:" + lead.replace("_", " ")) if lead else None


def commons_info(titles):
    out = {}
    for i in range(0, len(titles), 40):
        d = api({"action": "query", "titles": "|".join(titles[i:i + 40]), **INFO})
        for pg in pages(d):
            if pg.get("missing") or not pg.get("imageinfo"):
                continue                                     # not on Commons (local, non-free upload): never used
            out[pg["title"]] = pg
    return out


def candidates(p, country, current_title):
    shown = SHOWN.get(p["slug"], set()) if any(a == "--fresh" for a in sys.argv) else set()
    name = re.sub(r"\(.*?\)", "", p["name"]).split(",")[0].strip()
    arts = articles(p, country)
    seen = {}
    for (lang, title), port_specific in arts.items():
        files, lead = article_images(lang, title)
        for f in files:
            if not re.search(r"\.jpe?g$", f, re.I):
                continue
            prev = seen.get(f)
            entry = {"article": f"{lang}:{title}", "port_article": port_specific, "lead": f == lead}
            if not prev or (entry["port_article"] and not prev["port_article"]) or entry["lead"]:
                seen[f] = entry
        time.sleep(0.3)
    info = commons_info(list(seen))
    out = []
    for title, pg in info.items():
        ii = pg["imageinfo"][0]
        meta = ii.get("extmetadata") or {}
        lic = strip((meta.get("LicenseShortName") or {}).get("value"))
        if ii.get("mime") != "image/jpeg" or (ii.get("width") or 0) < 1200 or ii["width"] < ii.get("height", 0) * 1.15:
            continue
        if not ALLOWED.match(lic) or re.search(r"\b(nc|nd)\b", lic, re.I):
            continue
        bare = title.removeprefix("File:")
        if BAD.search(title) or bare in REJECTED or bare.replace(" ", "_") == current_title or title in shown:
            continue
        desc = strip((meta.get("ImageDescription") or {}).get("value"))[:300]
        text = f"{title} {desc}"
        src = seen.get(title) or {}
        if not (GOOD.search(text) or YACHT.search(text) or src.get("port_article")
                or (WIDE and (GLAM.search(text) or src.get("lead")))):
            continue                                 # castles, churches, streets: the page wants the waterfront
        score = (6 if SUPERYACHT.search(text) else 0) + (4 if YACHT.search(text) else 0) \
            + (3 if GOOD.search(text) else 0) + (2 if GLAM.search(text) else 0) + (2 if name.lower() in text.lower() else 0) \
            + (3 if src.get("port_article") else 0) + (2 if src.get("lead") else 0) \
            + min(ii["width"] // 1500, 2) - (2 if SHIPPING.search(text) else 0)
        out.append({
            "title": title, "article": src.get("article"), "score": score, "width": ii["width"], "height": ii["height"],
            "thumb": ii.get("thumburl"), "page_url": ii.get("descriptionurl"),
            "credit": strip((meta.get("Artist") or {}).get("value"))[:200] or "Unknown author",
            "licence": lic, "licence_url": strip((meta.get("LicenseUrl") or {}).get("value")) or None,
            "description": desc,
        })
    out.sort(key=lambda c: -c["score"])
    return out[:NEW_PER_PLACE], sorted({f"{lang}:{t}" for lang, t in arts})


def main():
    which = next((a[8:] for a in sys.argv if a.startswith("--which=")), "ports")
    ports = rest("ports", "id,name,slug,location_type,latitude,longitude,country_id,transit_hub,public_visibility,"
                          "photo_file_url,photo_credit,city", "&is_current=eq.true&order=name")
    countries = {c["id"]: c for c in rest("countries", "id,name,public_hidden")}
    ports = [p for p in ports if p.get("public_visibility") != "hidden"
             and not (countries.get(p["country_id"]) or {}).get("public_hidden")]
    if which.startswith("slugs:"):
        want = which[6:].split(",")
        ports = [p for p in ports if p["slug"] in want]
    elif which == "missing":
        ports = [p for p in ports if not p.get("photo_file_url")]
    else:
        ports = [p for p in ports if p.get("location_type") == "Port" or p.get("transit_hub")]
    OUT.mkdir(parents=True, exist_ok=True)
    result = []
    for n, p in enumerate(ports, 1):
        country = (countries.get(p["country_id"]) or {}).get("name", "")
        cur = p.get("photo_file_url") or ""
        cur_title = cur.split("Special:FilePath/", 1)[1] if "Special:FilePath/" in cur else None
        try:
            c, arts = candidates(p, country, cur_title)
        except Exception as e:                               # noqa: BLE001
            print(f"  failed {p['slug']}: {e}", flush=True)
            c, arts = [], []
        result.append({"id": p["id"], "name": p["name"], "slug": p["slug"], "type": p["location_type"],
                       "country": country, "transit_hub": bool(p.get("transit_hub")),
                       "current": cur or None, "current_credit": p.get("photo_credit"),
                       "articles": arts, "candidates": c})
        print(f"{n}/{len(ports)} {p['name']}: {len(c)} new from {len(arts)} articles", flush=True)
    (OUT / "candidates.json").write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")


def fetch(url):
    from io import BytesIO
    from PIL import Image
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return Image.open(BytesIO(resp.read())).convert("RGB")


def sprites(dest):
    from PIL import Image
    tw, th = 400, 267
    dest.mkdir(parents=True, exist_ok=True)
    data = json.loads((OUT / "candidates.json").read_text(encoding="utf-8"))
    for r in data:
        if not r["candidates"]:
            continue
        tiles = []
        if r["current"]:
            tiles.append(("own", r["current"]) if r["current"].startswith("own:") else ("url", r["current"] + "?width=480"))
        tiles += [("url", c["thumb"]) for c in r["candidates"]]
        sheet = Image.new("RGB", (tw * 4, th * 2), (20, 8, 50))
        for i, (kind, src) in enumerate(tiles[:8]):
            try:
                im = Image.open(ROOT / "assets" / "img" / "own" / src[4:]).convert("RGB") if kind == "own" else fetch(src)
            except Exception as e:                           # noqa: BLE001
                print(f"  tile failed {r['slug']} {i + 1}: {e}", flush=True)
                continue
            scale = max(tw / im.width, th / im.height)
            im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
            left, top = (im.width - tw) // 2, (im.height - th) // 2
            sheet.paste(im.crop((left, top, left + tw, top + th)), ((i % 4) * tw, (i // 4) * th))
            time.sleep(0.2)
        sheet.save(dest / f"{r['slug']}.jpg", "JPEG", quality=74, optimize=True, progressive=True)
        print(f"sheet {r['slug']} ({len(tiles[:8])})", flush=True)


if __name__ == "__main__":
    if not any(a.startswith("--sprites-only") for a in sys.argv):
        main()
    sprites_to = next((a[10:] for a in sys.argv if a.startswith("--sprites=")), None)
    if sprites_to:
        sprites(Path(sprites_to))
