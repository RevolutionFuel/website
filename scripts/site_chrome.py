"""Shared page chrome (head links, header, footer) for the Revolution Fuel site.

`prefix` is the relative path back to the site root: "" for root pages, "../" for guide/.
"""
import hashlib
import json
import posixpath
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TAGLINE = "Worldwide Yacht Fuel and Superyacht Bunkering"
# Absolute address of the site, for canonical links, structured data and the sitemap.
# Change to https://www.revolutionfuel.com/ at launch.
SITE_URL = "https://revolutionfuel.github.io/website/"


# Page addresses (decided 17 Dec 2026, pre-launch list B3): directory-style addresses for the
# static pages and the tools. The builders still write links and pages under the old names;
# relink() turns every link (relative, or absolute on SITE_URL) into the new address, and
# final_path() gives the file a page is written to. Old addresses forward to the new ones
# (redirect pages from build_pages.py; on the live host, its redirect list).
MOVES = {
    "about.html": "about/",
    "products.html": "products/",
    "enquiry.html": "enquiry/",
    "credit-application.html": "credit-application/",
    "company-details.html": "company-details/",
    "privacy.html": "privacy/",
    "terms.html": "terms/",
    "glossary.html": "glossary/",
    "tools/fuel-calculator.html": "voyage-planner/",
    "tools/fuel-converter.html": "fuel-converter/",
    "tools/market-prices.html": "market-prices/",
    "tools/fuel-specifications.html": "products/specifications/",
    "tools/mgo-specifications.html": "products/mgo-specifications/",
    "tools/ulsd-specifications.html": "products/ulsd-specifications/",
    "tools/ago-en590-specifications.html": "products/ago-en590-specifications/",
}


# The guide's chapters live in folders too (guide/06-....html -> guide/06-.../; 20 Dec 2026): Cloudflare redirects
# an address ending in .html to the same address without it, so a chapter's own address must not end in .html.
_GUIDE_CHAPTER = re.compile(r"guide/(?!index\.html$)[^/]+\.html")


def moved(root):
    """The new address of a page built as `root` (MOVES, and the guide's chapters)."""
    if root in MOVES:
        return MOVES[root]
    if _GUIDE_CHAPTER.fullmatch(root):
        return root[:-len(".html")] + "/"
    return root


def final_path(path):
    """The file a page built as `path` is written to (about.html -> about/index.html)."""
    new = moved(path)
    return new + "index.html" if new != path else path


# data-index and data-base: the menu search's place list (they were missed until 18 Dec 2026, so
# the search could not load on the moved pages)
_LINK = re.compile(r'(\b(?:href|src|action|content|data-index|data-base)=")([^"]*)(")')


def relink(html, built_at, final_at=None):
    """Rewrite the links in a page built as `built_at` for its final file `final_at`, applying MOVES."""
    final_at = final_at or final_path(built_at)
    base_old, base_new = posixpath.dirname(built_at), posixpath.dirname(final_at)

    def fix(m):
        url = m.group(2)
        absolute = url.startswith(SITE_URL)
        if m.group(1).startswith("content") and not absolute:
            return m.group(0)                     # meta content is text (descriptions), unless it is a site address
        if absolute:
            rel = url[len(SITE_URL):]
        elif (not url or url.startswith(("#", "/", "mailto:", "tel:", "data:", "javascript:", "{"))
              or re.match(r"^[a-z][a-z0-9+.-]*:", url)):
            return m.group(0)
        else:
            rel = url
        path, sep, rest = re.match(r"([^?#]*)([?#]?)(.*)", rel).groups()
        if not absolute:
            joined = posixpath.normpath(posixpath.join(base_old, path)) if path else built_at
            if joined.startswith(".."):
                return m.group(0)                 # outside the site
            if path.endswith("/") or path in ("", "."):
                joined = joined.rstrip("/") + "/" if joined != "." else ""
        else:
            joined = path
        root = "" if joined in (".", "./", "index.html") else joined
        if root.endswith("/index.html"):
            root = root[: -len("index.html")]
        new = moved(root)
        if absolute:
            out = SITE_URL + new
        elif not path and sep:                    # "#top", "?q=" on the page itself
            return m.group(0)
        else:
            target = new or "."
            out = posixpath.relpath(target, base_new or ".")
            if (new.endswith("/") or new == "") and not out.endswith("/"):
                out = "./" if out == "." else out + "/"
        return m.group(1) + out + sep + rest + m.group(3)

    return _LINK.sub(fix, html)


