"""Build the site's hand-written pages (home, ports, glossary, tools) with the shared chrome.

Usage (from the repository root):
    python3 scripts/build_pages.py

Edit page content here, not in the generated .html files. The Yacht Fuel Guide
has its own builder (scripts/build_guide.py).
"""
import posixpath
import re
from pathlib import Path

from site_chrome import MOVES, SITE_URL, org_ld, TAGLINE, fill_counts, final_path, relink, cta_panel, footer, head, header, v
import specs
import forms
import version_assets

ROOT = Path(__file__).resolve().parent.parent

from home_page import HOME_BODY

PAGES = {
    "index.html": dict(
        current="Home",
        title="Superyacht Fuel and Bunkering Worldwide | Revolution Fuel",
        desc="Superyacht fuel and bunkering at more than {LOCATIONS_CLAIM} ports and marinas worldwide, arranged around your yacht's itinerary by Revolution Fuel.",
        body=HOME_BODY,
        body_class="home",
        # The opening's logo and camera-path modules are fetched at once rather than only
        # after home-intro.js has loaded and asked for them (they import nothing themselves,
        # so their stamps here match the ones in home-intro.js's imports).
        head_extra=f"""
  <link rel="modulepreload" href="assets/js/logo-intro.js{v('assets/js/logo-intro.js')}">
  <link rel="modulepreload" href="assets/js/globe-path.js{v('assets/js/globe-path.js')}">""",
        # logo-tuner.js is the "Adjust intro" button, shown only with ?dev in the address. It runs before home-intro.js so saved adjustments
        # are in place for the first frame.
        script=["assets/js/logo-tuner.js", "assets/js/home-intro.js", "assets/js/home.js", "assets/js/home-examples.js", "assets/js/home-sections.js", "assets/js/location-map.js"],
    ),
    "about.html": dict(
        current="About us",
        title="About Revolution Fuel | Independent Superyacht Fuel Supplier",
        desc="Revolution Fuel is an independent, London-based superyacht fuel company, founded in 2016, arranging yacht fuel and bunkering in more than {COUNTRIES_CLAIM} countries.",
        body="""  <main id="main" tabindex="-1">
    <section class="hero hero-photo hero-helicopter">
      <h1>About Revolution Fuel: independent superyacht fuel supplier</h1>
      <p>Revolution Fuel is an independent superyacht fuel company, headquartered in London. Because we are not tied to any supplier, we find the best fuel and price for each delivery, then look after every detail before, during and after it, at <span class="stat">more than {LOCATIONS_CLAIM} ports and marinas worldwide</span>.</p>
      <p>We remain on hand after the fuel is on board and the invoice is paid, and that long-term care is why so many captains, engineers and yacht managers have stayed with us year after year.</p>
      <div class="btn-row"><a class="btn btn-gold" href="enquiry.html">Make a fuel enquiry</a></div>
    </section>

    <ul class="about-stats" aria-label="Revolution Fuel in numbers">
      <li><strong>{LOCATIONS_CLAIM}+</strong><span>ports and marinas covered worldwide</span></li>
      <li><strong>{COUNTRIES_CLAIM}+</strong><span>countries supplied</span></li>
      <li><strong>200+</strong><span>trusted suppliers</span></li>
      <li><strong>250+</strong><span>yachts who rely on us</span></li>
      <li><strong data-experience="2001,2008">{EXPERIENCE}</strong><span>years&rsquo; combined experience in yacht fuel</span></li>
      <li><strong>2016</strong><span>a fully independent company</span></li>
      <li><strong>150 million+</strong><span>litres of fuel supplied</span></li>
      <li><strong>24/7</strong><span>support, wherever you are</span></li>
    </ul>

    <section class="about-deliveries" aria-labelledby="h-deliveries">
      <h2 id="h-deliveries">From one barge to a convoy of tankers</h2>
      <div class="delivery-photos">
        <figure><img src="assets/img/own/barge-alongside-panama.webp" width="1600" height="900" alt="A bunker barge alongside an expedition superyacht in Panama, delivering fuel" loading="lazy"><figcaption>By bunker barge, Panama</figcaption></figure>
        <figure><img src="assets/img/own/barge-sunset.webp" width="738" height="553" alt="A red bunker barge moored alongside an expedition superyacht at anchor, at sunset" loading="lazy"><figcaption>At anchor, at sunset</figcaption></figure>
        <figure><img src="assets/img/own/tankers-la-ciotat.webp" width="1600" height="900" alt="Three road tankers lined up beside a superyacht at La Ciotat shipyard for a single delivery" loading="lazy"><figcaption>Three road tankers for one delivery, La Ciotat shipyard</figcaption></figure>
      </div>
    </section>

    <section class="about-story">
      <div class="prose">
      <h2>Who we are</h2>
      <p>Having managed one of the leading yacht fuel companies, Barnaby Skipwith and John Sipson founded Revolution Fuel in May 2016 to do things their way: personal service, fair pricing, and no one else&rsquo;s priorities ahead of the client&rsquo;s.</p>
      <p>Just as important, they wanted to be free to give honest advice. Revolution Fuel is not tied to any supplier, yacht agency or management company, so every recommendation we make is in our client&rsquo;s best interest, and everything we do is aimed at the best possible outcome for the yacht.</p>
      <p>With decades of experience and trusted relationships across the industry behind them, Revolution Fuel started as a worldwide business, not a local one that grew. Today most of our clients are captains, chief engineers and yacht managers, many of whom have worked with Barnaby and John for years. We also work directly with owners, and can arrange bespoke fuel management for those who want their yacht&rsquo;s fuelling handled end to end.</p>
      </div>
      <div class="story-photos">
        <img src="assets/img/team/john-london.webp" width="480" height="600" alt="John Sipson by the Thames in London" loading="lazy">
        <img src="assets/img/team/barnaby-london.webp" width="480" height="600" alt="Barnaby Skipwith by the Thames in London, smiling" loading="lazy">
      </div>
    </section>

    <section class="about-why">
      <h2>Why yachts choose Revolution Fuel</h2>
      <div class="why-grid">
        <article class="why">
          <span class="why-num">1</span>
          <h3>The right supplier, wherever you are</h3>
          <p>We work with more than 200 trusted suppliers in more than {COUNTRIES_CLAIM} countries, each with a proven record on yacht deliveries, including in places yachts rarely visit. For every delivery we compare the options and recommend the best combination of price, product and service. Because we are not tied to any supplier, that recommendation is always made for the yacht.</p>
        </article>
        <article class="why">
          <span class="why-num">2</span>
          <h3>Expert eyes on every specification</h3>
          <p>Fuel quality varies from port to port. We review the specification and delivery standards for every supply and flag anything that could affect your engines, equipment or compliance in your cruising area, so you can buy with confidence.</p>
        </article>
        <article class="why">
          <span class="why-num">3</span>
          <h3>No surprises on price or delivery</h3>
          <p>Taxes and duties can change the cost of a fill dramatically from one port to the next. Every offer shows the full price, any exemption the yacht qualifies for, and exactly how, when and where the fuel will be delivered, with the documents and port requirements involved. So you can compare ports and fuel in the right place.</p>
        </article>
        <article class="why">
          <span class="why-num">4</span>
          <h3>With you from planning to delivery</h3>
          <p>We help plan fuel stops around the yacht&rsquo;s programme, manage the arrangements with the supplier and stay on hand while the fuel goes on board. Short notice or emergency, day or night, we are always on call.</p>
        </article>
        <article class="why">
          <span class="why-num">5</span>
          <h3>Flexible credit, clear invoices</h3>
          <p>No need to pay up front. Once a yacht has completed a simple credit application, we can supply on account, typically on 21-day terms from delivery, with flexibility where needed. Invoices are issued promptly and can be raised in the yacht&rsquo;s own currency at competitive exchange rates.</p>
        </article>
        <article class="why">
          <span class="why-num">6</span>
          <h3>On your side if anything goes wrong</h3>
          <p>Our focus on quality assurance and proper sampling reduces the risk of claims, but they can happen to any yacht. If one does, we are there with you every step of the way, arranging independent verification and negotiating a fair resolution, from financial compensation to full product replacement, with minimal disruption on board.</p>
        </article>
      </div>
    </section>

    <section class="about-quotes">
      <h2>What our clients say</h2>
      <div class="quotes">
        <figure class="quote"><blockquote>When an unexpected trip meant we needed fuel on a Sunday in Antibes, Revolution Fuel went above and beyond to make it happen. With weekend restrictions on trucking in France, they arranged special permission for the trucks to remain in the port over the weekend, ensuring we could fuel on Sunday and depart as planned. It&rsquo;s this level of service that sets them apart from other fuel suppliers.</blockquote><figcaption>Andy, Captain, 67&nbsp;m Benetti</figcaption></figure>
        <figure class="quote"><blockquote>Whilst transiting the Northwest Passage, adverse conditions left us concerned about our remaining range. John and Barnaby at Revolution Fuel managed to arrange for fuel to be flown into a remote port in northern Canada, allowing us to complete the passage with confidence. Their ability to find a solution in one of the most remote and logistically challenging regions in the world was exceptional. It&rsquo;s reassuring to know you have this kind of support.</blockquote><figcaption>Captain, 50&nbsp;m motor yacht</figcaption></figure>
        <figure class="quote"><blockquote>Our FOBAS report flagged the fuel&rsquo;s flash point as out of specification. Barnaby arranged independent analysis of the official sample with Intertek the very next day, which confirmed the flash point was correct. We departed on schedule and the owner was happy. That quick response is exactly what you need from a fuel supplier.</blockquote><figcaption>Chief Engineer, 90&nbsp;m yacht</figcaption></figure>
        <figure class="quote"><blockquote>I have used Revolution Fuel for years. Always well organised, quick and convenient. The service is good and the prices have been excellent.</blockquote><figcaption>Matt, Captain, 52&nbsp;m Amels</figcaption></figure>
        <figure class="quote"><blockquote>I have used John Sipson and Barney Skipwith of Revolution Fuel globally and I find them faultless!</blockquote><figcaption>Glen, Captain, 50&nbsp;m Feadship</figcaption></figure>
        <figure class="quote"><blockquote>I have relied on John and Barnaby now at Revolution Fuel for as long as I can remember.</blockquote><figcaption>Peter A, Captain, 48&nbsp;m Codecasa</figcaption></figure>
      </div>
    </section>

    <section class="about-team">
      <h2>Your contacts</h2>
      <div class="team">
        <article class="person">
          <img src="assets/img/team/barnaby.webp" width="480" height="600" alt="Barnaby Skipwith" loading="lazy">
          <div>
          <h3>Barnaby Skipwith</h3>
          <p class="role">Co-founder and Director</p>
          <p>Barnaby has been a yacht fuel supply specialist since 2001. A leader in superyacht fuelling, he is respected for his technical expertise, precise communication and the detailed logistical and regulatory information he gives yachts worldwide.</p>
          <p class="contact"><a href="mailto:barnaby@revolutionfuel.com">barnaby@revolutionfuel.com</a><br><a href="tel:+447554534317">+44 7554 534 317</a> &middot; <a href="https://wa.me/447554534317" rel="noopener">WhatsApp</a></p>
          </div>
        </article>
        <article class="person">
          <img src="assets/img/team/john.webp" width="480" height="600" alt="John Sipson" loading="lazy">
          <div>
          <h3>John Sipson</h3>
          <p class="role">Co-founder and Director</p>
          <p>John has been a yacht fuel supply specialist since 2008. He holds a degree in mathematics and was a manager at Lloyds Bank, then a compliance manager for a share registrar, before joining the industry, which gives him a sharp eye for pricing, credit and compliance. Away from work he is a keen motor cruiser, sailor and light aircraft pilot, and a Flag Officer of the Cabot Cruising Club in Bristol.</p>
          <p class="contact"><a href="mailto:john@revolutionfuel.com">john@revolutionfuel.com</a><br><a href="tel:+447399904444">+44 7399 904 444</a> &middot; <a href="https://wa.me/447399904444" rel="noopener">WhatsApp</a></p>
          </div>
        </article>
      </div>
    </section>

    <section class="about-cta">
      <h2>Planning your next fuel stop?</h2>
      <p>Tell us where and when, and we will come back with clear options, prices and delivery details.</p>
      <p class="address"><strong>Head office:</strong> Revolution Fuel (Marine) Limited, Silverstream House, 45 Fitzroy Street, London W1T&nbsp;6EB, United Kingdom</p>
      <div class="btn-row"><a class="btn btn-gold" href="enquiry.html">Make a fuel enquiry</a><a class="btn" href="tel:+442073837072">+44 20 7383 7072</a></div>
    </section>
  </main>""",
        script="assets/js/about.js",
    ),
    "products.html": dict(
        current="Products and specs",
        title="Superyacht Fuel and Lubricants: MGO, AGO, ULSD, HVO | Revolution Fuel",
        desc="Marine gas oil, EN 590 diesel, ULSD, HVO, petrol, Jet A-1, lubricants and AdBlue for superyachts, delivered worldwide by Revolution Fuel.",
        body="""  <main id="main" tabindex="-1">
    <figure class="photo-band band-drop"><img src="assets/img/site/fuel-drop-dark.webp" alt="A drop of golden fuel falling into a pool of fuel" width="1920" height="600" fetchpriority="high"></figure>
    <h1>Superyacht fuel products and specifications</h1>
    <p>Revolution Fuel supplies superyacht fuel, lubricants and fluids at more than {LOCATIONS_CLAIM} ports and marinas worldwide, delivered by fuel dock, road tanker, pipeline or bunker barge. Availability varies by port, so we confirm the grades and delivery options for each enquiry.</p>
    <div class="product-photos">
      <figure><img src="assets/img/site/engine-room.webp" width="1200" height="803" alt="Twin diesel main engines in a superyacht engine room" loading="lazy"><figcaption>For main engines and generators</figcaption></figure>
      <figure><img src="assets/img/own/tanker-toulon-dusk.webp" width="1600" height="1200" alt="A road tanker on the quay beside a superyacht at dusk, ready to deliver fuel" loading="lazy"><figcaption>By road tanker, Toulon</figcaption></figure>
      <figure><img src="assets/img/own/barge-deck.webp" width="900" height="1600" alt="The deck of a bunker barge moored alongside a superyacht, hoses ready" loading="lazy"><figcaption>By bunker barge</figcaption></figure>
    </div>
    <div id="catalogue" class="catalogue">
      <section data-group="fuels" id="fuels">
        <h2>Marine and diesel fuels</h2>
        <p>Diesel grades for main engines and generators, supplied to the specification agreed for each delivery. Compare the grades in the <a href="tools/fuel-specifications.html">specification table</a>.</p>
        <div class="items"><!--data:products-fuels--><!--/data:products-fuels--></div>
      </section>
      <section data-group="alternative">
        <h2>Alternative fuels</h2>
        <p>Renewable and synthetic diesels that may suit existing engines with the manufacturer&rsquo;s approval, and fuels for yachts designed to use them. The <a href="guide/02-types-of-yacht-fuel-conventional-alternative-and-emerging-fuels.html#22-alternative-and-emerging-fuels">Yacht Fuel Guide</a> explains what to check before changing fuel.</p>
        <div class="items"><!--data:products-alternative--><!--/data:products-alternative--></div>
      </section>
      <section data-group="petrol">
        <h2>Petrol / Gasoline</h2>
        <p>For tenders, personal watercraft and other petrol equipment on board. European grades are rated by research octane number (RON); US gasoline grades are rated by anti-knock index (AKI), the figure on US pumps, so the numbers are lower for similar fuel: regular 87 AKI is roughly equivalent to 91&ndash;92 RON. When ordering, state the octane rating and the rating system the equipment manufacturer uses, and any limit on ethanol content.</p>
        <div class="items"><!--data:products-petrol--><!--/data:products-petrol--></div>
      </section>
      <section data-group="aviation" id="aviation">
        <h2>Aviation fuels</h2>
        <p>For yachts equipped to refuel helicopters. Confirm the aircraft&rsquo;s required grade with each enquiry.</p>
        <div class="items"><!--data:products-aviation--><!--/data:products-aviation--></div>
      </section>
      <section data-group="lubricants" id="lubricants">
        <h2>Lubricants and greases</h2>
        <p>Engine oils, gear oils, hydraulic fluids and greases, including environmentally acceptable lubricants (EAL). Select a range to see the products.</p>
        <div class="items"><!--data:products-lubricants--><!--/data:products-lubricants--></div>
      </section>
      <section data-group="fluids">
        <h2>Fluids and additives</h2>
        <p>Urea for exhaust treatment, coolants and fuel treatment.</p>
        <div class="items"><!--data:products-fluids--><!--/data:products-fluids--></div>
      </section>
    </div>
""" + cta_panel("", "Need a quotation?", "Tell us the port, the dates and roughly how much fuel the yacht needs, with any lubricants or other products, and we will come back with prices and delivery options.", ("Apply for a credit account", "credit-application.html")) + """
    <section class="spec-links">
      <h2>Fuel specifications</h2>
      <p>Typical minimum and maximum values for the main superyacht diesel grades, with test methods. A guide only: each delivery is supplied to the specification confirmed for it.</p>
      <div class="cards">
        <a class="card" href="tools/fuel-specifications.html">
          <h3>Diesel specifications compared</h3>
          <p>AGO EN&nbsp;590, MGO to ISO&nbsp;8217 DMA and ULSD to ASTM&nbsp;D975, side by side.</p>
        </a>
        <a class="card" href="tools/ago-en590-specifications.html">
          <h3>AGO EN&nbsp;590</h3>
          <p>Automotive gas oil, also called auto gas oil, to the European road diesel standard.</p>
        </a>
        <a class="card" href="tools/mgo-specifications.html">
          <h3>MGO ISO&nbsp;8217 DMA</h3>
          <p>Marine gas oil to the international marine distillate standard.</p>
        </a>
        <a class="card" href="tools/ulsd-specifications.html">
          <h3>ULSD ASTM&nbsp;D975</h3>
          <p>Ultra-low sulphur diesel to the North American standard.</p>
        </a>
      </div>
    </section>
  </main>""",
    ),
    "glossary.html": dict(
        current="Glossary",
        title="Yacht Fuel and Bunkering Glossary | Revolution Fuel",
        desc="Plain-English definitions of marine fuel, bunkering and lubricant terms for superyacht captains, engineers and managers.",
        body="""  <main id="main" tabindex="-1">
    <p class="crumbs"><a href="guide/">Yacht Fuel Guide</a></p>
    <figure class="photo-band band-molecule"><img src="assets/img/site/molecule.webp" alt="A ball-and-stick model of a hydrocarbon molecule" width="1920" height="600" fetchpriority="high"></figure>
    <h1>Yacht fuel and bunkering glossary</h1>
    <div class="toolbar">
      <input id="search" type="search" placeholder="Search terms and definitions" aria-label="Search glossary">
    </div>
    <p id="status" class="status" aria-live="polite"></p>
    <div id="glossary"><!--data:glossary--><!--/data:glossary--></div>
""" + cta_panel("", "Need fuel for your yacht?", "Tell us where and when, and roughly how much, and we will come back with prices and delivery options.", ("Read the Yacht Fuel Guide", "guide/"), "cta-end") + """
  </main>""",
        script="assets/js/glossary.js",
    ),
    "tools/fuel-converter.html": dict(
        current="Fuel converter",
        title="Fuel Converter: Litres, Gallons, Tonnes and Prices | Revolution Fuel",
        desc="Convert superyacht fuel quantities between litres, gallons, cubic metres and tonnes, and fuel prices per litre, gallon and tonne in seven currencies.",
        body="""  <main id="main" tabindex="-1">
    <h1>Yacht fuel converter: litres, gallons and tonnes</h1>
    <p>Convert superyacht fuel quantities and prices between the units and currencies used around the world: litres, US and imperial gallons, cubic metres and tonnes, per-litre, per-gallon and per-tonne prices in seven currencies.</p>
    <p class="hint">Planning a passage? The <a href="fuel-calculator.html">voyage planner</a> works out the distance, fuel and cost.</p>
    <div class="tabs" role="tablist" aria-label="Converter">
      <button type="button" role="tab" id="tab-quantity" aria-controls="quantity" aria-selected="true">Quantity</button>
      <button type="button" role="tab" id="tab-price" aria-controls="price" aria-selected="false" tabindex="-1">Price</button>
    </div>
    <section id="quantity" class="tab-panel" role="tabpanel" aria-labelledby="tab-quantity">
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
            <p class="hint">Use the density from the product data sheet or bunker delivery note. 845&nbsp;kg/m&sup3; is a typical value for EN 590 diesel.</p>
          </fieldset>
          <fieldset>
            <legend>Fuel temperature</legend>
            <div class="row">
              <label>Fuel temperature <input id="temp" type="number" inputmode="decimal" step="any" value="15"></label>
              <label>Unit <select id="tempUnit"><option value="C">&deg;C</option><option value="F">&deg;F</option></select></label>
            </div>
            <label class="check"><input id="air" type="checkbox" checked> Weight in air (density less 1.1&nbsp;kg/m&sup3;), the bunkering norm. Untick for weight in vacuum.</label>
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
    </section>
    <section id="price" class="tab-panel" role="tabpanel" aria-labelledby="tab-price" hidden>
      <p>Compare fuel quotes on the same basis. Enter a price in any currency and unit to see it per tonne, per litre, per gallon, per m&sup3; and per barrel, in seven currencies.</p>
      <div class="calc">
        <form class="calc-inputs" onsubmit="return false">
          <fieldset>
            <legend>Price</legend>
            <div class="row three">
              <label>Price <input id="p-price" type="number" inputmode="decimal" min="0" step="any" value="1.00"></label>
              <label>Currency <select id="p-currency"></select></label>
              <label>Unit <select id="p-unit"></select></label>
            </div>
          </fieldset>
          <fieldset>
            <legend>Fuel density</legend>
            <label>Density at 15&nbsp;&deg;C (kg/m&sup3;) <input id="p-density" type="number" inputmode="decimal" step="any" value="845"></label>
            <p class="hint">Needed to convert between prices per tonne and per litre or gallon. 845&nbsp;kg/m&sup3; is a typical value for EN 590 diesel. Use the <a href="#quantity" data-tab="quantity">quantity converter</a> to work it out from API gravity.</p>
          </fieldset>
          <fieldset>
            <legend>Exchange rates</legend>
            <p id="p-rateNote" class="hint"></p>
            <details class="rates-edit">
              <summary>Use your own exchange rates</summary>
              <table class="rates-table">
                <thead><tr><th scope="col">Currency</th><th scope="col">Rate per 1 USD</th></tr></thead>
                <tbody id="p-rates"></tbody>
              </table>
              <button type="button" id="p-resetRates" class="btn-link" hidden>Restore today&rsquo;s reference rates</button>
            </details>
          </fieldset>
        </form>
        <section class="calc-results" aria-live="polite">
          <h2>Results</h2>
          <p id="p-error" class="error"></p>
          <div id="p-answer"></div>
        </section>
      </div>
      <section class="matrix-section" aria-live="polite">
        <h2>All units and currencies</h2>
        <div id="p-matrix"></div>
      </section>
      <p class="disclaimer">Prices per litre, gallon, m&sup3; and barrel are per unit of volume at 15&nbsp;&deg;C. Exchange rates are daily mid-market reference rates, not the rate a bank or card provider will charge. Quotations are confirmed in the currency and unit stated on the quote.</p>
    </section>
  </main>""",
        script="assets/js/converters.js",
    ),
    "tools/fuel-calculator.html": dict(
        current="Voyage planner",
        title="Yacht Fuel Calculator and Voyage Planner | Revolution Fuel",
        desc="Free yacht fuel calculator: sea-route distance between ports, fuel for engines and generators, reserve, cost and refuelling stops for a superyacht passage.",
        head_extra="""
  <link rel="stylesheet" href="../assets/vendor/leaflet-1.9.4/leaflet.css">
  <script src="../assets/vendor/leaflet-1.9.4/leaflet.js"></script>""",
        body="""  <main id="main" tabindex="-1" class="calc-page">
    <figure class="photo-band band-anchor"><img src="../assets/img/site/yachts-at-anchor.webp" alt="Superyachts at anchor off the Mediterranean coast, seen from above" width="1920" height="600" fetchpriority="high"></figure>
    <h1>Yacht fuel voyage planner and range calculator</h1>
    <p>Plan the yacht fuel for a superyacht passage between ports, islands or countries. This yacht fuel calculator works out a sea route around land, the distance and time underway, the fuel burned by the main engines and generators, a reserve, how much fuel to order and what it will cost. If the passage is beyond the yacht&rsquo;s range, it suggests refuelling stops from our worldwide network of superyacht fuel delivery ports.</p>
    <p class="hint">Need to convert litres, gallons or tonnes, or a price per unit? Use the <a href="fuel-converter.html">fuel converter</a>.</p>
    <section class="route-panel">
      <h2>1. Passage route</h2>
      <div class="calc-inputs route-inputs">
        <label>From <input id="from" list="portList" placeholder="Port, island or country" autocomplete="off"><span id="fromNote" class="hint"></span></label>
        <label>To <input id="to" list="portList" placeholder="Port, island or country" autocomplete="off"><span id="toNote" class="hint"></span></label>
        <datalist id="portList"></datalist>
      </div>
      <div id="map" class="map" role="application" aria-label="Route map. Click to add a waypoint."></div>
      <p class="hint">The route is worked out through open water, keeping a few miles off the coast and using the Suez, Panama and Kiel canals where they are shorter. Click the map to add waypoints if the yacht will take a different way; drag a waypoint to move it, or click it to remove it. <button type="button" id="clearWaypoints" class="btn-link">Clear waypoints</button></p>
      <p id="routeDistance" class="status"></p>
    </section>
    <div class="calc">
      <form class="calc-inputs" onsubmit="return false">
        <fieldset>
          <legend>2. Passage</legend>
          <div class="row">
            <label>Cruising speed (knots) <input id="speed" type="number" inputmode="decimal" min="0" step="any" value="12"></label>
            <label>Or enter a known distance (nm) <input id="distanceOverride" type="number" inputmode="decimal" min="0" step="any" placeholder="optional"></label>
          </div>
        </fieldset>
        <fieldset>
          <legend>3. Consumption</legend>
          <div class="row">
            <label>Units <select id="unit"><option value="L">Litres</option><option value="usg">US gallons</option><option value="ig">Imperial gallons</option></select></label>
            <label>Density at 15&nbsp;&deg;C (kg/m&sup3;) <input id="density" type="number" inputmode="decimal" step="any" value="845"></label>
          </div>
          <div class="row">
            <label><span>Main engines at that speed, all engines (<span data-unit>litres</span> per hour) </span><input id="mainBurn" type="number" inputmode="decimal" min="0" step="any" value="300"></label>
            <label><span>Generators underway (<span data-unit>litres</span> per hour) </span><input id="genUnderway" type="number" inputmode="decimal" min="0" step="any" value="25"></label>
          </div>
          <p class="hint">Example figures: replace them with the yacht&rsquo;s own, from the engine log or the builder&rsquo;s data.</p>
          <p class="hint saved-note">The yacht&rsquo;s consumption, tank and reserve figures are saved in this browser as you enter them, ready for your next visit. <span id="savedNote" hidden><button type="button" id="forgetFigures" class="btn-link">Forget my figures</button></span><span id="forgotNote" hidden>Forgotten: they won&rsquo;t be filled in next time.</span></p>
        </fieldset>
        <fieldset>
          <legend>4. Time in port or at anchor</legend>
          <div class="row three">
            <label>Days <input id="portDays" type="number" inputmode="decimal" min="0" step="any" value="0"></label>
            <label>Generator hours per day <input id="portGenHours" type="number" inputmode="decimal" min="0" max="24" step="any" value="24"></label>
            <label><span>Generator burn (<span data-unit>litres</span> per hour) </span><input id="portGenBurn" type="number" inputmode="decimal" min="0" step="any" value="20"></label>
          </div>
        </fieldset>
        <fieldset>
          <legend>5. Tanks and price</legend>
          <div class="row three">
            <label><span>Fuel on board (<span data-unit>litres</span>) </span><input id="onBoard" type="number" inputmode="decimal" min="0" step="any" value="0"></label>
            <label><span>Usable tank capacity (<span data-unit>litres</span>) </span><input id="capacity" type="number" inputmode="decimal" min="0" step="any" placeholder="optional"></label>
            <label>Reserve (%) <input id="reserve" type="number" inputmode="decimal" min="0" step="any" value="10"></label>
          </div>
          <div class="row">
            <label>Fuel price per unit (optional) <input id="price" type="number" inputmode="decimal" min="0" step="any"></label>
            <label>Currency <select id="currency"><option value="€">EUR (&euro;)</option><option value="$">USD ($)</option><option value="£">GBP (&pound;)</option><option value="C$">CAD (C$)</option><option value="A$">AUD (A$)</option><option value="NZ$">NZD (NZ$)</option><option value="¥">JPY (&yen;)</option></select></label>
          </div>
          <p class="hint">Need to convert a quote first? Use the <a href="fuel-converter.html#price">price converter</a>.</p>
        </fieldset>
      </form>
      <section class="calc-results" aria-live="polite">
        <h2>Results</h2>
        <div id="results"></div>
        <div class="btn-row">
          <a id="enquire" class="btn btn-gold" href="../enquiry.html" data-source="planner">Make a fuel enquiry</a>
          <button type="button" id="print" class="btn">Print this plan</button>
        </div>
        <p class="hint">The enquiry form adds this passage plan to your enquiry, so our fuel desk sees the route, consumption and quantity.</p>
      </section>
    </div>
    <section class="calc-extra">
      <h2>Speed and yacht fuel consumption</h2>
      <p class="hint">Estimate only. Main-engine burn is scaled with the cube of speed, which is typical of displacement hulls; planing and semi-displacement yachts differ, so check against the yacht&rsquo;s own figures.</p>
      <div id="speedTable"></div>
      <h2>Refuelling stops</h2>
      <p class="hint">Stops are planned around the yacht&rsquo;s range on full tanks, keeping the reserve: each is chosen towards the end of a leg, preferring key transit ports, then the shortest detour. On longer passages a larger detour is accepted, so hubs such as the Canary Islands are included on an Atlantic crossing.</p>
      <div id="stops"></div>
    </section>
    <section class="howto">
      <h2>How to use the yacht fuel calculator</h2>
      <ol>
        <li><strong>Set the route.</strong> Type the departure and destination: a port, an island or a country. The calculator draws a sea route around land, through the Suez, Panama or Kiel canals where they are shorter. To follow a different way, click the map to add waypoints; drag a waypoint to move it or click it to remove it. If you already have the distance from a passage plan, enter it instead.</li>
        <li><strong>Enter the cruising speed</strong> in knots.</li>
        <li><strong>Enter the yacht&rsquo;s fuel consumption</strong> at that speed: all main engines together, plus the generators while underway. Use the figures from the engine log or the builder&rsquo;s data rather than the examples, and choose litres, US gallons or imperial gallons. The density converts volumes to tonnes; 845&nbsp;kg/m&sup3; is typical for EN&nbsp;590 diesel.</li>
        <li><strong>Add any time in port or at anchor</strong>, with the generator hours and burn, so their fuel is counted too.</li>
        <li><strong>Enter the tanks:</strong> the fuel already on board and the usable tank capacity. With the capacity, the calculator works out the yacht&rsquo;s range and whether a refuelling stop is needed.</li>
        <li><strong>Set the reserve</strong> you want to arrive with, as a percentage of the fuel needed. 10% is a common starting point; long ocean passages often carry more.</li>
        <li><strong>Add a price</strong> per unit to estimate the cost. The <a href="fuel-converter.html#price">fuel price converter</a> turns a quote per tonne or per gallon into the same unit.</li>
        <li><strong>Read the results:</strong> how much fuel to order, a breakdown by main engines, generators and reserve, the effect of going faster or slower, and any suggested refuelling stops.</li>
        <li><strong>Print the plan or make a fuel enquiry.</strong> The enquiry form includes the plan, so you only add the yacht, dates and contact details. The yacht&rsquo;s consumption and tank figures are remembered in your browser for next time.</li>
      </ol>
      <h3>Tips for superyacht fuel planning</h3>
      <ul>
        <li>Fuel burn rises steeply with speed. The speed table shows how much yacht fuel a knot or two slower can save on a long passage.</li>
        <li>Generators keep running at anchor and alongside, so include days in port when planning a season or a long charter.</li>
        <li>Refuelling stops are suggested towards the end of each leg, preferring key transit ports such as Gibraltar, the Canary Islands, Panama or Suez, then the shortest detour from the route.</li>
        <li>Prices, taxes and delivery options vary from port to port. The <a href="../guide/">Yacht Fuel Guide</a> explains how to compare them, and the <a href="fuel-specifications.html">specification table</a> how the diesel grades differ.</li>
      </ul>
    </section>
    <p class="disclaimer">For planning only. The sea route is an approximation drawn from a world coastline map, not a charted passage plan, and does not account for traffic separation schemes, restricted areas or canal regulations. Actual consumption depends on loading, sea state, weather, currents and hull condition. Keep a reserve that suits the passage and follow the yacht&rsquo;s own procedures.</p>
  </main>""",
        script="assets/js/fuel-calculator.js",
    ),
    "tools/market-prices.html": dict(
        current="Market prices",
        title="Market Report and Yacht Fuel Prices | Revolution Fuel",
        desc="The oil market today and what it means for yacht fuel prices: which way superyacht diesel and marine gas oil prices are heading, from Revolution Fuel.",
        body="""  <main id="main" tabindex="-1">
    <figure class="photo-band band-terminal"><img src="../assets/img/site/fuel-terminal.webp" alt="Fuel storage tanks on a harbour mole, with tankers in the bay beyond" width="1920" height="600" fetchpriority="high"></figure>
    <h1>Market report and yacht fuel prices</h1>
    <p class="lead">Yacht fuel prices follow the oil market. Brent crude is the benchmark that marine gasoil, and so superyacht diesel, moves with. Follow it here to see which way fuel prices are heading before you plan a fill.</p>

    <section class="market-changes" aria-label="Brent crude oil price change">
      <h2>Brent crude oil price change</h2>
      <div class="tiles">
        <figure class="tile"><figcaption>Last 24 hours</figcaption><div data-tile="1D"></div></figure>
        <figure class="tile"><figcaption>Last week</figcaption><div data-tile="5D"></div></figure>
        <figure class="tile"><figcaption>Last month</figcaption><div data-tile="1M"></div></figure>
        <figure class="tile"><figcaption>Last year</figcaption><div data-tile="12M"></div></figure>
      </div>
    </section>

    <section class="market-direction">
      <h2>Which way is the market heading?</h2>
      <div class="direction-grid">
        <div class="gauge">
          <div id="brentGauge"></div>
          <p class="hint">TradingView&rsquo;s technical rating for Brent crude oil on the daily chart, based on moving averages and momentum indicators.</p>
        </div>
        <div class="direction-key">
          <p>The gauge is written for traders, so its signals read the other way round for anyone buying fuel. Here is what each one means for a superyacht fuel order:</p>
          <table class="key-table">
            <thead><tr><th scope="col">Gauge shows</th><th scope="col">Market</th><th scope="col">For your yacht fuel</th></tr></thead>
            <tbody>
              <tr><td>Strong buy / Buy</td><td class="mk-up">Bullish</td><td>The market is rising. Fuel prices are likely to go up, so confirming an order sooner may pay.</td></tr>
              <tr><td>Neutral</td><td class="mk-flat">Sideways</td><td>No clear direction. Prices are likely to stay around the same.</td></tr>
              <tr><td>Sell / Strong sell</td><td class="mk-down">Bearish</td><td>The market is falling. Fuel prices are likely to ease.</td></tr>
            </tbody>
          </table>
          <p class="hint">A guide to market direction only, not a forecast or advice to buy or wait. Delivered prices also depend on gasoil margins, exchange rates, taxes and local delivery costs.</p>
        </div>
      </div>
    </section>

    <section class="market-chart">
      <div class="chart-head">
        <h2>Brent crude oil price chart</h2>
        <div class="toggle" role="radiogroup" aria-label="Chart period">
          <label><input type="radio" name="range" value="1D" checked><span>Day</span></label>
          <label><input type="radio" name="range" value="5D"><span>Week</span></label>
          <label><input type="radio" name="range" value="1M"><span>Month</span></label>
          <label><input type="radio" name="range" value="12M"><span>Year</span></label>
          <label><input type="radio" name="range" value="ALL"><span>Max</span></label>
        </div>
      </div>
      <div id="brentChart" class="chart-frame"></div>
      <p class="hint">Brent crude oil in US dollars per barrel. Indicative prices from TradingView, which may be delayed.</p>
    </section>

    <section class="prose">
      <h2>How oil prices affect yacht fuel prices</h2>
      <p>Superyacht diesel is priced from the gasoil market, and gasoil follows crude oil. When Brent rises or falls, the wholesale price of marine gasoil usually moves the same way within a day or two, and delivered yacht fuel prices follow.</p>
      <p>The oil price is only part of a delivered price. Refining margins for diesel, the euro and dollar exchange rate, local duties and taxes, and the cost of delivery by truck, barge or fuel dock all add to it, so yacht fuel prices can differ widely between ports on the same day. The <a href="../guide/">Yacht Fuel Guide</a> explains each part.</p>
      <h2>Using the chart to plan a fill</h2>
      <ul>
        <li>A sharp rise over a few days often reaches delivered prices quickly. If the market is climbing and a large fill is due, it can pay to confirm the order sooner.</li>
        <li>A falling market can take a little longer to show up in quotes, because suppliers price from recent purchases.</li>
        <li>Prices are quoted per tonne, per litre or per gallon in different currencies. The <a href="fuel-converter.html#price">fuel price converter</a> puts quotes on the same basis.</li>
      </ul>
      <p>For a firm price for your next superyacht fuel delivery, <a href="../enquiry.html">make a fuel enquiry</a> and our team will come back with a quotation.</p>
    </section>
    <p class="disclaimer">Market data is provided by TradingView for information only and may be delayed. Brent crude oil is shown as a guide to market direction; it is not a fuel price or an offer. Yacht fuel is quoted separately for each delivery.</p>
  </main>""",
        script="assets/js/market.js",
    ),
    "enquiry.html": dict(
        current="Make a fuel enquiry",
        title="Yacht Fuel Quote and Bunker Enquiry | Revolution Fuel",
        desc="Ask Revolution Fuel for prices and delivery options for yacht fuel at any port, marina or anchorage worldwide. A short step-by-step enquiry form.",
        body=forms.ENQUIRY_BODY,
        script="assets/js/forms.js",
    ),
    "credit-application.html": dict(
        current="Apply for a credit account",
        title="Yacht Fuel Credit Account Application | Revolution Fuel",
        desc="Apply for a Revolution Fuel credit account for superyacht fuel deliveries: company details, yachts covered, credit requested and references.",
        body=forms.CREDIT_BODY,
        script="assets/js/forms.js",
    ),
    # The company's registered details (also in every footer) and invoicing instructions for
    # suppliers, from the billing instructions John sends them (17 Dec 2026).
    "company-details.html": dict(
        current="Company details",
        title="Company Details and Invoicing Instructions | Revolution Fuel",
        desc="Registered details of Revolution Fuel (Marine) Limited, and how suppliers should address their invoices to Revolution Fuel.",
        body="""  <main id="main" tabindex="-1">
    <section class="hero">
      <h1>Company details</h1>
      <p>Revolution Fuel is a trading name of Revolution Fuel (Marine) Limited, a company registered in England and Wales.</p>
    </section>

    <section class="prose company-details">
      <h2>Registered details</h2>
      <table class="kv-table">
        <tbody>
          <tr><th scope="row">Company name</th><td>Revolution Fuel (Marine) Limited</td></tr>
          <tr><th scope="row">Trading name</th><td>Revolution Fuel</td></tr>
          <tr><th scope="row">Registered in</th><td>England and Wales</td></tr>
          <tr><th scope="row">Company number</th><td>10142387</td></tr>
          <tr><th scope="row">Registered office</th><td>Silverstream House, 45 Fitzroy Street, London W1T&nbsp;6EB, United Kingdom</td></tr>
          <tr><th scope="row">VAT number</th><td>GB 243 7637 92</td></tr>
          <tr><th scope="row">Telephone</th><td><a href="tel:+442073837072">+44 20 7383 7072</a></td></tr>
          <tr><th scope="row">Email</th><td><a href="mailto:fuel@revolutionfuel.com">fuel@revolutionfuel.com</a></td></tr>
        </tbody>
      </table>

      <h2>Invoicing instructions for suppliers</h2>
      <p>Please address all invoices for Revolution Fuel as follows:</p>
      <p class="billing-address">Revolution Fuel (Marine) Limited<br>Silverstream House<br>45 Fitzroy Street<br>London<br>W1T&nbsp;6EB<br>United Kingdom</p>
      <ul>
        <li><strong>VAT number:</strong> GB 243 7637 92. Suppliers in the European Union, please show it on every invoice.</li>
        <li><strong>Company number:</strong> 10142387, if required.</li>
        <li>To ensure timely payment, invoices must be addressed as above and should reach us as soon as possible after delivery.</li>
        <li>Please confirm your full bank details: beneficiary name and address, intermediary bank details, and SWIFT/BIC code and IBAN.</li>
      </ul>
      <p class="notice"><strong>Our bank details never change by email.</strong> If you receive a message asking you to pay Revolution Fuel into a different account, or to change our details on file, do not act on it: call us first on <a href="tel:+442073837072">+44 20 7383 7072</a>.</p>
      <p>Questions about these instructions: call <a href="tel:+442073837072">+44 20 7383 7072</a> or email <a href="mailto:fuel@revolutionfuel.com">fuel@revolutionfuel.com</a>.</p>
    </section>
  </main>""",
    ),
    # Privacy notice (UK GDPR), approved by John 19 Dec 2026. Clause 24 of the terms of sale points here.
    "privacy.html": dict(
        current="Privacy notice",
        title="Privacy Notice | Revolution Fuel",
        desc="How Revolution Fuel (Marine) Limited collects, uses, shares and keeps personal data, and your rights under UK data protection law.",
        body="""  <main id="main" tabindex="-1">
    <section class="hero">
      <h1>Privacy notice</h1>
      <p>How Revolution Fuel collects, uses and protects personal data.</p>
    </section>

    <section class="prose legal">
      <p class="updated">Last updated: 19 December 2026</p>

      <h2>1. Who we are</h2>
      <p>Revolution Fuel (Marine) Limited (&ldquo;Revolution Fuel&rdquo;, &ldquo;we&rdquo;) supplies marine fuels and lubricants to yachts. We are the controller of the personal data described in this notice. We are registered in England and Wales (company number 10142387), with our registered office at Silverstream House, 45 Fitzroy Street, London W1T&nbsp;6EB, and we are registered with the Information Commissioner&rsquo;s Office under number ZA894562.</p>
      <p>Questions about this notice or your data: <a href="mailto:fuel@revolutionfuel.com">fuel@revolutionfuel.com</a> or <a href="tel:+442073837072">+44 20 7383 7072</a>.</p>

      <h2>2. What we collect</h2>
      <ul>
        <li><strong>Enquiries:</strong> your name, role, email, phone, how you prefer to be contacted, and the vessel and delivery details you give us. Unless you choose to leave them out, an enquiry also tells us which location pages on this website you looked at and the page you started it from.</li>
        <li><strong>Credit applications:</strong> contact details, company details, directors and beneficial owners, vessel details, the names and contact details of trade referees, and the applicant&rsquo;s bank name.</li>
        <li><strong>Orders and deliveries:</strong> names, roles and contact details of the buyer&rsquo;s representatives and of the master, crew, managers and agents involved, vessel details, and invoicing and payment records.</li>
        <li><strong>Compliance checks:</strong> information about a vessel&rsquo;s owners, managers and payers that we need for sanctions, anti-money laundering and fraud checks. This can include information from public sources and screening services.</li>
        <li><strong>Correspondence:</strong> emails, calls and messages, including WhatsApp.</li>
        <li><strong>Use of this website:</strong> we do not use analytics or advertising cookies. Our hosting provider processes IP addresses and technical data to deliver the website and protect it from attack; we do not use this to identify you.</li>
      </ul>

      <h2>3. Why we use it, and on what basis</h2>
      <table class="kv-table">
        <thead><tr><th scope="col">Purpose</th><th scope="col">Lawful basis</th></tr></thead>
        <tbody>
          <tr><td>Replying to enquiries and preparing quotes</td><td>Taking steps at your request before a contract, or our legitimate interest in responding to business enquiries</td></tr>
          <tr><td>Arranging deliveries, invoicing and collecting payment</td><td>Performing our contract, or our legitimate interest where you act for a customer</td></tr>
          <tr><td>Assessing credit applications, including contacting referees and, where we choose to, credit reference agencies</td><td>Our legitimate interest in making sure we are paid</td></tr>
          <tr><td>Sanctions, anti-money laundering, anti-bribery and tax checks</td><td>Legal obligation and our legitimate interests</td></tr>
          <tr><td>Keeping tax, accounting and company records</td><td>Legal obligation</td></tr>
          <tr><td>Protecting our rights and bringing or defending legal claims</td><td>Our legitimate interests</td></tr>
          <tr><td>Running and securing this website</td><td>Our legitimate interests</td></tr>
          <tr><td>Sending occasional news and offers to business contacts</td><td>Our legitimate interests; you can opt out at any time</td></tr>
        </tbody>
      </table>

      <h2>4. Who we share it with</h2>
      <ul>
        <li>Fuel suppliers and delivery operators, port agents, and port, customs and tax authorities, as needed to make a delivery.</li>
        <li>Banks and payment providers, trade referees, credit reference agencies, insurers, professional advisers and debt collection agencies.</li>
        <li>Regulators and law enforcement agencies, where the law requires it.</li>
        <li>Service providers acting on our behalf: Microsoft (email), Resend (sending this website&rsquo;s form emails), Cloudflare (website hosting and security) and Supabase (storing form submissions on servers in the United Kingdom).</li>
      </ul>
      <p>We do not sell personal data.</p>

      <h2>5. Transfers outside the United Kingdom</h2>
      <p>We deliver fuel worldwide, so we share delivery details with suppliers, agents and authorities in the country of delivery. Some of our service providers also process data outside the United Kingdom. Where data goes to a country without UK adequacy status, we use safeguards approved under UK law, such as the International Data Transfer Agreement or Addendum, or, where the law allows, rely on the transfer being necessary for the contract.</p>

      <h2>6. How long we keep it</h2>
      <ul>
        <li><strong>Enquiries and credit applications sent through this website:</strong> deleted automatically 6 years after they are sent.</li>
        <li><strong>Customer, order, compliance and accounting records:</strong> 10 years after the end of the business relationship, so that we can deal with claims, audits and official enquiries, or longer while a claim or legal requirement continues.</li>
      </ul>

      <h2>7. Storage in your browser, and content from other providers</h2>
      <p>This website saves some information in your own browser so that its tools work as you left them. It stays on your device unless you send a form:</p>
      <ul>
        <li>the location pages you have visited, for up to 90 days, so an enquiry can tell us where you are looking for fuel (you can leave this out when you send the enquiry);</li>
        <li>your details from an enquiry, for up to 180 days, so a credit application can be filled in for you;</li>
        <li>the yacht and passage settings you use in the voyage planner, and whether you prefer the map or list of locations;</li>
        <li>a draft of a form you have started, until you send it or close the browser tab.</li>
      </ul>
      <p>This storage is used only to provide features you ask for, so it does not need your consent. You can clear it at any time in your browser settings.</p>
      <p>Some pages load content from other providers, which receive your IP address when they do: maps from Mapbox and from services based on OpenStreetMap, exchange rates from Frankfurter, and market charts from TradingView. These providers handle that data under their own privacy policies.</p>

      <h2>8. Your rights</h2>
      <p>You can ask us for a copy of your personal data, and to correct it, delete it, restrict how we use it or transfer it. You can object to our using it on the basis of legitimate interests, and you can always tell us to stop sending you news and offers. We reply within one month.</p>
      <p>If you are unhappy with how we have handled your data, please tell us first at <a href="mailto:fuel@revolutionfuel.com">fuel@revolutionfuel.com</a> and we will look into it. You can also complain to the Information Commissioner&rsquo;s Office at <a href="https://ico.org.uk/make-a-complaint/">ico.org.uk</a> or on 0303 123 1113.</p>

      <h2>9. Changes to this notice</h2>
      <p>We update this notice when the way we handle personal data changes. The date at the top shows the current version.</p>
    </section>
  </main>""",
    ),
}


