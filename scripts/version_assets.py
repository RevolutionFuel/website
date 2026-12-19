"""Stamp content hashes onto the site's JavaScript imports and data files.

GitHub Pages lets browsers cache files for 10 minutes, so after an update a
visitor can get a mix of old and new scripts. Each relative import (static or import('./x.js'), and the
sea-grid data file and routing worker) is rewritten to include ?v=<hash of the
file>, so a changed file always has a new address. Run automatically by
build_pages.py; safe to run repeatedly.
"""
import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JS = ROOT / "assets" / "js"
DATA = ROOT / "assets" / "data"

IMPORT = re.compile(r"(from\s+'\./)([\w-]+\.js)(?:\?v=[0-9a-f]+)?(')")
DYNAMIC = re.compile(r"(import\('\./)([\w-]+\.js)(?:\?v=[0-9a-f]+)?(')")
WORKER = re.compile(r"(new URL\('\./)([\w-]+\.js)(?:\?v=[0-9a-f]+)?(')")
DATAFILE = re.compile(r"(new URL\('\.\./data/)([\w.-]+)(?:\?v=[0-9a-f]+)?(')")


def digest(path):
    return hashlib.sha1(path.read_bytes()).hexdigest()[:8]


def deps(path):
    text = path.read_text(encoding="utf-8")
    return ({m.group(2) for m in IMPORT.finditer(text)} | {m.group(2) for m in DYNAMIC.finditer(text)}
            | {m.group(2) for m in WORKER.finditer(text)})


def stamp(path):
    text = path.read_text(encoding="utf-8")
    new = IMPORT.sub(lambda m: f"{m.group(1)}{m.group(2)}?v={digest(JS / m.group(2))}{m.group(3)}", text)
    new = DYNAMIC.sub(lambda m: f"{m.group(1)}{m.group(2)}?v={digest(JS / m.group(2))}{m.group(3)}", new)
    new = WORKER.sub(lambda m: f"{m.group(1)}{m.group(2)}?v={digest(JS / m.group(2))}{m.group(3)}", new)
    new = DATAFILE.sub(lambda m: f"{m.group(1)}{m.group(2)}?v={digest(DATA / m.group(2))}{m.group(3)}", new)
    if new != text:
        path.write_text(new, encoding="utf-8")


def main():
    # Stamp dependencies before the files that import them, so each hash reflects
    # the final content of the file it points at.
    files = {p.name: p for p in JS.glob("*.js")}
    done = set()

    def visit(name, trail=()):
        if name in done or name not in files:
            return
        if name in trail:
            raise SystemExit(f"Import cycle: {' -> '.join(trail + (name,))}")
        for d in deps(files[name]):
            visit(d, trail + (name,))
        stamp(files[name])
        done.add(name)

    for name in sorted(files):
        visit(name)


if __name__ == "__main__":
    main()
