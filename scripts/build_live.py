"""Assemble the live site: a clean copy of the files the public site needs, in _live/.

The repository is also the staging site (GitHub Pages publishes all of it, kept out of search
engines). The live host gets only this copy: the pages, the location pages, the guide, the
tools, the assets and the brand files the pages load. Working files stay on staging:
scripts/, supabase/, content/, CLAUDE.md and READMEs, brand notes and logo test pages, the
photo and website candidate sheets, unused media. Decided 17 Dec 2026 (pre-launch list A10).

After copying, every page, stylesheet and script in the copy is checked for references to
local files (links, images, scripts, styles, imports, fetches); a reference to a file that
isn't in the copy stops the build, so nothing can go live with a missing file.

    python3 scripts/build_live.py            # build _live/ and check it

Still to come, once the host is chosen (pre-launch list I2): live settings for the copy
(SITE_URL = the real address, no "noindex", a live robots.txt and sitemap) and the upload.
"""
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import urlsplit, unquote

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_live"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from site_chrome import SITE_URL  # noqa: E402

# What goes live: (path in the repository, glob of files under it)
INCLUDE = [
    (".", "*.html"),                                      # front page, 404, forwarding pages for old addresses
    (".", "*/index.html"),                                # about/, products/, enquiry/, glossary/, voyage-planner/ ...
    ("products", "*/index.html"),                         # the specification sheets
    ("yacht-fuel", "**/*.html"),
    ("yacht-fuel", "map-data.json"),
    ("yacht-fuel", "search-index.json"),
    ("yacht-fuel", "sitemap.xml"),
    ("guide", "*.html"),
    ("tools", "*.html"),                                  # not the candidate sheets in its sub-folders
    ("assets", "**/*"),
    ("brand/02_Vector_logo_set_rebuilt", "*.svg"),
    ("brand/02_Vector_logo_set_rebuilt", "*.ico"),
    ("brand/02_Vector_logo_set_rebuilt/png", "*.png"),
    ("brand/03_Brand_pack/map-pins", "*.svg"),
    ("brand/03_Brand_pack/map-pins/png", "*.png"),
    ("brand/03_Brand_pack/colour-tokens", "*.css"),
]
# Never live, even inside an included folder
EXCLUDE = [
    re.compile(r"^_live/"),                               # the copy itself
    re.compile(r"^assets/video/"),                        # flyover films, not used by any page
    re.compile(r"^assets/img/hero-poster\.jpg$"),         # not used by any page
    re.compile(r"(^|/)README\.md$"),
    re.compile(r"(^|/)\.DS_Store$"),
]

LOCAL_REF = [
    re.compile(r'\b(?:src|href|poster|data-src)\s*=\s*"([^"]+)"'),
    re.compile(r"\bsrcset\s*=\s*\"([^\"]+)\""),
    re.compile(r"url\(\s*['\"]?([^'\")]+)['\"]?\s*\)"),
    re.compile(r"""\bimport\s*(?:[\w*{}\s,]+from\s*)?['"](\.{1,2}/[^'"]+)['"]"""),
    re.compile(r"""\bimport\(\s*['"](\.{1,2}/[^'"]+)['"]"""),
    re.compile(r"""\bnew URL\(\s*['"]([^'"$`]+)['"]\s*,\s*import\.meta\.url"""),
]


def wanted(rel):
    return not any(p.search(rel) for p in EXCLUDE)


def copy():
    if OUT.exists():
        shutil.rmtree(OUT)
    n = size = 0
    for base, pattern in INCLUDE:
        for f in sorted((ROOT / base).glob(pattern)):
            if not f.is_file():
                continue
            rel = f.relative_to(ROOT).as_posix()
            if not wanted(rel):
                continue
            dest = OUT / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dest)
            n += 1
            size += f.stat().st_size
    return n, size


def refs(path, text):
    """Local files a page, stylesheet or script refers to, as paths inside the copy.
    In scripts only imports and new URL(..., import.meta.url) are checked: links written into
    a page by a script are relative to that page, not to the script."""
    found = set()
    for rx in (LOCAL_REF[3:] if path.suffix == ".js" else LOCAL_REF):
        for m in rx.finditer(text):
            for raw in (m.group(1).split(",") if "srcset" in rx.pattern else [m.group(1)]):
                url = raw.strip().split(" ")[0]
                if url.startswith(SITE_URL):
                    url = "/" + url[len(SITE_URL):]
                if not url or url.startswith(("#", "%23", "data:", "mailto:", "tel:", "javascript:", "blob:")) or "${" in url or "{" in url:
                    continue
                parts = urlsplit(url)
                if parts.scheme or parts.netloc:
                    continue                              # another site
                p = unquote(parts.path)
                if not p:
                    continue
                target = (OUT / p.lstrip("/")) if p.startswith("/") else (path.parent / p)
                found.add(target.resolve())
    return found


def check():
    missing = {}
    for f in OUT.rglob("*"):
        if f.suffix not in (".html", ".css", ".js"):
            continue
        text = f.read_text(encoding="utf-8", errors="replace")
        for t in refs(f, text):
            ok = t.is_file() or (t.is_dir() and (t / "index.html").is_file())
            if not ok:
                try:
                    rel = t.relative_to(OUT.resolve()).as_posix()
                except ValueError:
                    rel = str(t)
                missing.setdefault(rel, set()).add(f.relative_to(OUT).as_posix())
    return missing


def main():
    n, size = copy()
    print(f"Copied {n:,} files ({size / 1e6:.0f} MB) to {OUT.relative_to(ROOT)}/")
    missing = check()
    if missing:
        print(f"\n{len(missing)} referenced file(s) are not in the live copy:")
        for rel, users in sorted(missing.items()):
            print(f"  {rel}   (from {', '.join(sorted(users)[:3])}{' ...' if len(users) > 3 else ''})")
        sys.exit(1)
    print("Every local link and file reference in the copy resolves.")


if __name__ == "__main__":
    main()
