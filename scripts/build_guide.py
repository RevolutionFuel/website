"""Build the Yacht Fuel Guide pages from content/yacht-fuel-guide.md.

Usage (from the repository root):
    pip install markdown
    python3 scripts/build_guide.py

Writes guide/index.html (contents) and one page per chapter. The Markdown
file is the master copy: edit it, re-run this script, commit both.
"""
import html
import re
from pathlib import Path

import markdown

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from site_chrome import head, header, footer, cta_panel, TAGLINE  # noqa: E402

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


def desc_for(page):
    """Meta description: the chapter's 'In brief' text, trimmed."""
    for line in page["body"]:
        if line.startswith("> **In brief.**"):
            text = line.replace("> **In brief.**", "").strip()
            return (text[:155].rsplit(" ", 1)[0] + "…") if len(text) > 158 else text
    return f"{strip_number(page['title'])}: part of the Revolution Fuel guide to superyacht fuel."


def render(md_text):
    # The guide's master copy links to the live site's enquiry address; point it at the form here.
    md_text = md_text.replace("https://www.revolutionfuel.com/enquiry", "../enquiry.html")
    return markdown.markdown(md_text, extensions=["tables", "toc", "sane_lists"])


PAGE = """<!DOCTYPE html>
<html lang="en-GB">
<head>
{head}
</head>
<body>
{header}
  <main class="guide-layout">
    <aside class="guide-toc">
      <a class="guide-toc-title" href="./">Yacht Fuel Guide</a>
      <ol>
{toc}
      </ol>
    </aside>
    <article class="guide-body">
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
    md = SOURCE.read_text(encoding="utf-8")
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

    for i, p in enumerate(pages):
        body_html = fix_links(render("\n".join(p["body"])))
        # Mark "In brief" summaries.
        body_html = body_html.replace("<blockquote>", '<blockquote class="in-brief">')
        prev_link = f'<a class="prev" href="{pages[i-1]["file"]}">← {html.escape(strip_number(pages[i-1]["title"]))}</a>' if i > 0 else "<span></span>"
        next_link = f'<a class="next" href="{pages[i+1]["file"]}">{html.escape(strip_number(pages[i+1]["title"]))} →</a>' if i + 1 < len(pages) else "<span></span>"
        pager = f'      <nav class="guide-pager">{prev_link}{next_link}</nav>'
        body = f"      <h1>{html.escape(p['title'])}</h1>\n{body_html}"
        (OUT / p["file"]).write_text(
            PAGE.format(head=head("../", f"{html.escape(strip_number(p['title']))} | Yacht Fuel Guide | Revolution Fuel", html.escape(desc_for(p))),
                        header=header("../", "Guide and Glossary"), footer=footer("../"),
                        toc=toc(p["file"]), body=body, pager=pager,
                        cta=cta_panel("../", "Need fuel for your yacht?", "Tell us where and when, and roughly how much, and we will come back with prices, delivery options and the tax position for that location.", extra_class="cta-end")),
            encoding="utf-8",
        )

    # Contents page
    cards = "\n".join(
        f'        <li><a href="{p["file"]}"><span class="num">{i + 1:02d}</span> {html.escape(strip_number(p["title"]))}</a></li>'
        for i, p in enumerate(pages)
    )
    index_body = f"""      <h1>{html.escape(guide_title)}</h1>
      <p class="byline">{html.escape(byline)}</p>
      <p>A practical reference for captains, chief engineers, yacht managers and owners: fuel grades and specifications, prices and taxes, bunkering procedures, claims, and managing fuel on board.</p>
      <ol class="guide-contents">
{cards}
      </ol>
      <p>Looking for a term? The <a href="../glossary.html">yacht fuel glossary</a> gives plain-English definitions of marine fuel, bunkering and lubricant terms.</p>"""
    (OUT / "index.html").write_text(
        PAGE.format(head=head("../", "Yacht Fuel Guide: Fuelling Superyachts | Revolution Fuel",
                             "The complete guide to superyacht fuel: grades and specifications, prices and taxes, bunkering procedures, claims and fuel management."),
                        header=header("../", "Guide and Glossary"), footer=footer("../"),
                        toc=toc("index.html"), body=index_body, pager="",
                        cta=cta_panel("../", "Need fuel for your yacht?", "Tell us where and when, and roughly how much, and we will come back with prices, delivery options and the tax position for that location.", extra_class="cta-end")),
        encoding="utf-8",
    )
    print(f"Built {len(pages)} chapter pages + contents in {OUT.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()
