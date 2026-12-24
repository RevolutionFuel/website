"""The menu search's second list (H3, 18 Dec 2026): glossary terms, Yacht Fuel Guide chapters and
sections, and the product and specification pages, read from the finished pages and written to
search-extra.json at the top of the site. The menu (assets/js/site-menu.js) searches it after the
places in yacht-fuel/search-index.json.

Runs after the glossary, the products and the guide are built:
    python3 scripts/build_search_extra.py

Each entry: n (name shown), t (kind: Glossary, Guide or Product), p (address from the top of the
site), c (where it sits: glossary category or guide chapter), k (extra words it is found by).
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TAG = re.compile(r"<[^>]+>")


def text(s):
    return re.sub(r"\s+", " ", html.unescape(TAG.sub("", s))).strip()


def glossary():
    page = (ROOT / "glossary/index.html").read_text(encoding="utf-8")
    out = []
    for sec in re.finditer(r'<section class="group" id="[^"]*">\s*<h2>(.*?)</h2>(.*?)</section>', page, re.S):
        category = text(sec.group(1))
        for m in re.finditer(r'<dt id="([^"]+)">(.*?)</dt>', sec.group(2), re.S):
            out.append({"n": text(m.group(2)), "t": "Glossary", "p": f"glossary/{m.group(1)}/", "c": category})
    return out


def guide():
    out = []
    for f in sorted((ROOT / "guide").glob("[0-9][0-9]-*/index.html")):       # chapter folders (20 Dec 2026)
        page = f.read_text(encoding="utf-8")
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", page, re.S)
        if not h1:
            continue
        chapter = re.sub(r"^\d+\.\s*", "", text(h1.group(1)))
        out.append({"n": chapter, "t": "Guide", "p": f"guide/{f.parent.name}/", "c": "Yacht Fuel Guide"})
        for m in re.finditer(r'<h2 id="([^"]+)">(.*?)</h2>', page, re.S):
            name = re.sub(r"^\d+(\.\d+)*\s*", "", text(m.group(2)))
            out.append({"n": name, "t": "Guide", "p": f"guide/{f.parent.name}/#{m.group(1)}", "c": chapter})
    return out


# the product pages, with the words people search them by
PRODUCTS = [
    ("products/", "Products and specifications", "fuel lubricants oils shell"),
    ("products/mgo-specifications/", "MGO specifications", "marine gas oil iso 8217 dma diesel"),
    ("products/ago-en590-specifications/", "AGO EN 590 specifications", "auto gas oil en590 road diesel"),
    ("products/ulsd-specifications/", "ULSD specifications", "ultra low sulphur sulfur diesel astm d975"),
    ("products/specifications/", "MGO vs EN 590 vs ULSD compared", "specifications comparison compare"),
]


def products():
    out = []
    for path, name, words in PRODUCTS:
        if (ROOT / path / "index.html").exists():
            out.append({"n": name, "t": "Product", "p": path, "c": "Products", "k": words})
    # each product's and lubricant range's own page (build_products.py, 24 Dec 2026)
    links = ROOT / "products" / "catalogue-links.json"
    if links.exists():
        m = json.loads(links.read_text(encoding="utf-8"))
        for name, slug in m["products"].items():
            out.append({"n": name, "t": "Product", "p": f"products/{slug}/", "c": "Products"})
        for name, slug in m["ranges"].items():
            out.append({"n": f"{name} range", "t": "Product", "p": f"products/{slug}/", "c": "Lubricants", "k": "lubricants oils greases"})
    return out


# the free downloads (20 Dec 2026), shown as guide entries
DOWNLOADS = [
    ("bunkering-checklist/", "Yacht fuel bunkering delivery checklist", "checklist bunkering bunker delivery printable pdf download form"),
    ("yacht-bunker-delivery-note/", "Yacht bunker delivery note (BDN)", "bdn bunker delivery note template blank marpol form pdf download yacht"),
]


def downloads():
    return [{"n": n, "t": "Guide", "p": p, "c": "Free download", "k": k} for p, n, k in DOWNLOADS if (ROOT / p / "index.html").exists()]


# short explainers that sit beside the downloads (20 Dec 2026)
EXPLAINERS = [
    ("what-is-a-bunker-delivery-note/", "What is a bunker delivery note (BDN)?", "bdn bunker delivery note what is marpol annex vi appendix v regulation 18 requirements keep three years sample sign"),
]


def explainers():
    return [{"n": n, "t": "Guide", "p": p, "c": "Guide", "k": k} for p, n, k in EXPLAINERS if (ROOT / p / "index.html").exists()]


def main():
    items = products() + downloads() + explainers() + glossary() + guide()
    (ROOT / "search-extra.json").write_text(json.dumps(items, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    kinds = {k: sum(1 for i in items if i["t"] == k) for k in ("Product", "Glossary", "Guide")}
    print("search-extra.json:", ", ".join(f"{n} {k.lower()}" for k, n in kinds.items()))


if __name__ == "__main__":
    main()
