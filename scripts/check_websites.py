#!/usr/bin/env python3
"""Open proposed official websites and report what they are, for a person to check.

Reads tools/website-candidates/check.txt (one "slug url" per line), opens each page and its
contact page, and writes tools/website-candidates/check-results.txt with the final address,
the page title, and the phone numbers and emails published there. Nothing is written to the
database. Runs in GitHub Actions (the workflow "Check location websites").
"""
import html
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from site_chrome import ROOT  # noqa: E402
from website_candidates import get, read_site  # noqa: E402

DIR = ROOT / "tools" / "website-candidates"
TITLE = re.compile(r"<title[^>]*>(.*?)</title>", re.I | re.S)


def check(line):
    slug, url = line.split()[:2]
    r = read_site(url)
    title = ""
    if r["final_url"]:
        try:
            _, body = get(r["final_url"])
            m = TITLE.search(body)
            title = re.sub(r"\s+", " ", html.unescape(m.group(1))).strip()[:90] if m else ""
        except Exception:                                  # noqa: BLE001
            pass
    return (f"{slug} :: {url} :: final {r['final_url'] or '-'} :: title {title or '-'} :: "
            f"tel {', '.join(r['phones']) or '-'} :: mail {', '.join(r['emails']) or '-'}"
            + (f" :: ERR {r['error']}" if r["error"] else ""))


def main():
    lines = [x for x in (DIR / "check.txt").read_text(encoding="utf-8").splitlines() if x.strip() and not x.startswith("#")]
    with ThreadPoolExecutor(8) as ex:
        out = list(ex.map(check, lines))
    (DIR / "check-results.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
