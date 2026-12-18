#!/usr/bin/env python3
"""Find photos for the country, island, city, cruising area and US state pages, for a person to choose from.

For each of those pages without a photo (read from yacht-fuel/search-index.json and the built pages), it
finds the Wikipedia article about the place and collects the photos on it, plus a Wikimedia Commons search
for its coast and harbours. It keeps only Commons files with licences that allow commercial use (public
domain, CC0, CC BY, CC BY-SA), landscape JPEGs at least 1600 px wide, and ranks them: coast, harbour and
yacht shots first, the article's lead photo next.

Output, for the photo picker page:
  tools/group-photo-candidates/candidates.json  up to 8 candidates per page, keyed by the page's path
  --sprites=DIR                                 one contact sheet per page (4 x 2 tiles of 400 x 267)

Choosing is a separate, manual step. Runs in GitHub Actions ("Find photos for country and area pages").

    python3 scripts/group_photo_candidates.py --sprites=/tmp/sprites
"""
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from photo_candidates import ALLOWED, BAD, GOOD, INFO, REJECTED, SHIPPING, SUPERYACHT, YACHT, api, pages, strip  # noqa: E402
from site_chrome import ROOT  # noqa: E402
import wiki_photo_candidates as W  # noqa: E402

OUT = ROOT / "tools" / "group-photo-candidates"
PER_PAGE = 8
GROUP_TYPES = {"Country", "Island", "City", "Cruising area", "State"}
SCENIC = re.compile(r"coast|beach|cliff|island|sea|bay|harbou?r|marina|port|yacht|aerial|panorama|view|skyline|lagoon|"
                    r"waterfront|promenade|sunset|lighthouse|cove|shore|riviera", re.I)
NOT_SCENIC = re.compile(r"\bmap\b|locator|location|orthographic|satellite image|topographic|relief|flag|emblem|seal of|"
                        r"parliament|president|minister|demonstration|protest|stadium|football|parade|festival|soldier|"
                        r"military|police|market|interior|mosque|temple|palace", re.I)


def groups():
    """Pages of the group types that show no photo yet: (path, name, type, country)."""
    idx = json.loads((ROOT / "yacht-fuel" / "search-index.json").read_text(encoding="utf-8"))
    out = []
    for e in idx:
        if e["t"] not in GROUP_TYPES:
            continue
        html = (ROOT / "yacht-fuel" / e["p"] / "index.html").read_text(encoding="utf-8")
        if re.search(r"<img[^>]+assets/img/(locations|own)/", html):
            continue
        out.append(e)
    return out


def article_for(e):
    """The English Wikipedia article about the page's place, skipping disambiguation pages."""
    n, c, t = e["n"], e.get("c") or "", e["t"]
    guesses = [n, f"{n} ({'island' if t == 'Island' else 'state' if t == 'State' else 'city'})", f"{n}, {c}" if c else n]
    for g in dict.fromkeys(guesses):
        d = W.wapi("en", {"action": "query", "titles": g, "redirects": "1", "prop": "pageprops", "ppprop": "disambiguation"})
        pg = (pages(d) or [{}])[0]
        if pg.get("missing") or pg.get("invalid") or "disambiguation" in (pg.get("pageprops") or {}):
            continue
        return pg["title"]
    return None


def candidates(e):
    shown = set()
    seen = {}
    art = article_for(e)
    if art:
        files, lead = W.article_images("en", art)
        for f in files:
            if re.search(r"\.jpe?g$", f, re.I):
                seen[f] = {"article": f"en:{art}", "lead": f == lead}
    for q in (f"{e['n']} coast", f"{e['n']} harbour yacht" if e["t"] != "Country" else f"{e['n']} marina"):
        d = api({"action": "query", "list": "search", "srnamespace": "6", "srlimit": "25", "srsearch": q + " filetype:bitmap"})
        for s in (d.get("query") or {}).get("search") or []:
            if re.search(r"\.jpe?g$", s["title"], re.I):
                seen.setdefault(s["title"], {"article": None, "lead": False})
        time.sleep(0.3)
    info = W.commons_info(list(seen))
    out = []
    for title, pg in info.items():
        ii = pg["imageinfo"][0]
        meta = ii.get("extmetadata") or {}
        lic = strip((meta.get("LicenseShortName") or {}).get("value"))
        if ii.get("mime") != "image/jpeg" or (ii.get("width") or 0) < 1600 or ii["width"] < ii.get("height", 0) * 1.2:
            continue
        if not ALLOWED.match(lic) or re.search(r"\b(nc|nd)\b", lic, re.I):
            continue
        bare = title.removeprefix("File:")
        if BAD.search(title) or NOT_SCENIC.search(title) or bare in REJECTED or title in shown:
            continue
        desc = strip((meta.get("ImageDescription") or {}).get("value"))[:300]
        text = f"{title} {desc}"
        src = seen.get(title) or {}
        if not (SCENIC.search(text) or src.get("lead")):
            continue
        score = (5 if SUPERYACHT.search(text) else 0) + (4 if YACHT.search(text) else 0) + (3 if GOOD.search(text) else 0) \
            + (3 if SCENIC.search(text) else 0) + (2 if W.GLAM.search(text) else 0) + (4 if src.get("lead") else 0) \
            + (2 if e["n"].lower() in text.lower() else 0) + min(ii["width"] // 2000, 2) - (2 if SHIPPING.search(text) else 0)
        out.append({
            "title": title, "article": src.get("article"), "score": score, "width": ii["width"], "height": ii["height"],
            "thumb": ii.get("thumburl"), "page_url": ii.get("descriptionurl"),
            "credit": strip((meta.get("Artist") or {}).get("value"))[:200] or "Unknown author",
            "licence": lic, "licence_url": strip((meta.get("LicenseUrl") or {}).get("value")) or None,
            "description": desc,
        })
    out.sort(key=lambda c: -c["score"])
    return out[:PER_PAGE], art


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    result = []
    gs = groups()
    for n, e in enumerate(gs, 1):
        try:
            c, art = candidates(e)
        except Exception as ex:                              # noqa: BLE001
            print(f"  failed {e['p']}: {ex}", flush=True)
            c, art = [], None
        result.append({"slug": e["p"].strip("/").replace("/", "--"), "path": e["p"], "name": e["n"], "type": e["t"],
                       "country": e.get("c") or "", "current": None, "article": art, "candidates": c})
        print(f"{n}/{len(gs)} {e['n']} ({e['t']}): {len(c)}", flush=True)
    (OUT / "candidates.json").write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
    to = next((a[10:] for a in sys.argv if a.startswith("--sprites=")), None)
    if to:
        W.OUT = OUT                                          # reuse the Wikipedia finder's contact-sheet maker
        W.sprites(Path(to))
