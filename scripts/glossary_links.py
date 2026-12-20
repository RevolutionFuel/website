"""Link glossary terms where they first appear on a page (the guide and the specification pages; John, 19 Dec 2026).

The terms and their anchors are read from the built glossary page (glossary/index.html, written from the
database by build_data_pages.py), so a new term in the database is linked on the next build.

Each term is linked once per page, at its first appearance in running text, table cells or row headings.
Never inside a link, a heading, a summary line, a table's header row, a caption, code or a script.
Variants: "Marine gas oil (MGO)" also matches "marine gas oil" and "MGO"; "Catalyst fines/cat fines" matches
either half. Abbreviations match in capitals only; names match in any case, with an optional plural "s".
"""
import html as htmllib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GLOSSARY = ROOT / "glossary" / "index.html"

# Words that are glossary terms but too ordinary to link in running text (they would point readers at the
# glossary for "acid", "drum" or "synthetic" used in their everyday sense).
SKIP = {
    "acid", "gravity", "synthetic", "polymer", "soap", "appearance", "colour", "friction", "penetration",
    "inhibitor", "detergent", "additive", "drum", "pail", "silicone", "purchase order", "compatibility",
    "bunkers", "flammability", "toxicity", "grease", "stabiliser", "bleeding", "pitting", "abrasion",
    "insolubles", "immiscible", "miscible", "monograde", "multigrade", "hydrogen", "ammonia", "methanol",
    "hydrocarbons", "refining", "volatility", "acidity", "ash", "fuel blend", "spot purchase", "manifold",
    "fuel injection", "laboratory report", "pro forma invoice", "fuel connection", "solid lubricant",
}
# Extra spellings for terms whose name doesn't appear as such in running text.
EXTRA = {
    "en-590-diesel": ["EN 590", "EN&nbsp;590"],
    "dmx-dma-dmz-and-dmb-grades": ["DMA"],
    "iso-8217": ["ISO 8217", "ISO&nbsp;8217"],
    "bunker-delivery-note-bdn": ["bunker delivery note"],
    "ultra-low-sulphur-diesel-ulsd": ["ultra-low sulphur diesel"],
    "international-convention-for-the-safety-of-life-at-sea-solas": ["SOLAS"],
    "emission-control-area-eca": ["emission control area"],
    "excise-duty-fuel-duty": ["excise duty", "fuel duty"],
    "high-frequency-reciprocating-rig-hfrr": ["HFRR"],
    "sulphur-content": ["sulphur content"],
    "fatty-acid-methyl-ester-fame": ["FAME"],
    "microbial-contamination-diesel-bug": ["microbial growth", "microbial contamination", "biological growth", "biological contamination"],
}
# Spellings never to use (they belong to a more specific term, or are too short to be safe).
NOT = {"ISO 8217 grade designation", "Delivered", "all-in price", "Spot", "grab sample", "L", "t", "MT", "US gal", "Imp gal", "DM", "RM", "EP", "VI", "TAN", "TBN",
       "CCAI - cross-reference", "Ash (sulphated)", "FAME content"}

NO_LINK = {"a", "h1", "h2", "h3", "h4", "h5", "h6", "summary", "thead", "caption", "code", "pre", "script",
           "style", "button", "label", "figcaption", "title", "head", "nav", "select", "option", "textarea"}
VOID = {"br", "img", "input", "meta", "link", "hr", "wbr", "source", "col", "area", "base", "embed", "track"}


def _variants(name, anchor):
    out = [name]
    m = re.match(r"^(.*?)\s*\(([^)]+)\)$", name)
    if m:
        out += [m.group(1), m.group(2)]
    for part in list(out):
        if "/" in part and " / " not in part:
            out += [p.strip() for p in part.split("/")]
    out += EXTRA.get(anchor, [])
    seen, good = set(), []
    for v in out:
        v = v.strip()
        if not v or v in NOT or v.lower() in SKIP or v in seen or len(v) < 3 or "," in v:
            continue
        seen.add(v)
        good.append(v)
    return good


def load_terms():
    """[(anchor, [spellings])] from the built glossary; empty if it hasn't been built."""
    if not GLOSSARY.exists():
        return []
    page = GLOSSARY.read_text(encoding="utf-8")
    return [(a, _variants(htmllib.unescape(re.sub(r"<[^>]+>", "", n)), a)) for a, n in re.findall(r'<dt id="([^"]+)">(.*?)</dt>', page)]


