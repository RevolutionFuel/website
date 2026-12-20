"""Build the site's hand-written pages (home, ports, glossary, tools) with the shared chrome.

Usage (from the repository root):
    python3 scripts/build_pages.py

Edit page content here, not in the generated .html files. The Yacht Fuel Guide
has its own builder (scripts/build_guide.py).
"""
import html as htmllib
import json
import posixpath
import re
from pathlib import Path

from site_chrome import MOVES, SITE_URL, TOKENS_CSS, org_ld, TAGLINE, fill_counts, final_path, relink, cta_panel, footer, head, header, v
import specs
from glossary_links import link_terms, add_guide_links
import policies
import checklist
import forms
import version_assets

ROOT = Path(__file__).resolve().parent.parent

from home_page import HOME_BODY

PAGES = {
    "index.html": dict(
        current="Home",
        title="Worldwide Yacht Fuel and Superyacht Bunkering | Revolution Fuel",
        desc="Yacht fuel and superyacht bunkering at more than {LOCATIONS_CLAIM} ports and marinas worldwide, arranged around your yacht's itinerary by Revolution Fuel.",
        body=HOME_BODY,
        body_class="home",
        # Modules the page's scripts import are fetched at once, beside the scripts themselves, rather than
        # only after their importer has downloaded and asked for them (19 Dec 2026: this halves the longest
        # request chain). Each address must match the stamped import exactly; main() fills them in after
        # stamping. The map's modules (rf-map, weather) too: small, and otherwise the end of the longest chain.
        preload=["assets/js/logo-intro.js", "assets/js/globe-path.js", "assets/js/globe-fx.js", "assets/js/logo-video.js",
                 "assets/js/site-header.js", "assets/js/site-menu.js", "assets/js/tv.js", "assets/js/units.js",
                 "assets/js/rf-map.js", "assets/js/weather.js"],
        # The colour tokens are tiny, so the front page carries them in a <style> rather than holding up its
        # first paint for a second stylesheet (19 Dec 2026).
        inline_tokens=True,
        # The "Adjust intro" panel (logo-tuner.js) is no longer listed: home-intro.js loads it only with ?dev.
        script=["assets/js/home-intro.js", "assets/js/home.js", "assets/js/home-examples.js", "assets/js/home-sections.js", "assets/js/location-map.js"],
    ),
    "about.html": dict(
        current="About us",
        title="About Revolution Fuel | Independent Superyacht Fuel Supplier",
        desc="Revolution Fuel is an independent, London-based superyacht fuel company, founded in 2016, arranging yacht fuel and bunkering in more than {COUNTRIES_CLAIM} countries.",
        # The heading's photo is a CSS background (site.css .hero-helicopter), which the browser only finds once the
        # styles have loaded: named here so it starts at once (19 Dec 2026; it was the page's largest paint).
        head_extra="""
  <link rel="preload" as="image" href="../assets/img/site/helicopter-deck.webp" media="(min-width: 701px)" fetchpriority="high">
  <link rel="preload" as="image" href="../assets/img/r/site-helicopter-deck-960.webp" media="(max-width: 700px)" fetchpriority="high">""",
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
          <p>No need to pay for fuel up front. <a href="credit-application.html">Apply for a credit account</a> and we can supply on flexible payment terms. Invoices are issued promptly and can be raised in the yacht&rsquo;s own currency at competitive exchange rates.</p>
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
      <section data-group="alternative" id="alternative">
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
        title="Yacht Fuel Glossary: Bunkering and Marine Fuel Terms | Revolution Fuel",
        desc="More than 280 yacht fuel, bunkering and lubricant terms in plain English, from MGO, EN 590 and flash point to bunker delivery notes and duty-free fuel.",
        body="""  <main id="main" tabindex="-1">
    <p class="crumbs"><a href="guide/">Yacht Fuel Guide</a></p>
    <figure class="photo-band band-molecule"><img src="assets/img/site/molecule.webp" alt="A ball-and-stick model of a hydrocarbon molecule" width="1920" height="600" fetchpriority="high"></figure>
    <h1>Yacht fuel and bunkering glossary</h1>
    <div class="gloss-intro">
      <p class="lead">This glossary explains, in plain English, more than 280 terms used when ordering, delivering and testing yacht fuel. It covers the fuel grades yachts burn, such as marine gas oil (MGO), AGO EN&nbsp;590 and ultra-low sulphur diesel (ULSD); the properties listed on a fuel specification; the paperwork and sampling of a bunker delivery; lubricants; and the taxes and regulations that decide what a yacht can take on board and at what price.</p>
      <h2>Why the words matter when fuelling a yacht</h2>
      <p>Yacht fuel is bought by specification, not by name. &ldquo;Diesel&rdquo; can mean marine gas oil to ISO&nbsp;8217, road diesel to EN&nbsp;590 or ULSD to ASTM&nbsp;D975, each with its own limits on flash point, sulphur, lubricity and biodiesel content. The same terms then appear in the quotation, the bunker delivery note, the certificate of quality and, if something goes wrong, in a claim.</p>
      <p>Knowing exactly what each one means helps captains, chief engineers and yacht managers compare offers on equal terms, check that the fuel delivered is the fuel ordered, and keep the records that MARPOL Annex&nbsp;VI requires. It also makes a quotation easier to read: whether a price is duty-paid or duty-free, delivered or ex-wharf, per litre or per metric tonne.</p>
      <h2>How to use the glossary</h2>
      <p>Search for a term, or for a word in its definition, with the box below, or go straight to a section. For the wider picture, the <a href="guide/">Yacht Fuel Guide</a> explains how fuel is specified, priced, taxed and delivered, and the specification pages set out every limit of <a href="tools/mgo-specifications.html">MGO</a>, <a href="tools/ago-en590-specifications.html">AGO EN&nbsp;590</a> and <a href="tools/ulsd-specifications.html">ULSD</a>. Terms in the guide and on those pages link back here.</p>
{GLOSSARY_SECTIONS}
    </div>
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
            <p class="hint">Needed to convert between prices per tonne and per litre or gallon. Tonnes are weight in air (density less 1.1&nbsp;kg/m&sup3;), the bunkering norm. 845&nbsp;kg/m&sup3; is a typical value for EN 590 diesel. Use the <a href="#quantity" data-tab="quantity">quantity converter</a> to work it out from API gravity.</p>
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
        # Leaflet is loaded by fuel-calculator.js (rf-map.js loadLeaflet) when the map starts, not in the head (19 Dec 2026)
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
    <p class="lead">Brent crude gives an indication of market direction. Your delivered yacht fuel price also depends on gasoil prices, local taxes, exchange rates and delivery costs. You can use this data to indicate which way fuel prices are moving before you plan a fill.</p>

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
        <li><strong>Enquiries:</strong> your name, role, email, phone, how you prefer to be contacted, and the vessel and delivery details you give us.</li>
        <li><strong>Credit applications:</strong> contact details, company details, directors and beneficial owners, vessel details, the names and contact details of trade referees, and the applicant&rsquo;s bank name.</li>
        <li><strong>Orders and deliveries:</strong> names, roles and contact details of the buyer&rsquo;s representatives and of the master, crew, managers and agents involved, vessel details, and invoicing and payment records.</li>
        <li><strong>Compliance checks:</strong> information about a vessel&rsquo;s owners, managers and payers that we need for sanctions, anti-money laundering and fraud checks. This can include information from public sources and screening services.</li>
        <li><strong>Correspondence:</strong> emails, calls and messages, including WhatsApp.</li>
        <li><strong>Use of this website:</strong> we do not use analytics or advertising cookies. We count visits with Cloudflare Web Analytics, which sets no cookies and does not identify or track individual visitors. Our hosting provider processes IP addresses and technical data to deliver the website and protect it from attack; we do not use this to identify you.</li>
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
        <li>Service providers acting on our behalf: Microsoft (email), Resend (sending this website&rsquo;s form emails), Cloudflare (website hosting, security and visitor statistics) and Supabase (storing form submissions on servers in the United Kingdom).</li>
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
        <li>your details from an enquiry, for up to 180 days, so a credit application can be filled in for you;</li>
        <li>the yacht settings you use in the voyage planner, and whether you prefer the map or list of locations;</li>
        <li>a draft of a form you have started, until you send it or close the browser tab.</li>
      </ul>
      <p>This storage is used only to provide features you ask for. The front-page globe, provided by Mapbox, also keeps an identifier in your browser that Mapbox uses to count how its maps are used. You can clear any of this at any time in your browser settings.</p>
      <p>Some pages load content from other providers, which receive your IP address when they do: maps from Mapbox and from services based on OpenStreetMap, exchange rates from Frankfurter, and market charts from TradingView. These providers handle that data under their own privacy policies.</p>

      <h2>8. Your rights</h2>
      <p>You can ask us for a copy of your personal data, and to correct it, delete it, restrict how we use it or transfer it. You can object to our using it on the basis of legitimate interests, and you can always tell us to stop sending you news and offers. We reply within one month.</p>
      <p>If you are unhappy with how we have handled your data, please tell us first at <a href="mailto:fuel@revolutionfuel.com">fuel@revolutionfuel.com</a> and we will look into it. You can also complain to the Information Commissioner&rsquo;s Office at <a href="https://ico.org.uk/make-a-complaint/">ico.org.uk</a> or on 0303 123 1113.</p>

      <h2>9. Changes to this notice</h2>
      <p>We update this notice when the way we handle personal data changes. The date at the top shows the current version.</p>
    </section>
  </main>""",
    ),
    # Terms and conditions of sale, December 2026 version (approved by John 19 Dec 2026; the Word
    # original and PDF are John's). The PDF in terms/ is the clean Word file converted.
    "terms.html": dict(
        current="Terms and conditions",
        title="Terms and Conditions of Sale | Revolution Fuel",
        desc="Revolution Fuel's general terms and conditions of sale and supply of marine fuels and lubricants, December 2026 version.",
        body="""  <main id="main" tabindex="-1">
    <section class="hero">
      <h1>Terms and conditions of sale</h1>
      <p>General terms and conditions of sale and supply of marine fuels and lubricants by Revolution Fuel (Marine) Limited.</p>
    </section>

    <section class="prose legal terms">
      <p class="updated">Version: December 2026. These terms apply to every Nomination and Delivery from 19 December 2026.</p>
      <p><a class="btn btn-outline" href="terms/revolution-fuel-terms-and-conditions-december-2026.pdf" download>Download as PDF</a></p>
      <nav class="terms-toc" aria-label="Clauses">
        <h2>Contents</h2>
        <ol>
        <li><a href="#clause-1">1. Definitions</a></li>
        <li><a href="#clause-2">2. Nomination</a></li>
        <li><a href="#clause-3">3. Prices</a></li>
        <li><a href="#clause-4">4. Charges</a></li>
        <li><a href="#clause-5">5. Payment</a></li>
        <li><a href="#clause-6">6. Delivery</a></li>
        <li><a href="#clause-7">7. Risk and title</a></li>
        <li><a href="#clause-8">8. Quality</a></li>
        <li><a href="#clause-9">9. Quantity and measurement</a></li>
        <li><a href="#clause-10">10. Environmental protection and health and safety</a></li>
        <li><a href="#clause-11">11. Indemnity</a></li>
        <li><a href="#clause-12">12. Liabilities and consequential loss</a></li>
        <li><a href="#clause-13">13. Waiver</a></li>
        <li><a href="#clause-14">14. Agents</a></li>
        <li><a href="#clause-15">15. Assignment</a></li>
        <li><a href="#clause-16">16. Notices</a></li>
        <li><a href="#clause-17">17. Entire agreement</a></li>
        <li><a href="#clause-18">18. Disputes</a></li>
        <li><a href="#clause-19">19. Anti-bribery and corruption</a></li>
        <li><a href="#clause-20">20. Sanctions</a></li>
        <li><a href="#clause-21">21. Anti-money laundering and know your customer</a></li>
        <li><a href="#clause-22">22. Modern slavery</a></li>
        <li><a href="#clause-23">23. Data protection</a></li>
        <li><a href="#clause-24">24. Governing law and arbitration</a></li>
        <li><a href="#clause-25">25. Miscellaneous</a></li>
        </ol>
      </nav>
      <p class="preamble">Except as otherwise expressly agreed by the Buyer and Seller, in writing, all sales and supplies of Marine Fuels and Lubricants shall be subject to the following Terms and Conditions: -</p>
      <h2 id="clause-1">1. Definitions</h2>
      <p class="cl d1" id="clause-1.1"><span class="cn">1.1</span> “Buyer” means the party requesting the Seller either to sell and to deliver or to arrange delivery of Marine Fuels and/or Lubricants, including its servants, the Captain/Master of the Vessel or other Vessel representatives, agents, assigns, brokers, managers, representatives, subsidiaries, charterers or affiliates wherever applicable;</p>
      <p class="cl d1" id="clause-1.2"><span class="cn">1.2</span> “Delivery” means each delivery of Marine Fuels, Fuels and/or Lubricants;</p>
      <p class="cl d1" id="clause-1.3"><span class="cn">1.3</span> “Delivery Port” means the physical location at which the Marine Fuels and/or Lubricants are delivered;</p>
      <p class="cl d1" id="clause-1.4"><span class="cn">1.4</span> “Prices” means those prices quoted by the Seller against the Buyer’s specified requirements;</p>
      <p class="cl d1" id="clause-1.5"><span class="cn">1.5</span> “Lubricants” means engine lubricants, engine oils, hydraulic oils, greases, oil additives and other such oils of this nature;</p>
      <p class="cl d1" id="clause-1.6"><span class="cn">1.6</span> “Marine Fuels” or “Fuels” means marine fuel oil, marine diesel oil, marine gas oil, automotive gas oil, petroleum and or gasoline;</p>
      <p class="cl d1" id="clause-1.7"><span class="cn">1.7</span> “Parties” shall mean the Buyer and Seller;</p>
      <p class="cl d1" id="clause-1.8"><span class="cn">1.8</span> “Seller” means Revolution Fuel (Marine) Limited; registered office: Silverstream House, 45 Fitzroy Street, London, W1T 6EB (company number 10142387);</p>
      <p class="cl d1" id="clause-1.9"><span class="cn">1.9</span> “Supplier” means the party physically supplying the Marine Fuels or Lubricants to the Vessel, together with its servants, agents, successors, subcontractors and assigns;</p>
      <p class="cl d1" id="clause-1.10"><span class="cn">1.10</span> “Supply” means the act of delivering Marine Fuels and/or Lubricants by the Seller / Supplier to the Buyer</p>
      <p class="cl d1" id="clause-1.11"><span class="cn">1.11</span> “Vessel” means the vessel to which the Marine Fuels and/or Lubricants are to be delivered by the Seller to the Buyer;</p>
      <p class="cl d1" id="clause-1.12"><span class="cn">1.12</span> “Working Day” means a business day at the Delivery Port;</p>
      <p class="cl d1" id="clause-1.13"><span class="cn">1.13</span> “Agreement” means the contract for each Delivery, made up of these Terms and Conditions, the Nomination, the Confirmation of Sale and any other terms agreed in writing between the Buyer and the Seller for that Delivery. Where such other terms conflict with these Terms and Conditions, the terms agreed in writing for that Delivery shall prevail;</p>
      <p class="cl d1" id="clause-1.14"><span class="cn">1.14</span> “Confirmation of Sale” means the Seller’s written confirmation of a Nomination under Clause 2.1.5;</p>
      <p class="cl d1" id="clause-1.15"><span class="cn">1.15</span> “Consumer” means an individual acting for purposes wholly or mainly outside their trade, business, craft or profession;</p>
      <p class="cl d1" id="clause-1.16"><span class="cn">1.16</span> “In writing” or “written” includes email and messages sent by text, WhatsApp or any other messaging service, but does not include anything said orally, whether in person or by telephone, unless the Seller has confirmed it in writing;</p>
      <h2 id="clause-2">2. Nomination</h2>
      <p class="cl d1" id="clause-2.1"><span class="cn">2.1</span> For each Delivery:</p>
      <p class="cl d2" id="clause-2.1.1"><span class="cn">2.1.1</span> the Buyer shall give the Seller, unless otherwise agreed by the Seller, not less than 5 days’ written notice specifying the name of the Vessel, the Vessel’s agent, contact name and details, Delivery Port, the estimated arrival date and time of the Vessel and the required grades and quantities of Marine Fuels and/or Lubricants;</p>
      <p class="cl d2" id="clause-2.1.2"><span class="cn">2.1.2</span> The Seller will contact the Buyer by telephone or in writing and provide details of the price (the “Offer”), availability and any other unique terms and conditions applicable. The Buyer must respond to confirm acceptance of the Offer by either telephone or in writing (the “Nomination”);</p>
      <p class="cl d2" id="clause-2.1.3"><span class="cn">2.1.3</span> By making the Nomination the Buyer shall be deemed to have accepted and agreed to these Terms and Conditions;</p>
      <p class="cl d2" id="clause-2.1.4"><span class="cn">2.1.4</span> If the Buyer gives a Nomination to the Seller which provides less than 5 days notice, the Seller will use reasonable endeavours, but will be under no duty, to fulfill the Buyer’s requirements;</p>
      <p class="cl d2" id="clause-2.1.5"><span class="cn">2.1.5</span> The Seller will provide the Buyer with a Confirmation of Sale, confirming the Nomination for Marine Fuel and/or Lubricants that has been placed and stating the Price;</p>
      <p class="cl d1" id="clause-2.2"><span class="cn">2.2</span> The Seller may decline a Nomination by giving written notice to the Buyer at any point prior to supply;</p>
      <p class="cl d1" id="clause-2.3"><span class="cn">2.3</span> The Buyer shall give not less than 2 Working Days notice to the Seller and/or Supplier of the Vessel’s readiness to receive the Delivery and confirmation of arrival time and date or such earlier notice as may be required to make arrangements or secure any necessary permission from the local authorities to carry out the Delivery;</p>
      <p class="cl d1" id="clause-2.4"><span class="cn">2.4</span> If the Vessel has not arrived at the Delivery Port within the determined time range, and no additional arrangements have been made between Buyer and Seller the Nomination shall be deemed to have been cancelled;</p>
      <p class="cl d1" id="clause-2.5"><span class="cn">2.5</span> In the event of cancellation, or deemed cancellation pursuant to Clause 2.4 above, by the Buyer, the Buyer shall be liable to the Seller for all consequential loss, damage and expenses incurred by the Seller.</p>
      <h2 id="clause-3">3. Prices</h2>
      <p class="cl d1" id="clause-3.1"><span class="cn">3.1</span> The Prices may be subject to change without notice up to and including the date of Delivery;</p>
      <p class="cl d1" id="clause-3.2"><span class="cn">3.2</span> The Prices are quoted by the Seller to the Buyer, in the Confirmation of Sale or otherwise, on the condition that such Prices may be adjusted to reflect any increases imposed upon the Seller by the Supplier effective from the date such increases are made by the Supplier whether or not such increases are retrospective. The Buyer accepts this situation when placing an order for Marine Fuels and/or Lubricants.</p>
      <h2 id="clause-4">4. Charges</h2>
      <p class="cl d1" id="clause-4.1"><span class="cn">4.1</span> In addition to the Prices payable for Marine Fuels and/or Lubricants the Buyer shall pay the following charges:-</p>
      <p class="cl d2" id="clause-4.1.1"><span class="cn">4.1.1</span> All charges for any delivery by barge/lighter including any barging or lighterage charges or charges incurred for bulk truck, metered truck, rail tank wagon, drum or pipeline delivery;</p>
      <p class="cl d2" id="clause-4.1.2"><span class="cn">4.1.2</span> Any mooring or unmooring charges or port dues which may be incurred by the Seller and/or Supplier in connection with the Delivery of Marine Fuels and/or Lubricants hereunder;</p>
      <p class="cl d2" id="clause-4.1.3"><span class="cn">4.1.3</span> Any expenses incurred as a result of the Buyer rejecting, without valid reason and supporting evidence, the whole or any part of the Delivery including, but without limitation, any losses incurred by the Seller and/or Supplier in returning and/or downgrading the Marine Fuels or Lubricants;</p>
      <p class="cl d2" id="clause-4.1.4"><span class="cn">4.1.4</span> Any duties, taxes, impositions, charges, freights, premiums or other costs incurred by the Seller and/or Supplier in respect of the Delivery hereunder, together with any duties or taxes payable by the Seller and/or Supplier as a result of the Seller and/or Supplier not having bonded Marine Fuel and/or Lubricant stocks available (and having first advised the Buyer that this is the case) which may be assessed or subsequently assessed;</p>
      <p class="cl d2" id="clause-4.1.5"><span class="cn">4.1.5</span> Any other charges incurred by the Seller and/or Supplier in respect of the Delivery made hereunder including but not limited to any payments in respect of overtime.</p>
      <h2 id="clause-5">5. Payment</h2>
      <p class="cl d1" id="clause-5.1"><span class="cn">5.1</span> The Seller shall invoice the Buyer in EURO, US Dollars or Pounds Sterling or in any such other currency as may have been agreed between the Seller and the Buyer before Delivery;</p>
      <p class="cl d1" id="clause-5.2"><span class="cn">5.2</span> At the sole discretion of the Seller, invoices may be submitted to the Buyer by email or other written means;</p>
      <p class="cl d1" id="clause-5.3"><span class="cn">5.3</span> The Seller shall submit paper copies of invoices by standard post to the Buyer’s registered billing address only where the Buyer has expressly requested. The Seller accepts no responsibility for loss of invoices placed in the postal system;</p>
      <p class="cl d1" id="clause-5.4"><span class="cn">5.4</span> The Buyer shall pay the total of the invoice in full without any deductions or set off/offset and such payment shall be made by the invoice due date. All bank charges in respect of the payment shall be for the Buyer’s account;</p>
      <p class="cl d1" id="clause-5.5"><span class="cn">5.5</span> Payments are to be made in the currency of the invoice, by telegraphic transfer, chaps payment or another means of electronic interbank transfer to the bank account details set out on the invoice;</p>
      <p class="cl d1" id="clause-5.6"><span class="cn">5.6</span> With prior agreement between the Seller and the Buyer, payment may be made by Visa or Mastercard credit or debit card. The full invoice amount will be converted to pounds sterling at the Seller’s bank’s purchase rate on the day of payment, and a surcharge of 2.5% of the invoice total will be added, except where the law does not permit a surcharge;</p>
      <p class="cl d1" id="clause-5.7"><span class="cn">5.7</span> Notwithstanding the above, the Seller may agree in writing with the Buyer a period of credit for the Buyer to effect payment;</p>
      <p class="cl d1" id="clause-5.8"><span class="cn">5.8</span> If payment is not received in full in advance of Delivery or, where credit terms have been agreed, at the expiry of the invoice due date, any amounts outstanding shall bear interest at the rate of 2.8% per 30-day period. All amounts outstanding for more than 30 days past the invoice due date shall incur a 5% administration fee in addition to interest charges as outlined within this clause.</p>
      <p class="cl d2" id="clause-5.8.1"><span class="cn">5.8.1</span> In addition, the Buyer shall reimburse the Seller on demand for any interest, late payment charges or other costs charged to the Seller by the Supplier, and for any loss of discount or rebate suffered by the Seller, as a result of the Buyer’s failure to pay any amount when due;</p>
      <p class="cl d2" id="clause-5.8.2"><span class="cn">5.8.2</span> If any amount is overdue, the Seller may withdraw any credit terms for all future Deliveries, require payment in advance or security before any further Delivery, and suspend any outstanding Delivery until all overdue amounts have been paid;</p>
      <p class="cl d1" id="clause-5.9"><span class="cn">5.9</span> Any amount due on Delivery whether or not credit facilities have been granted shall become a maritime lien against the vessel immediately upon such Delivery;</p>
      <p class="cl d1" id="clause-5.10"><span class="cn">5.10</span> Notwithstanding that the Seller may have agreed a period of credit with the Buyer, the Seller hereby reserves the right that if Marine Fuels and/or Lubricants are supplied or to be supplied on credit, and, in the Seller’s opinion, the financial conditions of the Buyer becomes impaired or unsatisfactory, the Seller may demand that payment be made before the due date for payment whether before or after Delivery of the Marine Fuels and/or Lubricants, or may demand the giving of such security as the Seller, in its sole discretion, may specify;</p>
      <p class="cl d1" id="clause-5.11"><span class="cn">5.11</span> If at any time the Buyer fails to make any payment or give such security that may be required by the Seller pursuant to Clause 5.10, the Seller shall, in addition to any other remedy, be entitled to suspend or terminate Delivery (insofar as it has not already taken place) and to assert all rights against the Vessel and procure that any other deliveries may be suspended or terminated and in any such event the suspension or termination shall not allow the Buyer any recourse against the Seller;</p>
      <p class="cl d1" id="clause-5.12"><span class="cn">5.12</span> The Buyer agrees to pay, in addition to other charges contained herein, the Seller’s internal and external legal fees on a full indemnity basis for the collection of any non-payment or underpayment, as well as any other charges incurred by the Seller in such collection including, but not limited to, the cost of bonds, internal and external legal fees associated with enforcing a maritime lien, attachment or other available right, whether in law, equity or otherwise;</p>
      <p class="cl d1" id="clause-5.13"><span class="cn">5.13</span> Marine Fuels and/or Lubricants are supplied under a bunkering commitment on the faith and credit of the Vessel to which they are supplied as well as on the faith and credit of the Buyer.</p>
      <p class="cl d1" id="clause-5.14"><span class="cn">5.14</span> If the Buyer or the Vessel’s registered owner becomes insolvent or unable to pay its debts as they fall due; enters administration, liquidation, receivership or any arrangement with its creditors; has a petition presented, order made or resolution passed for its winding up; ceases or threatens to cease trading; or suffers any similar event in any jurisdiction; or if the Vessel is arrested or detained for debt, then:</p>
      <p class="cl d2" id="clause-5.14.1"><span class="cn">5.14.1</span> all sums owed to the Seller, whether or not yet due, shall become immediately due and payable, regardless of any credit terms agreed; and</p>
      <p class="cl d2" id="clause-5.14.2"><span class="cn">5.14.2</span> the Seller may suspend or cancel any outstanding Nomination or Delivery by written notice, without liability.</p>
      <h2 id="clause-6">6. Delivery</h2>
      <p class="cl d1" id="clause-6.1"><span class="cn">6.1</span> The Delivery of Marine Fuels and/or Lubricants hereunder shall be made ex-pipeline, lighter, road tank wagon, barge or by another means as agreed between the Seller and/or Supplier and the Buyer prior to Delivery;</p>
      <p class="cl d1" id="clause-6.2"><span class="cn">6.2</span> The Buyer is responsible for checking that the grades of Marine Fuels and/or Lubricants ordered are correct before accepting Delivery. Thereafter, all responsibility for the use of these products lies with the Buyer;</p>
      <p class="cl d1" id="clause-6.3"><span class="cn">6.3</span> Delivery shall be made during the normal working hours of the Delivery Port in question, unless required at other times and permitted by port regulations, in which event the Buyer shall pay all overtime and extra expenses incurred;</p>
      <p class="cl d1" id="clause-6.4"><span class="cn">6.4</span> The Vessel will be bunkered as promptly as circumstances permit but neither the Seller nor the Supplier shall be liable for any loss, damage, delay or demurrage whatsoever which may be suffered by the Buyer as a result of any delay or congestion affecting the Seller’s and/or Supplier’s facilities however caused;</p>
      <p class="cl d1" id="clause-6.5"><span class="cn">6.5</span> Delivery is at all times conditional on the availability of the grade of Marine Fuels and/or Lubricants requested by the Buyer to the Seller/Supplier at the Delivery Port;</p>
      <p class="cl d1" id="clause-6.6"><span class="cn">6.6</span> Where Delivery is made by road tank wagon, barge or by any other means as agreed between Seller and Buyer, such Delivery shall always be within harbour limits as established by the Seller. Current barge and/or transportation rates and other taxes/charges applicable on each Delivery will be charged to the Buyer and the amount in each case will be calculated on the basis of not less than the quantity ordered by the Buyer always applicable to any minimum Delivery provisions;</p>
      <p class="cl d1" id="clause-6.7"><span class="cn">6.7</span> Barges/lighters making Delivery shall be immediately given a clear and safe berth free of costs alongside the Vessel’s receiving lines and the Buyer shall furnish or pay for all necessary steam and all wharfage or similar charges incurred provided always that terminal or barge Delivery need not be made where in the Seller’s and/or Supplier’s sole opinion a clear and safe berth is not available;</p>
      <p class="cl d1" id="clause-6.8"><span class="cn">6.8</span> The Buyer shall make all connections and disconnections of delivery hose to the Vessel and shall give all necessary assistance including provision of sufficient tankage and equipment to receive prompt delivery of Marine Fuels and/or Lubricants hereunder;</p>
      <p class="cl d1" id="clause-6.9"><span class="cn">6.9</span> The Buyer shall promptly receive each Delivery and promptly withdraw the Vessel from the terminal and any delay by the Buyer in the use of Delivery or barging facilities or in vacating the berth will result in the Buyer being immediately responsible to pay demurrage at the Seller’s current rate;</p>
      <p class="cl d1" id="clause-6.10"><span class="cn">6.10</span> Where necessary, the Buyer shall be responsible for obtaining a government permit or license for the export of Marine Fuel and/or Lubricants and shall provide evidence of the same to the Supplier if requested. If such license or permit is not obtained then the Seller and/or Supplier shall be under no obligation to deliver the Marine Fuels and/or Lubricants and shall not be responsible for any loss or damage resulting from such non-delivery, or for any retrospective taxes, duties or fines;</p>
      <p class="cl d1" id="clause-6.11"><span class="cn">6.11</span> On completion of the Delivery of Marine Fuels and/or Lubricants to the Vessel, the Buyer shall sign the receipt form to acknowledge receipt;</p>
      <p class="cl d1" id="clause-6.12"><span class="cn">6.12</span> The Buyer is responsible for checking that the grades of Marine Fuels and/or Lubricants together with all other details of the Delivery on the receipt form are correct and noting any protest on the receipt form, evidencing any discrepancies, prior to the Marine Fuels and/or Lubricant passing the Vessel’s manifold and Delivery on board.</p>
      <p class="cl d1" id="clause-6.13"><span class="cn">6.13</span> Where available, Revolution Fuel will seek physical suppliers who perform in accordance with Marpol ANNEX VI regulations.</p>
      <h2 id="clause-7">7. Risk and title</h2>
      <p class="cl d1" id="clause-7.1"><span class="cn">7.1</span> Delivery shall be complete, and risk in the Marine Fuels and/or Lubricants shall pass to the Buyer, as they pass the flange connecting the delivery facilities of the Seller and/or Supplier to the receiving facilities of the Vessel.</p>
      <p class="cl d1" id="clause-7.2"><span class="cn">7.2</span> Title to the Marine Fuels and/or Lubricants shall remain with the Seller until the Seller has received payment in full of all sums due for them, including any interest and charges. Until then, the Buyer holds them as bailee for the Seller, may use them only for the propulsion and operation of the Vessel, and shall not sell, transfer, pledge or otherwise dispose of them.</p>
      <p class="cl d1" id="clause-7.3"><span class="cn">7.3</span> If the Marine Fuels and/or Lubricants are mixed with other fuel or lubricants on board, the Seller shall retain title to a quantity equal to the quantity delivered and not yet paid for.</p>
      <p class="cl d1" id="clause-7.4"><span class="cn">7.4</span> If payment is not made when due, the Seller may, without affecting any other right, recover the Marine Fuels and/or Lubricants from the Vessel, and the Buyer shall give the Seller and its agents access to the Vessel for that purpose and shall pay all costs of doing so.</p>
      <p class="cl d1" id="clause-7.5"><span class="cn">7.5</span> The Seller’s rights under this Clause are in addition to, and do not affect, its maritime lien under Clause 5.9 and any other rights it has against the Buyer or the Vessel.</p>
      <h2 id="clause-8">8. Quality</h2>
      <p class="cl d1" id="clause-8.1"><span class="cn">8.1</span> The Marine Fuels and/or Lubricants supplied hereunder shall be the Supplier’s commercial grade of Marine Fuels and/or Lubricants offered generally to the Supplier’s customers for similar use at the Delivery Port provided always that the Seller may from time to time without notice to the Buyer, change the grades of Marine Fuel and/or Lubricants and maximum quantities thereof which will be made available;</p>
      <p class="cl d1" id="clause-8.2"><span class="cn">8.2</span> Any claim as to the quality of the Marine Fuels delivered must be submitted by the Buyer to the Seller in writing within seven (7) days of the date of delivery, failing which, such claim shall be deemed waived and forever barred;</p>
      <p class="cl d1" id="clause-8.3"><span class="cn">8.3</span> In the event of a claim being made by the Buyer pursuant to Clause 8.2, it will be the Supplier’s official sample(s) from that Delivery which will be used to determine the claim.</p>
      <h2 id="clause-9">9. Quantity and measurement</h2>
      <p class="cl d1" id="clause-9.1"><span class="cn">9.1</span> Unless agreed otherwise between Buyer and Seller, the ‘Measurement Unit’ used by the Seller for the sale of Marine Fuels and/or Lubricants shall be the same as those confirmed at the time of the Confirmation of Sale;</p>
      <p class="cl d1" id="clause-9.2"><span class="cn">9.2</span> The quantity of Marine Fuels and/or Lubricant delivered shall, at the election of the Seller and/or Supplier, be determined from the gauge or meter of the shore tank, barge or road tank wagon effecting Delivery. Where pre-measured quantities are delivered, the Buyer is responsible for checking the containers and/or compartments of the Delivery vehicle prior and post Delivery for verification of quantity.</p>
      <p class="cl d1" id="clause-9.3"><span class="cn">9.3</span> The Buyer shall be entitled to be present when such measurements are taken but if the Buyer is not present then the determination of the volume and quantity made by the Seller and/or Supplier shall be conclusive.</p>
      <p class="cl d1" id="clause-9.4"><span class="cn">9.4</span> The Buyer shall be deemed to have waived all claims relating to volume and quantity of any Marine Fuel and/or Lubricants delivered hereunder unless a complaint is made by the Buyer to the Seller and/or Supplier at the time of Delivery and noted on the receipt form pursuant to Clause 6.12 and the complaint confirmed in writing to the Seller within 7 days from the date of Delivery, with the full details of the claim together with supporting evidence being received by the Seller within 21 days of Delivery.</p>
      <p class="cl d1" id="clause-9.5"><span class="cn">9.5</span> The Buyer is obliged to receive the exact quantity of Marine Fuels and/or Lubricants or a quantity within a pre-agreed range, as specified on the Nomination and Confirmation of Sale. Any costs incurred in the event of the Buyer’s failure to abide by this clause will be for the Buyer’s own account.</p>
      <h2 id="clause-10">10. Environmental protection and health and safety</h2>
      <p class="cl d1" id="clause-10.1"><span class="cn">10.1</span> If an escape, spillage or discharge of oil (“Spill”) occurs during Delivery of Marine Fuels and/or Lubricants, the Buyer shall promptly take such action as is reasonably necessary to remove the Spill and mitigate its effects;</p>
      <p class="cl d1" id="clause-10.2"><span class="cn">10.2</span> Notwithstanding the cause of the Spill, the Seller and/or Supplier is hereby authorised at its sole discretion, upon giving oral or written notice to the Buyer, to take measures either in co-operation with the Buyer or without and to incur such expenses, whether by employing its own resources or by contracting with third parties (as reasonably necessary in the sole judgement of the Seller and/or Supplier) to remove and mitigate the effect of the Spill. If the Seller and/or Supplier has exercised its option to mitigate the effects of the Spill, the Buyer agrees to co-operate and render such assistance as is required by the Seller and/or Supplier in the course of such action. Any expenses, damages, costs, fines and/or penalties arising from the Spill shall be paid for by the party that causes the Spill by its negligent act or omission provided always that if the Seller and/or the Supplier together with the Buyer acted negligently, any such expenses, damages, costs, fines and/or penalties shall be divided equally between them</p>
      <p class="cl d1" id="clause-10.3"><span class="cn">10.3</span> In the event of a Spill, the Buyer will have a responsibility to collect evidence at the scene to support any denial of liability by the Buyer. In the event that the Buyer does not collect any such evidence, it agrees to indemnify the Seller and/or Supplier from liability.</p>
      <p class="cl d1" id="clause-10.4"><span class="cn">10.4</span> The Buyer shall give or cause to be given to the Seller and/or Supplier all such documentation or other information concerning a Spill or any program for the prevention or remedy thereof, which may be requested by the Seller and/or Supplier or required by law and regulations applicable at the time and place where the Seller and/or Supplier makes the Delivery of the Marine Fuels or Lubricants to the Buyer.</p>
      <p class="cl d1" id="clause-10.5"><span class="cn">10.5</span> The Seller and/or Supplier shall not be responsible in any respect whatsoever for any loss, damage or injury resulting from any hazards inherent in the nature of Marine Fuels and/or Lubricants.</p>
      <p class="cl d1" id="clause-10.6"><span class="cn">10.6</span> The Buyer shall at all times comply with any obligations, requirements or recommendations contained in any law, statute, directive or regulation of any territory, state or jurisdiction in which Marine Fuels and/or Lubricants may be delivered, sold or used and all Government, state or local regulations at the Delivery Port such as, but not limited to, those related to fire, or spillage or loss of Marine Fuels and/or Lubricants.</p>
      <h2 id="clause-11">11. Indemnity</h2>
      <p class="cl d1" id="clause-11.1"><span class="cn">11.1</span> The Buyer shall indemnify the Seller and/or Supplier against all claims, losses, costs (whether legal or otherwise), damages, liabilities, fines, penalties and expenses whatsoever incurred or sustained, that arise in whole or in part out of or in connection with the Delivery of Marine Fuels and/or Lubricants pursuant to a Nomination or the provision of advice arising out of or in connection with a Nomination or a potential Nomination except for any such claims, losses, costs, damages, liabilities, fines, penalties and expenses which arise solely through the failure of the Seller and/ or Supplier to perform its obligations under the Agreement, whether as a result of breach of this Agreement, negligence, recklessness or wilful default.</p>
      <h2 id="clause-12">12. Liabilities and consequential loss</h2>
      <p class="cl d1" id="clause-12.1"><span class="cn">12.1</span> Subject to Clauses 12.3, 12.4, 12.7 and 12.8, the liability of the Seller for any loss, damage, claim or other expenditure arising out of or in connection with the failure by the Seller to perform its obligations under the Agreement, whether as a result of breach of this Agreement, negligence, recklessness or wilful default, shall not be greater than and shall be limited to:</p>
      <p class="cl d2" id="clause-12.1.1"><span class="cn">12.1.1</span> the removal of and replacement or reimbursement by the Seller, at a reasonable location to be agreed between the Parties, of any Marine Fuels and/or Lubricants supplied which are not in accordance with this Agreement. The replacement or reimbursement is at the Seller’s election; and</p>
      <p class="cl d2" id="clause-12.1.2"><span class="cn">12.1.2</span> the reasonable repair costs of any components that are physically damaged as a direct result of using any of the Marine Fuels and/or Lubricants that is supplied by the Seller and is not in accordance with this Agreement.</p>
      <p class="cl d1" id="clause-12.2"><span class="cn">12.2</span> Nothing in this Agreement shall in any way limit the Buyer’s obligation to mitigate any of its losses;</p>
      <p class="cl d1" id="clause-12.3"><span class="cn">12.3</span> The Seller shall not be responsible for any consequential, indirect, punitive, incidental or special losses or special damages whatsoever, arising out of or connected with its performance, or failure to perform the Agreement, whether as a result of breach of this Agreement, negligence, recklessness or wilful default. This includes, without limitation, loss of profit or anticipated profit, loss of time or hire, loss of use of the Vessel, loss of contract(s) or losses associated with business interruption;</p>
      <p class="cl d1" id="clause-12.4"><span class="cn">12.4</span> Nothing in this Agreement shall limit the Seller’s liability for death or personal injury.</p>
      <p class="cl d1" id="clause-12.5"><span class="cn">12.5</span> Exceptions to Liability:</p>
      <p class="cl d2" id="clause-12.5.1"><span class="cn">12.5.1</span> Neither the Seller nor the Supplier shall be responsible for any loss, damage, expenses whatsoever or any failure to fulfil their obligations hereunder if such losses, damage, expenses or failure result in whole or in part from:</p>
      <p class="cl d3" id="clause-12.5.1.1"><span class="cn">12.5.1.1</span> any circumstances whatsoever, whether foreseeable or unforeseeable, which are not within the immediate control of the Seller and/or Supplier;</p>
      <p class="cl d3" id="clause-12.5.1.2"><span class="cn">12.5.1.2</span> any curtailment, failure or cessation of supplies in Marine Fuels and/or Lubricants or any of the Seller’s and/or Supplier’s sources of supply (whether in fact such sources of supply are for the Marine Fuels or Lubricants to be delivered against a Nomination or not);</p>
      <p class="cl d3" id="clause-12.5.1.3"><span class="cn">12.5.1.3</span> compliance with any Court order, demand or request of any international or national port, transportation, governmental, local or other authority or agency of any body or person purporting to represent such authority or agency;</p>
      <p class="cl d3" id="clause-12.5.1.4"><span class="cn">12.5.1.4</span> any breakdown of, or accident to plant or facilities;</p>
      <p class="cl d3" id="clause-12.5.1.5"><span class="cn">12.5.1.5</span> any reason beyond its/their control including, but not limited to, an Act of God, legislation, war, fire, drought, adverse weather conditions, failure of power supply, lock out, strike or other action taken by employees in contemplation of a trade dispute of furtherance of a trade dispute whether or not the Seller and/or Supplier is a party thereto or would be able to influence or procure settlement thereof.</p>
      <p class="cl d1" id="clause-12.6"><span class="cn">12.6</span> All express or implied warranties, conditions, undertakings or representations, imposed by statute or otherwise are hereby expressly excluded unless specifically set out in these Terms and Conditions. In the event the Buyer is a Consumer, all express or implied warranties, conditions, undertakings or representations imposed by statute or otherwise, shall be excluded to the fullest extent permitted by law.</p>
      <p class="cl d1" id="clause-12.7"><span class="cn">12.7</span> Subject to Clause 12.4, the Seller’s total liability arising out of or in connection with any Delivery, whether in contract, tort (including negligence) or otherwise, shall not exceed the greater of:</p>
      <p class="cl d2" id="clause-12.7.1"><span class="cn">12.7.1</span> the price of the Marine Fuels and/or Lubricants supplied in that Delivery (excluding any charges, duties and taxes); and</p>
      <p class="cl d2" id="clause-12.7.2"><span class="cn">12.7.2</span> the amount actually recovered by the Seller from the Supplier or the Seller’s insurers in respect of the claim.</p>
      <p class="cl d1" id="clause-12.8"><span class="cn">12.8</span> The Buyer acknowledges that the Marine Fuels and/or Lubricants are physically supplied by the Supplier. The Seller’s liability to the Buyer in respect of the quality, quantity, Delivery or any other matter concerning the Marine Fuels and/or Lubricants shall be no greater than the Supplier’s liability to the Seller for the same matter. Where the Supplier’s terms contain shorter time limits for claims, or further limitations or exclusions of liability, than these Terms, those time limits, limitations and exclusions shall also apply to the Buyer’s claims against the Seller, whether or not the Buyer has been notified of them. The Seller will provide a copy of the Supplier’s terms on request.</p>
      <p class="cl d1" id="clause-12.9"><span class="cn">12.9</span> The Seller may, at its option, assign to the Buyer its rights against the Supplier in respect of any claim, and shall give the Buyer reasonable assistance in pursuing them. Once such an assignment is made, the Seller shall have no further liability to the Buyer in respect of that claim.</p>
      <h2 id="clause-13">13. Waiver</h2>
      <p class="cl d1" id="clause-13.1"><span class="cn">13.1</span> Any forbearance or indulgence by the Seller in enforcing any term or condition of this Agreement shall not prejudice or restrict its rights or powers under this Agreement and no waiver of any breach shall operate as a waiver of any subsequent or continuing breach.</p>
      <h2 id="clause-14">14. Agents</h2>
      <p class="cl d1" id="clause-14.1"><span class="cn">14.1</span> If the Delivery is contracted for by the Buyer as an agent of any other person or by any person as an agent of the Buyer, whether such agency is disclosed or not, such agents and principals shall be jointly and severally liable with the Buyer for all obligations expressed to be those of the Buyer under the Agreement and for the due and proper performance of the Agreement.</p>
      <h2 id="clause-15">15. Assignment</h2>
      <p class="cl d1" id="clause-15.1"><span class="cn">15.1</span> The Seller may assign all or any of its rights and obligations hereunder by giving written notice to the Buyer.</p>
      <p class="cl d1" id="clause-15.2"><span class="cn">15.2</span> The Buyer may assign all or any of its rights and obligations hereunder if the Seller provides authority in writing, such authority not to be unreasonably withheld.</p>
      <h2 id="clause-16">16. Notices</h2>
      <p class="cl d1" id="clause-16.1"><span class="cn">16.1</span> All communications (including invoices) by either Party to the other shall be sufficiently given if made in writing and sent by email, messaging service or post to the address or number last notified by the other Party. A communication sent by email or messaging service shall be deemed received when sent, unless the sender receives notice that it was not delivered; a communication sent by post shall be deemed received in the ordinary course of post.</p>
      <h2 id="clause-17">17. Entire agreement</h2>
      <p class="cl d1" id="clause-17.1"><span class="cn">17.1</span> This Agreement, together with the Nomination, Confirmation of Sale and associated Delivery documents and any other agreement in writing, constitutes the entire and complete contract between the Parties with regard to subject matter and supersedes all prior communications and/or representations between the Parties of this nature.</p>
      <h2 id="clause-18">18. Disputes</h2>
      <p class="cl d1" id="clause-18.1"><span class="cn">18.1</span> In the event of a dispute, the full amount of the invoice must be paid by the due date and pursuant to any agreed credit terms;</p>
      <p class="cl d1" id="clause-18.2"><span class="cn">18.2</span> Disputes regarding quality or quantity/volume of Marine Fuels or Lubricants must be reported to the Seller in accordance with clauses 8.2 and 9.4 respectively.</p>
      <p class="cl d1" id="clause-18.3"><span class="cn">18.3</span> Any claim against the Seller not covered by Clauses 8.2 and 9.4 must be notified to the Seller in writing, with reasonable details, within 21 days of the Delivery to which it relates, or, if there was no Delivery, within 21 days of the date on which the Delivery was due. In any event, the Seller shall be discharged from all liability for any claim unless legal or arbitration proceedings are commenced within 12 months of that date. Where the Supplier’s terms impose a shorter period on the Seller, that shorter period shall apply instead, in accordance with Clause 12.8.</p>
      <h2 id="clause-19">19. Anti-bribery and corruption</h2>
      <p class="cl d1" id="clause-19.1"><span class="cn">19.1</span> “Anti-Corruption Laws” means the UK Bribery Act 2010, the US Foreign Corrupt Practices Act 1977 and any other law relating to bribery or corruption that applies to the Buyer, the Vessel or any Delivery.</p>
      <p class="cl d1" id="clause-19.2"><span class="cn">19.2</span> The Buyer shall comply, and shall ensure that its employees, agents, the Vessel’s master, crew, owners, operators and managers, and any other person acting on its behalf comply, with Anti-Corruption Laws in connection with the Agreement and any Delivery.</p>
      <p class="cl d1" id="clause-19.3"><span class="cn">19.3</span> The Buyer warrants that neither it nor any person referred to in Clause 19.2 has offered, promised, given, requested or accepted, or will offer, promise, give, request or accept, any bribe, facilitation payment or other improper advantage in connection with the Agreement or any Delivery, whether to or from any public, port or customs official, any employee of the Seller or the Supplier, or any other person.</p>
      <p class="cl d1" id="clause-19.4"><span class="cn">19.4</span> The Buyer shall notify the Seller promptly in writing of any actual or suspected breach of this Clause, and shall provide such information and assistance as the Seller may reasonably request.</p>
      <p class="cl d1" id="clause-19.5"><span class="cn">19.5</span> If any official or other person demands a payment not required by law as a condition of a Delivery, the Seller and/or the Supplier may refuse to make it, and shall not be liable for any resulting delay or failure to deliver.</p>
      <p class="cl d1" id="clause-19.6"><span class="cn">19.6</span> If the Seller reasonably believes that the Buyer or any person referred to in Clause 19.2 has breached this Clause, the Seller may suspend or terminate the Agreement and any outstanding Nomination with immediate effect by written notice, without liability. The Buyer shall remain liable for all sums due for Deliveries already made.</p>
      <p class="cl d1" id="clause-19.7"><span class="cn">19.7</span> The Buyer shall indemnify the Seller against all losses, costs (including legal costs), fines and penalties arising from any breach of this Clause by the Buyer or any person referred to in Clause 19.2.</p>
      <h2 id="clause-20">20. Sanctions</h2>
      <p class="cl d1" id="clause-20.1"><span class="cn">20.1</span> “Sanctions” means any trade, economic or financial sanctions, embargoes or other restrictive measures imposed, administered or enforced by the United Kingdom, the United Nations, the European Union or any of its member states, or the United States (including the Office of Foreign Assets Control), or by any other authority whose measures apply to the Buyer, the Vessel or the Delivery.</p>
      <p class="cl d1" id="clause-20.2"><span class="cn">20.2</span> The Buyer warrants, at the time of each Nomination and until payment in full, that:</p>
      <p class="cl d2" id="clause-20.2.1"><span class="cn">20.2.1</span> neither the Buyer, the Vessel, the Vessel’s registered owner, operator or manager, nor any person on whose behalf the Buyer is acting, is the subject or target of Sanctions, or is owned or controlled by, or acting for, any such person;</p>
      <p class="cl d2" id="clause-20.2.2"><span class="cn">20.2.2</span> the Vessel is not trading to, from or within any country or territory in breach of Sanctions; and</p>
      <p class="cl d2" id="clause-20.2.3"><span class="cn">20.2.3</span> the sale, Delivery and payment will not breach Sanctions or expose the Seller, the Supplier or their banks to any penalty or restrictive measure under Sanctions.</p>
      <p class="cl d1" id="clause-20.3"><span class="cn">20.3</span> The Buyer shall promptly provide such information as the Seller may reasonably request to confirm compliance with this Clause, including the Vessel’s IMO number, flag, registered and beneficial ownership, management, and recent and intended ports of call.</p>
      <p class="cl d1" id="clause-20.4"><span class="cn">20.4</span> The Buyer shall notify the Seller promptly in writing if any warranty in Clause 20.2 ceases to be true.</p>
      <p class="cl d1" id="clause-20.5"><span class="cn">20.5</span> The Seller shall not be obliged to make a Delivery or to receive or make any payment if, in the Seller’s reasonable judgement, doing so would or might breach Sanctions or expose the Seller, the Supplier or their banks to any penalty or restrictive measure under Sanctions. In that case the Seller may suspend or terminate the Agreement and any outstanding Nomination with immediate effect by written notice, without liability. The Buyer shall remain liable for all sums due for Deliveries already made.</p>
      <p class="cl d1" id="clause-20.6"><span class="cn">20.6</span> Payment shall not be made from or through any bank, account or country that is the subject or target of Sanctions. The Seller may refuse or return any such payment, and the Buyer shall remain liable for the full amount due.</p>
      <p class="cl d1" id="clause-20.7"><span class="cn">20.7</span> The Buyer shall indemnify the Seller against all losses, costs (including legal costs), fines and penalties arising from any breach of this Clause by the Buyer.</p>
      <h2 id="clause-21">21. Anti-money laundering and know your customer</h2>
      <p class="cl d1" id="clause-21.1"><span class="cn">21.1</span> The Buyer shall comply with all laws relating to money laundering and terrorist financing that apply to it.</p>
      <p class="cl d1" id="clause-21.2"><span class="cn">21.2</span> Before accepting a Nomination or granting credit, and at any time afterwards, the Seller may request such information and documents as it reasonably requires to verify the identity of the Buyer, the Buyer’s beneficial owners, the Vessel’s registered owner, operator and manager, and the source of the funds used for payment. The Buyer shall provide them promptly.</p>
      <p class="cl d1" id="clause-21.3"><span class="cn">21.3</span> Payment shall be made from an account held in the name of the Buyer (including, for this purpose, the Vessel’s registered owner, operator or manager, or a management company acting for the Vessel), or of another party approved in advance in writing by the Seller. The Seller may ask the Buyer to confirm who will make a payment, and may refuse or return any payment from any other party, in which case the Buyer shall remain liable for the full amount due.</p>
      <p class="cl d1" id="clause-21.4"><span class="cn">21.4</span> The Seller may decline any Nomination, or suspend or terminate the Agreement and any outstanding Nomination with immediate effect by written notice, without liability, if the Buyer fails to provide information requested under Clause 21.2, or if the Seller reasonably suspects that any payment or transaction involves the proceeds of crime. The Buyer shall remain liable for all sums due for Deliveries already made.</p>
      <p class="cl d1" id="clause-21.5"><span class="cn">21.5</span> The Seller may be required by law to report suspicions to the authorities, and may be prohibited from telling the Buyer that it has done so. The Seller shall not be liable for making any such report, or for any delay or failure to deliver that results from it.</p>
      <h2 id="clause-22">22. Modern slavery</h2>
      <p class="cl d1" id="clause-22.1"><span class="cn">22.1</span> The Buyer shall comply with the Modern Slavery Act 2015 and any other law relating to slavery, servitude, forced or compulsory labour or human trafficking that applies to it or to the Vessel, including, where applicable, the crew employment requirements of the Maritime Labour Convention 2006.</p>
      <p class="cl d1" id="clause-22.2"><span class="cn">22.2</span> The Buyer warrants that neither it nor, to the best of its knowledge, the Vessel’s registered owner, operator or manager engages in slavery, servitude, forced or compulsory labour or human trafficking, including in the employment of the Vessel’s crew.</p>
      <p class="cl d1" id="clause-22.3"><span class="cn">22.3</span> The Buyer shall notify the Seller promptly in writing if it becomes aware of any breach of this Clause, and shall provide such information as the Seller may reasonably request.</p>
      <p class="cl d1" id="clause-22.4"><span class="cn">22.4</span> If the Seller reasonably believes that this Clause has been breached, the Seller may suspend or terminate the Agreement and any outstanding Nomination with immediate effect by written notice, without liability. The Buyer shall remain liable for all sums due for Deliveries already made.</p>
      <h2 id="clause-23">23. Data protection</h2>
      <p class="cl d1" id="clause-23.1"><span class="cn">23.1</span> In arranging and making Deliveries, the Seller collects and uses personal data about the Buyer’s representatives, the Vessel’s master, crew and managers, and others involved in a Delivery, such as names, roles and contact details. It uses this data to arrange and carry out Deliveries, manage accounts and credit, comply with the law (including Clauses 20 and 21), and recover sums due. Further details are in the Seller’s privacy notice at www.revolutionfuel.com/privacy/.</p>
      <p class="cl d1" id="clause-23.2"><span class="cn">23.2</span> The Seller may share such personal data, as needed for those purposes, with Suppliers, agents, port and customs authorities, banks, credit reference agencies, insurers, professional advisers and debt collection agencies, including outside the United Kingdom.</p>
      <p class="cl d1" id="clause-23.3"><span class="cn">23.3</span> The Buyer warrants that it is entitled to provide to the Seller any personal data of other people that it supplies in connection with the Agreement, and that it has told those people that their data may be used as described in this Clause.</p>
      <h2 id="clause-24">24. Governing law and arbitration</h2>
      <p class="cl d1" id="clause-24.1"><span class="cn">24.1</span> The Parties hereby agree that this Agreement shall be construed in accordance with the laws of England and Wales;</p>
      <p class="cl d1" id="clause-24.2"><span class="cn">24.2</span> The Parties shall use best endeavours to resolve disputes amicably by mutual conference;</p>
      <p class="cl d1" id="clause-24.3"><span class="cn">24.3</span> Any dispute arising out of or in connection with the Agreement which cannot be settled by mutual conference shall be referred to arbitration in London under the Arbitration Act 1996 and the London Maritime Arbitrators Association (LMAA) Terms in force at the time. Where the amount in dispute falls within the limit of the LMAA Small Claims Procedure, that procedure shall apply. The award shall be final and binding on the Parties.</p>
      <p class="cl d1" id="clause-24.4"><span class="cn">24.4</span> Notwithstanding Clause 24.3, the Seller may, at its option, bring proceedings to recover any sum due, or to arrest or detain the Vessel or obtain other security, in the courts of any country, and the Buyer submits to the jurisdiction of those courts for that purpose.</p>
      <h2 id="clause-25">25. Miscellaneous</h2>
      <p class="cl d1" id="clause-25.1"><span class="cn">25.1</span> If any provision of this Agreement is held to be invalid, void or unenforceable, this will not affect the validity, legality or enforceability of any other provision.</p>
      <p class="cl d1" id="clause-25.2"><span class="cn">25.2</span> This Agreement is made for the benefit of the parties, and is not intended to benefit any third party or be enforceable by any third party whether for the purpose of the Contracts (Rights of Third Parties) Act 1999 or otherwise. The rights of the parties to terminate, rescind, or agree any amendment, waiver, variation or settlement under or relating to this Agreement are not subject to the consent of any third party.</p>
      <p class="terms-end">Revolution Fuel (Marine) Limited, registered in England and Wales, company number 10142387. Registered office: Silverstream House, 45 Fitzroy Street, London W1T&nbsp;6EB. Questions about these terms: <a href="mailto:fuel@revolutionfuel.com">fuel@revolutionfuel.com</a>.</p>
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
      <form class="nf-search" action="{P}yacht-fuel/#list" method="get" role="search" aria-label="Search fuel locations">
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
# (The development-era addresses tools/index.html, tools/price-converter.html and ports.html were
# retired on 19 Dec 2026, I7; they were never on the old public site.)
REDIRECTS = {}
REDIRECT_TO = {}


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


def inline_tokens(page_head, prefix):
    """Swap the colour-token stylesheet link for the same rules in a <style> (front page only)."""
    link = f'  <link rel="stylesheet" href="{prefix}{TOKENS_CSS}{v(TOKENS_CSS)}">'
    assert link in page_head, "colour token link not found in head()"
    css = re.sub(r"/\*.*?\*/", "", (ROOT / TOKENS_CSS).read_text(encoding="utf-8"), flags=re.S)
    css = re.sub(r"\s*([{};:,])\s*", r"\1", re.sub(r"\s+", " ", css)).strip()
    return page_head.replace(link, f"  <style>{css}</style>")


def keep_data_blocks(html, out):
    """Pages with lists built from the database (glossary, products) carry them between
    <!--data:name--> markers, filled by scripts/build_data_pages.py. Keep what is there."""
    if not out.exists():
        return html
    old = {m.group(1): m.group(0) for m in DATA_BLOCK.finditer(out.read_text(encoding="utf-8"))}
    return DATA_BLOCK.sub(lambda m: old.get(m.group(1), m.group(0)), html)


def glossary_sections():
    """Links to the glossary's sections (its categories), read from the built page; empty if not built yet."""
    page = ROOT / "glossary" / "index.html"
    if not page.exists():
        return ""
    secs = re.findall(r'<section class="group" id="([^"]+)">\s*<h2>(.*?)</h2>', page.read_text(encoding="utf-8"))
    if not secs:
        return ""
    links = "".join(f'<li><a href="#{a}">{t}</a></li>' for a, t in secs)
    return f'      <nav class="gloss-sections" aria-label="Glossary sections"><h2>Sections</h2><ul>{links}</ul></nav>'


def crumbs_ld(path, body):
    """Breadcrumb data for search engines on pages that show a breadcrumb trail (the product and specification
    pages and the glossary; K9, 20 Dec 2026), matching the trail on the page, ending with the page itself."""
    m = re.search(r'<p class="crumbs">(.*?)</p>', body, re.S)
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", body, re.S)
    if not m or not h1:
        return ""
    items = []
    for href, text in re.findall(r'<a href="([^"]+)">(.*?)</a>', m.group(1)):
        link = href.split("#")[0]
        target = posixpath.normpath(posixpath.join(posixpath.dirname(path), link))
        target = MOVES.get(target, target + ("/" if link.endswith("/") else ""))   # "guide/" keeps its slash
        items.append((htmllib.unescape(re.sub(r"<[^>]+>", "", text)).strip(), SITE_URL + target))
    items.append((htmllib.unescape(re.sub(r"<[^>]+>", "", h1.group(1))).strip(), None))
    data = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": name.replace("\xa0", " "), **({"item": url} if url else {})}
        for i, (name, url) in enumerate(items)]}
    return f'\n  <script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>'


