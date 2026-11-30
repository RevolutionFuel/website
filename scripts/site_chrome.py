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

# The main menu, in groups by what a visitor has come to do. Each label is also the
# `current` value a page passes to header() to highlight itself.
NAV = [
    ("Get fuel", [("Fuel locations", "yacht-fuel/"), ("Make a fuel enquiry", "enquiry.html"), ("Apply for a credit account", "credit-application.html")]),
    ("Plan", [("Voyage planner", "tools/fuel-calculator.html"), ("Fuel converter", "tools/fuel-converter.html"), ("Market prices", "tools/market-prices.html")]),
    ("Learn", [("Products and specs", "products.html"), ("Guide and glossary", "guide/"), ("About us", "about.html")]),
]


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
    """Site header: logo and tagline, with the menu behind a hamburger button."""
    groups = []
    for heading, items in NAV:
        links = []
        for label, href in items:
            cur = ' aria-current="page"' if label == current else ""
            links.append(f'        <a href="{prefix}{href or "./"}"{cur}>{label}</a>')
        groups.append(f'      <div class="nav-group">\n        <span class="nav-heading">{heading}</span>\n' + "\n".join(links) + "\n      </div>")
    nav = "\n".join(groups)
    return f"""  <div class="dev-banner">Development site: work in progress, not the live Revolution Fuel website.</div>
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
    <nav id="site-nav" aria-label="Main">
{nav}
    </nav>
    <script>
    (() => {{                                   // open and close the menu
      const btn = document.currentScript.parentElement.querySelector('.nav-toggle');
      const set = open => {{ btn.setAttribute('aria-expanded', String(open)); document.body.classList.toggle('nav-open', open); }};
      btn.addEventListener('click', () => set(btn.getAttribute('aria-expanded') !== 'true'));
      document.addEventListener('keydown', e => {{ if (e.key === 'Escape') set(false); }});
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
