"""Shared page chrome (head links, header, footer) for the Revolution Fuel site.

`prefix` is the relative path back to the site root: "" for root pages, "../" for guide/.
"""
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TAGLINE = "Worldwide Superyacht Fuel and Bunkering"
# Absolute address of the site, for canonical links, structured data and the sitemap.
# Change to https://www.revolutionfuel.com/ at launch.
SITE_URL = "https://revolutionfuel.github.io/website/"


def v(path):
    """Cache-busting suffix: a short hash of the file, so browsers fetch a new copy
    whenever it changes (GitHub Pages lets browsers cache files for 10 minutes)."""
    f = ROOT / path
    return "?v=" + hashlib.sha1(f.read_bytes()).hexdigest()[:8] if f.exists() else ""
LOGO_DIR = "brand/02_Vector_logo_set_rebuilt/"

# The main menu, in groups by what a visitor has come to do: (label, address, one-line
# description, the `current` values that highlight it). A page passes `current` to header().
NAV = [
    ("Get fuel", [
        ("Fuel locations", "yacht-fuel/", "Ports, marinas and islands in 115 countries", ("Fuel locations",)),
        ("Make a fuel enquiry", "enquiry.html", "Prices, delivery and tax for your next bunkering", ("Make a fuel enquiry",)),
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
        ("Glossary", "glossary.html", "Marine fuel and bunkering terms explained", ("Glossary",)),
    ]),
]
# Popular cruising grounds: quick links to busy location pages (and links into the
# location pages from every page). build_pages.py warns if one of these pages is missing.
NAV_PLACES = [
    ("French Riviera", "yacht-fuel/areas/french-riviera/"),
    ("Balearic Islands", "yacht-fuel/areas/balearic-islands/"),
    ("Greece", "yacht-fuel/greece/"),
    ("Croatia", "yacht-fuel/croatia/"),
    ("Leeward Islands", "yacht-fuel/areas/leeward-islands/"),
    ("St Maarten", "yacht-fuel/sint-maarten/"),
    ("Bahamas", "yacht-fuel/bahamas/"),
    ("Florida", "yacht-fuel/united-states/florida/"),
]
CONTACT_EMAIL = "fuel@revolutionfuel.com"
CONTACT_PHONE = ("+442073837072", "+44 20 7383 7072")


def head(prefix, title, description):
    return f"""  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex, nofollow">
  <title>{title}</title>
  <meta name="description" content="{description}">
  <meta name="theme-color" content="#1F064F">
  <link rel="icon" href="{prefix}{LOGO_DIR}favicon.ico" sizes="any">
  <link rel="icon" type="image/png" sizes="32x32" href="{prefix}{LOGO_DIR}png/favicon-32.png">
  <link rel="apple-touch-icon" href="{prefix}{LOGO_DIR}png/favicon-180.png">
  <link rel="stylesheet" href="{prefix}assets/css/site.css{v('assets/css/site.css')}">"""


def header(prefix, current):
    """Site header: logo and tagline, the enquiry button, the map button and the menu.
    The menu opens as a panel under the header (full screen on phones): a location search,
    the three groups with a line on each page, popular cruising grounds and the contact details.
    The inline script opens and closes it; assets/js/site-menu.js adds the search and the rest."""
    def cur(keys):
        return ' aria-current="page"' if current in keys else ""
    groups = []
    for heading, items in NAV:
        links = "\n".join(
            f'          <a href="{prefix}{href}"{cur(keys)}><span class="nav-label">{label}</span><span class="nav-desc">{desc}</span></a>'
            for label, href, desc, keys in items)
        groups.append(f'        <div class="nav-group">\n          <span class="nav-heading">{heading}</span>\n{links}\n        </div>')
    places = "\n".join(f'            <a href="{prefix}{href}">{label}</a>' for label, href in NAV_PLACES)
    groups.append(f"""        <div class="nav-group nav-places">
          <span class="nav-heading">Popular cruising grounds</span>
          <div class="nav-place-links">
{places}
          </div>
          <a class="nav-all" href="{prefix}yacht-fuel/">All locations and map &rsaquo;</a>
        </div>""")
    nav = "\n".join(groups)
    tel, tel_text = CONTACT_PHONE
    return f"""  <header class="site">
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
      <form class="menu-search" role="search" action="{prefix}yacht-fuel/" autocomplete="off">
        <label class="nav-heading" for="menu-q">Find yacht fuel</label>
        <div class="menu-search-box">
          <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m15.5 15.5 5 5"/></svg>
          <input id="menu-q" name="q" type="search" placeholder="Search 600+ ports, marinas and islands" role="combobox" aria-expanded="false" aria-controls="menu-results" aria-autocomplete="list" enterkeyhint="search" data-index="{prefix}yacht-fuel/search-index.json" data-base="{prefix}yacht-fuel/">
        </div>
        <ul id="menu-results" class="menu-results" role="listbox" aria-label="Locations" hidden></ul>
      </form>
      <div class="menu-cols">
{nav}
      </div>
      <div class="menu-foot">
        <a class="menu-about" href="{prefix}about.html"{cur(("About us",))}>About Revolution Fuel</a>
        <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a>
        <a href="tel:{tel}">{tel_text}</a>
        <a class="btn btn-gold menu-cta" href="{prefix}enquiry.html">Make a fuel enquiry</a>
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


def footer(prefix):
    return f"""  <footer class="site">
    <div class="inner">
      <div>
        <img src="{prefix}{LOGO_DIR}RevolutionFuel_lockup-horizontal_white_gold-propeller.svg" alt="Revolution Fuel" width="118" height="32">
        <p class="tagline">{TAGLINE}</p>
      </div>
      <nav class="footer-links" aria-label="Footer">
        <a href="{prefix or './'}">Home</a>
        <a href="{prefix}about.html">About us</a>
        <a href="{prefix}enquiry.html">Make a fuel enquiry</a>
        <a href="{prefix}credit-application.html">Apply for a credit account</a>
      </nav>
      <div>
        <p><a href="mailto:fuel@revolutionfuel.com">fuel@revolutionfuel.com</a></p>
        <p><a href="tel:+442073837072">+44 20 7383 7072</a></p>
        <p class="address">Head office: Silverstream House, 45 Fitzroy Street, London W1T&nbsp;6EB</p>
      </div>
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
