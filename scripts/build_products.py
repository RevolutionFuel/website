"""A page for every product, and for every lubricant range (John, 24 Dec 2026).

    products/<product>/index.html   e.g. products/shell-argina-s3-40/, products/marine-gas-oil-mgo/
    products/<range>/index.html     e.g. products/shell-argina/ (a lubricant range, with its grades compared)

Each page reads like a stop in the middle of the whole catalogue, as the glossary term pages do: the product and
what is known about it, previous and next, the products either side of it, and the whole catalogue down the side.
assets/js/catalogue.js swaps the product in place when another is chosen (the address changes as for a separate
page). The Products page (products/) stays as the catalogue's front page and links every product to its page.

Content comes from the database: products (public_summary, public_description, main_applications, approvals and
the typical values), product_ranges (kind, public_summary, public_description) and product_documents (data sheets;
shown only where public = true, which is set once the publisher has agreed in writing to the site hosting them).
Where a fuel or fluid has no text of its own yet, its glossary definition stands in, with a link to the term.

No Product structured data: Google's product rich results need prices, offers or reviews, which the site does
not publish (an old Webflow page with Product markup and no offer was flagged in Search Console, Dec 2026).

Run after build_pages.py and build_glossary_terms.py:  python3 scripts/build_products.py [--fixture FILE]
"""
import html as htmllib
import json
import re
import shutil
import sys
import unicodedata
from collections import OrderedDict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from site_chrome import SITE_URL, head, header, footer, cta_panel, relink, v  # noqa: E402
from glossary_links import link_terms  # noqa: E402
from build_glossary_terms import ABOUT, counts, read_glossary, short  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "products"
MANIFEST = OUT / "catalogue-pages.json"      # the folders this script made, so it never touches the spec pages
NEAR = 3

GROUPS = [  # products.public_group, in catalogue order, with the Products page section it belongs to
    ("Marine and diesel fuels", "fuels"),
    ("Alternative fuels", "alternative"),
    ("Petrol / Gasoline", "petrol"),
    ("Aviation fuels", "aviation"),
    ("Lubricants and greases", "lubricants"),
    ("Fluids and additives", "fluids"),
]

# Fuel grades with a full specification page (products.name)
SPEC_PAGES = {
    "Marine Gas Oil": ("products/mgo-specifications/", "Marine gas oil (MGO) specifications: every ISO 8217 DMA limit"),
    "Auto Gas Oil": ("products/ago-en590-specifications/", "AGO EN 590 specifications"),
    "Ultra Low Sulphur Diesel": ("products/ulsd-specifications/", "ULSD specifications"),
}

# Glossary terms whose definition stands in for a product's own text until it has some (by product page slug)
GLOSSARY = {
    "gas-to-liquids-diesel-gtl": "gas-to-liquids-fuel-gtl",
    "automotive-gas-oil-ago-en-590": "automotive-gas-oil-ago",
    "automotive-diesel-oil-ado": "automotive-gas-oil-ago",
    "urea-32-5-adblue-def": "urea-aqueous-urea-solution-aus-40",
    "urea-40-marine-scr": "urea-aqueous-urea-solution-aus-40",
    "grotamar-71-fuel-biocide": "microbial-contamination-diesel-bug",
    "grotamar-82-fuel-biocide": "microbial-contamination-diesel-bug",
}

# Typical values shown in the table: (field, label, unit)
VALUES = [
    ("viscosity_grade", "Viscosity grade", ""),
    ("viscosity_40c", "Kinematic viscosity at 40 °C", "mm²/s"),
    ("viscosity_100c", "Kinematic viscosity at 100 °C", "mm²/s"),
    ("viscosity_index", "Viscosity index", ""),
    ("density_15c", "Density at 15 °C", "kg/m³"),
    ("base_number", "Total base number (TBN)", "mg KOH/g"),
    ("sulphated_ash_pct", "Sulphated ash", "% max"),
    ("flash_point_c", "Flash point", "°C"),
    ("pour_point_c", "Pour point", "°C"),
]
GREASE_GRADE = "NLGI grade"


def esc(s):
    return htmllib.escape(str(s) if s is not None else "", quote=True)


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "product"


def label(p):
    return p.get("public_name") or p["name"]


