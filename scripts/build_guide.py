"""Build the Yacht Fuel Guide pages from content/yacht-fuel-guide.md.

Usage (from the repository root):
    pip install markdown
    python3 scripts/build_guide.py

Writes guide/index.html (contents) and one page per chapter. The Markdown
file is the master copy: edit it, re-run this script, commit both.
"""
import html
import re
import shutil
from pathlib import Path

import markdown

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from glossary_links import link_terms, link_places
from site_chrome import ORG_ID, ORG_LOGO, SITE_URL, head, header, footer, cta_panel, fill_counts, relink, TAGLINE, final_path, moved
import json  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "content" / "yacht-fuel-guide.md"
OUT = ROOT / "guide"


def slugify(text):
    text = text.lower().replace("—", "-").replace("–", "-")
    text = re.sub(r"[^a-z0-9\s-]", "", text)
    text = re.sub(r"[\s-]+", "-", text).strip("-")
    return text


def strip_number(title):
    return re.sub(r"^\d+\.\s*", "", title).strip()


def split_chapters(md):
    """Return (preamble_lines, [(title, body_lines), ...]) split on H1 headings."""
    preamble, chapters = [], []
    current = None
    for line in md.splitlines():
        if line.startswith("# "):
            current = (line[2:].strip(), [])
            chapters.append(current)
        elif current is None:
            preamble.append(line)
        else:
            current[1].append(line)
    return preamble, chapters


# Search titles and headings per chapter number: (title before " | Revolution Fuel", H1 after the number).
# Kept apart from the chapter names in content/yacht-fuel-guide.md, which set the page addresses and contents list.
SEO = {
    1: ("What Is Yacht Fuel? Superyacht Fuel Explained", "What is yacht fuel? Superyacht fuel explained"),
    2: ("Types of Yacht Fuel: MGO, Diesel, HVO and Alternatives", "Types of yacht fuel: MGO, diesel, HVO and alternatives"),
    3: ("Yacht Fuel Specifications: ISO 8217 and EN 590", "Yacht fuel specifications and standards: ISO 8217 and EN 590"),
    4: ("Yacht Fuel Quality and Engine Compatibility", "Yacht fuel quality and engine compatibility"),
    5: ("Yacht Fuel Prices: How Superyacht Fuel Is Priced", "Yacht fuel prices: how superyacht fuel is priced"),
    6: ("Yacht Fuel Tax and Duty-Free Fuel Worldwide", "Yacht fuel tax, duties and duty-free fuel worldwide"),
    7: ("Superyacht Bunkering by Pipeline, Truck and Barge", "Superyacht bunkering worldwide: pipeline, road tanker and barge"),
    8: ("Yacht Bunkering Procedures and Best Practices", "Yacht bunkering procedures and best practices"),
    9: ("Bunker Disputes: Fuel Quality and Quantity Claims", "Bunker disputes: yacht fuel quality and quantity claims"),
    10: ("Yacht Fuel Storage, Treatment and Management", "Yacht fuel storage, treatment and management"),
    11: ("Yacht Fuel FAQs: Superyacht Bunkering Questions", "Yacht fuel FAQs: superyacht bunkering questions answered"),
    12: ("Worldwide Superyacht Fuel Supply", "Worldwide superyacht fuel supply from Revolution Fuel"),
}


# The guide's author, shown on its front page and every chapter (19 Dec 2026; on the chapters too, K5, 20 Dec 2026).
AUTHOR = {"name": "John Sipson", "role": "Director", "since": 2008}
# When the guide's text last changed (the "dateModified" search engines read). Update it with the text.
GUIDE_UPDATED = "2026-12-19"


def author_ld():
    return {"@type": "Person", "name": AUTHOR["name"], "jobTitle": AUTHOR["role"], "worksFor": {"@id": ORG_ID},
            "image": SITE_URL + "assets/img/team/john-avatar.webp"}


def article_ld(p, headline):
    """Structured data for a chapter: an Article by John, published by Revolution Fuel (B7; author and date K5)."""
    org = {"@type": "Organization", "@id": ORG_ID, "name": "Revolution Fuel", "url": SITE_URL,
           "logo": {"@type": "ImageObject", "url": ORG_LOGO}}
    data = {"@context": "https://schema.org", "@type": "Article", "headline": headline, "description": desc_for(p),
            "inLanguage": "en-GB", "mainEntityOfPage": SITE_URL + moved("guide/" + p["file"]), "dateModified": GUIDE_UPDATED,
            "isPartOf": {"@type": "Book", "name": "The Yacht Fuel Guide", "url": SITE_URL + "guide/"},
            "author": author_ld(), "publisher": org, "image": SITE_URL + "assets/img/share/revolution-fuel-share.png"}
    return f'\n  <script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>'


