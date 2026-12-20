"""A page for every glossary term: glossary/<anchor>/index.html (John, 20 Dec 2026).

The old site had a page per term (/glossary/cetane-number), and those pages brought about a fifth of its search
clicks. Each term again has its own page at the same address, so it can rank for its own name, while the full
glossary (glossary/) stays as the A to Z index and links every term to its page.

A term page reads like a stop in the middle of the whole glossary: the term and its definition, its guide or
download links, the terms either side of it in glossary order with their definitions, previous and next, and the
whole list down the side with the current term marked. assets/js/glossary-term.js swaps the term in place when
another is chosen (the address changes as for a separate page), so moving round feels like one glossary.

Reads the built glossary (glossary/index.html, written from the database by build_data_pages.py and given its
guide links by build_pages.py), so it runs after both. Run: python3 scripts/build_glossary_terms.py
"""
import html as htmllib
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from site_chrome import SITE_URL, head, header, footer, cta_panel, relink, v  # noqa: E402
from glossary_links import link_terms  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
GLOSSARY = ROOT / "glossary" / "index.html"
NEAR = 3                                   # terms shown either side

# Terms with a better page elsewhere on the site, shown as "More on this" (in addition to any guide link)
MORE = {
    "dmx-dma-dmz-and-dmb-grades": ("tools/mgo-specifications.html", "Marine gas oil (MGO) specifications: every DMA limit"),
    "marine-gas-oil-mgo": ("tools/mgo-specifications.html", "Marine gas oil (MGO) specifications"),
    "en-590-diesel": ("tools/ago-en590-specifications.html", "AGO EN 590 specifications"),
    "automotive-gas-oil-ago": ("tools/ago-en590-specifications.html", "AGO EN 590 specifications"),
    "ultra-low-sulphur-diesel-ulsd": ("tools/ulsd-specifications.html", "ULSD specifications"),
    "bunker-delivery-note-bdn": ("what-is-a-bunker-delivery-note/", "What a bunker delivery note must contain"),
}

ABOUT = """    <aside class="gt-about">
      <p class="gt-about-h">About Revolution Fuel</p>
      <p>Revolution Fuel is an independent superyacht fuel company, headquartered in London, arranging yacht fuel and bunker deliveries at more than {LOCS} locations in over {CTRY} countries. Captains, chief engineers and yacht managers come to us for the right grade, delivered at the right price, with the tax position and the paperwork taken care of.</p>
      <p><a href="{P}about.html">About us</a> &middot; <a href="{P}yacht-fuel/">Fuel locations</a> &middot; <a href="{P}guide/">Yacht Fuel Guide</a></p>
    </aside>"""


def plain(s):
    return re.sub(r"\s+", " ", htmllib.unescape(re.sub(r"<[^>]+>", "", s))).strip()


def read_glossary():
    page = GLOSSARY.read_text(encoding="utf-8")
    terms = []
    for sec in re.finditer(r'<section class="group" id="([^"]*)">\s*<h2>(.*?)</h2>(.*?)</section>', page, re.S):
        cat_id, cat = sec.group(1), plain(sec.group(2))
        for m in re.finditer(r'<dt id="([^"]+)">(.*?)</dt><dd>(.*?)</dd>', sec.group(3), re.S):
            dd = m.group(3)
            cut = dd.find(' <a class="gloss-')
            definition, links = (dd[:cut], dd[cut:]) if cut >= 0 else (dd, "")
            terms.append({"a": m.group(1), "name": plain(m.group(2)), "def_html": definition.strip(),
                          "def": plain(definition), "links": re.findall(r'<a class="gloss-[^"]*" href="([^"]+)">(.*?)</a>', links),
                          "cat": cat, "cat_id": cat_id})
    return terms, page


