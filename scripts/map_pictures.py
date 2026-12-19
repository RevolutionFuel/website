"""Write the map pictures into the location pages (19 Dec 2026).

Each location page's map box gets the picture of its map made by tools/map-shots/render.mjs (listed in
assets/img/maps/manifest.json): a <picture> with the phone and desktop versions, which the page shows at once;
assets/js/location-map.js starts the live map over it when someone shows interest. Port pages also get the
place's position (data-wx) so the weather can show over the picture before the live map is running.

Safe to run repeatedly: an existing picture is replaced. Pages without a picture yet keep the live map as
before. Run after the location pages are built (build_locations.py) and before responsive_images.py and the
first-view styles (tools/critical-css), as the build workflow does; after building pages by hand, run it too.
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAPS = "assets/img/maps/"
MANIFEST = ROOT / MAPS / "manifest.json"

# the map box, with any picture already in it
BOX = re.compile(r'<div class="loc-map(?: has-pic)?"((?:(?!>).)*?)\sdata-map="([^"]+)"([^>]*)>(.*?)</div>(?=\n)', re.S)
ATTR = re.compile(r'\s(?:data-wx|tabindex|aria-label)="[^"]*"')
H1 = re.compile(r'<h1>.*?<span>(.*?)</span></h1>', re.S)


def picture(prefix, m, name):
    p, d = m["p"], m["d"]
    alt = html.escape("Map of every Revolution Fuel yacht fuel location" if name == "the world"
                      else f"Map of {name} and the yacht fuel locations around it", quote=True)
    return (f'<picture class="map-pic">'
            f'<source media="(max-width: 760px)" srcset="{prefix}{MAPS}{p["file"]}?v={p["v"]}" width="{p["w"]}" height="{p["h"]}">'
            f'<img src="{prefix}{MAPS}{d["file"]}?v={d["v"]}" alt="{alt}" width="{d["w"]}" height="{d["h"]}" fetchpriority="high">'
            f'</picture>')


def main():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8")) if MANIFEST.exists() else {}
    changed = with_pic = 0
    for page in sorted((ROOT / "yacht-fuel").rglob("index.html")):
        text = page.read_text(encoding="utf-8")
        if 'class="loc-map' not in text:
            continue
        rel = page.parent.relative_to(ROOT).as_posix() + "/"
        prefix = "../" * rel.count("/")
        m = manifest.get(rel)
        ok = bool(m and "p" in m and "d" in m and all((ROOT / MAPS / m[v]["file"]).exists() for v in ("p", "d")))
        h1 = H1.search(text)
        title = html.unescape(re.sub(r"<[^>]+>", "", h1.group(1))).strip() if h1 else ""
        name = re.sub(r"^Yacht fuel (?:at|in|on|for) ", "", title) or "this place"     # "Yacht fuel at Gibraltar port" -> "Gibraltar port"
        if rel == "yacht-fuel/":          # the Ports page: every location
            name = "the world"

        def fix(b):
            before, cfg, after = ATTR.sub("", b.group(1)), b.group(2), ATTR.sub("", b.group(3))
            focus = json.loads(html.unescape(cfg)).get("focus")
            if not ok or focus not in ("group", "port", "all"):
                return f'<div class="loc-map"{before} data-map="{cfg}"{after}></div>'
            self_pos = m["d"].get("self") or m["p"].get("self")
            wx = f' data-wx="{self_pos[0]:.4f},{self_pos[1]:.4f}"' if focus == "port" and self_pos else ""
            label = html.escape(f"Map of {name}. Point at it, tap it or tab to it to use the live map.", quote=True)
            return (f'<div class="loc-map has-pic"{before} data-map="{cfg}"{after}{wx} tabindex="0" aria-label="{label}">'
                    f'{picture(prefix, m, name)}</div>')

        new = BOX.sub(fix, text, count=1)
        if ok:
            with_pic += 1
        if new != text:
            page.write_text(new, encoding="utf-8")
            changed += 1
    print(f"Map pictures: {with_pic} pages with a picture, {changed} pages updated")


if __name__ == "__main__":
    main()