def sort_key(p):
    s = p.get("public_sort")
    return (s if s is not None else 999, [int(x) if x.isdigit() else x.lower() for x in re.split(r"(\d+)", label(p))])


def num(x):
    if x is None or x == "":
        return None
    if isinstance(x, (int, float)):
        return f"{x:g}"
    try:
        return f"{float(x):g}"
    except ValueError:
        return str(x)


def paras(text):
    return "".join(f"<p>{esc(p.strip())}</p>" for p in re.split(r"\n\s*\n", text or "") if p.strip())


def lines(text):
    return [l.strip(" -•\t") for l in (text or "").splitlines() if l.strip(" -•\t")]


def is_grease(p, rng):
    kind = ((rng or {}).get("kind") or "").lower()
    return not p.get("viscosity_40c") and ("grease" in label(p).lower() or kind == "greases")


def load(fixture):
    if fixture:
        data = json.loads(Path(fixture).read_text(encoding="utf-8"))
        return data["products"], data["ranges"], data.get("documents", [])
    from build_locations import rest
    products = rest("products", "id,name,public_name,public_group,public_family,public_sort,viscosity_grade,viscosity_40c,"
                    "viscosity_100c,viscosity_index,base_number,flash_point_c,pour_point_c,density_15c,sulphated_ash_pct,"
                    "spec_source,public_summary,public_description,main_applications,approvals", "&public_visible=eq.true")
    ranges = rest("product_ranges", "name,maker,kind,public_summary,public_description,public_sort")
    docs = rest("product_documents", "product_id,kind,publisher,version,issued,file_path")   # public rows only (RLS)
    return products, ranges, docs


def catalogue(products, ranges):
    """Products in catalogue order, each with its group, range and page slug."""
    rmap = {r["name"]: r for r in ranges}
    items, used = [], set()
    for gname, gid in GROUPS:
        ps = [p for p in products if p.get("public_group") == gname]
        if gname == "Lubricants and greases":
            fams = OrderedDict()
            for p in sorted(ps, key=lambda p: ((p.get("public_family") or "zz").lower(), sort_key(p))):
                fams.setdefault(p.get("public_family") or "Other", []).append(p)
            ordered = [(f, p) for f, fps in fams.items() for p in fps]
        else:
            ordered = [(None, p) for p in sorted(ps, key=sort_key)]
        for fam, p in ordered:
            s = base = slug(label(p))
            n = 2
            while s in used:
                s, n = f"{base}-{n}", n + 1
            used.add(s)
            items.append({"p": p, "slug": s, "group": gname, "gid": gid, "range": rmap.get(fam) if fam else None, "fam": fam})
    return items


def plan(products, ranges):
    """The catalogue in order, the lubricant ranges with their products, and each range's page slug.
    Also used by build_data_pages.py to link the Products page to these pages."""
    items = catalogue(products, ranges)
    fams = OrderedDict()
    for it in items:
        if it["fam"]:
            fams.setdefault(it["fam"], []).append(it)
    taken, range_slugs = {it["slug"] for it in items}, {}
    for f in fams:
        rs = slug(f)
        if rs in taken:
            rs = f"{rs}-range"
        range_slugs[f] = rs
        taken.add(rs)
    return items, fams, range_slugs


def side_list(items, range_slugs):
    out, cur_g, cur_f = [], None, None
    for it in items:
        if it["group"] != cur_g:
            if cur_g is not None:
                out.append("</ul>")
            out.append(f'<p class="gt-list-h">{esc(it["group"])}</p><ul>')
            cur_g, cur_f = it["group"], None
        if it["fam"] and it["fam"] != cur_f:
            rs = range_slugs[it["fam"]]
            out.append(f'<li class="gt-list-range"><a href="../{rs}/" data-term="{rs}">{esc(it["fam"])}</a></li>')
            cur_f = it["fam"]
        cls = ' class="gt-sub"' if it["fam"] else ""
        out.append(f'<li{cls}><a href="../{it["slug"]}/" data-term="{it["slug"]}">{esc(label(it["p"]))}</a></li>')
    out.append("</ul>")
    return "".join(out)


