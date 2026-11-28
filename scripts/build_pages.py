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
      <a class="card" href="price-converter.html">
        <h3>Fuel price converter</h3>
        <p>Compare quotes in $ per tonne, &euro; per litre, &pound; per gallon and more, in seven currencies at today&rsquo;s mid-market rates.</p>
      </a>
      <a class="card" href="fuel-specifications.html">
        <h3>Fuel specifications compared</h3>
        <p>Key limits for AGO EN&nbsp;590, MGO to ISO&nbsp;8217 DMA and ULSD to ASTM&nbsp;D975, side by side.</p>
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
    "tools/price-converter.html": dict(
        current="Tools",
        title="Fuel Price Converter: $/MT to €/Litre, Gallons, Currencies | Revolution Fuel",
        desc="Convert superyacht fuel prices between per tonne, per litre, per US and imperial gallon, per m³ and per barrel, in USD, EUR, GBP, CAD, AUD, NZD and JPY at daily mid-market rates.",
        body="""  <main>
    <p class="crumbs"><a href="./">Fuel tools</a></p>
    <h1>Fuel price converter</h1>
    <p>Compare fuel quotes on the same basis. Enter a price in any currency and unit to see it per tonne, per litre, per gallon, per m&sup3; and per barrel, in seven currencies.</p>
    <div class="calc">
      <form class="calc-inputs" onsubmit="return false">
        <fieldset>
          <legend>Price</legend>
          <div class="row three">
            <label>Price <input id="price" type="number" inputmode="decimal" min="0" step="any" value="1.00"></label>
            <label>Currency <select id="currency"></select></label>
            <label>Unit <select id="unit"></select></label>
          </div>
        </fieldset>
        <fieldset>
          <legend>Fuel density</legend>
          <label>Density at 15&nbsp;&deg;C (kg/m&sup3;) <input id="density" type="number" inputmode="decimal" step="any" value="845"></label>
          <p class="hint">Needed to convert between prices per tonne and per litre or gallon. 845&nbsp;kg/m&sup3; is a typical value for EN590 diesel. Use the <a href="fuel-converter.html">quantity converter</a> to work it out from API gravity.</p>
        </fieldset>
        <fieldset>
          <legend>Exchange rates</legend>
          <p id="rateNote" class="hint"></p>
          <details class="rates-edit">
            <summary>Use your own exchange rates</summary>
            <table class="rates-table">
              <thead><tr><th scope="col">Currency</th><th scope="col">Rate per 1 USD</th></tr></thead>
              <tbody id="rates"></tbody>
            </table>
            <button type="button" id="resetRates" class="btn-link" hidden>Restore today&rsquo;s reference rates</button>
          </details>
        </fieldset>
      </form>
      <section class="calc-results" aria-live="polite">
        <h2>Results</h2>
        <p id="error" class="error"></p>
        <div id="answer"></div>
      </section>
    </div>
    <section class="matrix-section" aria-live="polite">
      <h2>All units and currencies</h2>
      <div id="matrix"></div>
    </section>
    <p class="disclaimer">Prices per litre, gallon, m&sup3; and barrel are per unit of volume at 15&nbsp;&deg;C. Exchange rates are daily mid-market reference rates, not the rate a bank or card provider will charge. Quotations are confirmed in the currency and unit stated on the quote.</p>
  </main>""",
        script="assets/js/price-converter.js",
    ),
    "tools/fuel-specifications.html": dict(
        current="Tools",
        title="Diesel and MGO Specifications: EN 590, ISO 8217 DMA, ASTM D975 | Revolution Fuel",
        desc="Side-by-side limits for AGO EN 590, MGO to ISO 8217 DMA and ULSD to ASTM D975 No. 2-D S15: sulphur, density, viscosity, flash point, cetane, lubricity, FAME and more.",
        body="""  <main>
    <p class="crumbs"><a href="./">Fuel tools</a></p>
    <h1>Fuel specifications compared</h1>
    <p>The main limits set by the three standards a superyacht is most likely to be offered: automotive gas oil to EN&nbsp;590, marine gas oil to ISO&nbsp;8217 grade DMA, and ultra-low sulphur diesel to ASTM&nbsp;D975 grade No.&nbsp;2-D&nbsp;S15.</p>
    <div class="notice" role="note">
      <strong>For guidance only.</strong> These are the limits published in each standard, summarised. They are not a guarantee of what any delivery will contain. A supplier&rsquo;s guaranteed specification can differ from the standard and between editions of it, so check the product data sheet or certificate of quality for every delivery, and confirm any additional limits the yacht needs, such as a 60&nbsp;&deg;C minimum flash point, in writing before bunkering.
    </div>
    <div class="matrix-wrap spec-wrap">
      <table class="results spec-table">
        <thead>
          <tr><th scope="col">Property</th><th scope="col">AGO<br><span>EN&nbsp;590:2025</span></th><th scope="col">MGO<br><span>ISO&nbsp;8217:2024 DMA</span></th><th scope="col">ULSD<br><span>ASTM&nbsp;D975 No.&nbsp;2-D&nbsp;S15</span></th></tr>
        </thead>
        <tbody>
          <tr><th scope="row">Sulphur, max</th><td>10&nbsp;mg/kg</td><td>Statutory limit <a class="note-ref" href="#note-1">(see&nbsp;note&nbsp;1)</a></td><td>15&nbsp;mg/kg</td></tr>
          <tr><th scope="row">Density at 15&nbsp;&deg;C</th><td>815.0&ndash;845.0&nbsp;kg/m&sup3; <a class="note-ref" href="#note-2">(see&nbsp;note&nbsp;2)</a></td><td>890.0&nbsp;kg/m&sup3; max</td><td>Not specified</td></tr>
          <tr><th scope="row">Viscosity at 40&nbsp;&deg;C</th><td>2.000&ndash;4.500&nbsp;mm&sup2;/s</td><td>2.000&ndash;6.000&nbsp;mm&sup2;/s</td><td>1.9&ndash;4.1&nbsp;mm&sup2;/s <a class="note-ref" href="#note-3">(see&nbsp;note&nbsp;3)</a></td></tr>
          <tr><th scope="row">Flash point, min</th><td>Above 55&nbsp;&deg;C <a class="note-ref" href="#note-flash-point">(see&nbsp;note)</a></td><td>60.0&nbsp;&deg;C</td><td>52&nbsp;&deg;C <a class="note-ref" href="#note-3">(see&nbsp;note&nbsp;3)</a></td></tr>
          <tr><th scope="row">Cetane number, min</th><td>51.0</td><td>&ndash;</td><td>40</td></tr>
          <tr><th scope="row">Cetane index, min</th><td>46.0</td><td>40.0</td><td>40, or aromatics max 35% vol</td></tr>
          <tr><th scope="row">Lubricity, HFRR wear scar at 60&nbsp;&deg;C, max</th><td>460&nbsp;&micro;m</td><td>520&nbsp;&micro;m <a class="note-ref" href="#note-4">(see&nbsp;note&nbsp;4)</a></td><td>520&nbsp;&micro;m</td></tr>
          <tr><th scope="row">FAME (biodiesel), max</th><td>7.0% v/v</td><td>De minimis <a class="note-ref" href="#note-5">(see&nbsp;note&nbsp;5)</a></td><td>5% vol</td></tr>
          <tr><th scope="row">Water, max</th><td>200&nbsp;mg/kg</td><td>Clear and bright <a class="note-ref" href="#note-6">(see&nbsp;note&nbsp;6)</a></td><td>Water and sediment 0.05% vol</td></tr>
          <tr><th scope="row">Contamination / sediment, max</th><td>Total contamination 24&nbsp;mg/kg</td><td>Total sediment existent 0.10% mass <a class="note-ref" href="#note-6">(see&nbsp;note&nbsp;6)</a></td><td>Included in water and sediment</td></tr>
          <tr><th scope="row">Ash, max</th><td>0.010% m/m</td><td>0.010% mass</td><td>0.01% mass</td></tr>
          <tr><th scope="row">Carbon residue, max</th><td>0.30% m/m (on 10% distillation residue)</td><td>0.30% mass (micro method)</td><td>0.35% mass (Ramsbottom, on 10% residue)</td></tr>
          <tr><th scope="row">Oxidation stability, max</th><td>25&nbsp;g/m&sup3;, and min 20&nbsp;h if FAME over 2%</td><td>25&nbsp;g/m&sup3;</td><td>&ndash;</td></tr>
          <tr><th scope="row">Cold flow</th><td>CFPP by climate grade, from A (+5&nbsp;&deg;C) to F (&minus;20&nbsp;&deg;C)</td><td>Pour point max &minus;6&nbsp;&deg;C (winter), 0&nbsp;&deg;C (summer); cloud point and CFPP reported</td><td>Cloud point agreed between buyer and seller</td></tr>
          <tr><th scope="row">Distillation</th><td>Under 65% recovered at 250&nbsp;&deg;C; at least 85% at 350&nbsp;&deg;C; 95% recovered by 360&nbsp;&deg;C</td><td>&ndash;</td><td>90% recovered between 282 and 338&nbsp;&deg;C</td></tr>
          <tr><th scope="row">Copper strip corrosion (3&nbsp;h at 50&nbsp;&deg;C), max</th><td>Class 1</td><td>&ndash;</td><td>No. 3</td></tr>
          <tr><th scope="row">Polycyclic aromatic hydrocarbons, max</th><td>8.0% m/m</td><td>&ndash;</td><td>&ndash;</td></tr>
          <tr><th scope="row">Acid number, max</th><td>&ndash;</td><td>0.5&nbsp;mg&nbsp;KOH/g</td><td>&ndash;</td></tr>
          <tr><th scope="row">Hydrogen sulphide, max</th><td>&ndash;</td><td>2.00&nbsp;mg/kg</td><td>&ndash;</td></tr>
          <tr><th scope="row">Electrical conductivity, min</th><td>&ndash;</td><td>&ndash;</td><td>25&nbsp;pS/m</td></tr>
          <tr><th scope="row">Manganese, max</th><td>2.0&nbsp;mg/l</td><td>&ndash;</td><td>&ndash;</td></tr>
        </tbody>
      </table>
    </div>
    <p class="hint">&ndash; means the standard sets no limit for that property.</p>
    <ol class="footnotes">
      <li id="note-1">ISO&nbsp;8217 leaves sulphur to statutory requirements and the buyer. Under MARPOL Annex&nbsp;VI, fuel burned in an emission control area, including the Mediterranean since 1&nbsp;May&nbsp;2025, must not exceed 0.10%, and 0.50% elsewhere. Order MGO with the maximum the yacht needs.</li>
      <li id="note-2">Minimum for temperate summer grades A to C. Winter grades D to F may have a lower minimum.</li>
      <li id="note-3">If a cloud point below &minus;12&nbsp;&deg;C is specified, the minimum flash point is 38&nbsp;&deg;C and the minimum viscosity 1.7&nbsp;mm&sup2;/s.</li>
      <li id="note-4">Applies to fuel with sulphur below 500&nbsp;mg/kg (0.050%).</li>
      <li id="note-5">DM grades such as DMA allow only trace FAME. Bio-distillate DF grades such as DFA may contain any proportion, which must be reported.</li>
      <li id="note-6">DMA must be clear and bright. If a sample is not, water and total sediment are tested instead.</li>
    </ol>
    <h2>What to check for a yacht</h2>
    <ul>
      <li id="note-flash-point"><strong>Flash point:</strong> EN&nbsp;590 and ASTM&nbsp;D975 set minimums below the 60&nbsp;&deg;C SOLAS requirement. Where it applies, get the supplier&rsquo;s written confirmation that the delivery meets 60&nbsp;&deg;C.</li>
      <li><strong>Lubricity:</strong> engines approved to a 460&nbsp;&micro;m limit need confirmation when offered MGO or ULSD, which are only guaranteed to 520&nbsp;&micro;m.</li>
      <li><strong>FAME:</strong> EN&nbsp;590 and ULSD can contain biodiesel. Ask for the FAME content if the engine manufacturer limits it or the fuel will be stored for a long time.</li>
      <li><strong>Edition:</strong> ask which edition of the standard the supplier is quoting, as limits change between editions.</li>
    </ul>
    <p>The <a href="../guide/03-yacht-fuel-specifications-and-standards.html">Yacht Fuel Guide</a> explains each property in more detail.</p>
    <p class="disclaimer">Summary prepared from the published requirements of EN&nbsp;590:2025, ISO&nbsp;8217:2024 and ASTM&nbsp;D975, and provided for general information. The standards themselves, and the specification guaranteed by the supplier for each delivery, take precedence.</p>
  </main>""",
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
