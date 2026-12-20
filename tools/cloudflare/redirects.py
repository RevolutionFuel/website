"""Writes dist/_redirects (Cloudflare) from tools/cloudflare/redirects.csv: the old Webflow site's addresses
and where each now lives (A18). The CSV is a copy of the "Redirects" sheet of the redirect map Sheet in
the claude.ai project; after changing the Sheet, copy its first two columns here again.

- Permanent (301) redirects. Each old address is listed with and without a trailing slash.
- Rows whose old and new address are the same (the front page) are skipped, and where they differ only by
  the trailing slash only the address without it is listed: on Cloudflare a redirect wins over a file.
- Every new address is checked against dist/; a missing one is reported (never fatal: a location page can
  drop out when a place is hidden) and still written, so the visitor at least reaches the 404 page.
- A new address that is merged into another page (its canonical link names that page) is replaced by it.
Cloudflare allows 2,000 static redirects.
"""
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DIST = ROOT / "dist"


def exists(target):
    path = target.split("#", 1)[0].split("?", 1)[0].lstrip("/")
    if path == "" or path.endswith("/"):
        return (DIST / path / "index.html").is_file()
    return (DIST / path).is_file() or (DIST / path / "index.html").is_file()


def canonical(target):
    """A target page that is merged into another (its canonical link names another page, e.g. Kodiak's one
    port into the Kodiak page) is replaced by that page, so the old address leads straight to the page
    search engines are told to keep, in one step."""
    path, frag = (target.split("#", 1) + [""])[:2]
    page = DIST / path.lstrip("/") / "index.html" if path.endswith("/") else None
    if not page or not page.is_file():
        return target
    m = re.search(r'<link rel="canonical" href="https://www\.revolutionfuel\.com(/[^"]*)"', page.read_text(encoding="utf-8", errors="ignore")[:4000])
    if not m or m.group(1) == path:
        return target
    return m.group(1)


def main():
    lines, missing, seen = [], [], set()
    with open(ROOT / "tools/cloudflare/redirects.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            old, new = row["old"].strip(), row["new"].strip()
            new = re.sub(r"^(/guide/\d\d-[^/#]+)\.html", r"\1/", new)   # guide chapters are folders (20 Dec 2026)
            if not old or not new or old == new:
                continue
            if not exists(new):
                missing.append(f"{old} -> {new}")
            else:
                new = canonical(new)
            # /terms -> /terms/: only the address without the slash (the other would loop); Cloudflare
            # otherwise serves the folder's page at /terms itself, where its relative links break
            same = old.rstrip("/") == new.split("#")[0].rstrip("/")
            for src in ((old.rstrip("/"),) if same else (old.rstrip("/"), old.rstrip("/") + "/")):
                if src and src not in seen:
                    seen.add(src)
                    lines.append(f"{src} {new} 301")
    # Pages renamed on the new site (old names in yacht-fuel/ forward to the new page with a refresh note):
    # answer them with a proper 301 as well
    for f in sorted(DIST.rglob("*.html")):
        t = f.read_text(encoding="utf-8", errors="ignore")
        if 'http-equiv="refresh"' not in t:
            continue
        m = re.search(r'<link rel="canonical" href="https://www\.revolutionfuel\.com(/[^"]*)"', t)
        if not m:
            continue
        rel = "/" + f.relative_to(DIST).as_posix()
        src = rel[: -len("index.html")] if rel.endswith("/index.html") else rel
        for x in (src, src.rstrip("/")) if src.endswith("/") else (src,):
            if x and x not in seen and x != m.group(1):
                seen.add(x)
                lines.append(f"{x} {m.group(1)} 301")
    # The guide's chapters moved from guide/NN-....html into folders (20 Dec 2026): the old addresses forward
    for d in sorted((DIST / "guide").glob("[0-9][0-9]-*/index.html")):
        src, new = f"/guide/{d.parent.name}.html", f"/guide/{d.parent.name}/"
        if src not in seen:
            seen.add(src)
            lines.append(f"{src} {new} 301")
    if len(lines) > 2000:
        sys.exit(f"redirects: {len(lines)} lines, over Cloudflare's limit of 2,000")
    (DIST / "_redirects").write_text("# Old site addresses (built by tools/cloudflare/redirects.py)\n" + "\n".join(lines) + "\n", encoding="utf-8")
    print(f"Redirects: {len(lines)} rules")
    for m in missing:
        print(f"  WARNING: target not in the site: {m}")


if __name__ == "__main__":
    main()
