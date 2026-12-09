#!/usr/bin/env python3
"""Find free-licence photos on Wikimedia Commons for location pages, for a person to choose from.

For each location it looks for photos taken near the location's coordinates (Commons geosearch)
and photos whose title or description names the place, keeps only licences that allow commercial
use (public domain, CC0, CC BY, CC BY-SA), landscape JPEGs at least 1600 px wide, and writes a
contact sheet: tools/photo-candidates/index.html (thumbnails numbered per location) and
tools/photo-candidates/candidates.json (the metadata needed to use a photo: file URL, page URL,
author, licence).

Choosing a photo is a separate, manual step: the chosen candidate's fields are copied into
ports.photo_file_url, photo_page_url, photo_credit, photo_licence and photo_licence_url.

Runs in GitHub Actions (the workflow "Find location photos"), which can reach Commons.

    python3 scripts/photo_candidates.py --which=transit
    python3 scripts/photo_candidates.py --which=slugs:falmouth-harbour-marina,gibraltar
    python3 scripts/photo_candidates.py --which=missing --limit=100
"""
import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_locations import rest  # noqa: E402
from site_chrome import ROOT  # noqa: E402

OUT = ROOT / "tools" / "photo-candidates"
API = "https://commons.wikimedia.org/w/api.php"
UA = "RevolutionFuelWebsite/1.0 (https://revolutionfuel.github.io/website/; location photo search)"
ALLOWED = re.compile(r"^(public domain|pd|cc0|cc by(-sa)? \d(\.\d)?( [a-z]+)?|cc by(-sa)?)$", re.I)
GOOD = re.compile(r"harbou?r|marina|port|quay|pier|yacht|boat|bay|waterfront|dock|mole|wharf|lagoon|anchorage|seafront|coast", re.I)
BAD = re.compile(r"\bmap\b|plan|chart|diagram|logo|coat of arms|flag of|interior|inside|museum|painting|engraving|"
                 r"drawing|postcard|stamp|portrait|selfie|food|menu|sign\b|ticket|bus\b|train|aircraft|airport|"
                 r"church|cathedral|altar|grave|tomb|statue|plaque|street|road|traffic|night|\bimo\b|boeing|airbus|census|"
                 r"wikimania|signage|station|hotel|casino|\bhouse\b|plant|flower|bird|insect|crab|fish market", re.I)
YACHT = re.compile(r"yacht|marina|sailing boat|sailboat", re.I)
SUPERYACHT = re.compile(r"superyacht|super yacht|megayacht|mega yacht|motor yacht|\bM/?Y\b", re.I)   # superyachts in shot are a bonus
SHIPPING = re.compile(r"cruise|ferry|container|cargo|tanker|ro-?ro|freighter|mein schiff|aida|costa |msc |of the seas", re.I)
PER_PLACE = 8


def api(params):
    params = {**params, "format": "json", "formatversion": "2"}
    req = urllib.request.Request(API + "?" + urllib.parse.urlencode(params), headers={"User-Agent": UA})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except Exception:                                    # noqa: BLE001  (rate limit or network blip)
            time.sleep(3 * (attempt + 1))
    return {}


INFO = {"prop": "imageinfo", "iiprop": "url|size|mime|extmetadata", "iiurlwidth": "480",
        "iiextmetadatafilter": "Artist|LicenseShortName|LicenseUrl|ImageDescription|DateTimeOriginal|Restrictions"}


def strip(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s or ""))).strip()


def pages(data):
    return (data.get("query") or {}).get("pages") or []


REJECTED_FILE = ROOT / "tools" / "photo-candidates" / "rejected.txt"
REJECTED = set()
if REJECTED_FILE.exists():
    for _line in REJECTED_FILE.read_text(encoding="utf-8").splitlines():
        if _line and not _line.startswith("#") and "File:" in _line:
            REJECTED.add(urllib.parse.unquote(_line.split("File:", 1)[1]).replace("_", " ").strip())


