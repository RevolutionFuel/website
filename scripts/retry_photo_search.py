#!/usr/bin/env python3
"""Second-round photo search for the locations and area pages whose first candidates were wrong or weak.

Reads tools/retry-photo-candidates/spec.json ({key: {kind, slug or path, name, spots, not}}). For each
spot it searches Wikimedia Commons for yacht, marina and beach shots, then keeps only photos that:
  - are free-licence landscape JPEGs at least 1600 px wide;
  - name the place (one of the spots, in the title, description or categories), and none of "not";
  - show no military, coastguard or police subjects and are not close-ups of animals or plants.
Yacht and marina shots rank first, then touristic sea and coast views (John, 18 Dec 2026).
Writes tools/retry-photo-candidates/candidates.json; --sprites=DIR builds contact sheets.
Runs in GitHub Actions ("Retry photo search").
"""
import json
import re
import sys
import time
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from photo_candidates import ALLOWED, BAD, REJECTED, SHIPPING, SUPERYACHT, YACHT, api, pages, strip  # noqa: E402
from site_chrome import ROOT  # noqa: E402
import wiki_photo_candidates as W  # noqa: E402
from group_photo_candidates import NOT_SCENIC  # noqa: E402

OUT = ROOT / "tools" / "retry-photo-candidates"
INFO = {"prop": "imageinfo", "iiprop": "url|size|mime|extmetadata", "iiurlwidth": "480",
        "iiextmetadatafilter": "Artist|LicenseShortName|LicenseUrl|ImageDescription|Categories"}

NO_MILITARY = re.compile(r"\bnavy\b|naval|military|army|\bmarines?\b(?! *(bay|park|drive))|marine corps|coast ?guard|uscg|"
                         r"\busn[sc]?\b|\buss\b|\bhms\b|\bhmas\b|\bins\b|\bjs\b|police|soldier|sailors|airmen|troops|"
                         r"warship|frigate|destroyer|corvette|patrol|submarine|aircraft carrier|amphibious|exercise|"
                         r"deployment|landing craft|\bdvids\b|seabee|\bnato\b|defen[cs]e force|guardsm|"
                         r"\d{6}-[a-z]-[a-z0-9]{5}", re.I)
NO_ANIMALS = re.compile(r"\bbirds?\b|gull|pelican|heron|egret|cormorant|frigatebird|booby|tern\b|penguin|flamingo|"
                        r"\bfish\b|crab|turtle|tortoise|dolphin|whale|\bseals?\b|sea lion|iguana|lizard|gecko|snake|"
                        r"crocodile|alligator|insect|butterfly|dragonfly|\bbee\b|spider|coral|shark|\bray\b|octopus|"
                        r"starfish|urchin|jellyfish|monkey|\bdog\b|\bcat\b|\bgoat\b|\bcow\b|\bhorse\b|donkey|"
                        r"rhinella|toad|\bsapo\b|serpiente|stilt|flower|orchid|blossom|\bleaf\b|mushroom|fungus|close-?up|macro|specimen", re.I)
NO_OLD = re.compile(r"\b(18\d\d|19[0-7]\d)\b|post ?card|photochrom|album|lithograph|painting|oil on canvas|"
                    r"\bcarta\b|\bmapa\b|^File:No-nb|\bISS[-\d]|astronaut|satellite|NASA|restaurant|volleyball|"
                    r"triathlon|\bvs\b|tournament|stazione|railcar|railway|cemetery|monument", re.I)
FLAG_CAT = re.compile(r"registered|flag|ships? (of|by|built)|built (in|by)|\bIMO\b|yachts by|ships by", re.I)
FLAG_DESC = re.compile(r"flag|regist|owner|owned|built|home ?port|shipyard", re.I)
NOT_HERE = re.compile(r"sidewalk|parking|\bcalle\b|avenida|outcrop|geolog|building|tower|\bmall\b|troupes|draught|"
                      r"narrative|expedition|engraving|pennant|retratos|portrait|fossil|f[oó]siles|conchilla|graffiti|ajuntament|"
                      r"funnel|lettering|torre de|kaljurand|glezer|masked|figure|assistito|paesaggio con|noaa photo|"
                      r"blechnum|avicenn?ia|\(forsk|cinema|colegio|balcones|bugwarp|hemithea", re.I)
NO_DISASTER = re.compile(r"hurricane|flood|damage|destroy|wreck|debris|tsunami|earthquake|oil spill|fire\b|smoke|erupt|errupt", re.I)
SEA = re.compile(r"beach|coast|bay\b|cove|harbou?r|marina|sea\b|seafront|waterfront|lagoon|island|cliff|shore|"
                 r"anchorage|port\b|sunset|sunrise|aerial|panorama|view", re.I)