NOT_FOUND_BODY = """  <main id="main" tabindex="-1">
    <section class="hero not-found">
      <p class="nf-kicker">Error 404</p>
      <h1>Page not found</h1>
      <p>This page seems to have drifted off course. It may have moved when we rebuilt our website, or the link may be mistyped.</p>
      <div id="nf-suggest" class="nf-suggest" hidden>
        <p>Were you looking for:</p>
        <ul></ul>
      </div>
      <form class="nf-search" action="{P}yacht-fuel/#list" method="get" role="search">
        <label for="nf-q">Search our fuelling locations</label>
        <div><input id="nf-q" name="q" type="search" placeholder="Port, marina, island or country" autocomplete="off"><button class="btn btn-gold" type="submit">Search</button></div>
      </form>
    </section>
    <section class="nf-more">
      <h2>Or start from here</h2>
      <div class="cards">
        <a class="card" href="{P}yacht-fuel/"><h3>Fuel locations</h3><p>Ports, marinas and islands worldwide, with delivery and tax notes for each.</p></a>
        <a class="card" href="{P}products.html"><h3>Products and specifications</h3><p>MGO, AGO EN 590, ULSD, Jet A-1 and lubricants, with spec sheets.</p></a>
        <a class="card" href="{P}guide/"><h3>The Yacht Fuel Guide</h3><p>Grades, pricing, taxes, bunkering procedures and disputes, explained.</p></a>
        <a class="card" href="{P}tools/fuel-calculator.html"><h3>Voyage planner</h3><p>Fuel, range and refuelling stops for a passage between any two ports.</p></a>
      </div>
      <p class="nf-call">Need fuel urgently? Call us 24/7 on <a href="tel:+442073837072">+44 20 7383 7072</a> or email <a href="mailto:fuel@revolutionfuel.com">fuel@revolutionfuel.com</a>.</p>
    </section>
  </main>
  <script type="module" src="{P}assets/js/not-found.js{V}"></script>"""