def main():
    version_assets.main()   # stamp import hashes first, so page script hashes are final
    spec_paths = set(specs.pages())
    for path, p in {**PAGES, **specs.pages(), **policies.pages(), **checklist.pages()}.items():
        prefix = "../" * path.count("/")
        if path == "glossary.html":                # section links, from the glossary as last built from the database
            p = {**p, "body": p["body"].replace("{GLOSSARY_SECTIONS}", glossary_sections())}
        if path in spec_paths:                     # glossary terms linked where they first appear (John, 19 Dec 2026)
            p = {**p, "body": link_terms(p["body"], prefix)}
        srcs = p.get("script") or []
        srcs = [srcs] if isinstance(srcs, str) else srcs
        script = "".join(f'  <script type="module" src="{prefix}{src}{v(src)}"></script>\n' for src in srcs)
        preload = "".join(f'\n  <link rel="modulepreload" href="{prefix}{src}{v(src)}">' for src in p.get("preload", []))
        page_head = head(prefix, fill_counts(p["title"]), fill_counts(p["desc"]), "" if path == "index.html" else path)
        if p.get("inline_tokens"):
            page_head = inline_tokens(page_head, prefix)
        html = f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
{page_head}{org_ld() if path in ("index.html", "about.html") else ""}{crumbs_ld(path, p["body"])}{preload}{p.get("head_extra", "")}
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
        page_html = keep_data_blocks(relink(html, path), out)
        if path == "glossary.html":                # entries with their own section in the guide link to it
            page_html = add_guide_links(page_html)
        out.write_text(page_html, encoding="utf-8")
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
    print(f"Built {len(PAGES) + len(specs.pages()) + len(policies.pages()) + len(checklist.pages())} pages, {len(REDIRECTS) + len(MOVES)} redirects")


if __name__ == "__main__":
    main()
