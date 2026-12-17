#!/usr/bin/env python3
"""Try the https:// version of official websites still stored as http:// (pre-launch list B13).

Reads tools/website-candidates/https-check.txt (one address per line) and writes
https-results.txt: for each address, whether https works (status and final address after
redirects) and where the http address itself ends up. Nothing is written to the database;
a person (or Claude) updates ports.website_url from the results. Runs in GitHub Actions
(the workflow "Check https websites").
"""
import ssl
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DIR = Path(__file__).resolve().parent.parent / "tools" / "website-candidates"
UA = "Mozilla/5.0 (compatible; RevolutionFuelWebsiteCheck/1.0; +https://www.revolutionfuel.com)"


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with urllib.request.urlopen(req, timeout=25, context=ssl.create_default_context()) as r:
            return r.status, r.geturl(), ""
    except urllib.error.HTTPError as e:
        return e.code, e.geturl() or url, ""
    except Exception as e:                                  # noqa: BLE001
        return 0, "", type(e).__name__ + ": " + str(e)[:80]


def check(url):
    https = "https://" + url[len("http://"):]
    s1, f1, e1 = fetch(https)
    s2, f2, e2 = fetch(url)
    ok = 200 <= s1 < 400 and f1.startswith("https://")
    return f"{url}\thttps {'OK' if ok else 'FAIL'} {s1} {f1 or '-'}{(' ' + e1) if e1 else ''}\thttp-ends {s2} {f2 or '-'}{(' ' + e2) if e2 else ''}"


def main():
    urls = [x.strip() for x in (DIR / "https-check.txt").read_text(encoding="utf-8").splitlines()
            if x.strip() and not x.startswith("#")]
    with ThreadPoolExecutor(8) as pool:
        lines = list(pool.map(check, urls))
    (DIR / "https-results.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    sys.exit(main())