GLAM = re.compile(r"aerial|panorama|sunset|sunrise|turquoise|crystal|paradise|luxury", re.I)


def fold(s):
    return unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()


def words_re(words):
    return re.compile(r"(?<![a-z])(" + "|".join(re.escape(fold(w)) for w in words if w) + r")(?![a-z])")


RAW = None


def main():
    spec = json.loads((OUT / "spec.json").read_text(encoding="utf-8"))
    result = []
    raw = {}
    for key, s in spec.items():
        must = words_re(s.get("must") or (s["spots"] + [s["name"]]))
        bar = words_re(s.get("not") or []) if s.get("not") else None
        found = {}
        if RAW is not None:                       # --raw=FILE: re-run the filters on an earlier search
            found = {pg["title"]: pg for pg in RAW.get(key, [])}
        for spot in ([] if RAW is not None else s["spots"][:7]):
            for extra in ("yacht", "marina", "beach", "coast"):
                d = api({"action": "query", "generator": "search", "gsrnamespace": "6", "gsrlimit": "25",
                         "gsrsearch": f"{spot} {extra} filetype:bitmap", **INFO})
                for pg in pages(d):
                    found.setdefault(pg["title"], pg)
                time.sleep(0.2)
        raw[key] = list(found.values())
        out = []
        for title, pg in found.items():
            ii = (pg.get("imageinfo") or [{}])[0]
            meta = ii.get("extmetadata") or {}
            lic = strip((meta.get("LicenseShortName") or {}).get("value"))
            if ii.get("mime") != "image/jpeg" or (ii.get("width") or 0) < 1600 or ii["width"] < ii.get("height", 0) * 1.2:
                continue
            if not ALLOWED.match(lic) or re.search(r"\b(nc|nd)\b", lic, re.I):
                continue
            desc = strip((meta.get("ImageDescription") or {}).get("value"))[:300]
            cats = "; ".join(c for c in strip((meta.get("Categories") or {}).get("value")).split("|")
                             if not FLAG_CAT.search(c))
            text = f"{title} {desc}"
            own = " ".join(x for x in re.split(r"(?<=[.;])\s+", desc) if not FLAG_DESC.search(x))
            full = fold(f"{title} {own} {cats}")
            if BAD.search(title) or NOT_SCENIC.search(title) or title.removeprefix("File:") in REJECTED:
                continue
            if NO_MILITARY.search(f"{text} {cats}") or NO_ANIMALS.search(f"{title} {cats}") or NO_DISASTER.search(text) \
                    or NO_OLD.search(text):
                continue
            if not must.search(full) or (bar and bar.search(full)):
                continue
            if not (YACHT.search(text) or SEA.search(text)) or NOT_HERE.search(text):
                continue
            score = (8 if SUPERYACHT.search(text) else 0) + (5 if YACHT.search(f"{text} {cats}") else 0) \
                + (3 if SEA.search(text) else 0) + (2 if GLAM.search(text) else 0) \
                + min(ii["width"] // 2000, 2) - (3 if SHIPPING.search(text) else 0)
            out.append({"title": title, "article": None, "score": score, "width": ii["width"], "height": ii["height"],
                        "thumb": ii.get("thumburl"), "page_url": ii.get("descriptionurl"),
                        "credit": strip((meta.get("Artist") or {}).get("value"))[:200] or "Unknown author",
                        "licence": lic, "licence_url": strip((meta.get("LicenseUrl") or {}).get("value")) or None,
                        "description": desc})
        out.sort(key=lambda c: -c["score"])
        result.append({"slug": key, "kind": s["kind"], "target": s.get("slug") or s.get("path"), "name": s["name"],
                       "current": None, "candidates": out[:8]})
        print(f"{s['name']}: {len(found)} found, {len(out)} usable", flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "candidates.json").write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    d = next((a[10:] for a in sys.argv if a.startswith("--sprites=")), None)
    if d:                                         # everything found, so the filters can be re-run offline
        import gzip
        Path(d).mkdir(parents=True, exist_ok=True)
        with gzip.open(Path(d) / "raw.json.gz", "wt", encoding="utf-8") as f:
            json.dump(raw, f, ensure_ascii=False)


if __name__ == "__main__":
    _r = next((a[6:] for a in sys.argv if a.startswith("--raw=")), None)
    if _r:
        import gzip
        with gzip.open(_r, "rt", encoding="utf-8") as _f:
            RAW = json.load(_f)
    if "--sprites-only" not in sys.argv:
        main()
    W.OUT = OUT                                   # reuse the Wikipedia finder's contact-sheet builder
    d = next((a[10:] for a in sys.argv if a.startswith("--sprites=")), None)
    if d:
        W.sprites(Path(d))