def values_table(p, rng):
    grease = is_grease(p, rng)
    rows = []
    for f, name, unit in VALUES:
        val = num(p.get(f))
        if val is None:
            continue
        if f == "density_15c" and float(val) < 5:                    # entered in kg/l
            val, unit = f"{float(val) * 1000:g}", "kg/m³"
        if f == "viscosity_grade":
            name = GREASE_GRADE if grease else ("SAE grade" if re.search(r"W-|^\d0$", val) else "ISO VG / grade")
        rows.append(f"<tr><th scope=\"row\">{esc(name)}</th><td>{esc(val)}{(' ' + esc(unit)) if unit else ''}</td></tr>")
    if not rows:
        return ""
    src = p.get("spec_source")
    note = f"Typical values{(' from ' + esc(src)) if src else ''}. They are not a specification: we confirm the current data sheet with each order."
    return (f'<section class="pc-values"><h2>Typical values</h2><table class="pc-table"><tbody>{"".join(rows)}</tbody></table>'
            f'<p class="pc-note">{note}</p></section>')


def grades_table(sheet):
    """A series' grades side by side, from its data sheet (Mobil publishes one sheet per series)."""
    grades = sheet.get("grades") or {}
    if len(grades) < 2:
        return ""
    cols = [c for c in VALUES if any(g.get(c[0]) not in (None, "") for g in grades.values())]
    head_cells = "".join(f'<th scope="col">{esc(c[1].replace("Kinematic viscosity", "Viscosity"))}{("<br><span>" + esc(c[2]) + "</span>") if c[2] else ""}</th>' for c in cols)
    rows = "".join(f'<tr><th scope="row">{esc(g)}</th>' + "".join(f"<td>{esc(v.get(f)) if v.get(f) not in (None, '') else '&ndash;'}</td>" for f, _, _ in cols) + "</tr>"
                   for g, v in sorted(grades.items(), key=lambda kv: [int(x) if x.isdigit() else x.lower() for x in re.split(r"(\d+)", kv[0])]))
    tds = (sheet.get("docs") or {}).get("tds") or {}
    src = f"the {sheet.get('publisher', 'manufacturer')} data sheet{(' (' + tds['issued'] + ')') if tds.get('issued') else ''}"   # Mobil's carry no date
    return (f'<section class="pc-values"><h2>Grades and typical values</h2><div class="pc-scroll"><table class="pc-table pc-compare">'
            f'<thead><tr><th scope="col">Grade</th>{head_cells}</tr></thead><tbody>{rows}</tbody></table></div>'
            f'<p class="pc-note">Typical values from {esc(src)}. They are not a specification: we confirm the current data sheet with each order.</p></section>')


def doc_links(p, slug_, docs, sheets, P):
    """Data sheet buttons: the site's copies fetched by product_datasheets.py (products/datasheets.json), and any
    row in product_documents (public = true, with a file_path) for sheets added by hand."""
    found = []
    for kind, d in (sheets.get(slug_, {}).get("docs") or {}).items():
        found.append((kind, d.get("file"), sheets[slug_].get("publisher"), d.get("version"), d.get("issued")))
    for d in docs:
        if d.get("product_id") == p.get("id") and d.get("file_path") and d["kind"] not in {k for k, *_ in found}:
            found.append((d["kind"], d["file_path"], d.get("publisher"), d.get("version"), d.get("issued")))
    out = []
    for kind, path, pub, ver, issued in sorted(found, key=lambda x: x[0] != "tds"):
        if not path or not (ROOT / path).exists():
            continue
        what = "Technical data sheet" if kind == "tds" else "Safety data sheet"
        bits = [x for x in (pub, f"version {ver}" if ver else None, issued) if x]
        out.append(f'<li><a class="pc-doc" href="{P}{esc(path)}" target="_blank" rel="noopener">{what} (PDF)</a>'
                   f'{(" <span>" + esc(", ".join(bits)) + "</span>") if bits else ""}</li>')
    per = sheets.get(slug_, {}).get("sds_grades") or {}           # a series with one safety data sheet per grade
    links = [f'<a href="{P}{esc(d["file"])}" target="_blank" rel="noopener">{esc(g)}</a>'
             for g, d in sorted(per.items(), key=lambda kv: [int(x) if x.isdigit() else x.lower() for x in re.split(r"(\d+)", kv[0])])
             if d.get("file") and (ROOT / d["file"]).exists()]
    if links:
        out.append(f'<li class="pc-sds-grades"><span class="pc-doc-plain">Safety data sheets (PDF), by grade:</span> <span>{" &middot; ".join(links)}</span></li>')
    return f'<ul class="pc-docs">{"".join(out)}</ul>' if out else ""