def v(path):
    """Cache-busting suffix: a short hash of the file, so browsers fetch a new copy
    whenever it changes (GitHub Pages lets browsers cache files for 10 minutes)."""
    f = ROOT / path
    return "?v=" + hashlib.sha1(f.read_bytes()).hexdigest()[:8] if f.exists() else ""
LOGO_DIR = "brand/02_Vector_logo_set_rebuilt/"
# The brand colour tokens (--rf-*), linked beside site.css rather than @imported from it, so both
# download at once and the page can show text one round trip sooner (E6, 18 Dec 2026).
TOKENS_CSS = "brand/03_Brand_pack/colour-tokens/revolution-fuel-colours.css"


# How many fuelling locations and countries the site covers, for the claims in the page text.
# build_locations.py writes yacht-fuel/counts.json from the database on every build; claims are
# rounded down (locations to 50, countries to 10) so "more than ..." stays true as the list grows
# (decided 17 Dec 2026, pre-launch list A9). Pages use the tokens below, filled in by fill_counts().
def _counts():
    try:
        c = json.loads((ROOT / "yacht-fuel" / "counts.json").read_text(encoding="utf-8"))
        return int(c["locations"]), int(c["countries"])
    except (OSError, ValueError, KeyError):
        return 564, 113          # last known figures (17 Dec 2026), if the file is missing


def _below(n, step):
    """The largest multiple of step that n is more than (564 -> 550, 550 -> 500)."""
    return (n - 1) // step * step


N_LOCATIONS, N_COUNTRIES = _counts()
LOCATIONS_CLAIM = _below(N_LOCATIONS, 50)     # "more than 550 ports and marinas", "550+"
COUNTRIES_CLAIM = _below(N_COUNTRIES, 10)     # "more than 110 countries", "110+"


def fill_counts(text):
    return text.replace("{LOCATIONS_CLAIM}", str(LOCATIONS_CLAIM)).replace("{COUNTRIES_CLAIM}", str(COUNTRIES_CLAIM))

# The main menu, in groups by what a visitor has come to do: (label, address, one-line
# description, the `current` values that highlight it). A page passes `current` to header().
# The enquiry page isn't in the menu: the header's enquiry button stays in view while the menu is open.
NAV = [
    ("Get fuel", [
        ("Fuel locations", "yacht-fuel/", f"Ports, marinas and islands in more than {COUNTRIES_CLAIM} countries", ("Fuel locations",)),
        ("Apply for a credit account", "credit-application.html", "An account for your yacht or fleet", ("Apply for a credit account",)),
    ]),
    ("Plan a voyage", [
        ("Voyage planner", "tools/fuel-calculator.html", "Fuel, range and cost for a passage", ("Voyage planner",)),
        ("Fuel converter", "tools/fuel-converter.html", "Litres, gallons and tonnes, and prices per unit", ("Fuel converter",)),
        ("Market prices", "tools/market-prices.html", "Brent crude and how fuel prices are moving", ("Market prices",)),
    ]),
    ("Learn", [
        ("Fuel products and specifications", "products.html", "MGO, AGO, ULSD, HVO and lubricants", ("Products and specs",)),
        ("Yacht Fuel Guide", "guide/", "Twelve chapters on fuelling superyachts", ("Guide and glossary",)),
        ("Bunkering checklist", "bunkering-checklist/", "Free checklist and blank delivery note to print", ("Bunkering checklist",)),
        ("Glossary", "glossary.html", "Marine fuel and bunkering terms explained", ("Glossary",)),
    ]),
]
CONTACT_EMAIL = "fuel@revolutionfuel.com"
CONTACT_PHONE = ("+442073837072", "+44 20 7383 7072")


SHARE_IMAGE = "assets/img/share/revolution-fuel-share.png"     # 1200 x 630, from the official logo file