def counts():
    try:
        c = json.loads((ROOT / "yacht-fuel" / "counts.json").read_text())
        return str(int(c["locations"]) // 50 * 50), str(int(c["countries"]) // 10 * 10)      # "more than 550", as elsewhere
    except Exception:
        return "550", "110"


def short(s, n=150):
    return s if len(s) <= n else s[:n].rsplit(" ", 1)[0].rstrip(",;:.") + "…"


def page(t, i, terms, side):
    P = "../../"
    a, name = t["a"], t["name"]
    prev_t, next_t = (terms[i - 1] if i > 0 else None), (terms[i + 1] if i + 1 < len(terms) else None)
    lo, hi = max(0, i - NEAR), min(len(terms), i + NEAR + 1)
    # the definition, with other terms linked (not this one)
    body_def = link_terms(f"<p class=\"gt-def\">{t['def_html']}</p>", P, skip_anchors=(a,))
    links = []
    for href, label in t["links"]:                     # guide sections and free downloads, as on the glossary
        href = href.replace("../", P, 1) if href.startswith("../") else href
        links.append(f'<li><a href="{href}">{label}</a></li>')
    if a in MORE:
        links.insert(0, f'<li><a href="{P}{MORE[a][0]}">{htmllib.escape(MORE[a][1])}</a></li>')
    near = []
    for j in range(lo, hi):
        o = terms[j]
        if j == i:
            near.append(f'<li class="gt-here" aria-current="true"><span class="gt-near-name">{htmllib.escape(o["name"])}</span></li>')
        else:
            near.append(f'<li><a href="../{o["a"]}/" data-term="{o["a"]}"><span class="gt-near-name">{htmllib.escape(o["name"])}</span>'
                        f'<span class="gt-near-def">{htmllib.escape(short(o["def"]))}</span></a></li>')
    nav = '<nav class="gt-pn" aria-label="Previous and next terms">' + \
        (f'<a class="gt-prev" href="../{prev_t["a"]}/" data-term="{prev_t["a"]}" rel="prev"><span>Previous</span>{htmllib.escape(prev_t["name"])}</a>' if prev_t else '<span></span>') + \
        (f'<a class="gt-next" href="../{next_t["a"]}/" data-term="{next_t["a"]}" rel="next"><span>Next</span>{htmllib.escape(next_t["name"])}</a>' if next_t else '<span></span>') + '</nav>'
    locs, ctry = counts()
    main = f"""  <main id="main" tabindex="-1" class="gt-page">
    <p class="crumbs"><a href="../">Glossary</a> &rsaquo; <a href="../#{t['cat_id']}">{htmllib.escape(t['cat'])}</a></p>
    <div class="gt-layout">
      <div class="gt-main" id="gt-main" data-term="{a}">
        <p class="gt-kicker">{htmllib.escape(t['cat'])}</p>
        <h1>{htmllib.escape(name)}</h1>
        {body_def}
        {('<ul class="gt-more">' + "".join(links) + '</ul>') if links else ''}
        {nav}
        <section class="gt-near" aria-label="Nearby terms in the glossary">
          <p class="gt-near-h">Nearby in the glossary</p>
          <ol>{"".join(near)}</ol>
        </section>
{ABOUT.replace("{P}", P).replace("{LOCS}", locs).replace("{CTRY}", ctry)}
      </div>
      <aside class="gt-side" aria-label="All glossary terms">
        <label class="gt-find"><span class="visually-hidden">Find a term</span><input type="search" placeholder="Find a term" autocomplete="off"></label>
        <nav class="gt-list">{side.replace(f'data-term="{a}"', f'data-term="{a}" aria-current="page"', 1)}</nav>
        <p class="gt-all"><a href="../">The whole glossary on one page</a></p>
      </aside>
    </div>
""" + cta_panel(P, "Need fuel for your yacht?", "Tell us where and when, and roughly how much, and we will come back with prices and delivery options.", ("Read the Yacht Fuel Guide", "guide/"), "cta-end") + """
  </main>"""
    title = f"{name}: Yacht Fuel Glossary | Revolution Fuel"
    desc = htmllib.escape(short(f"{name}: {t['def']}", 155), quote=True)
    ld = [{"@context": "https://schema.org", "@type": "DefinedTerm", "name": name, "description": t["def"],
           "url": f"{SITE_URL}glossary/{a}/",
           "inDefinedTermSet": {"@type": "DefinedTermSet", "name": "Yacht fuel glossary", "url": f"{SITE_URL}glossary/"}},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Glossary", "item": f"{SITE_URL}glossary/"},
              {"@type": "ListItem", "position": 2, "name": t["cat"], "item": f"{SITE_URL}glossary/#{t['cat_id']}"},
              {"@type": "ListItem", "position": 3, "name": name, "item": f"{SITE_URL}glossary/{a}/"}]}]
    lds = "".join('\n  <script type="application/ld+json">' + json.dumps(x, ensure_ascii=False).replace("</", "<\\/") + "</script>" for x in ld)
    src = "assets/js/glossary-term.js"
    doc = f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
{head(P, htmllib.escape(title), desc, f"glossary/{a}/")}{lds}
</head>
<body>
{header(P, "Glossary")}
{main}
{footer(P)}
  <script type="module" src="{P}{src}{v(src)}"></script>
</body>
</html>
"""
    return relink(doc, f"glossary/{a}/index.html")


def main():
    if not GLOSSARY.exists():
        sys.exit("glossary/index.html not built yet")
    terms, gpage = read_glossary()
    if len(terms) < 100:
        sys.exit(f"Only {len(terms)} glossary terms found; leaving the term pages as they are.")
    # the side list: every term, grouped by section as on the glossary
    side, cur = [], None
    for t in terms:
        if t["cat"] != cur:
            if cur is not None:
                side.append("</ul>")
            side.append(f'<p class="gt-list-h">{htmllib.escape(t["cat"])}</p><ul>')
            cur = t["cat"]
        side.append(f'<li><a href="../{t["a"]}/" data-term="{t["a"]}">{htmllib.escape(t["name"])}</a></li>')
    side.append("</ul>")
    side = "".join(side)
    keep = set()
    for i, t in enumerate(terms):
        out = ROOT / "glossary" / t["a"] / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page(t, i, terms, side), encoding="utf-8")
        keep.add(t["a"])
    # a term removed from the database loses its page
    for d in (ROOT / "glossary").iterdir():
        if d.is_dir() and d.name not in keep and (d / "index.html").exists():
            shutil.rmtree(d)
    print(f"Glossary term pages: {len(terms)}")


if __name__ == "__main__":
    main()