def with_sheet_values(p, slug_, sheets):
    """The figures read from the product's current data sheet take the place of older ones in the database, so the
    table always agrees with the sheet linked above it; the database's figures stay for anything the sheet lacks."""
    sheet = sheets.get(slug_, {})
    vals = sheet.get("values") or {}
    if not vals:
        return p
    q = dict(p)
    q.update({k: v for k, v in vals.items() if v not in (None, "")})
    tds = (sheet.get("docs") or {}).get("tds") or {}
    bits = ", ".join(x for x in (f"version {tds['version']}" if tds.get("version") else "", tds.get("issued") or "") if x)
    q["spec_source"] = f"the {sheet.get('publisher', 'manufacturer')} technical data sheet{(' (' + bits + ')') if bits else ''}"
    return q


def generated_summary(it):
    """A factual line built from the data, until the product has text of its own."""
    p, rng = it["p"], it["range"]
    if rng:
        kind = (rng.get("kind") or "lubricants").split(":")[0]
        k = kind[0].lower() + kind[1:] if not kind[:3].isupper() else kind
        return f"{label(p)} is one of the {it['fam']} range of {k}. We supply it to yachts alongside their fuel, delivered with the bunker or separately."
    return f"{label(p)}: ask us about availability and delivery at the yacht's next port."


def product_page(i, items, side, gloss, docs, sheets, range_slugs):
    P = "../../"
    it = items[i]
    s, rng = it["slug"], it["range"]
    p = with_sheet_values(it["p"], s, sheets)
    name = label(p)
    prev_i, next_i = (items[i - 1] if i > 0 else None), (items[i + 1] if i + 1 < len(items) else None)
    summary = p.get("public_summary")
    body = paras(p.get("public_description"))
    from_gloss = ""
    if not summary and not body:
        g = gloss.get(GLOSSARY.get(s, s))
        if g:
            summary = g["def"]
            from_gloss = f'<p class="pc-from">From our glossary: <a href="{P}glossary/{g["a"]}/">{esc(g["name"])}</a></p>'
        else:
            summary = generated_summary(it)
    intro = link_terms(f'<p class="gt-def">{esc(summary)}</p>', P) + from_gloss + (link_terms(body, P) if body else "")
    apps, appr = lines(p.get("main_applications")), lines(p.get("approvals"))
    extra = ""
    if apps:
        extra += "<section><h2>Main applications</h2><ul>" + "".join(f"<li>{esc(a)}</li>" for a in apps) + "</ul></section>"
    if appr:
        extra += "<section><h2>Specifications and approvals</h2><ul>" + "".join(f"<li>{esc(a)}</li>" for a in appr) + "</ul></section>"
    more = []
    if p["name"] in SPEC_PAGES:
        href, text = SPEC_PAGES[p["name"]]
        more.append(f'<li><a href="{P}{href}">{esc(text)}</a></li>')
    if rng:
        more.append(f'<li><a href="../{range_slugs[it["fam"]]}/">The whole {esc(it["fam"])} range compared</a></li>')
    lo, hi = max(0, i - NEAR), min(len(items), i + NEAR + 1)
    near = []
    for j in range(lo, hi):
        o = items[j]
        sub = o["fam"] or o["group"]
        if j == i:
            near.append(f'<li class="gt-here" aria-current="true"><span class="gt-near-name">{esc(label(o["p"]))}</span></li>')
        else:
            near.append(f'<li><a href="../{o["slug"]}/" data-term="{o["slug"]}"><span class="gt-near-name">{esc(label(o["p"]))}</span>'
                        f'<span class="gt-near-def">{esc(sub)}</span></a></li>')
    nav = '<nav class="gt-pn" aria-label="Previous and next products">' + \
        (f'<a class="gt-prev" href="../{prev_i["slug"]}/" data-term="{prev_i["slug"]}" rel="prev"><span>Previous</span>{esc(label(prev_i["p"]))}</a>' if prev_i else '<span></span>') + \
        (f'<a class="gt-next" href="../{next_i["slug"]}/" data-term="{next_i["slug"]}" rel="next"><span>Next</span>{esc(label(next_i["p"]))}</a>' if next_i else '<span></span>') + '</nav>'
    crumbs = f'<a href="../">Products</a> &rsaquo; <a href="../#{it["gid"]}">{esc(it["group"])}</a>'
    if rng:
        crumbs += f' &rsaquo; <a href="../{range_slugs[it["fam"]]}/">{esc(it["fam"])}</a>'
    kicker = (rng.get("kind") if rng and rng.get("kind") else None) or it["group"]
    enquire = f'<p class="pc-ask"><a class="btn btn-gold" href="{P}enquiry.html">Ask for a quote</a></p>'
    main_html = f"""<div class="gt-main" id="gt-main" data-term="{s}">
        <p class="gt-kicker">{esc(kicker)}</p>
        <h1>{esc(name)}</h1>
        {intro}
        {doc_links(p, s, docs, sheets, P)}
        {grades_table(sheets.get(s, {})) or values_table(p, rng)}
        {extra}
        {('<ul class="gt-more">' + "".join(more) + '</ul>') if more else ''}
        {enquire}
        {nav}
        <section class="gt-near" aria-label="Nearby in the catalogue">
          <p class="gt-near-h">Nearby in the catalogue</p>
          <ol>{"".join(near)}</ol>
        </section>
{about(P)}
      </div>"""
    title = f"{name}: {it['fam'] + ' ' if rng else ''}{'Lubricant' if rng else it['group'].split(' /')[0].rstrip('s')} for Yachts | Revolution Fuel"
    if len(title) > 75:
        title = f"{name} for Yachts | Revolution Fuel"
    desc = short(f"{name}: {re.sub(r'<[^>]+>', '', summary)}", 155)
    crumbs_ld = [("Products", "products/"), (it["group"], f"products/#{it['gid']}")]
    if rng:
        crumbs_ld.append((it["fam"], f"products/{range_slugs[it['fam']]}/"))
    crumbs_ld.append((name, f"products/{s}/"))
    return doc(P, title, desc, f"products/{s}/", crumbs, main_html, side, s, crumbs_ld)


