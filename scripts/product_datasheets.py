"""Fetch the data sheets for the products we supply and keep the site's copies up to date (John, 24 Dec 2026).

John has the publishers' written permission (Shell, Mobil, MTU; technical and safety data sheets) for the site to
host their data sheets on the product pages. This script fetches Shell's (and AeroShell's) from Shell's public
product catalogue, epc.shell.com, for the United Kingdom in English:

    search the product by name -> its TDS and MSDS links -> the download page -> the PDF on shell-livedocs.com

Only exact name matches are taken. For each one it writes:

    assets/docs/products/<product-slug>-tds.pdf and -sds.pdf      the site's copies (replaced when Shell's changes)
    products/datasheets.json                                       what was found: version, date, figures read from
                                                                   the TDS; build_products.py shows the buttons and
                                                                   fills missing typical values from it
    tools/datasheets/report.md                                     found, changed, not found (for John to check)

The extracted text of each TDS goes to /tmp/datasheet-text (uploaded as a workflow artifact), for writing the
product descriptions in our own words. Nothing here prints data or secrets; it uses no keys at all.

Run by the "Product data sheets" workflow (by hand, and on the 3rd of each month to pick up new versions):
    python3 scripts/product_datasheets.py [--only slug,slug] [--limit N]
"""
import hashlib
import html
import http.cookiejar
import json
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_products import label, plan  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "assets" / "docs" / "products"
INDEX = ROOT / "products" / "datasheets.json"
REPORT = ROOT / "tools" / "datasheets" / "report.md"
TEXT = Path("/tmp/datasheet-text")
EPC = "https://www.epc.shell.com"
UA = "Mozilla/5.0 (compatible; RevolutionFuelWebsite/1.0; +https://www.revolutionfuel.com/; data sheets for products we supply)"
LUBRICANTS = "1247422"   # epc business type "Shell lubricants"

opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))


def fetch(url, data=None, binary=False):
    body = urllib.parse.urlencode(data).encode() if data is not None else None
    req = urllib.request.Request(url if url.startswith("http") else EPC + url, data=body, headers={"User-Agent": UA})
    for attempt in range(3):
        try:
            with opener.open(req, timeout=60) as r:
                raw = r.read()
            time.sleep(1.0)                                   # gently: one request a second
            return raw if binary else raw.decode("utf-8", "replace")
        except Exception:
            if attempt == 2:
                raise
            time.sleep(5 * (attempt + 1))


def token(page):
    m = re.search(r'name="__RequestVerificationToken"[^>]*value="([^"]+)"', page)
    return m.group(1) if m else ""


def start_session():
    page = fetch("/home/HomeSetup?inLang=EN")
    page = fetch("/Home/HomeSetup", {"countryId": "GB", "__RequestVerificationToken": token(page)})
    page = fetch("/Home/BusinessType", {"businessTypeId": LUBRICANTS, "__RequestVerificationToken": token(page)})
    return token(page)


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", html.unescape(s).lower()).strip()


def search(name, tok):
    """The EN TDS and MSDS request links for the product whose name matches exactly."""
    q = re.sub(r"^Shell\s+", "", name)
    page = fetch("/Product/ProductList", {"searchTextBoxValue": q, "radioButtonValue": "ProdName", "__RequestVerificationToken": tok})
    rows = re.split(r'<tr[\s>]', page)
    for row in rows:
        m = re.search(r'href="/Product/Product\?productId=\d+"[^>]*>(.*?)</a>', row, re.S)
        if not m or norm(re.sub(r"<[^>]+>", "", m.group(1))) != norm(name):
            continue
        links = {}
        for href, kind in re.findall(r'href="(/DocumentManagement/DocumentRequest/\d+\?[^"]*Type=(TDS|MSDS))"[^>]*>\s*(?:<span[^>]*>)?\s*EN\s*<', row):
            links.setdefault("tds" if kind == "TDS" else "sds", html.unescape(href))
        return links, token(page) or tok
    return {}, token(page) or tok