# Retired URLs that forward to their new home.
REDIRECTS = {
    "tools/index.html": "../",
    "tools/price-converter.html": "../fuel-converter/#price",
    "ports.html": "yacht-fuel/",
}
REDIRECT_TO = {"tools/index.html": "", "tools/price-converter.html": "fuel-converter/", "ports.html": "yacht-fuel/"}   # from the site root


def experience(since_years, step=5):
    """Combined years in the industry, rounded down to a step, e.g. 43 -> '40+'."""
    import datetime
    year = datetime.date.today().year
    total = sum(year - y for y in since_years)
    return f"{total // step * step}+"


def stamp_images(body, prefix):
    """Add a content hash to local image links so a replaced photo shows straight away."""
    import re
    return re.sub(r'src="((?:\.\./)*)(assets/img/[^"?]+)"',
                  lambda m: f'src="{m.group(1)}{m.group(2)}{v(m.group(2))}"', body)


DATA_BLOCK = re.compile(r"<!--data:([a-z-]+)-->.*?<!--/data:\1-->", re.S)


def keep_data_blocks(html, out):
    """Pages with lists built from the database (glossary, products) carry them between
    <!--data:name--> markers, filled by scripts/build_data_pages.py. Keep what is there."""
    if not out.exists():
        return html
    old = {m.group(1): m.group(0) for m in DATA_BLOCK.finditer(out.read_text(encoding="utf-8"))}
    return DATA_BLOCK.sub(lambda m: old.get(m.group(1), m.group(0)), html)