def range_page(fam, rs, its, side, ranges_by_name, sheets):
    P = "../../"
    rng = ranges_by_name.get(fam) or {}
    kind = rng.get("kind") or "Lubricants"
    summary = rng.get("public_summary") or f"{fam}: {kind[0].lower() + kind[1:] if not kind[:3].isupper() else kind}. Every grade we supply is listed below with its typical values; choose one for its own page."
    its = [dict(it, p=with_sheet_values(it["p"], it["slug"], sheets)) for it in its]
    cols = [c for c in VALUES if any(num(it["p"].get(c[0])) is not None for it in its)]
    head_cells = "".join(f'<th scope="col">{esc(c[1].replace("Kinematic viscosity", "Viscosity"))}{("<br><span>" + esc(c[2]) + "</span>") if c[2] else ""}</th>' for c in cols)
    rows = []
    for it in its:
        cells = []
        for f, _, _ in cols:
            val = num(it["p"].get(f))
            if f == "density_15c" and val is not None and float(val) < 5:
                val = f"{float(val) * 1000:g}"
            cells.append(f"<td>{esc(val) if val is not None else '&ndash;'}</td>")
        rows.append(f'<tr><th scope="row"><a href="../{it["slug"]}/" data-term="{it["slug"]}">{esc(label(it["p"]))}</a></th>{"".join(cells)}</tr>')
    table = (f'<div class="pc-scroll"><table class="pc-table pc-compare"><thead><tr><th scope="col">Grade</th>{head_cells}</tr></thead>'
             f'<tbody>{"".join(rows)}</tbody></table></div><p class="pc-note">Typical values. They are not a specification: we confirm the current data sheet with each order.</p>')
    main_html = f"""<div class="gt-main" id="gt-main" data-term="{rs}">
        <p class="gt-kicker">{esc(kind)}</p>
        <h1>{esc(fam)}</h1>
        {link_terms(f'<p class="gt-def">{esc(summary)}</p>', P)}
        {link_terms(paras(rng.get("public_description")), P)}
        <section class="pc-values"><h2>{len(its)} grade{'s' if len(its) != 1 else ''} we supply</h2>{table}</section>
        <p class="pc-ask"><a class="btn btn-gold" href="{P}enquiry.html">Ask for a quote</a></p>
{about(P)}
      </div>"""
    title = f"{fam} {kind.split(':')[0].split('(')[0].strip()} for Yachts | Revolution Fuel"
    if len(title) > 75:
        title = f"{fam} for Yachts | Revolution Fuel"
    crumbs = '<a href="../">Products</a> &rsaquo; <a href="../#lubricants">Lubricants and greases</a>'
    crumbs_ld = [("Products", "products/"), ("Lubricants and greases", "products/#lubricants"), (fam, f"products/{rs}/")]
    return doc(P, title, short(summary, 155), f"products/{rs}/", crumbs, main_html, side, rs, crumbs_ld)