def pdf_url(request_link):
    page = fetch(request_link)
    m = re.search(r'href="(/DocumentManagement/DocumentDownload\?[^"]+)"', page)
    if not m:
        return None
    page = fetch(html.unescape(m.group(1)))
    # most TDS come from shell-livedocs.com; safety data sheets and some TDS from Shell's own document store
    m = re.search(r"pdfUrl\s*=\s*'(https://www\.shell-livedocs\.com/[^']+\.pdf)'", page) or \
        re.search(r"pdfDownload\s*=\s*'(https://epcprod\.azurewebsites\.net/DocumentManagement/BlobDocumentDownload\?DocId=\d+)'", page)
    return html.unescape(m.group(1)) if m else None


def pdf_text(path):
    try:
        return subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, timeout=60).stdout
    except Exception:
        return ""


FIGURES = [   # (field in products, label on the TDS, temperature for viscosities)
    ("viscosity_grade", r"^(SAE|ISO)\b.*(grade|class)|^NLGI", None),
    ("viscosity_40c", r"^Kinematic\s+Viscosity", "40"),
    ("viscosity_100c", r"^Kinematic\s+Viscosity", "100"),
    ("viscosity_index", r"^Viscosity\s+Index", None),
    ("density_15c", r"^Density", "15"),
    ("base_number", r"^(Total\s+)?Base\s+Number", None),
    ("sulphated_ash_pct", r"^Sulphated\s+Ash", None),
    ("flash_point_c", r"^Flash\s+Point", None),
    ("pour_point_c", r"^Pour\s+Point", None),
]
METHOD = re.compile(r"\b(ASTM|ISO|IP|CEC|DIN|EN|NF|JIS)\s*[A-Z]?\s*\d[\w./-]*")


def temperature(rec):
    """'@400C' is 40 °C (the degree sign comes out of the PDF as a 0), '@1000C' 100 °C, '@40 C' 40 °C."""
    m = re.search(r"@\s*(-?\d+?)0C", rec) or re.search(r"@\s*(-?\d+)\s+C", rec)
    return m.group(1) if m else None


def records(text):
    """The Typical Physical Characteristics table as one string per property (values often wrap to a second line)."""
    m = re.search(r"Typical Physical Characteristics(.*?)(These characteristics are typical|Health, Safety|$)", text, re.S)
    if not m:
        return []
    out = []
    for line in m.group(1).splitlines():
        if not line.strip() or re.match(r"\s*Properties\b", line) or re.search(r"Page \d+ of \d+|\d{2}\.\d{2}\.20\d{2}", line):
            continue                                          # headings and the page footer (name, version, date)
        if re.match(r"\s{1,8}[A-Za-z]", line) and not re.match(r"\s{20,}", line):
            out.append(line.strip())
        elif out:
            out[-1] += " " + line.strip()
    return out


def value_of(rec):
    ms = list(METHOD.finditer(rec))
    tail = rec[ms[-1].end():] if ms else rec
    tail = re.sub(r"@\s*-?\d+\s*0?\s*C\s*0?", " ", tail)
    m = re.search(r"([<>]?\s*-?\d[\d ]*(?:[.,]\d+)?(?:\s*/\s*\d+)?|[0-9]+W-?[0-9]+)\s*$", tail.strip())
    if not m:
        return None
    v = m.group(1).replace(" ", "").replace(",", ".")
    return v or None


def read_tds(text):
    """Version, date and the typical figures from a Shell TDS."""
    out = {}
    m = re.search(r",\s*v\s?(\d+(?:\.\d+)+)\s", text) or re.search(r"\bv\s?(\d+\.\d+)\b", text)
    if m:
        out["version"] = m.group(1)
    m = re.search(r"\b(\d{2})\.(\d{2})\.(20\d{2})\b", text)
    if m:
        out["issued"] = f"{m.group(3)}-{m.group(2)}-{m.group(1)}"
    figs = {}
    for rec in records(text):
        for field, pat, temp in FIGURES:
            if field in figs or not re.search(pat, rec, re.I):
                continue
            if temp and temperature(rec) != temp:
                continue
            v = value_of(rec)
            if v is None:
                continue
            if field == "density_15c":
                try:
                    f = float(v.lstrip("<>"))
                    v = f"{f * 1000:g}" if f < 5 else f"{f:g}"
                except ValueError:
                    continue
            figs[field] = v
            break
    if figs:
        out["values"] = figs
    return out


