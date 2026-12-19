#!/usr/bin/env python3
"""Smaller copies of the site's photos, and srcset/sizes on every <img> that shows one (pre-launch list E1).

Runs after the other builders (build-locations.yml), and can be run by hand: python3 scripts/responsive_images.py

1. Photos in assets/img/locations/, assets/img/own/ and assets/img/site/ get WebP copies in assets/img/r/:
   480 and 960 px wide for all of them, plus 1280 px for stock and own photos at least 1400 px wide.
   Copies are only made once: assets/img/r/manifest.json remembers each source by its content hash.
2. Big JPEG originals (location photos from Wikimedia Commons arrive at around 600 KB) are re-saved once at
   quality 82 and at most 1600 px wide. They stay JPEG: they are the fallback and the link-preview image.
3. Every built page: each <img> of one of those photos gets srcset (the WebP copies plus the original),
   sizes to suit where it sits, and its real width and height so the text does not jump as it loads.
4. Copies whose photo has gone are deleted.

Team portraits (480 px), the share image and the hero poster are already small and are left alone.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "assets" / "img"
OUT = IMG / "r"
MANIFEST = OUT / "manifest.json"
FOLDERS = ("locations", "own", "site")
WIDTHS = (480, 960)
BIG = 1280                      # extra copy for stock and own photos at least 1400 px wide
JPEG_MAX_W, JPEG_Q, JPEG_REDO_KB = 1600, 82, 330
WEBP_Q = 78
SKIP_DIRS = {".git", "brand", "tools", "node_modules", "scripts", "dist"}   # dist: the published copy (assemble.sh)

# Where each photo sits on the page decides the sizes attribute (CSS: site.css).
SIZES = [
    # location side column; on phones the 960 px copy is enough (sharp at 2.5x), so sizes caps it at 320px
    ("loc-photo", "(min-width: 900px) 20rem, (min-width: 52rem) 50rem, min(100vw, 320px)"),
    ("photo-band", "100vw"),                                                        # full-width bands
]
DEFAULT_SIZES = "(min-width: 900px) 33vw, (min-width: 600px) 50vw, 100vw"           # figures in a grid


def copy_name(src, w):
    return f"{src.parent.name}-{src.stem}-{w}.webp"


def widths_for(w, folder):
    ws = [x for x in WIDTHS if x < w]
    if folder != "locations" and w >= 1400:      # stock and own photos fill wider spaces: one more step
        ws.append(BIG)
    return ws


def process_images():
    OUT.mkdir(parents=True, exist_ok=True)
    try:
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        manifest = {}
    info, keep, made = {}, set(), 0
    for folder in FOLDERS:
        for src in sorted((IMG / folder).glob("*")):
            if src.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp"):
                continue
            rel = src.relative_to(IMG).as_posix()
            st = src.stat()
            m = manifest.get(rel)
            digest = hashlib.sha1(src.read_bytes()).hexdigest()[:12]   # not the date: a git checkout resets it
            fresh = m and m.get("sha") == digest
            if fresh and m["copies"] == widths_for(m["w"], folder) and all((OUT / copy_name(src, w)).exists() for w in m["copies"]):
                info[rel] = m
                keep.update(copy_name(src, w) for w in m["copies"])
                continue
            with Image.open(src) as im:
                im = ImageOps.exif_transpose(im)
                if im.mode not in ("RGB", "RGBA"):
                    im = im.convert("RGB")
                # once only: shrink heavy JPEG originals (never twice: the manifest remembers the result)
                if src.suffix.lower() in (".jpg", ".jpeg") and not m and \
                        (st.st_size > JPEG_REDO_KB * 1024 or im.width > JPEG_MAX_W):
                    if im.width > JPEG_MAX_W:
                        im = im.resize((JPEG_MAX_W, round(im.height * JPEG_MAX_W / im.width)), Image.LANCZOS)
                    im.convert("RGB").save(src, "JPEG", quality=JPEG_Q, optimize=True, progressive=True)
                    st = src.stat()
                    digest = hashlib.sha1(src.read_bytes()).hexdigest()[:12]
                w, h = im.size
                copies = widths_for(w, folder)
                for cw in copies:
                    small = im.resize((cw, round(h * cw / w)), Image.LANCZOS)
                    small.save(OUT / copy_name(src, cw), "WEBP", quality=WEBP_Q, method=5)
                    made += 1
            info[rel] = manifest[rel] = {"w": w, "h": h, "copies": copies,
                                         "bytes": st.st_size, "sha": digest}
            keep.update(copy_name(src, x) for x in copies)
    for rel in [r for r in manifest if r not in info]:
        del manifest[rel]
    gone = 0
    for f in OUT.glob("*.webp"):
        if f.name not in keep:
            f.unlink()
            gone += 1
    MANIFEST.write_text(json.dumps(manifest, indent=0, sort_keys=True), encoding="utf-8")
    print(f"Photos: {len(info)}; {made} copies made, {gone} old copies removed.")
    return info


IMG_TAG = re.compile(r"<img\b[^>]*>", re.I)
SRC = re.compile(r'\bsrc="([^"]*?)assets/img/((?:' + "|".join(FOLDERS) + r')/[^"/?]+)(\?v=[0-9a-f]+)?"')


def attr_set(tag, name, value):
    pat = re.compile(r'\s' + name + r'="[^"]*"')
    if pat.search(tag):
        return pat.sub(f' {name}="{value}"', tag, count=1)
    return tag[:-1].rstrip("/").rstrip() + f' {name}="{value}">'


def rewrite_page(path, info):
    html = path.read_text(encoding="utf-8")

    def one(mt):
        tag = mt.group(0)
        sm = SRC.search(tag)
        if not sm:
            return tag
        prefix, rel, ver = sm.group(1), sm.group(2), sm.group(3) or ""
        m = info.get(rel)
        if not m:
            return tag
        before = html[max(0, mt.start() - 300):mt.start()]
        fig = before[before.rfind("<figure"):] if "<figure" in before else ""
        sizes = next((s for cls, s in SIZES if cls in fig), DEFAULT_SIZES)
        stem = Path(rel)
        v = f"?v={m['bytes'] % 0xFFFFFFFF:08x}"            # a new photo under the same name gets new copies
        parts = [f"{prefix}assets/img/r/{stem.parent.name}-{stem.stem}-{w}.webp{v} {w}w" for w in m["copies"]]
        parts.append(f"{prefix}assets/img/{rel}{ver} {m['w']}w")
        tag = attr_set(tag, "srcset", ", ".join(parts))
        tag = attr_set(tag, "sizes", sizes)
        tag = attr_set(tag, "width", str(m["w"]))
        tag = attr_set(tag, "height", str(m["h"]))
        if 'fetchpriority="high"' not in tag and "loading=" not in tag:
            tag = attr_set(tag, "loading", "lazy")
        if "decoding=" not in tag:
            tag = attr_set(tag, "decoding", "async")
        return tag

    new = IMG_TAG.sub(one, html)
    if new != html:
        path.write_text(new, encoding="utf-8")
        return True
    return False


def pages():
    for p in ROOT.rglob("*.html"):
        if not SKIP_DIRS.intersection(p.relative_to(ROOT).parts):
            yield p


def main():
    info = process_images()
    if "--images-only" in sys.argv:
        return
    changed = sum(rewrite_page(p, info) for p in pages())
    print(f"Pages updated: {changed}")


if __name__ == "__main__":
    main()