def _pattern(spelling):
    words = re.escape(spelling).replace(r"\ ", r"(?:\s|&nbsp;)+")
    if re.fullmatch(r"[A-Z0-9][A-Z0-9 +&;.-]*", spelling):      # an abbreviation: capitals only
        return re.compile(rf"(?<![\w-]){words}(?![\w-])")
    return re.compile(rf"(?<![\w-]){words}(?:s|es)?(?![\w-])", re.I)


_CACHE = {}


def _compiled():
    if "terms" not in _CACHE:
        pats = []
        for anchor, spellings in load_terms():
            for s in spellings:
                pats.append((len(s), anchor, _pattern(s)))
        pats.sort(key=lambda x: -x[0])                           # longest first: "marine gas oil" before "gas oil"
        _CACHE["terms"] = pats
    return _CACHE["terms"]


def link_terms(html_text, href_prefix, skip_anchors=()):
    """Link each glossary term's first appearance in html_text. href_prefix: the path to glossary.html from the
    page as built (e.g. "../"), so links read "../glossary.html#flash-point" and relink() moves them."""
    pats = _compiled()
    if not pats:
        return html_text
    done = set(skip_anchors)
    parts = re.split(r"(<[^>]+>)", html_text)
    stack = []
    for i, part in enumerate(parts):
        if part.startswith("<"):
            m = re.match(r"<\s*(/)?\s*([a-zA-Z0-9]+)", part)
            if not m:
                continue
            tag = m.group(2).lower()
            if tag in VOID or part.endswith("/>"):
                continue
            if m.group(1):
                if tag in stack:
                    while stack and stack.pop() != tag:
                        pass
            else:
                stack.append(tag)
            continue
        if not part.strip() or any(t in NO_LINK for t in stack):
            continue
        text = part
        for _, anchor, pat in pats:
            if anchor in done:
                continue
            m = pat.search(text)
            if not m:
                continue
            # don't link inside a link we have just added to this text node
            before = text[:m.start()]
            if before.count("<a ") > before.count("</a>"):
                continue
            done.add(anchor)
            text = (text[:m.start()] + f'<a class="gloss" href="{href_prefix}glossary/{anchor}/">{m.group(0)}</a>'
                    + text[m.end():])
        parts[i] = text
    return "".join(parts)


# ---------------------------------------------------------------- glossary -> guide (John, 19 Dec 2026)
# Terms with a section of their own in the Yacht Fuel Guide link to it from their glossary entry.
# chapter number, heading id in that chapter, glossary anchors. A link is only added where that section's text
# actually mentions the term (checked at build time), so a rewritten chapter can't leave a link pointing nowhere useful.
GUIDE_SECTIONS = [
    (2, "211-marine-gas-oil-mgo", ["marine-gas-oil-mgo", "low-sulphur-marine-gas-oil-lsmgo", "dmx-dma-dmz-and-dmb-grades"]),
    (2, "212-automotive-gas-oil-ago-en-590", ["automotive-gas-oil-ago", "en-590-diesel"]),
    (2, "213-ultra-low-sulphur-diesel-ulsd", ["ultra-low-sulphur-diesel-ulsd"]),
    (2, "214-marine-diesel-oil-mdo-and-automotive-diesel-oil-ado", ["marine-diesel-oil-mdo"]),
    (2, "215-petrol-and-other-petroleum-derived-fuels", ["ethanol-free-petrol"]),
    (2, "221-gas-to-liquids-diesel-gtl", ["gas-to-liquids-fuel-gtl"]),
    (2, "222-hydrotreated-vegetable-oil-hvo", ["hydrotreated-vegetable-oil-hvo", "renewable-diesel", "renewable-hydrocarbon-diesel"]),
    (2, "223-fame-biodiesel", ["fatty-acid-methyl-ester-fame", "biodiesel", "fame-blend", "fame-content", "fame-free-diesel", "b100"]),
    (2, "224-synthetic-e-fuels", ["synthetic-fuel-e-fuel", "e-diesel", "e-methanol", "renewable-fuel-of-non-biological-origin-rfnbo"]),
    (2, "225-methanol", ["methanol"]),
    (2, "226-hydrogen", ["hydrogen"]),
    (2, "227-ammonia", ["ammonia"]),
    (3, "31-iso-8217-and-relevant-fuel-standards", ["iso-8217", "iso-8217-grade-designation"]),
    (3, "32-critical-fuel-properties", ["flash-point", "lubricity", "cetane-number", "cetane-index", "sulphur-content", "viscosity",
                                         "kinematic-viscosity", "density", "cold-flow-properties", "cloud-point",
                                         "cold-filter-plugging-point-cfpp", "high-frequency-reciprocating-rig-hfrr"]),
    (3, "33-regulations-and-fuel-documentation", ["marpol-annex-vi", "marpol-regulation-14", "marpol-regulation-18",
                                                  "emission-control-area-eca", "sulphur-emission-control-area-seca",
                                                  "global-sulphur-limit", "eca-sulphur-limit"]),
    (5, "53-delivery-charges-and-quotation-comparisons", ["delivered-all-in-price", "ex-wharf-price"]),
    (6, "61-vessel-classification-and-duty-free-eligibility", ["duty-free-fuel", "duty-paid-fuel"]),
    (6, "62-regional-tax-regimes", ["excise-duty-fuel-duty", "value-added-tax-vat", "goods-and-services-tax-gst"]),
    (6, "united-kingdom", ["red-diesel", "marked-gas-oil", "rebated-fuel"]),
    (7, "72-how-yacht-fuel-is-delivered", ["pumping-rate", "receiving-rate"]),
    (7, "connections", ["fuel-connection", "manifold", "hose-length"]),
    (7, "measurement", ["ullage", "tank-sounding"]),
    (8, "81-ordering-and-agreeing-specifications", ["bunker-nomination", "bunker-stem"]),
    (8, "84-sampling-and-documentation", ["marpol-delivered-sample", "representative-sample", "commercial-sample", "sample-seal",
                                          "seal-number", "bunker-delivery-note-bdn", "certificate-of-quality-coq"]),
    (9, "93-fuel-quality-claims", ["quality-claim"]),
    (9, "94-quantity-claims", ["quantity-claim"]),
    (9, "97-making-a-formal-claim", ["notice-of-claim", "claim-time-bar", "letter-of-protest"]),
    (10, "104-preventing-and-managing-microbial-growth", ["microbial-contamination-diesel-bug"]),
]


