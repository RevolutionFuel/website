"""Writes dist/sitemap.xml: every published page's own address, taken from its canonical link, so pages that
point to another page (merged ports, "moved" pages) are left out by themselves. Run after the live address
has been put into the pages (assemble.sh). A6, 19 Dec 2026."""
import re
from pathlib import Path

DIST = Path(__file__).resolve().parents[2] / "dist"
LIVE = "https://www.revolutionfuel.com/"
CANON = re.compile(r'<link rel="canonical" href="([^"]+)"')

urls = set()
for f in DIST.rglob("*.html"):
    if f.name == "404.html":
        continue
    m = CANON.search(f.read_text(encoding="utf-8", errors="ignore")[:20000])
    if m and m.group(1).startswith(LIVE):
        urls.add(m.group(1))
urls = sorted(urls, key=lambda u: (u.count("/"), u))
(DIST / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
(DIST / "yacht-fuel" / "sitemap.xml").unlink(missing_ok=True)
print(f"Sitemap: {len(urls)} pages")
