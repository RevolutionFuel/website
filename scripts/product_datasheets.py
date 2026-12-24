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
    m = re.search(r"pdfUrl\s*=\s*'(https://www\.shell-livedocs\.com/[^']+\.pdf)'", page)
    return m.group(1) if m else None


def pdf_text(path):
    try:
        return subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, timeout=60).stdout
    except Exception:
        return ""


NUM = r"(-?<?>?\s?\d+(?:[.,]\d+)?)"
FIGURES = [   # (field in products, pattern on the TDS's "Typical Physical Characteristics" lines)
    ("viscosity_40c", r"Kinematic\s+Viscosity\s*@?\s*40"),
    ("viscosity_100c", r"Kinematic\s+Viscosity\s*@?\s*100"),
    ("viscosity_index", r"Viscosity\s+Index"),
    ("density_15c", r"Density\s*@?\s*15"),
    ("base_number", r"(Total\s+)?Base\s+Number"),
    ("sulphated_ash_pct", r"Sulphated\s+Ash"),
    ("flash_point_c", r"Flash\s+Point"),
    ("pour_point_c", r"Pour\s+Point"),
]


def read_tds(text):
    """Version, date and the typical figures from a Shell TDS."""
    out = {}
    m = re.search(r"\bv(\d+(?:\.\d+)+)\b", text)
    if m:
        out["version"] = m.group(1)
    m = re.search(r"\b(\d{2})\.(\d{2})\.(20\d{2})\b", text)
    if m:
        out["issued"] = f"{m.group(3)}-{m.group(2)}-{m.group(1)}"
    figs = {}
    for line in text.splitlines():
        for field, pat in FIGURES:
            if field in figs or not re.search(pat, line, re.I):
                continue
            nums = re.findall(NUM, re.sub(r"@\s*-?\d+\s*°?\s*C|ASTM\s*D\s*\d+|ISO\s*\d+|IP\s*\d+|mm2|mm²|kg/m3|kg/m³|kg/l|mg\s*KOH/g", " ", line))
            if nums:
                v = nums[-1].replace(",", ".").replace(" ", "")
                try:
                    if field == "density_15c" and float(v.lstrip("<>")) < 5:
                        v = f"{float(v.lstrip('<>')) * 1000:g}"
                except ValueError:
                    pass
                figs[field] = v
    if figs:
        out["values"] = figs
    return out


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
        f"- Searched: {len(todo)} Shell products\n- With data sheets: {len(found)}\n- Updated by Shell since the last run: {len(changed)}\n"
        f"- Not found: {len(missing)}\n\n"
        + ("## Updated\n\n" + "".join(f"- {c}\n" for c in changed) + "\n" if changed else "")
        + ("## Not found (check the name, or add the sheet by hand)\n\n" + "".join(f"- {n}: {why}\n" for n, why in missing) if missing else ""),
        encoding="utf-8")
    print(f"Data sheets: {len(found)} of {len(todo)} products, {len(changed)} updated, {len(missing)} not found")


if __name__ == "__main__":
    main()