# ---------- Mobil (ExxonMobil's product library; one data sheet per series) ----------
MOBIL = ROOT / "tools" / "datasheets" / "mobil-series.json"
XOM = "https://www.exxonmobil.com"
MOBIL_FIELDS = [
    ("viscosity_grade", r"^(Grade|SAE Grade|ISO Viscosity Grade|Viscosity Grade|NLGI Grade)\b"),
    ("viscosity_40c", r"Kinematic Viscosity\s*@\s*40\b"),
    ("viscosity_100c", r"Kinematic Viscosity\s*@\s*100\b"),
    ("viscosity_index", r"^Viscosity Index"),
    ("density_15c", r"^Density\s*@\s*15\b"),
    ("base_number", r"Base Number"),
    ("sulphated_ash_pct", r"Ash,?\s*Sulfated|Sulfated Ash|Sulphated Ash"),
    ("flash_point_c", r"^Flash Point"),
    ("pour_point_c", r"^Pour Point"),
]


def mobil_pdf_url(segment, slug):
    # the library's own addresses sometimes drop the hyphen in viscosity grades (…-mx-15w40)
    for cand in dict.fromkeys([slug, re.sub(r"(\d+w)-(\d+)", r"\1\2", slug)]):
        try:
            page = fetch(f"{XOM}/en/{segment}/{cand}/pds-gb")
        except Exception:
            continue
        m = re.search(r'href="(https://[^"]*PdfGeneratorHandler\.ashx\?component=PDS[^"]+)"', page)
        if m:
            return urllib.parse.quote(html.unescape(m.group(1)), safe=":/?&=%-._~")   # the address can contain spaces
    return None


class _Tables(__import__("html.parser").parser.HTMLParser):
    """The tables on a Mobil PDS page, as lists of rows of cell text."""
    def __init__(self):
        super().__init__()
        self.tables, self.row, self.cell = [], None, None

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.tables.append([])
        elif tag == "tr" and self.tables:
            self.row = []
        elif tag in ("td", "th") and self.row is not None:
            self.cell = []

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.cell is not None and self.row is not None:
            self.row.append(re.sub(r"\s+", " ", "".join(self.cell)).strip())
            self.cell = None
        elif tag == "tr" and self.row is not None and self.tables:
            self.tables[-1].append(self.row)
            self.row = None

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)


def tidy_grade(g):
    """'MOBIL DTE 21 ULTRA' -> 'Mobil DTE 21 Ultra' (short codes and anything with a digit stay as they are)."""
    g = re.sub(r"\s+", " ", g).strip()
    if not g.isupper():
        return g
    return " ".join(w if len(w) <= 3 or re.search(r"\d", w) or w in ("SHC", "XMP", "OGL", "HSD", "DTE") else w.title() for w in g.split())


def mobil_figures(pdf_url):
    """Typical figures, grade by grade, from the PDS page on mobil.com that the PDF is made from (its HTML table is
    far more reliable than the PDF's text)."""
    m = re.search(r"downloadUrl=(https?://[^?]+?)/pdsdownload/([^?&]+)", urllib.parse.unquote(pdf_url))
    if not m:
        return {}
    base = re.sub(r"^https?://www\.exxonmobil\.com", "https://www.mobil.com", m.group(1)).lower().replace(" ", "-")
    try:
        page = fetch(f"{base}/pds/{m.group(2).lower()}")
    except Exception:
        return {}
    t = _Tables()
    t.feed(page)
    table = next((tb for tb in t.tables if tb and tb[0] and tb[0][0].lower().startswith("property")), None)
    if not table:
        return {}
    grades = [g for g in table[0][1:]] or ["grade"]
    per = {g: {} for g in grades}
    for row in table[1:]:
        if len(row) < 2:
            continue
        for field, pat in MOBIL_FIELDS:
            if re.search(pat, row[0], re.I):
                for g, x in zip(grades, row[1:]):
                    x = x.replace(",", ".").strip()
                    if not x or x in ("-", "–"):
                        continue
                    if field == "viscosity_grade":
                        per[g].setdefault(field, re.sub(r"^(SAE|ISO( VG)?|NLGI)\s*", "", x))
                        continue
                    x = re.sub(r"\s", "", x)
                    if field == "density_15c":
                        try:
                            f = float(x.lstrip("<>"))
                            x = f"{f * 1000:g}" if f < 5 else f"{f:g}"
                        except ValueError:
                            continue
                    per[g].setdefault(field, x)
                break
    per = {tidy_grade(g): v for g, v in per.items() if v}
    out = {"grades": per} if per else {}
    if len(per) == 1:
        out["values"] = next(iter(per.values()))
    elif per:
        vg = [v.get("viscosity_grade") for v in per.values() if v.get("viscosity_grade")]
        if vg:
            out["values"] = {"viscosity_grade": ", ".join(vg)}
    return out