def head(prefix, title, description, canonical=None, image=None):
    """canonical: the page's own address, relative to the site root ("about.html", "guide/",
    "" for the front page), written as a canonical link on SITE_URL (pre-launch list B1).
    None: no canonical link (the 404 page; location pages that point Google elsewhere add their own)."""
    canon = f'\n  <link rel="canonical" href="{SITE_URL}{canonical}">' if canonical is not None else ""
    # Link previews (WhatsApp, LinkedIn, email, X): pre-launch list B2. image: a site-relative path
    # (a location's own photo); otherwise the branded share image. Previews carry no photo credit.
    img = image or SHARE_IMAGE
    size = '\n  <meta property="og:image:width" content="1200">\n  <meta property="og:image:height" content="630">' if not image else ""
    canon += (f'\n  <meta property="og:type" content="website">'
              f'\n  <meta property="og:site_name" content="Revolution Fuel">'
              f'\n  <meta property="og:locale" content="en_GB">'
              f'\n  <meta property="og:title" content="{title}">'
              f'\n  <meta property="og:description" content="{description}">'
              + (f'\n  <meta property="og:url" content="{SITE_URL}{canonical}">' if canonical is not None else "")
              + f'\n  <meta property="og:image" content="{SITE_URL}{img}">{size}'
              f'\n  <meta name="twitter:card" content="summary_large_image">')
    return f"""  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex, nofollow">
  <title>{title}</title>
  <meta name="description" content="{description}">{canon}
  <meta name="theme-color" content="#1F064F">
  <script>try{{var r=document.documentElement,m=document.querySelector('meta[name=theme-color]');['rf-ip-colours','rf-colours'].forEach(function(n){{var c=JSON.parse(localStorage.getItem(n));if(!c)return;for(var k in c.v||{{}})r.style.setProperty(k,c.v[k]);if(c.v&&c.v['--rf-purple-900'])m.content=c.v['--rf-purple-900'];if(n=='rf-colours')r.dataset.rfColours=c.panel?'panel':'on'}})}}catch(e){{}}</script>
  <link rel="icon" href="{prefix}{LOGO_DIR}favicon.ico" sizes="any">
  <link rel="icon" type="image/png" sizes="32x32" href="{prefix}{LOGO_DIR}png/favicon-32.png">
  <link rel="apple-touch-icon" href="{prefix}{LOGO_DIR}png/favicon-180.png">
  <link rel="preload" href="{prefix}assets/fonts/inter-latin.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{prefix}{TOKENS_CSS}{v(TOKENS_CSS)}">
  <link rel="stylesheet" href="{prefix}assets/css/site.css{v('assets/css/site.css')}">"""