def candidates(p, country):
    found = {}
    if p.get("latitude") is not None:
        for radius in (1000, 3000):
            d = api({"action": "query", "generator": "geosearch", "ggsnamespace": "6", "ggslimit": "60",
                     "ggscoord": f"{p['latitude']}|{p['longitude']}", "ggsradius": str(radius), **INFO})
            for pg in pages(d):
                found.setdefault(pg["title"], (pg, "near"))
            if len(found) >= 25:
                break
    words = re.sub(r"\(.*?\)", "", p["name"]).strip()
    place = words.split(",")[0].strip()
    for q in (f'"{words}" superyacht', f'"{words}" {country} harbour', f'"{words}" marina', f'"{words}" port'):
        d = api({"action": "query", "generator": "search", "gsrnamespace": "6", "gsrlimit": "20",
                 "gsrsearch": q + " filetype:bitmap", **INFO})
        for pg in pages(d):
            found.setdefault(pg["title"], (pg, "named"))
    out = []
    for title, (pg, how) in found.items():
        ii = (pg.get("imageinfo") or [{}])[0]
        meta = ii.get("extmetadata") or {}
        lic = strip((meta.get("LicenseShortName") or {}).get("value"))
        if ii.get("mime") != "image/jpeg" or (ii.get("width") or 0) < 1600 or ii["width"] < ii.get("height", 0) * 1.2:
            continue
        if not ALLOWED.match(lic) or re.search(r"\b(nc|nd)\b", lic, re.I):
            continue
        desc = strip((meta.get("ImageDescription") or {}).get("value"))[:300]
        text = f"{title} {desc}"
        if BAD.search(title) or title.removeprefix("File:") in REJECTED:
            continue                                # rejected in John's photo review
        named = place.lower() in text.lower()
        if not named and not (how == "near" and GOOD.search(text)):
            continue                                # a search hit must name the place; a nearby photo must show water
        score = (5 if SUPERYACHT.search(text) else 0) + (3 if YACHT.search(text) else 0) + (2 if GOOD.search(text) else 0) + (3 if named else 0) \
            + (1 if how == "near" else 0) + min(ii["width"] // 1500, 3) - (2 if SHIPPING.search(text) else 0)
        out.append({
            "title": title, "how": how, "score": score, "width": ii["width"], "height": ii["height"],
            "thumb": ii.get("thumburl"), "file_url": ii.get("url"), "page_url": ii.get("descriptionurl"),
            "credit": strip((meta.get("Artist") or {}).get("value"))[:200] or "Unknown author",
            "licence": lic, "licence_url": strip((meta.get("LicenseUrl") or {}).get("value")) or None,
            "description": desc, "date": strip((meta.get("DateTimeOriginal") or {}).get("value"))[:40],
        })
    out.sort(key=lambda c: -c["score"])
    return out[:PER_PLACE]


def main():
    which = next((a[8:] for a in sys.argv if a.startswith("--which=")), "transit")
    limit = int(next((a[8:] for a in sys.argv if a.startswith("--limit=")), "1000"))
    ports = rest("ports", "id,name,slug,location_type,latitude,longitude,country_id,transit_hub,photo_file_url",
                 "&is_current=eq.true&order=name")
    countries = {c["id"]: c["name"] for c in rest("countries", "id,name")}
    if which == "transit":
        ports = [p for p in ports if p.get("transit_hub")]
    elif which == "missing":
        ports = [p for p in ports if not p.get("photo_file_url")]
    elif which.startswith("slugs:"):
        want = which[6:].split(",")
        ports = [p for p in ports if p["slug"] in want]
    ports = ports[:limit]
    OUT.mkdir(parents=True, exist_ok=True)
    result = []
    for n, p in enumerate(ports, 1):
        c = candidates(p, countries.get(p["country_id"], ""))
        result.append({"id": p["id"], "name": p["name"], "slug": p["slug"], "type": p["location_type"],
                       "country": countries.get(p["country_id"], ""), "candidates": c})
        print(f"{n}/{len(ports)} {p['name']}: {len(c)} candidates", flush=True)
        time.sleep(0.5)
    (OUT / "candidates.json").write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    rows = []
    for r in result:
        cells = "".join(
            f'<figure><a href="{html.escape(c["page_url"] or "")}"><img loading="lazy" src="{html.escape(c["thumb"] or "")}" alt=""></a>'
            f'<figcaption><b>{i}</b> {html.escape(c["title"][5:80])}<br><small>{html.escape(c["licence"])} · '
            f'{html.escape(c["credit"][:40])} · {c["width"]}px · {c["how"]}</small></figcaption></figure>'
            for i, c in enumerate(r["candidates"], 1)) or "<p>No candidates.</p>"
        rows.append(f'<section id="{r["slug"]}"><h2>{html.escape(r["name"])} <small>{html.escape(r["type"] or "")}, '
                    f'{html.escape(r["country"])}</small></h2><div class="row">{cells}</div></section>')
    (OUT / "index.html").write_text(f"""<!DOCTYPE html>
<html lang="en-GB"><head><meta charset="utf-8"><meta name="robots" content="noindex, nofollow">
<title>Location photo candidates</title>
<style>body{{font:14px system-ui,sans-serif;margin:16px;background:#f6f5f9}}h2{{font-size:16px;margin:18px 0 6px}}
.row{{display:flex;flex-wrap:wrap;gap:8px}}figure{{margin:0;width:240px;background:#fff;padding:4px}}
img{{width:240px;height:160px;object-fit:cover;display:block}}figcaption{{font-size:12px;line-height:1.3}}</style></head>
<body><h1>Location photo candidates</h1><p>Free-licence photos from Wikimedia Commons. Numbers match candidates.json.</p>
{''.join(rows)}</body></html>""", encoding="utf-8")


def sprites(dest):
    """One contact-sheet JPEG per location: up to 8 candidates in a 4 x 2 grid of 400 x 267 tiles,
    in candidates.json order, for the photo picker page (which cannot load images from Commons)."""
    from io import BytesIO
    from PIL import Image
    tw, th = 400, 267
    dest.mkdir(parents=True, exist_ok=True)
    data = json.loads((OUT / "candidates.json").read_text(encoding="utf-8"))
    for r in data:
        cands = r["candidates"][:8]
        if not cands:
            continue
        sheet = Image.new("RGB", (tw * 4, th * 2), (20, 8, 50))
        for i, c in enumerate(cands):
            try:
                req = urllib.request.Request(c["thumb"], headers={"User-Agent": UA})
                with urllib.request.urlopen(req, timeout=60) as resp:
                    im = Image.open(BytesIO(resp.read())).convert("RGB")
            except Exception as e:                           # noqa: BLE001
                print(f"  thumb failed {r['slug']} {i + 1}: {e}", flush=True)
                continue
            scale = max(tw / im.width, th / im.height)
            im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
            left, top = (im.width - tw) // 2, (im.height - th) // 2
            sheet.paste(im.crop((left, top, left + tw, top + th)), ((i % 4) * tw, (i // 4) * th))
            time.sleep(0.2)
        sheet.save(dest / f"{r['slug']}.jpg", "JPEG", quality=74, optimize=True, progressive=True)
        print(f"sheet {r['slug']} ({len(cands)})", flush=True)


if __name__ == "__main__":
    main()
    sprites_to = next((a[10:] for a in sys.argv if a.startswith("--sprites=")), None)
    if sprites_to:
        sprites(Path(sprites_to))