def cells(line):
    return [c.strip() for c in re.split(r"\s{2,}", line.strip()) if c.strip()]


def read_mobil(text):
    """Date and typical figures, grade by grade, from a Mobil PDS ('Properties and Specifications' table)."""
    out = {}
    m = re.search(r"\b(\d{2})\.(\d{2})\.(20\d{2})\b", text)
    if m:
        out["issued"] = f"{m.group(3)}-{m.group(2)}-{m.group(1)}"
    start = re.search(r"(Properties and Specifications|Typical Properties)", text)
    if not start:
        return out
    lines = text[start.end():].splitlines()
    grades, rows, carry = None, {}, ""
    for line in lines:
        if re.search(r"Health and Safety|Page \d+ of \d+|All trademarks", line):
            if grades and rows:
                if re.search(r"Health and Safety|All trademarks", line):
                    break
                continue
            continue
        c = cells(line)
        if not c:
            continue
        if grades is None and c[0].lower().startswith("property"):
            grades = c[1:] or ["-"]
            continue
        if grades is None:
            continue
        n = len(grades)
        vals = [x for x in c if re.fullmatch(r"(SAE|ISO|NLGI)?\s*[<>]?\s*-?\d[\w.,/-]*", x)]
        if len(c) > n and len(vals) >= n:
            label = carry + " ".join(c[:-n])
            carry = ""
            for field, pat in MOBIL_FIELDS:
                if re.search(pat, label, re.I) and field not in rows:
                    rows[field] = c[-n:]
                    break
        elif len(c) == 1 and not vals:
            carry = (carry + " " + c[0]).strip() + " "
    if not grades or not rows:
        return out
    per = {}
    for i, g in enumerate(grades):
        v = {}
        for field, vs in rows.items():
            x = vs[i].replace(",", ".")
            if field == "viscosity_grade":
                v[field] = re.sub(r"^(SAE|ISO|NLGI)\s*", "", x)
                continue
            x = re.sub(r"\s", "", x)
            if field == "density_15c":
                try:
                    f = float(x.lstrip("<>"))
                    x = f"{f * 1000:g}" if f < 5 else f"{f:g}"
                except ValueError:
                    continue
            v[field] = x
        per[g if g != "-" else "grade"] = v
    out["grades"] = per
    if len(per) == 1:
        out["values"] = next(iter(per.values()))
    else:
        vg = [g.get("viscosity_grade") for g in per.values() if g.get("viscosity_grade")]
        if vg:
            out["values"] = {"viscosity_grade": ", ".join(vg)}
    return out


def mobil(items, index, only, found, changed, missing):
    series = json.loads(MOBIL.read_text())["series"]
    for it in items:
        name, slug = label(it["p"]), it["slug"]
        src = series.get(name)
        if not src or (only and slug not in only):
            continue
        try:
            url = mobil_pdf_url(src["segment"], src["slug"])
            data = fetch(url, binary=True) if url else None
        except Exception as e:
            data = None
        if not data or not data.startswith(b"%PDF"):
            missing.append((name, "Mobil data sheet not downloadable"))
            continue
        entry = index.get(slug, {"publisher": "Mobil", "docs": {}})
        entry["publisher"] = "Mobil"
        path = DOCS / f"{slug}-tds.pdf"
        digest = hashlib.sha256(data).hexdigest()[:16]
        old = entry["docs"].get("tds", {})
        if old.get("sha") != digest:
            path.write_bytes(data)
            if old:
                changed.append(f"{name} TDS")
        text = pdf_text(path)
        (TEXT / f"{slug}-tds.txt").write_text(text, encoding="utf-8")
        info = mobil_figures(url) or read_mobil(text)
        doc = {"file": f"assets/docs/products/{path.name}", "sha": digest, "bytes": len(data), "checked": time.strftime("%Y-%m-%d")}
        entry["docs"]["tds"] = doc                       # (the PDF is made on request, so its date is the download date)
        for k in ("values", "grades"):
            if info.get(k):
                entry[k] = info[k]
        index[slug] = entry
        found.append(name)