def index_ld(headline):
    """Structured data for the guide's front page: an Article with a named author (19 Dec 2026)."""
    org = {"@type": "Organization", "@id": ORG_ID, "name": "Revolution Fuel", "url": SITE_URL,
           "logo": {"@type": "ImageObject", "url": ORG_LOGO}}
    person = author_ld()
    data = {"@context": "https://schema.org", "@type": "Article", "headline": headline,
            "description": "The complete guide to superyacht fuel: grades and specifications, prices and taxes, bunkering procedures, claims and fuel management.",
            "inLanguage": "en-GB", "mainEntityOfPage": SITE_URL + "guide/", "dateModified": GUIDE_UPDATED,
            "author": person, "publisher": org, "image": SITE_URL + "assets/img/share/revolution-fuel-share.png"}
    return f'\n  <script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>'


def seo_for(page):
    """(page title, H1) for a chapter, falling back to its name in the guide."""
    m = re.match(r"^(\d+)\.", page["title"])
    n = int(m.group(1)) if m else None
    if n in SEO:
        t, h = SEO[n]
        return f"{t} | Revolution Fuel", f"{n}. {h}"
    return f"{strip_number(page['title'])} | Yacht Fuel Guide | Revolution Fuel", page["title"]


def desc_for(page):
    """Meta description: the chapter's 'In brief' text, trimmed."""
    for line in page["body"]:
        if line.startswith("> **In brief.**"):
            text = line.replace("> **In brief.**", "").strip()
            return (text[:155].rsplit(" ", 1)[0] + "…") if len(text) > 158 else text
    return f"{strip_number(page['title'])}: part of the Revolution Fuel guide to superyacht fuel."


def label_cells(html_text):
    """Give each table cell its column's heading (data-label), so phones can show a row as a labelled card."""
    def one(table):
        heads = [re.sub(r"<[^>]+>", "", h).strip() for h in re.findall(r"<th[^>]*>(.*?)</th>", table, re.S)]
        if not heads:
            return table
        def row(m):
            i = iter(heads)
            return re.sub(r"<td(?=[ >])", lambda c: f'<td data-label="{html.escape(next(i, ""), quote=True)}"', m.group(0))
        return re.sub(r"<tr>.*?</tr>", row, table, flags=re.S)
    return re.sub(r"<table>.*?</table>", lambda m: one(m.group(0)), html_text, flags=re.S)


def render(md_text):
    # The guide's master copy links to the live site's enquiry address; point it at the form here.
    md_text = md_text.replace("https://www.revolutionfuel.com/enquiry", "../enquiry.html")
    return label_cells(markdown.markdown(md_text, extensions=["tables", "toc", "sane_lists", "md_in_html"]))


PAGE = """<!DOCTYPE html>
<html lang="en-GB">
<head>
{head}
</head>
<body>
{header}
  <main id="main" tabindex="-1" class="guide-layout">
    <aside class="guide-toc" id="chapters">
      <a class="guide-toc-title" href="./">Yacht Fuel Guide</a>
      <ol>
{toc}
      </ol>
    </aside>
    <article class="guide-body">
      <a class="guide-jump" href="#chapters">All chapters</a>
{body}
{cta}
{pager}
    </article>
  </main>
{footer}
</body>
</html>
"""


