#!/usr/bin/env python3
"""Targeted photo search for a few hard locations, from Wikimedia Commons categories and searches.

Reads tools/extra-photo-candidates/spec.json ({slug: {"cats": [Commons categories], "q": [searches]}}),
keeps free-licence landscape JPEGs at least 1000 px wide that were not rejected or already shown,
ranks harbour and yacht shots first and writes tools/extra-photo-candidates/candidates.json in the
same shape as the Wikipedia finder. --sprites=DIR builds contact sheets for the photo picker.
Runs in GitHub Actions ("Extra location photo search").
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_locations import rest  # noqa: E402
from photo_candidates import ALLOWED, BAD, GOOD, INFO, REJECTED, SHIPPING, SUPERYACHT, YACHT, api, pages, strip  # noqa: E402
from site_chrome import ROOT  # noqa: E402
import wiki_photo_candidates as W  # noqa: E402

OUT = ROOT / "tools" / "extra-photo-candidates"


def main():
    spec = json.loads((OUT / "spec.json").read_text(encoding="utf-8"))
    ports = {p["slug"]: p for p in rest("ports", "id,name,slug,location_type,country_id,transit_hub,photo_file_url",
                                        "&is_current=eq.true")}
    countries = {c["id"]: c["name"] for c in rest("countries", "id,name")}
    result = []
    for slug, s in spec.items():
        p = ports[slug]
        shown = W.SHOWN.get(slug, set())
        found = {}
        for cat in s.get("cats", []):
            d = api({"action": "query", "generator": "categorymembers", "gcmtitle": "Category:" + cat,
                     "gcmtype": "file", "gcmlimit": "80", **INFO})
            for pg in pages(d):
                found.setdefault(pg["title"], pg)
        for q in s.get("q", []):
            d = api({"action": "query", "generator": "search", "gsrnamespace": "6", "gsrlimit": "30",
                     "gsrsearch": q + " filetype:bitmap", **INFO})
            for pg in pages(d):
                found.setdefault(pg["title"], pg)
        out = []
        for title, pg in found.items():
            ii = (pg.get("imageinfo") or [{}])[0]
            meta = ii.get("extmetadata") or {}
            lic = strip((meta.get("LicenseShortName") or {}).get("value"))
            if ii.get("mime") != "image/jpeg" or (ii.get("width") or 0) < 1000 or ii["width"] < ii.get("height", 0) * 1.15:
                continue
            if not ALLOWED.match(lic) or re.search(r"\b(nc|nd)\b", lic, re.I):
                continue
            if BAD.search(title) or title.removeprefix("File:") in REJECTED or title in shown:
                continue
            desc = strip((meta.get("ImageDescription") or {}).get("value"))[:300]
            text = f"{title} {desc}"
            score = (6 if SUPERYACHT.search(text) else 0) + (4 if YACHT.search(text) else 0) + (3 if GOOD.search(text) else 0) \
                + (2 if W.GLAM.search(text) else 0) + min(ii["width"] // 1500, 2) - (1 if SHIPPING.search(text) else 0)
            out.append({"title": title, "article": None, "score": score, "width": ii["width"], "height": ii["height"],
                        "thumb": ii.get("thumburl"), "page_url": ii.get("descriptionurl"),
                        "credit": strip((meta.get("Artist") or {}).get("value"))[:200] or "Unknown author",
                        "licence": lic, "licence_url": strip((meta.get("LicenseUrl") or {}).get("value")) or None,
                        "description": desc})
        out.sort(key=lambda c: -c["score"])
        result.append({"id": p["id"], "name": p["name"], "slug": slug, "type": p["location_type"],
                       "country": countries.get(p["country_id"], ""), "transit_hub": bool(p.get("transit_hub")),
                       "current": p.get("photo_file_url"), "current_credit": None, "articles": [],
                       "candidates": out[:8]})
        print(f"{p['name']}: {len(found)} found, {len(out)} usable", flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "candidates.json").write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
    W.OUT = OUT                                   # reuse the Wikipedia finder's contact-sheet builder
    d = next((a[10:] for a in sys.argv if a.startswith("--sprites=")), None)
    if d:
        W.sprites(Path(d))