def main():
    only = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else None
    limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else 10 ** 6
    from build_locations import rest
    products = rest("products", "id,name,public_name,public_group,public_family,public_sort", "&public_visible=eq.true")
    ranges = rest("product_ranges", "name,maker,kind,public_summary,public_description,public_sort")
    makers = {r["name"]: r.get("maker") for r in ranges}
    items, _, _ = plan(products, ranges)
    todo = [it for it in items if it["fam"] and makers.get(it["fam"]) == "Shell" and (not only or it["slug"] in only)][:limit]
    index = json.loads(INDEX.read_text()) if INDEX.exists() else {}
    DOCS.mkdir(parents=True, exist_ok=True)
    TEXT.mkdir(parents=True, exist_ok=True)
    found, changed, missing = [], [], []
    mobil(items, index, only, found, changed, missing)
    tok = start_session()
    for it in todo:
        name, slug = label(it["p"]), it["slug"]
        try:
            links, tok = search(name, tok)
        except Exception as e:
            missing.append((name, f"search failed ({type(e).__name__})"))
            continue
        if not links:
            missing.append((name, "no exact match in Shell's UK catalogue"))
            continue
        entry = index.get(slug, {"publisher": "Shell", "docs": {}})
        for kind, req in links.items():
            try:
                url = pdf_url(req)
                data = fetch(url, binary=True) if url else None
            except Exception:
                data = None
            if not data or not data.startswith(b"%PDF"):
                missing.append((name, f"{kind.upper()} not downloadable"))
                continue
            path = DOCS / f"{slug}-{kind}.pdf"
            digest = hashlib.sha256(data).hexdigest()[:16]
            old = entry["docs"].get(kind, {})
            if old.get("sha") != digest:
                path.write_bytes(data)
                if old:
                    changed.append(f"{name} {kind.upper()}")
            doc = {"file": f"assets/docs/products/{path.name}", "sha": digest, "bytes": len(data), "checked": time.strftime("%Y-%m-%d")}
            text = pdf_text(path)
            if kind == "tds":
                (TEXT / f"{slug}-tds.txt").write_text(text, encoding="utf-8")
                info = read_tds(text)
                doc.update({k: info[k] for k in ("version", "issued") if k in info})
                if info.get("values"):
                    entry["values"] = info["values"]
            else:
                m = re.search(r"\bVersion\s+(\d+(?:\.\d+)*)", text)
                if m:
                    doc["version"] = m.group(1)
            entry["docs"][kind] = doc
        if entry["docs"]:
            index[slug] = entry
            found.append(name)
    INDEX.write_text(json.dumps(index, indent=1, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(
        f"# Product data sheets\n\nLast run {time.strftime('%Y-%m-%d %H:%M')} UTC, Shell's UK catalogue (epc.shell.com), English.\n\n"
        f"- Searched: {len(todo)} Shell products and the Mobil series in tools/datasheets/mobil-series.json\n- With data sheets: {len(found)}\n- Updated by Shell since the last run: {len(changed)}\n"
        f"- Not found: {len(missing)}\n\n"
        + ("## Updated\n\n" + "".join(f"- {c}\n" for c in changed) + "\n" if changed else "")
        + ("## Not found (check the name, or add the sheet by hand)\n\n" + "".join(f"- {n}: {why}\n" for n, why in missing) if missing else ""),
        encoding="utf-8")
    print(f"Data sheets: {len(found)} of {len(todo)} products, {len(changed)} updated, {len(missing)} not found")


if __name__ == "__main__":
    main()
