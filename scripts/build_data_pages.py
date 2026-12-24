"""Write the glossary and the product catalogue into their pages from the database, so the
terms and products are in the HTML that search engines read (not loaded later by the browser).

Runs in the hourly "Build location pages" GitHub Action, after the location pages. It fills the
<!--data:name--> ... <!--/data:name--> blocks that scripts/build_pages.py leaves in glossary.html
and products.html; build_pages.py keeps whatever is in those blocks when it rebuilds the pages.

Usage (from the repository root):
    python3 scripts/build_data_pages.py                 # read the database (needs network)
    python3 scripts/build_data_pages.py --fixture FILE  # read a JSON file {"glossary": [...], "products": [...]}
"""
import html
import json
import re
import sys
from collections import OrderedDict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_locations import rest, slugify  # noqa: E402
from site_chrome import SITE_URL, final_path, relink  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent

GROUPS = [  # products.public_group -> section id on products.html
    ("Marine and diesel fuels", "fuels"),
    ("Alternative fuels", "alternative"),
    ("Petrol / Gasoline", "petrol"),
    ("Aviation fuels", "aviation"),
    ("Lubricants and greases", "lubricants"),
    ("Fluids and additives", "fluids"),
]

# Fuel grades with their own specification pages (keyed by products.name).
SPEC_PAGES = {
    "Marine Gas Oil": "tools/mgo-specifications.html",
    "Auto Gas Oil": "tools/ago-en590-specifications.html",
    "Ultra Low Sulphur Diesel": "tools/ulsd-specifications.html",
}


def esc(s):
    return html.escape(s or "", quote=True)


def load(fixture):
    if fixture:
        data = json.loads(Path(fixture).read_text(encoding="utf-8"))
        return data["glossary"], data["products"]
    glossary = rest("glossary_terms", "term,definition,category,category_order,display_order",
                    "&order=category_order.asc,display_order.asc,term.asc")
    products = rest("products", "name,public_name,public_group,public_family,public_sort",
                    "&public_visible=eq.true")
    return glossary, products


def glossary_html(terms):
    groups = OrderedDict()
    for t in terms:
        groups.setdefault(t.get("category") or "Other", []).append(t)
    used, parts, ld = set(), [], []
    for category, items in groups.items():
        rows = []
        for t in items:
            anchor = slugify(t["term"]) or "term"
            base, n = anchor, 2
            while anchor in used:
                anchor, n = f"{base}-{n}", n + 1
            used.add(anchor)
            rows.append(f'<dt id="{anchor}"><a href="glossary/{anchor}/">{esc(t["term"])}</a></dt><dd>{esc(t.get("definition"))}</dd>')   # each term's own page (build_glossary_terms.py)
            ld.append({"@type": "DefinedTerm", "name": t["term"], "description": t.get("definition") or "",
                       "url": f"{SITE_URL}glossary/{anchor}/"})
        parts.append(f'\n      <section class="group" id="{slugify(category)}">\n'
                     f'        <h2>{esc(category)}</h2>\n'
                     f'        <dl>{"".join(rows)}</dl>\n      </section>')
    data = {"@context": "https://schema.org", "@type": "DefinedTermSet",
            "name": "Yacht fuel glossary", "url": f"{SITE_URL}glossary/", "hasDefinedTerm": ld}
    script = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    return "".join(parts) + f'\n      <script type="application/ld+json">{script}</script>\n    '


def label(p):
    return p.get("public_name") or p["name"]


def sort_key(p):
    s = p.get("public_sort")
    return (s if s is not None else 999, [int(x) if x.isdigit() else x.lower() for x in re.split(r"(\d+)", label(p))])


def products_html(products, group_name, gid):
    from build_products import plan          # each product's own page (24 Dec 2026)
    cat, _, range_slugs = plan(products, [])
    page = {id(it["p"]): it["slug"] for it in cat}
    items = sorted((p for p in products if p.get("public_group") == group_name), key=sort_key)
    if not items:
        return '<p class="hint">Ask us about availability.</p>'
    a = lambda p: f'<a href="products/{page[id(p)]}/">{esc(label(p))}</a>' if id(p) in page else esc(label(p))
    if gid == "lubricants":
        families = OrderedDict()
        for p in items:
            families.setdefault(p.get("public_family") or "Other", []).append(p)
        return "".join(
            f'\n        <details class="family">\n          <summary>{esc(f)} <span class="count">{len(ps)}</span></summary>\n'
            f'          <ul>{"".join(f"<li>{a(p)}</li>" for p in ps)}</ul>\n'
            + (f'          <p class="family-all"><a href="products/{range_slugs[f]}/">Compare the {esc(f)} range</a></p>\n' if f in range_slugs else "")
            + '        </details>'
            for f, ps in sorted(families.items())) + "\n        "
    lis = []
    for p in items:
        spec = SPEC_PAGES.get(p["name"])
        link = f' <a class="spec-link" href="{spec}">Specifications</a>' if spec else ""
        also = ", also called auto gas oil" if label(p).startswith("Automotive gas oil") else ""   # the term buyers search for (C6)
        lis.append(f"<li><span>{a(p)}{also}</span>{link}</li>")
    return f'<ul class="product-list">{"".join(lis)}</ul>'


def fill(path, blocks):
    """path: the page's original name (glossary.html); it lives at final_path(path) since the
    address change (B3), and the blocks' links are rewritten for it."""
    page = ROOT / final_path(path)
    text = page.read_text(encoding="utf-8")
    for name, content in blocks.items():
        content = relink(content, path)
        pat = re.compile(r"(<!--data:%s-->).*?(<!--/data:%s-->)" % (re.escape(name), re.escape(name)), re.S)
        text, n = pat.subn(lambda m: m.group(1) + content + m.group(2), text)
        if n != 1:
            sys.exit(f"{path}: data block '{name}' not found; rebuild the page with scripts/build_pages.py")
    page.write_text(text, encoding="utf-8")


def main():
    fixture = sys.argv[sys.argv.index("--fixture") + 1] if "--fixture" in sys.argv else None
    glossary, products = load(fixture)
    if not glossary or not products:
        sys.exit("No glossary terms or products returned; leaving the pages as they are.")
    fill("glossary.html", {"glossary": glossary_html(glossary)})
    fill("products.html", {f"products-{gid}": products_html(products, name, gid) for name, gid in GROUPS})
    print(f"Glossary: {len(glossary)} terms. Products: {len(products)}.")


if __name__ == "__main__":
    main()