def about(P):
    locs, ctry = counts()
    return ABOUT.replace("{P}", P).replace("{LOCS}", locs).replace("{CTRY}", ctry)


def doc(P, title, desc, path, crumbs, main_html, side, current, crumbs_ld):
    main = f"""  <main id="main" tabindex="-1" class="gt-page pc-page" data-catalogue="products">
    <p class="crumbs">{crumbs}</p>
    <div class="gt-layout">
      {main_html}
      <aside class="gt-side" aria-label="The whole catalogue">
        <label class="gt-find"><span class="visually-hidden">Find a product</span><input type="search" placeholder="Find a product" autocomplete="off"></label>
        <nav class="gt-list">{side.replace(f'data-term="{current}"', f'data-term="{current}" aria-current="page"', 1)}</nav>
        <p class="gt-all"><a href="../">All products on one page</a></p>
      </aside>
    </div>
""" + cta_panel(P, "Need fuel or lubricants for your yacht?", "Tell us the port, the dates and what the yacht needs, and we will come back with prices and delivery options.", ("Apply for a credit account", "credit-application.html"), "cta-end") + """
  </main>"""
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": n + 1, "name": nm, "item": f"{SITE_URL}{u}"} for n, (nm, u) in enumerate(crumbs_ld)]}
    lds = '\n  <script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>"
    src = "assets/js/catalogue.js"
    page = f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
{head(P, esc(title), esc(desc), path)}{lds}
</head>
<body>
{header(P, "Products")}
{main}
{footer(P)}
  <script type="module" src="{P}{src}{v(src)}"></script>
</body>
</html>
"""
    return relink(page, f"{path}index.html")


def main():
    fixture = sys.argv[sys.argv.index("--fixture") + 1] if "--fixture" in sys.argv else None
    products, ranges, docs = load(fixture)
    if len(products) < 50:
        sys.exit(f"Only {len(products)} products returned; leaving the product pages as they are.")
    sheets = json.loads((OUT / "datasheets.json").read_text(encoding="utf-8")) if (OUT / "datasheets.json").exists() else {}
    terms, _ = read_glossary()
    gloss = {t["a"]: t for t in terms}
    items, fams, range_slugs = plan(products, ranges)
    reserved = {d.name for d in OUT.iterdir() if d.is_dir()} - set(json.loads(MANIFEST.read_text()) if MANIFEST.exists() else [])
    clash = reserved & ({it["slug"] for it in items} | set(range_slugs.values()))
    if clash:
        sys.exit(f"Product pages would overwrite existing folders in products/: {sorted(clash)}")
    side = side_list(items, range_slugs)
    ranges_by_name = {r["name"]: r for r in ranges}
    made = []
    for i, it in enumerate(items):
        out = OUT / it["slug"] / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(product_page(i, items, side, gloss, docs, sheets, range_slugs), encoding="utf-8")
        made.append(it["slug"])
    for f, its in fams.items():
        out = OUT / range_slugs[f] / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(range_page(f, range_slugs[f], its, side, ranges_by_name, sheets), encoding="utf-8")
        made.append(range_slugs[f])
    # pages of products no longer in the database go (only folders this script made)
    old = set(json.loads(MANIFEST.read_text())) if MANIFEST.exists() else set()
    for gone in old - set(made):
        if (OUT / gone).is_dir():
            shutil.rmtree(OUT / gone)
    MANIFEST.write_text(json.dumps(sorted(made), indent=0) + "\n", encoding="utf-8")
    # the Products page and the search list link to these pages through this map
    (OUT / "catalogue-links.json").write_text(json.dumps(
        {"products": {label(it["p"]): it["slug"] for it in items}, "ranges": range_slugs}, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    print(f"Product pages: {len(items)} products, {len(fams)} ranges")


if __name__ == "__main__":
    main()