# Structured data about the company (pre-launch list B7): the Organization and WebSite on the front
# page and About page; guide chapters name it as author and publisher.
ORG_ID = SITE_URL + "#organization"
ORG_LOGO = SITE_URL + LOGO_DIR + "png/RevolutionFuel_lockup-horizontal_purple_2000w.png"
ORGANIZATION = {
    "@type": "Organization", "@id": ORG_ID,
    "name": "Revolution Fuel", "legalName": "Revolution Fuel (Marine) Limited",
    "url": SITE_URL, "logo": ORG_LOGO, "image": SITE_URL + "assets/img/share/revolution-fuel-share.png",
    "description": "Independent superyacht fuel and bunkering company, arranging yacht fuel deliveries worldwide.",
    "foundingDate": "2016-05", "founder": [{"@type": "Person", "name": "Barnaby Skipwith"}, {"@type": "Person", "name": "John Sipson"}],
    "email": CONTACT_EMAIL, "telephone": "+44 20 7383 7072",
    "address": {"@type": "PostalAddress", "streetAddress": "Silverstream House, 45 Fitzroy Street", "addressLocality": "London",
                "postalCode": "W1T 6EB", "addressCountry": "GB"},
    "contactPoint": [{"@type": "ContactPoint", "contactType": "sales", "telephone": "+44 20 7383 7072", "email": CONTACT_EMAIL,
                      "availableLanguage": "English",
                      # schema.org wants an OpeningHoursSpecification here; "Mo-Su 00:00-23:59" is the openingHours text form
                      "hoursAvailable": {"@type": "OpeningHoursSpecification",
                                         "dayOfWeek": ["https://schema.org/" + d for d in ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")],
                                         "opens": "00:00", "closes": "23:59"}}],
    "identifier": [{"@type": "PropertyValue", "propertyID": "UK company number", "value": "10142387"}],
    "vatID": "GB243763792",
    "sameAs": ["https://uk.linkedin.com/company/revolution-fuel", "https://maps.google.com/?cid=7595443574803995428"],
}
WEBSITE = {
    "@type": "WebSite", "@id": SITE_URL + "#website", "url": SITE_URL, "name": "Revolution Fuel", "inLanguage": "en-GB",
    "publisher": {"@id": ORG_ID},
    "potentialAction": {"@type": "SearchAction", "target": {"@type": "EntryPoint", "urlTemplate": SITE_URL + "yacht-fuel/?q={search_term_string}"},
                        "query-input": "required name=search_term_string"},
}


def org_ld():
    """<script> with the Organization and WebSite, for the front page and About page."""
    data = {"@context": "https://schema.org", "@graph": [ORGANIZATION, WEBSITE]}
    return f'\n  <script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>'


def header(prefix, current):
    """Site header: logo and tagline, the enquiry button, the map button and the menu.
    The menu opens as a panel under the header (full screen on phones): a location search,
    the three groups with a line on each page, and the contact details.
    The inline script opens and closes it; assets/js/site-menu.js adds the search and the rest."""
    def cur(keys):
        return ' aria-current="page"' if current in keys else ""
    groups = []
    for heading, items in NAV:
        links = "\n".join(
            f'          <a href="{prefix}{href}"{cur(keys)}><span class="nav-label">{label}</span><span class="nav-desc">{desc}</span></a>'
            for label, href, desc, keys in items)
        groups.append(f'        <div class="nav-group">\n          <span class="nav-heading">{heading}</span>\n{links}\n        </div>')
    nav = "\n".join(groups)
    tel, tel_text = CONTACT_PHONE
    # F1: a "skip to content" link, out of sight until it has keyboard focus; it jumps to #main
    return f"""  <a class="skip-link" href="#main">Skip to content</a>
  <header class="site">
    <a class="brand" href="{prefix or './'}" title="Home"{' aria-current="page"' if current == "Home" else ""}>
      <img src="{prefix}{LOGO_DIR}RevolutionFuel_lockup-horizontal_white_gold-propeller.svg" alt="Revolution Fuel home" width="147" height="40">
      <span class="tagline">{TAGLINE}</span>
    </a>
    <a class="header-cta" href="{prefix}enquiry.html"{' aria-current="page"' if current == "Make a fuel enquiry" else ""}><span class="long">Make a fuel enquiry</span><span class="short">Enquire</span></a>
    <a class="header-map" href="{prefix}yacht-fuel/#map" title="Map of fuelling locations" aria-label="Map of fuelling locations"{' aria-current="page"' if current == "Fuel locations" else ""}>
      <svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"><path d="M3 6.5 9 4l6 2.5L21 4v13.5L15 20l-6-2.5L3 20z"/><path d="M9 4v13.5M15 6.5V20"/></svg>
    </a>
    <button type="button" class="nav-toggle" aria-expanded="false" aria-controls="site-nav" aria-label="Menu">
      <span class="nav-toggle-bars" aria-hidden="true"></span><span class="nav-toggle-label">Menu</span>
    </button>
    <nav id="site-nav" class="menu" aria-label="Main">
      <div class="menu-inner">
      <form class="menu-search" role="search" aria-label="Site search" action="{prefix}yacht-fuel/" autocomplete="off">
        <label class="nav-heading" for="menu-q">Find yacht fuel</label>
        <div class="menu-search-box">
          <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m15.5 15.5 5 5"/></svg>
          <input id="menu-q" name="q" type="search" placeholder="Search ports, fuels and fuel terms" role="combobox" aria-expanded="false" aria-controls="menu-results" aria-autocomplete="list" enterkeyhint="search" data-index="{prefix}yacht-fuel/search-index.json" data-base="{prefix}yacht-fuel/">
        </div>
        <ul id="menu-results" class="menu-results" role="listbox" aria-label="Search results" hidden></ul>
      </form>
      <div class="menu-cols">
{nav}
      </div>
      <div class="menu-foot">
        <a class="menu-about" href="{prefix}about.html"{cur(("About us",))}>About Revolution Fuel</a>
        <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a>
        <a href="tel:{tel}">{tel_text}</a>
      </div>
      </div>
    </nav>
    <script>
    (() => {{                                   // open and close the menu (site-menu.js adds the rest)
      const hdr = document.currentScript.parentElement, btn = hdr.querySelector('.nav-toggle');
      const set = open => {{
        if (open) document.documentElement.style.setProperty('--menu-top', hdr.getBoundingClientRect().bottom + 'px');
        btn.setAttribute('aria-expanded', String(open)); document.body.classList.toggle('nav-open', open);
      }};
      btn.addEventListener('click', () => set(btn.getAttribute('aria-expanded') !== 'true'));
      document.addEventListener('keydown', e => {{ if (e.key === 'Escape' && btn.getAttribute('aria-expanded') === 'true') {{ set(false); btn.focus(); }} }});
      document.addEventListener('click', e => {{ if (!e.target.closest('header.site')) set(false); }});
    }})();
    </script>
  </header>"""


# The company's registered details (UK Companies Act disclosure). Shown in every page's
# footer and on the front page's closing slide; company-details.html has them in full.
COMPANY_LINE = ("Revolution Fuel is a trading name of Revolution Fuel (Marine) Limited, registered in England and Wales, "
                "company number 10142387. Registered office: Silverstream House, 45 Fitzroy Street, London W1T&nbsp;6EB, United Kingdom. "
                "VAT number GB&nbsp;243&nbsp;7637&nbsp;92.")


def footer(prefix):
    return f"""  <footer class="site">
    <div class="inner">
      <div>
        <img src="{prefix}{LOGO_DIR}RevolutionFuel_lockup-horizontal_white_gold-propeller.svg" alt="Revolution Fuel" width="118" height="32">
        <p class="tagline">{TAGLINE}</p>
      </div>
      <nav class="footer-links" aria-label="Footer">
        <div><h2>Fuel and services</h2>
          <a href="{prefix}yacht-fuel/">Fuel locations</a>
          <a href="{prefix}products.html">Products and specifications</a>
          <a href="{prefix}enquiry.html">Make a fuel enquiry</a>
          <a href="{prefix}credit-application.html">Apply for a credit account</a></div>
        <div><h2>Tools and guides</h2>
          <a href="{prefix}tools/fuel-calculator.html">Voyage planner</a>
          <a href="{prefix}tools/fuel-converter.html">Fuel converter</a>
          <a href="{prefix}tools/market-prices.html">Market prices</a>
          <a href="{prefix}guide/">The Yacht Fuel Guide</a>
          <a href="{prefix}bunkering-checklist/">Bunkering checklist</a>
          <a href="{prefix}glossary.html">Glossary</a></div>
        <div><h2>Company</h2>
          <a href="{prefix or './'}">Home</a>
          <a href="{prefix}about.html">About us</a>
          <a href="{prefix}company-details.html">Company details</a>
          <a href="{prefix}policies/">Company policies</a>
          <a href="{prefix}terms.html">Terms and conditions</a>
          <a href="{prefix}privacy.html">Privacy notice</a></div>
      </nav>
      <div>
        <p><a href="mailto:fuel@revolutionfuel.com">fuel@revolutionfuel.com</a></p>
        <p><a href="tel:+442073837072">+44 20 7383 7072</a></p>
        <p class="address">Head office: Silverstream House, 45 Fitzroy Street, London W1T&nbsp;6EB, United Kingdom</p>
      </div>
      <p class="footer-legal">{COMPANY_LINE} <span class="legal-links"><a href="{prefix}company-details.html">Company details</a> &middot; <a href="{prefix}terms.html">Terms and conditions</a> &middot; <a href="{prefix}privacy.html">Privacy notice</a></span></p>
    </div>
  </footer>
  <script type="module" src="{prefix}assets/js/cta.js{v('assets/js/cta.js')}"></script>"""


def cta_panel(prefix, title, text, second=("Plan a passage", "tools/fuel-calculator.html"), extra_class=""):
    """The site-wide call-to-action panel (same look as on the location pages).
    The enquiry form records which page it was opened from (assets/js/cta.js)."""
    s_label, s_href = second
    cls = f" {extra_class}" if extra_class else ""
    return f"""    <section class="cta-panel{cls}">
      <div>
        <p class="cta-title">{title}</p>
        <p>{text}</p>
      </div>
      <div class="btn-row">
        <a class="btn btn-gold" href="{prefix}enquiry.html">Make a fuel enquiry</a>
        <a class="btn btn-outline" href="{prefix}{s_href}">{s_label}</a>
      </div>
    </section>"""