def _section(page, hid):
    """(heading text, plain text of the section) for the heading with id hid, up to the next heading of its level or above."""
    m = re.search(rf'<h([23]) id="{re.escape(hid)}">(.*?)</h\1>', page, re.S)
    if not m:
        return None, ""
    level = int(m.group(1))
    title = htmllib.unescape(re.sub(r"<[^>]+>", "", m.group(2))).strip()
    if not title[:1].isdigit():                                 # a sub-heading: give it its section's number (6.2 United Kingdom)
        parent = re.findall(r'<h2 id="[^"]*">(\d+(?:\.\d+)*)\s', page[:m.start()])
        if parent:
            title = f"{parent[-1]} {title}"
    rest = page[m.end():]
    stop = re.search(rf"<h[1-{level}][ >]|</main>", rest)
    text = re.sub(r"<[^>]+>", " ", rest[:stop.start() if stop else len(rest)])
    return title, htmllib.unescape(text)


def guide_links():
    """{glossary anchor: (href from the glossary page's folder, label)}"""
    variants = dict(load_terms())
    out = {}
    for chapter, hid, anchors in GUIDE_SECTIONS:
        files = sorted((ROOT / "guide").glob(f"{chapter:02d}-*/index.html"))     # chapter folders (20 Dec 2026)
        if not files:
            continue
        heading, text = _section(files[0].read_text(encoding="utf-8"), hid)
        if not heading:
            print(f"glossary -> guide: no heading {hid} in {files[0].parent.name}")
            continue
        for a in anchors:
            spell = variants.get(a)
            if spell is None:
                continue                                          # not (or no longer) a glossary term
            names = spell + [a.replace("-", " ")]
            hay = heading + " " + text
            # the term as written, or every main word of its name (e.g. "quality" and "claim" under "Fuel quality claims")
            words = [w for w in re.findall(r"[a-z0-9]+", re.sub(r"\(.*?\)", "", spell[0] if spell else a).lower()) if len(w) > 3]
            loose = words and all(re.search(rf"\b{w}", hay, re.I) for w in words)
            if not loose and not any(_pattern(s).search(hay) for s in names if len(s) >= 3):
                print(f"glossary -> guide: {a} not mentioned in {heading}; not linked")
                continue
            out[a] = (f"../guide/{files[0].parent.name}/#{hid}", heading)
    return out