def main():
    version_assets.main()   # stamp import hashes first, so page script hashes are final
    for path, p in {**PAGES, **specs.pages()}.items():
        prefix = "../" * path.count("/")
        srcs = p.get("script") or []
        srcs = [srcs] if isinstance(srcs, str) else srcs
        script = "".join(f'  <script type="module" src="{prefix}{src}{v(src)}"></script>\n' for src in srcs)
        html = f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
{head(prefix, fill_counts(p["title"]), fill_counts(p["desc"]), "" if path == "index.html" else path)}{org_ld() if path in ("index.html", "about.html") else ""}{p.get("head_extra", "")}
</head>
<body{' class="' + p["body_class"] + '"' if p.get("body_class") else ""}>
{header(prefix, p["current"])}
{stamp_images(fill_counts(p["body"]).replace("{EXPERIENCE}", experience([2001, 2008])), prefix)}
{footer(prefix)}
{script}</body>
</html>
"""
        out = ROOT / final_path(path)                # page addresses (B3): about.html -> about/index.html
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(keep_data_blocks(relink(html, path), out), encoding="utf-8")
    # "Page not found": GitHub Pages (and Cloudflare Pages) serve 404.html for any missing address,
    # at whatever depth it was asked for, so its links use the full site address (SITE_URL) instead
    # of the relative paths every other page uses.
    nf = f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
{head(SITE_URL, "Page not found | Revolution Fuel", "This page could not be found. Search Revolution Fuel's yacht fuel locations, or make a fuel enquiry.")}
</head>
<body>
{header(SITE_URL, "")}
{NOT_FOUND_BODY.replace("{P}", SITE_URL).replace("{V}", v("assets/js/not-found.js"))}
{footer(SITE_URL)}
</body>
</html>
"""
    (ROOT / "404.html").write_text(relink(nf, "404.html"), encoding="utf-8")
    # old addresses forward to the new ones (B3); on the live host its redirect list does this
    stubs = {old: (posixpath.relpath(new, posixpath.dirname(old) or ".") + "/", new) for old, new in MOVES.items()}
    stubs.update({old: (target, REDIRECT_TO[old]) for old, target in REDIRECTS.items()})
    for path, (target, root) in stubs.items():
        (ROOT / path).parent.mkdir(parents=True, exist_ok=True)
        (ROOT / path).write_text(f"""<!DOCTYPE html>
<html lang="en-GB"><head><meta charset="utf-8"><meta name="robots" content="noindex">
<title>Moved</title><link rel="canonical" href="{SITE_URL}{root}"><meta http-equiv="refresh" content="0; url={target}">
</head><body><p>This page has moved: <a href="{target}">continue</a>.</p></body></html>
""", encoding="utf-8")
    print(f"Built {len(PAGES) + len(specs.pages())} pages, {len(REDIRECTS) + len(MOVES)} redirects")


if __name__ == "__main__":
    main()