def main():
    md = fill_counts(SOURCE.read_text(encoding="utf-8"))
    preamble, chapters = split_chapters(md)

    guide_title = chapters[0][0]
    chapters = chapters[1:]  # first H1 is the guide title

    # Byline under the title, e.g. "Revolution Fuel | Version 1.3 | Last reviewed ..."
    byline = " ".join(l.strip() for l in split_chapters(md)[1][0][1] if l.strip())

    pages = []
    for i, (title, body) in enumerate(chapters):
        num_match = re.match(r"^(\d+)\.", title)
        if num_match:
            filename = f"{int(num_match.group(1)):02d}-{slugify(strip_number(title))}.html"
        else:
            filename = f"{slugify(title)}.html"
        pages.append({"title": title, "body": body, "file": filename, "anchor": slugify(strip_number(title))})

    # The glossary appendix is empty in the source: send readers to the live glossary page.
    pages = [p for p in pages if p["title"] != "Appendix A: Glossary"]
    # Drop appendices that have no content yet.
    pages = [p for p in pages if any(l.strip() for l in p["body"])]

    anchor_to_file = {p["anchor"]: p["file"] for p in pages}
    byline_html = (f'      <p class="byline byline-author"><img src="../assets/img/team/john-avatar.webp?v=2" width="96" height="96" alt="" '
                   f'class="byline-avatar"><span>By {AUTHOR["name"]}, {AUTHOR["role"]} at Revolution Fuel and yacht fuel trader since '
                   f'{AUTHOR["since"]}. {html.escape(byline.replace("Revolution Fuel | ", "").replace(" | Last", ", last").replace(" | ", ", "))}.</span></p>')

    def fix_links(html_text):
        # FAQ links like href="#types-of-yacht-fuel-..." point at chapter headings.
        def repl(m):
            anchor = m.group(1)
            target = anchor_to_file.get(anchor)
            return f'href="{target}"' if target else m.group(0)
        html_text = re.sub(r'href="#([a-z0-9-]+)"', repl, html_text)
        # External links open in a new tab.
        html_text = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', html_text)
        # The source underlines link text; links are styled already.
        return html_text.replace("<u>", "").replace("</u>", "")

    def toc(current):
        items = []
        for p in pages:
            cur = ' aria-current="page"' if p["file"] == current else ""
            items.append(f'        <li><a href="{p["file"]}"{cur}>{html.escape(strip_number(p["title"]))}</a></li>')
        items.append('        <li><a href="../glossary.html">Glossary</a></li>')
        return "\n".join(items)

    OUT.mkdir(exist_ok=True)
    for old in OUT.glob("*.html"):
        old.unlink()
    for old in OUT.iterdir():                        # chapter folders (guide/06-.../index.html; 20 Dec 2026)
        if old.is_dir() and (old / "index.html").exists():
            shutil.rmtree(old)

    for i, p in enumerate(pages):
        body_html = link_terms(fix_links(render("\n".join(p["body"]))), "../")
        if p["title"].startswith("6."):           # the tax chapter's places link to their location pages (K15)
            body_html = link_places(body_html, "../")
        # Mark "In brief" summaries.
        body_html = body_html.replace("<blockquote>", '<blockquote class="in-brief">')
        prev_link = f'<a class="prev" href="{pages[i-1]["file"]}">← {html.escape(strip_number(pages[i-1]["title"]))}</a>' if i > 0 else "<span></span>"
        next_link = f'<a class="next" href="{pages[i+1]["file"]}">{html.escape(strip_number(pages[i+1]["title"]))} →</a>' if i + 1 < len(pages) else "<span></span>"
        pager = f'      <nav class="guide-pager">{prev_link}{next_link}</nav>'
        seo_title, seo_h1 = seo_for(p)
        body = f"      <h1>{html.escape(seo_h1)}</h1>\n{byline_html}\n{body_html}"
        (OUT / p["file"]).write_text(
            PAGE.format(head=head("../", html.escape(seo_title), html.escape(desc_for(p)), "guide/" + p["file"]) + article_ld(p, seo_h1),
                        header=header("../", "Guide and glossary"), footer=footer("../"),
                        toc=toc(p["file"]), body=body, pager=pager,
                        cta=cta_panel("../", "Need fuel for your yacht?", "Tell us where and when, and roughly how much, and we will come back with prices, delivery options and the tax position for that location.", extra_class="cta-end")),
            encoding="utf-8",
        )

    # Contents page
    cards = "\n".join(
        f'        <li><a href="{p["file"]}"><span class="num">{i + 1:02d}</span> {html.escape(strip_number(p["title"]))}</a></li>'
        for i, p in enumerate(pages)
    )
    overview_md = (ROOT / "content" / "yacht-fuel-guide-overview.md").read_text(encoding="utf-8")
    overview_md = re.sub(r"<!--.*?-->", "", overview_md, flags=re.S)
    overview = link_terms(fix_links(render(overview_md)), "../")
    index_body = f"""      <h1>{html.escape(guide_title)}</h1>
{byline_html}
      <p>A practical reference for captains, chief engineers, yacht managers and owners: fuel grades and specifications, prices and taxes, bunkering procedures, claims, and managing fuel on board.</p>
{overview}
      <h2 id="all-chapters">All chapters</h2>
      <ol class="guide-contents">
{cards}
      </ol>
      <aside class="guide-downloads" aria-labelledby="h-downloads">
        <h2 id="h-downloads">Free downloads</h2>
        <ul>
          <li><a href="../bunkering-checklist/">Yacht fuel bunkering delivery checklist</a>: every step from the order to signing for the fuel, to tick on screen or print.</li>
          <li><a href="../yacht-bunker-delivery-note/">Yacht bunker delivery note</a>: a blank BDN with every item MARPOL requires, for when the supplier has none.</li>
        </ul>
      </aside>
      <p>Looking for a term? The <a href="../glossary.html">yacht fuel glossary</a> gives plain-English definitions of marine fuel, bunkering and lubricant terms.</p>"""
    (OUT / "index.html").write_text(
        PAGE.format(head=head("../", "Yacht Fuel: The Complete Guide to Fuelling Superyachts | Revolution Fuel",
                             "The complete guide to superyacht fuel: grades and specifications, prices and taxes, bunkering procedures, claims and fuel management.", "guide/") + index_ld(guide_title),
                        header=header("../", "Guide and glossary"), footer=footer("../"),
                        toc=toc("index.html"), body=index_body, pager="",
                        cta=cta_panel("../", "Need fuel for your yacht?", "Tell us where and when, and roughly how much, and we will come back with prices, delivery options and the tax position for that location.", extra_class="cta-end")),
        encoding="utf-8",
    )
    for f in sorted(OUT.glob("*.html")):             # page addresses (B3): chapters move into folders (final_path)
        built = f"guide/{f.name}"
        out = ROOT / final_path(built)
        page_html = relink(f.read_text(encoding="utf-8"), built)
        if out != f:
            f.unlink()
            out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page_html, encoding="utf-8")
    print(f"Built {len(pages)} chapter pages + contents in {OUT.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()