def add_guide_links(page_html):
    """Add 'In the guide: …' after each linked term's definition on the built glossary page (idempotent)."""
    page_html = re.sub(r' <a class="gloss-guide"[^>]*>.*?</a>', "", page_html)
    links = guide_links()

    def add(m):
        anchor = m.group(1)
        if anchor not in links:
            return m.group(0)
        href, label = links[anchor]
        return (m.group(0)[:-5] + f' <a class="gloss-guide" href="{href}">In the guide: {htmllib.escape(label)}</a></dd>')
    page_html = re.sub(r'<dt id="([^"]+)">.*?</dt><dd>.*?</dd>', add, page_html, flags=re.S)
    # the free downloads (20 Dec 2026), after the term's guide link
    page_html = re.sub(r' <a class="gloss-dl"[^>]*>.*?</a>', "", page_html)
    extra = {"bunker-delivery-note-bdn": ("../yacht-bunker-delivery-note/", "Free template: yacht bunker delivery note"),
             "bunkering": ("../bunkering-checklist/", "Free download: bunkering delivery checklist")}

    def add_dl(m):
        if m.group(1) not in extra:
            return m.group(0)
        href, label = extra[m.group(1)]
        return m.group(0)[:-5] + f' <a class="gloss-dl gloss-guide" href="{href}">{label}</a></dd>'
    return re.sub(r'<dt id="([^"]+)">.*?</dt><dd>.*?</dd>', add_dl, page_html, flags=re.S)


# ---------------------------------------------------------------- places -> location pages (K15, 20 Dec 2026)
# The guide's tax chapter names many countries and islands; each links, at its first mention in running text,
# to its location page. Names are read from the location search index (yacht-fuel/search-index.json, written by
# build_locations.py), so a renamed or hidden place never gets a link to a page that doesn't exist.
PLACE_INDEX = ROOT / "yacht-fuel" / "search-index.json"
PLACE_TYPES = ["Country", "Island", "State", "Cruising area", "City"]      # first wins when two share a name
# Everyday names the guide uses for a place listed under another name (they are aliases in the database).
PLACE_EXTRA = {"Antigua": "Antigua and Barbuda", "St Maarten": "Sint Maarten"}
# "Northern Ireland" is not Ireland: a name right after one of these words is part of a longer name.
_NOT_AFTER = "".join(rf"(?<!{w} )" for w in ("Northern", "Southern", "Eastern", "Western", "North", "South", "East", "West", "New"))


def load_places():
    """[(name, path)] for countries, islands, states, cruising areas and cities, longest names first."""
    import json
    if not PLACE_INDEX.exists():
        return []
    best = {}
    for e in json.loads(PLACE_INDEX.read_text(encoding="utf-8")):
        t, name = e.get("t"), (e.get("n") or "").strip()
        if t not in PLACE_TYPES or len(name) < 4:
            continue
        if name not in best or PLACE_TYPES.index(t) < PLACE_TYPES.index(best[name][0]):
            best[name] = (t, e["p"])
    for extra, name in PLACE_EXTRA.items():
        if name in best and extra not in best:
            best[extra] = best[name]
    return sorted(((n, p) for n, (t, p) in best.items()), key=lambda x: -len(x[0]))


def link_places(html_text, href_prefix):
    """Link each place's first mention in running text to its location page (href_prefix: the path to the site's
    root from the page as built, e.g. "../"). Same rules as link_terms: never inside a link, heading or caption."""
    places = load_places()
    if not places:
        return html_text
    pats = [(name, path, re.compile(rf"{_NOT_AFTER}(?<![\w-]){re.escape(name).replace(chr(92) + ' ', r'(?:\s|&nbsp;)+')}(?![\w-])"))
            for name, path in places]
    done = set()
    parts = re.split(r"(<[^>]+>)", html_text)
    stack = []
    for i, part in enumerate(parts):
        if part.startswith("<"):
            m = re.match(r"<\s*(/)?\s*([a-zA-Z0-9]+)", part)
            if not m:
                continue
            tag = m.group(2).lower()
            if tag in VOID or part.endswith("/>"):
                continue
            if m.group(1):
                if tag in stack:
                    while stack and stack.pop() != tag:
                        pass
            else:
                stack.append(tag)
            continue
        if not part.strip() or any(t in NO_LINK for t in stack):
            continue
        text = part
        for name, path, pat in pats:
            if path in done:
                continue
            m = pat.search(text)
            if not m:
                continue
            before = text[:m.start()]
            if before.count("<a ") > before.count("</a>"):
                continue
            done.add(path)
            text = text[:m.start()] + f'<a href="{href_prefix}yacht-fuel/{path}">{m.group(0)}</a>' + text[m.end():]
        parts[i] = text
    return "".join(parts)
