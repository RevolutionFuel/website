"""Build the site's hand-written pages (home, ports, glossary, tools) with the shared chrome.

Usage (from the repository root):
    python3 scripts/build_pages.py

Edit page content here, not in the generated .html files. The Yacht Fuel Guide
has its own builder (scripts/build_guide.py).
"""
from pathlib import Path

from site_chrome import TAGLINE, footer, head, header

ROOT = Path(__file__).resolve().parent.parent

PAGES = {
    "index.html": dict(
        current="Home",
        title=f"Revolution Fuel | {TAGLINE}",
        desc="Superyacht fuel delivery and bunkering at more than 1,000 ports and marinas worldwide. Grades, specifications, taxes and delivery arranged around your yacht's itinerary.",
        body="""  <main>
    <section class="hero">
      <h1>Worldwide superyacht fuel and bunkering</h1>
      <p>Revolution Fuel helps captains, chief engineers, yacht managers and owners plan where to take fuel and arrange superyacht fuel delivery around the yacht&rsquo;s programme, at <span class="stat">more than 1,000 ports and marinas worldwide</span>.</p>
      <p>Diesel grades including MGO, AGO EN590 and ULSD, delivered by fuel dock, road tanker or bunker barge, with duty-free supply where the yacht qualifies.</p>
    </section>
    <div class="cards">
      <a class="card" href="guide/">
        <h3>Yacht Fuel Guide</h3>
        <p>Superyacht fuel grades, specifications, prices, taxes, bunkering and claims.</p>
      </a>
      <a class="card" href="tools/">
        <h3>Fuel tools</h3>
        <p>Convert litres, gallons and tonnes, API gravity and density, corrected to 15&nbsp;&deg;C.</p>
      </a>
      <a class="card" href="ports.html">
        <h3>Ports &amp; locations</h3>
        <p>Marinas, fuel docks, anchorages and shipyards we deliver to.</p>
      </a>
      <a class="card" href="glossary.html">
        <h3>Glossary</h3>
        <p>Plain-English definitions of marine fuel and lubricant terms.</p>
      </a>
    </div>
  </main>""",
    ),
    "ports.html": dict(
        current="Ports",
        title="Ports and Locations | Revolution Fuel",
        desc="Ports, marinas, fuel docks, anchorages and shipyards where Revolution Fuel delivers superyacht fuel worldwide.",
        body="""  <main>
    <h1>Ports &amp; locations</h1>
    <div class="toolbar">
      <input id="search" type="search" placeholder="Search by name or city" aria-label="Search ports">
      <select id="country" aria-label="Filter by country"><option value="">All countries</option></select>
    </div>
    <p id="status" class="status">Loading…</p>
    <table>
      <thead><tr><th>Name</th><th>Type</th><th>City</th><th>Country</th><th></th></tr></thead>
      <tbody id="ports"></tbody>
    </table>
  </main>""",
        script="assets/js/ports.js",
    ),
    "glossary.html": dict(
        current="Glossary",
        title="Yacht Fuel Glossary | Revolution Fuel",
        desc="Plain-English definitions of marine fuel, bunkering and lubricant terms for superyacht captains, engineers and managers.",
        body="""  <main>
    <h1>Glossary</h1>
    <div class="toolbar">
      <input id="search" type="search" placeholder="Search terms and definitions" aria-label="Search glossary">
    </div>
    <p id="status" class="status">Loading…</p>
    <div id="glossary"></div>
  </main>""",
        script="assets/js/glossary.js",
    ),
    "tools/index.html": dict(
        current="Tools",
        title="Superyacht Fuel Tools and Calculators | Revolution Fuel",
        desc="Free fuel calculators for superyacht crews: convert litres, US and imperial gallons, metric tonnes, API gravity and density, corrected to 15 °C.",
        body="""  <main>
    <h1>Fuel tools</h1>
    <p>Calculators for planning and checking a superyacht fuel delivery.</p>
    <div class="cards">
      <a class="card" href="fuel-converter.html">
        <h3>Fuel quantity converter</h3>
        <p>Litres, US and imperial gallons, cubic metres and tonnes. API gravity and density, with temperature correction to 15&nbsp;&deg;C.</p>
      </a>
      <div class="card card-soon">
        <h3>Gasoil market prices</h3>
        <p>Recent price trends in key markets. Coming soon.</p>
      </div>
    </div>
  </main>""",
    ),
    "tools/fuel-converter.html": dict(
        current="Tools",
        title="Fuel Quantity Converter: Litres, Gallons, Tonnes, API | Revolution Fuel",
        desc="Convert marine diesel quantities between litres, US gallons, imperial gallons, cubic metres and metric tonnes, with API gravity, density and temperature correction to 15 °C.",
        body="""  <main>
    <p class="crumbs"><a href="./">Fuel tools</a></p>
    <h1>Fuel quantity converter</h1>
    <p>Convert litres or gallons to tonnes, or tonnes to litres and gallons, for diesel and other fuels. Volumes measured at a different temperature are corrected to the 15&nbsp;&deg;C standard.</p>
    <div class="calc">
      <form class="calc-inputs" onsubmit="return false">
        <fieldset>
          <legend>Quantity</legend>
          <div class="toggle" role="radiogroup" aria-label="Conversion direction">
            <label><input type="radio" name="dir" value="volume" checked><span>Volume &rarr; weight</span></label>
            <label><input type="radio" name="dir" value="mass"><span>Weight &rarr; volume</span></label>
          </div>
          <div class="row">
            <label>Amount <input id="qty" type="number" inputmode="decimal" min="0" step="any" value="10000"></label>
            <label>Unit <select id="unit"></select></label>
          </div>
        </fieldset>
        <fieldset>
          <legend>Fuel density <span class="hint">enter any one</span></legend>
          <div class="row three">
            <label>Density at 15&nbsp;&deg;C (kg/m&sup3;) <input id="density" type="number" inputmode="decimal" step="any" value="845"></label>
            <label>API gravity (&deg;) <input id="api" type="number" inputmode="decimal" step="any"></label>
            <label>Specific gravity (60/60&nbsp;&deg;F) <input id="sg" type="number" inputmode="decimal" step="any"></label>
          </div>
          <p class="hint">Use the density from the product data sheet or bunker delivery note. 845&nbsp;kg/m&sup3; is a typical value for EN590 diesel.</p>
        </fieldset>
        <fieldset>
          <legend>Fuel temperature</legend>
          <div class="row">
            <label>Fuel temperature <input id="temp" type="number" inputmode="decimal" step="any" value="15"></label>
            <label>Unit <select id="tempUnit"><option value="C">&deg;C</option><option value="F">&deg;F</option></select></label>
          </div>
          <label class="check"><input id="air" type="checkbox"> Weight in air (density less 1.1&nbsp;kg/m&sup3;) instead of in vacuum</label>
        </fieldset>
      </form>
      <section class="calc-results" aria-live="polite">
        <h2>Results</h2>
        <p id="error" class="error"></p>
        <p id="answer" class="answer"></p>
        <div id="results"></div>
        <p id="notes" class="hint"></p>
      </section>
    </div>
    <p class="disclaimer">Temperature correction uses the ASTM D1250 / API MPMS 11.1 Table 54B formulas for generalised products. API gravity and specific gravity are referenced to 60&nbsp;&deg;F and converted to density at 15&nbsp;&deg;C approximately. Results are for planning only: delivered quantities are settled on the measurement method and tables in the supply terms.</p>
  </main>""",
        script="assets/js/fuel-converter.js",
    ),
}


def main():
    for path, p in PAGES.items():
        prefix = "../" * path.count("/")
        script = f'  <script type="module" src="{prefix}{p["script"]}"></script>\n' if p.get("script") else ""
        html = f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
{head(prefix, p["title"], p["desc"])}
</head>
<body>
{header(prefix, p["current"])}
{p["body"]}
{footer(prefix)}
{script}</body>
</html>
"""
        out = ROOT / path
        out.parent.mkdir(exist_ok=True)
        out.write_text(html, encoding="utf-8")
    print(f"Built {len(PAGES)} pages")


if __name__ == "__main__":
    main()
