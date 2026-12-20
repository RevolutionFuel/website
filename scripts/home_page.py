"""The front page body (index.html), used by build_pages.py.

Sections, top to bottom: the opening (animated logo on black, then the live Mapbox
globe with every delivery location; scrolling brings the hero up over the globe and
the logo into the header: assets/js/home-intro.js), the hero (heading and a Brent crude
strip over its foot), then one section per part of the site, each giving a taste of the
page it leads to: fuel locations (search and map), the voyage planner and fuel
converter (working mini versions), products, the guide and glossary, and why
Revolution Fuel. The scripts are assets/js/home.js and assets/js/location-map.js.
"""
from site_chrome import COMPANY_LINE, COUNTRIES_CLAIM, LOCATIONS_CLAIM  # noqa: E402

# Example destinations under the location search (17 Dec 2026, John): "popular" = the transit
# hubs, "further afield" = the list below. assets/js/home-examples.js shows a fresh random mix on
# each visit (6 hubs from yacht-fuel/map-data.json, 4 from FURTHER_AFIELD, no two from the same
# country); EXAMPLES is the fixed set in the HTML, for search engines and visitors without JavaScript.
EXAMPLES = [
    ("Antibes", "france/antibes/"),
    ("Palma", "spain/mallorca/palma/"),
    ("Gibraltar", "gibraltar/gibraltar/"),
    ("Falmouth Harbour Marina", "antigua-and-barbuda/falmouth-harbour/falmouth-harbour-marina/"),
    ("Valletta", "malta/valletta/"),
    ("Fort Lauderdale", "united-states/fort-lauderdale/"),
    ("Seychelles", "seychelles/"),
    ("Bahamas", "bahamas/"),
    ("Spitsbergen", "norway/spitsbergen/"),
    ("Fiji", "fiji/"),
]
FURTHER_AFIELD = [
    ("Bahamas", "bahamas/"), ("Sint Maarten", "sint-maarten/"), ("Canary Islands", "areas/canary-islands/"),
    ("Seychelles", "seychelles/"), ("Maldives", "maldives/"), ("Dubai", "united-arab-emirates/dubai/"),
    ("Fiji", "fiji/"), ("Norway", "norway/"), ("Spitsbergen", "norway/spitsbergen/"), ("Tromsø", "norway/tromso/"),
    ("Iceland", "iceland/"), ("Alaska", "united-states/alaska/"), ("Falkland Islands", "falkland-islands/"),
    ("Tonga", "tonga/"), ("Vanuatu", "vanuatu/"), ("New Caledonia", "new-caledonia/"), ("Palau", "palau/"),
    ("Bali", "indonesia/bali/"), ("Japan", "japan/"), ("Langkawi", "malaysia/langkawi/"), ("Mauritius", "mauritius/"),
    ("Grenada", "grenada/"), ("Belize", "belize/"), ("Costa Rica", "costa-rica/"), ("Chile", "chile/"),
]

PRODUCTS = [
    ("Marine gas oil (MGO)", "Distillate marine fuel to ISO 8217 DMA, the standard bunker grade for superyachts.", "tools/mgo-specifications.html"),
    ("AGO to EN&nbsp;590", "Auto gas oil, the road diesel specification, widely delivered by road tanker.", "tools/ago-en590-specifications.html"),
    ("Ultra-low sulphur diesel", "ULSD to ASTM D975 No.&nbsp;2-D S15, the diesel of the Americas.", "tools/ulsd-specifications.html"),
    ("Alternative fuels", "Renewable diesel (HVO) and other lower-carbon options, where they can be supplied.", "products.html#alternative"),
    ("Petrol and aviation fuel", "Petrol for tenders and toys, and jet fuel for helicopters.", "products.html#aviation"),
    ("Lubricants and fluids", "Engine oils, greases, coolants and additives, delivered with the fuel.", "products.html#lubricants"),
]

CHAPTERS = [   # all twelve chapters of the guide, in order, with a short title for the front page
    ("01", "Understanding yacht fuel", "guide/01-understanding-yacht-fuel.html"),
    ("02", "Types of yacht fuel", "guide/02-types-of-yacht-fuel-conventional-alternative-and-emerging-fuels.html"),
    ("03", "Specifications and standards", "guide/03-yacht-fuel-specifications-and-standards.html"),
    ("04", "Fuel quality and engines", "guide/04-fuel-quality-and-engine-compatibility.html"),
    ("05", "Prices and pricing", "guide/05-yacht-fuel-prices-and-pricing-mechanisms.html"),
    ("06", "Taxes, duties and exemptions", "guide/06-yacht-fuel-taxes-duties-and-exemptions-worldwide.html"),
    ("07", "Worldwide bunkering", "guide/07-worldwide-yacht-bunkering.html"),
    ("08", "Bunkering procedures", "guide/08-yacht-bunkering-procedures-and-best-practices.html"),
    ("09", "Disputes and claims", "guide/09-bunkering-disputes-fuel-quality-and-quantity-claims.html"),
    ("10", "Storage, treatment and management", "guide/10-yacht-fuel-storage-treatment-and-management.html"),
    ("11", "Frequently asked questions", "guide/11-yacht-fuel-frequently-asked-questions.html"),
    ("12", "Worldwide supply", "guide/12-worldwide-yacht-fuel-supply-revolution-fuel.html"),
]


def _examples():
    return "\n".join(f'          <li><a href="yacht-fuel/{path}">{name}</a></li>' for name, path in EXAMPLES)


def _further_json():
    import html, json
    return html.escape(json.dumps(FURTHER_AFIELD, ensure_ascii=False), quote=True)


def _products():
    return "\n".join(
        f'      <a class="prod-tile" href="{href}"><h3>{name}</h3><p>{text}</p><span class="tile-more">Specifications &rsaquo;</span></a>'
        if "specifications" in href else
        f'      <a class="prod-tile" href="{href}"><h3>{name}</h3><p>{text}</p><span class="tile-more">Products &rsaquo;</span></a>'
        for name, text, href in PRODUCTS)


def _chapters():
    return "\n".join(
        f'        <li><a href="{href}"><span class="ch-no">{no}</span><b>{title}</b></a></li>'
        for no, title, href in CHAPTERS)


# The opening plays at most once a day (A19, 19 Dec 2026): home-intro.js notes when it played (localStorage
# rf-opening); within 24 hours the page opens straight on the hero, globe behind it. ?intro or ?dev plays it anyway.
HOME_BODY = f"""  <script>if (!matchMedia('(prefers-reduced-motion: reduce)').matches) {{ var rfSeen = 0; try {{ rfSeen = +localStorage.getItem('rf-opening') || 0; }} catch (e) {{}} if (Date.now() - rfSeen > 864e5 || /[?&](intro|dev)\\b/.test(location.search)) document.body.classList.add('intro'); if (matchMedia('(max-width: 760px), (pointer: coarse) and (max-height: 500px)').matches) document.documentElement.classList.add('free-scroll'); else document.documentElement.classList.add('has-rail'); }}</script>
  <div class="home-intro" aria-hidden="true"></div>
  <main id="main" tabindex="-1" class="home">

    <section class="home-hero" aria-labelledby="home-h1">
      <div class="hh-shade" aria-hidden="true"></div>
      <div class="wrap hh-inner">
        <div class="hh-text">
          <h1 id="home-h1">Worldwide yacht fuel and superyacht bunkering</h1>
          <p>Revolution Fuel helps captains, chief engineers, yacht managers and owners plan where to bunker and arrange fuel deliveries for yachts, superyachts and megayachts around the yacht&rsquo;s schedule, at <span class="stat">more than {LOCATIONS_CLAIM} ports and marinas worldwide</span>.</p>
          <p>Diesel grades including MGO, AGO EN&nbsp;590 and ULSD, delivered by road tanker, pipeline, fuel dock or bunker barge, with duty-free supply where the yacht qualifies.</p>
          <div class="btn-row"><a class="btn btn-gold" href="enquiry.html">Make a fuel enquiry</a><a class="btn btn-on-dark" href="#plan">Plan a voyage</a></div>
        </div>
      </div>
      <div class="hh-market" role="region" aria-label="Brent crude market movements">
        <div class="wrap mk-strip">
          <a class="mk-title" href="tools/market-prices.html"><span class="mk-name">Brent Crude Market Movements</span><span class="mk-more">Market prices &rsaquo;</span></a>
          <div class="mk-tile mk-day"><span class="mk-label">24 hours</span><div data-mini="1D"></div></div>
          <div class="mk-tile mk-week"><span class="mk-label">Week</span><div data-mini="5D"></div></div>
          <a class="mk-tile mk-gauge" href="tools/market-prices.html">
            <span class="mk-label"><span class="visually-hidden">Brent crude: </span><span class="sm-hide">Market </span>outlook</span><div id="miniGauge" aria-hidden="true"></div>
            <span class="mk-key"><span class="k-down">Falling</span> <span class="k-up">Rising</span></span>
          </a>
        </div>
      </div>
    </section>
    <div class="home-after">

    <section class="home-sec hs-locations" aria-labelledby="h-locations">
      <div class="wrap hs-split">
        <div class="hs-copy">
          <p class="kicker">Fuel locations</p>
          <h2 id="h-locations">Where do you need fuel?</h2>
          <p>Revolution Fuel arranges superyacht fuel and bunker deliveries at ports, marinas, fuel docks, anchorages and shipyards in more than {COUNTRIES_CLAIM} countries: the busy Mediterranean and Caribbean harbours, and the remote islands where fuel is hardest to arrange.<span class="sm-hide"> Explore our delivery locations on the map and visit the location pages for further information on available products, delivery methods and taxes.</span></p>
          <div class="home-search">
            <label for="homeSearch" class="visually-hidden">Find a location</label>
            <input id="homeSearch" type="search" placeholder="Port, marina, island or country" autocomplete="off" aria-controls="homeResults">
            <ul id="homeResults" class="home-results" hidden></ul>
          </div>
          <p class="examples-label">Popular and further afield:</p>
          <ul class="examples" data-further="{_further_json()}">
{_examples()}
          </ul>
          <a class="btn btn-outline" href="yacht-fuel/">See every location on the map</a>
        </div>
        <div class="hs-visual">
          <div class="home-map-box">
            <div class="loc-map home-map" data-defer data-map="{{&quot;focus&quot;: &quot;all&quot;, &quot;key&quot;: &quot;&quot;, &quot;freeZoom&quot;: false}}" data-src="yacht-fuel/map-data.json"></div>
          </div>
        </div>
      </div>
    </section>

    <section class="home-sec hs-plan" id="plan" aria-label="Plan">
      <div class="wrap plan-grid" data-show="plan">
        <div class="plan-tabs" role="tablist" aria-label="Plan">
          <button type="button" role="tab" data-tab="plan" aria-selected="true">Voyage planner</button>
          <button type="button" role="tab" data-tab="conv" aria-selected="false">Fuel converter</button>
        </div>
        <div class="plan-card" data-card="plan">
          <p class="kicker">Voyage planner</p>
          <h2>Plan the passage</h2>
          <p>Enter where the yacht is leaving from and where it is heading, or visit the <a href="tools/fuel-calculator.html">full voyage planner</a> for more options. The planner works out a sea route around land, then the fuel and cost for the passage using the yacht&rsquo;s own figures.</p>
          <ul class="plan-points">
            <li><b>Route</b>Sea route and distance, around land and through the canals</li>
            <li><b>Fuel</b>Engines and generators, plus a reserve</li>
            <li><b>Cost</b>An estimate at the price you enter</li>
            <li><b>Stops</b>Refuelling ports when the passage is beyond range</li>
          </ul>
          <form class="mini-plan" action="tools/fuel-calculator.html" method="get">
            <label>From <input name="from" list="homePlaces" placeholder="Port, island or country" autocomplete="off" required></label>
            <label>To <input name="to" list="homePlaces" placeholder="Port, island or country" autocomplete="off" required></label>
            <datalist id="homePlaces"></datalist>
            <button class="btn btn-gold" type="submit">Plan the passage</button>
          </form>
        </div>
        <div class="plan-card" data-card="conv">
          <p class="kicker">Fuel converter</p>
          <h2>Litres, gallons or tonnes?</h2>
          <p>Suppliers quote in litres, gallons, cubic metres or tonnes. Convert a quantity here; the full converter adds temperature correction, API gravity and prices per unit in seven currencies.</p>
          <form class="mini-conv" onsubmit="return false">
            <div class="mc-row">
              <label>Quantity <input id="mcQty" type="number" inputmode="decimal" min="0" step="any" value="10000"></label>
              <label>Unit <select id="mcUnit">
                <option value="L">Litres</option><option value="usg">US gallons</option><option value="ig">Imperial gallons</option><option value="m3">Cubic metres</option><option value="mt">Metric tonnes</option>
              </select></label>
            </div>
            <div class="mc-row mc-fuel">
              <label>Fuel <select id="mcFuel">
                <option value="845">AGO EN 590 diesel</option><option value="860">Marine gas oil</option><option value="840">ULSD</option><option value="780">HVO renewable diesel</option><option value="">Known density</option>
              </select></label>
              <label>Density at 15&nbsp;&deg;C <span class="mc-dens"><input id="mcDens" type="number" inputmode="decimal" min="600" max="1100" step="any" value="845" aria-label="Density at 15 °C in kilograms per cubic metre"><span aria-hidden="true">kg/m&sup3;</span></span></label>
            </div>
            <dl id="mcOut" class="mc-out" aria-live="polite"></dl>
          </form>
          <a class="text-link" href="tools/fuel-converter.html">Full fuel converter &rsaquo;</a>
        </div>
      </div>
    </section>

    <section class="home-sec hs-products" aria-labelledby="h-products">
      <div class="wrap">
        <p class="kicker">Products and specifications</p>
        <h2 id="h-products">Fuel for everything on board</h2>
        <p class="lead">From the main engines to the tenders and the helicopter, with the specifications that apply where the yacht is taking fuel.</p>
        <div class="prod-grid">
{_products()}
        </div>
      </div>
    </section>

    <section class="home-sec hs-why" aria-labelledby="h-why">
      <div class="wrap">
        <p class="kicker">About Revolution Fuel</p>
        <h2 id="h-why">Independent, and on the yacht&rsquo;s side</h2>
        <div class="why-split">
          <div>
            <p class="lead">Founded in 2016 by people who had run one of the leading yacht fuel companies, Revolution Fuel is not tied to any supplier, yacht agency or management company. Every recommendation we make is in the client&rsquo;s best interest: the right supplier, product and price for each delivery, with the details looked after before, during and after it.</p>
            <div class="btn-row"><a class="btn btn-gold" href="about.html">About us</a></div>
          </div>
          <ul class="why-stats">
            <li><b>{COUNTRIES_CLAIM}+</b> countries supplied</li>
            <li><b>{LOCATIONS_CLAIM}+</b> ports and marinas covered</li>
            <li><b>200+</b> trusted suppliers</li>
            <li><b>24/7</b> support, wherever you are</li>
          </ul>
        </div>
        <div class="credit-strip">
          <p><b>Taking fuel regularly?</b> Open a credit account and skip the prepayment on every delivery.</p>
          <a class="btn btn-on-dark" href="credit-application.html">Apply for a credit account</a>
        </div>
      </div>
    </section>

    <section class="home-sec hs-guide" aria-labelledby="h-guide">
      <div class="wrap guide-split">
        <div>
          <p class="kicker">Yacht Fuel Guide</p>
          <h2 id="h-guide">Know what you are buying</h2>
          <p class="lead">Our free guide for captains, engineers and yacht managers: fuel grades and specifications, prices and taxes, bunkering, claims, and managing fuel on board. Twelve chapters, written by people who have arranged yacht fuel for decades.</p>
          <ul class="chapters">
{_chapters()}
          </ul>
          <a class="btn btn-outline" href="guide/">Read the guide</a>
          <p class="guide-dl">Free downloads: <a href="bunkering-checklist/">bunkering checklist</a> &middot; <a href="yacht-bunker-delivery-note/">yacht bunker delivery note</a></p>
        </div>
        <aside class="gloss-card" aria-labelledby="h-gloss">
          <p class="kicker">Glossary</p>
          <h3 id="h-gloss">Plain-English fuel terms</h3>
          <dl id="glossTerm" class="gloss-term">
            <dt>Bunker delivery note (BDN)</dt>
            <dd>The supplier&rsquo;s record of a delivery: the product, quantity, density, sulphur content and where and when it was delivered, signed by both sides.</dd>
            <dd class="gloss-more">Read the full definition</dd>
          </dl>
          <a class="text-link" href="glossary.html">Browse the glossary &rsaquo;</a>
        </aside>
      </div>
    </section>

    <section class="home-sec hs-close" aria-labelledby="h-close">
      <div class="wrap">
        <img class="close-logo" src="brand/02_Vector_logo_set_rebuilt/RevolutionFuel_lockup-horizontal_white_gold-propeller.svg" alt="Revolution Fuel" width="220" height="60">
        <h2 id="h-close">Need fuel for your next passage?</h2>
        <p class="close-lead">Tell us where and when the yacht needs fuel, and we will come back with prices, delivery options and the tax position for that location.</p>
        <div class="btn-row close-actions">
          <a class="btn btn-gold" href="enquiry.html">Make a fuel enquiry</a>
          <a class="btn btn-on-dark" href="tools/fuel-calculator.html">Plan a passage</a>
        </div>
        <div class="close-contact">
          <div><span class="close-label">Email</span><a href="mailto:fuel@revolutionfuel.com">fuel@revolutionfuel.com</a></div>
          <div><span class="close-label">Call us, 24/7</span><a href="tel:+442073837072">+44 20 7383 7072</a></div>
          <div><span class="close-label">Head office</span><span>Silverstream House, 45 Fitzroy Street, London W1T&nbsp;6EB, United Kingdom</span></div>
        </div>
        <nav class="close-links" aria-label="Site">
          <a href="yacht-fuel/">Ports</a><a href="tools/market-prices.html">Market prices</a><a href="tools/fuel-calculator.html">Voyage planner</a><a href="tools/fuel-converter.html">Fuel converter</a><a href="products.html">Products and specs</a><a href="guide/">Yacht Fuel Guide</a><a href="glossary.html">Glossary</a><a href="about.html">About us</a><a href="credit-application.html">Credit account</a>
        </nav>
        <p class="close-tag">Worldwide Yacht Fuel and Superyacht Bunkering</p>
        <p class="close-legal">{COMPANY_LINE} <a href="company-details.html">Company details</a> &middot; <a href="terms.html">Terms and conditions</a> &middot; <a href="privacy.html">Privacy notice</a></p>
      </div>
    </section>
    </div>
  </main>
  <!-- The opening's globe and animated logo: decorative, fixed-position layers (assets/js/home-intro.js). They sit
       after the page content in the code so the heading and text come first; their place on screen is set by CSS. -->
  <div class="hi-backdrop" aria-hidden="true">
    <div class="hi-mask"><div class="hi-globe"><div id="globeMap"></div></div></div>
  </div>
  <div class="hi-credits">
    <a class="mapboxgl-ctrl-logo" href="https://www.mapbox.com/" aria-label="Mapbox logo" tabindex="-1"></a>
    <details class="hi-attrib"><summary aria-label="Map credits" tabindex="-1">i</summary><span>&copy; <a href="https://www.mapbox.com/about/maps/" tabindex="-1">Mapbox</a> &copy; <a href="https://www.openstreetmap.org/copyright" tabindex="-1">OpenStreetMap</a> <a href="https://apps.mapbox.com/feedback/" tabindex="-1">Improve this map</a></span></details>
  </div>
  <div class="hi-logo" aria-hidden="true">
      <div class="intro-logo-box">
      <div class="hi-haze" aria-hidden="true"></div>
      <svg id="introLogo" class="intro-logo" viewBox="0 0 636 173" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" focusable="false">
        <defs>
          <filter id="bloom" x="-80%" y="-50%" width="260%" height="200%" color-interpolation-filters="sRGB">
            <feGaussianBlur stdDeviation="3.2"/>
            <feComponentTransfer><feFuncA type="linear" slope="2.4"/></feComponentTransfer>
          </filter>
          <!-- "Revolution" fades in as a soft-edged band opening from the middle of the word -->
          <linearGradient id="liRevGrad" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="0" stop-color="#fff" stop-opacity="0"/>
            <stop offset="1" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
          </linearGradient>
          <mask id="liRevMask" maskUnits="userSpaceOnUse" x="180" y="-10" width="480" height="110">
            <rect x="180" y="-10" width="480" height="110" fill="url(#liRevGrad)"/>
          </mask>
          <!-- zoom blur on "Fuel" as it stamps in -->
          <filter id="liZoomSoft" x="-20%" y="-40%" width="140%" height="180%"><feGaussianBlur stdDeviation="1"/></filter>
          <g id="glyphs"><path id="g0" d="M 207.54 79.85 L 207.54 15.57 L 235.28 15.57 C 240.05 15.57 244.23 16.43 247.8 18.17 C 251.38 19.91 254.16 22.41 256.15 25.67 C 258.14 28.94 259.13 32.85 259.13 37.41 C 259.13 42.02 258.11 45.9 256.06 49.06 C 254.03 52.21 251.17 54.6 247.49 56.21 C 243.83 57.82 239.55 58.63 234.66 58.63 L 218.09 58.63 L 218.09 45.07 L 231.14 45.07 C 233.19 45.07 234.94 44.82 236.38 44.32 C 237.84 43.79 238.96 42.97 239.74 41.84 C 240.54 40.71 240.93 39.23 240.93 37.41 C 240.93 35.57 240.54 34.07 239.74 32.93 C 238.96 31.75 237.84 30.89 236.38 30.35 C 234.94 29.79 233.19 29.5 231.14 29.5 L 224.99 29.5 L 224.99 79.85 Z M 245.2 50.34 L 261.27 79.85 L 242.31 79.85 L 226.62 50.34 Z"/><path id="g1" d="M 284.47 80.73 C 279.32 80.73 274.88 79.74 271.16 77.78 C 267.46 75.79 264.6 72.94 262.59 69.24 C 260.61 65.52 259.61 61.06 259.61 55.87 C 259.61 50.89 260.61 46.54 262.62 42.81 C 264.63 39.09 267.47 36.19 271.13 34.12 C 274.79 32.05 279.11 31.01 284.09 31.01 C 287.73 31.01 291.03 31.57 293.98 32.7 C 296.93 33.84 299.45 35.48 301.54 37.63 C 303.63 39.77 305.24 42.36 306.37 45.41 C 307.5 48.47 308.07 51.91 308.07 55.74 L 308.07 59.76 L 265.01 59.76 L 265.01 50.22 L 292.12 50.22 C 292.11 48.84 291.75 47.62 291.06 46.58 C 290.39 45.51 289.48 44.68 288.33 44.1 C 287.2 43.49 285.91 43.19 284.47 43.19 C 283.07 43.19 281.78 43.49 280.61 44.1 C 279.43 44.68 278.49 45.5 277.78 46.55 C 277.09 47.59 276.73 48.82 276.68 50.22 L 276.68 60.51 C 276.68 62.06 277.01 63.44 277.66 64.66 C 278.3 65.87 279.23 66.82 280.45 67.51 C 281.66 68.2 283.13 68.55 284.84 68.55 C 286.04 68.55 287.12 68.38 288.11 68.05 C 289.11 67.71 289.97 67.23 290.68 66.6 C 291.39 65.95 291.91 65.18 292.25 64.28 L 308.07 64.28 C 307.52 67.63 306.24 70.54 304.21 73 C 302.18 75.45 299.49 77.36 296.14 78.72 C 292.82 80.05 288.92 80.73 284.47 80.73 Z"/><path id="g2" d="M 358.09 31.64 L 341.9 79.85 L 321.81 79.85 L 305.62 31.64 L 323.82 31.64 L 331.61 63.53 L 332.11 63.53 L 339.89 31.64 Z"/><path id="g3" d="M 380.36 80.73 C 375.12 80.73 370.65 79.69 366.93 77.62 C 363.2 75.53 360.34 72.62 358.36 68.89 C 356.37 65.15 355.38 60.8 355.38 55.87 C 355.38 50.93 356.37 46.6 358.36 42.87 C 360.34 39.13 363.2 36.22 366.93 34.15 C 370.65 32.05 375.12 31.01 380.36 31.01 C 385.59 31.01 390.06 32.05 393.79 34.15 C 397.51 36.22 400.37 39.13 402.36 42.87 C 404.34 46.6 405.34 50.93 405.34 55.87 C 405.34 60.8 404.34 65.15 402.36 68.89 C 400.37 72.62 397.51 75.53 393.79 77.62 C 390.06 79.69 385.59 80.73 380.36 80.73 Z M 380.48 67.92 C 381.95 67.92 383.21 67.43 384.28 66.45 C 385.35 65.46 386.17 64.06 386.76 62.24 C 387.34 60.42 387.64 58.25 387.64 55.74 C 387.64 53.21 387.34 51.04 386.76 49.25 C 386.17 47.43 385.35 46.02 384.28 45.04 C 383.21 44.05 381.95 43.56 380.48 43.56 C 378.93 43.56 377.61 44.05 376.5 45.04 C 375.39 46.02 374.54 47.43 373.95 49.25 C 373.37 51.04 373.07 53.21 373.07 55.74 C 373.07 58.25 373.37 60.42 373.95 62.24 C 374.54 64.06 375.39 65.46 376.5 66.45 C 377.61 67.43 378.93 67.92 380.48 67.92 Z"/><path id="g4" d="M 407.95 15.57 L 425.27 15.57 L 425.27 79.85 L 407.95 79.85 Z"/><path id="g5" d="M 460.94 58.75 L 460.94 31.64 L 478.26 31.64 L 478.26 79.85 L 461.82 79.85 L 461.82 70.68 L 461.31 70.68 C 460.27 73.76 458.44 76.16 455.82 77.9 C 453.21 79.62 450.1 80.48 446.5 80.48 C 443.13 80.48 440.18 79.7 437.65 78.15 C 435.14 76.61 433.18 74.47 431.78 71.75 C 430.4 69.03 429.7 65.91 429.68 62.39 L 429.68 31.64 L 447 31.64 L 447 58.75 C 447.02 61.14 447.63 63.01 448.82 64.37 C 450.04 65.73 451.73 66.41 453.91 66.41 C 455.35 66.41 456.6 66.11 457.64 65.5 C 458.71 64.88 459.53 64 460.09 62.87 C 460.68 61.71 460.96 60.34 460.94 58.75 Z"/><path id="g6" d="M 511.4 31.64 L 511.4 44.19 L 479.64 44.19 L 479.64 31.64 Z M 485.79 20.09 L 503.11 20.09 L 503.11 64.34 C 503.11 65.01 503.23 65.58 503.46 66.04 C 503.69 66.48 504.05 66.81 504.53 67.04 C 505.01 67.25 505.63 67.36 506.38 67.36 C 506.9 67.36 507.51 67.29 508.2 67.17 C 508.91 67.04 509.43 66.94 509.77 66.85 L 512.28 79.03 C 511.5 79.26 510.4 79.54 508.95 79.88 C 507.53 80.21 505.84 80.43 503.87 80.54 C 499.89 80.75 496.55 80.34 493.86 79.31 C 491.16 78.27 489.13 76.62 487.77 74.39 C 486.41 72.15 485.75 69.34 485.79 65.97 Z"/><path id="g7" d="M 514.05 79.85 L 514.05 31.64 L 531.38 31.64 L 531.38 79.85 Z M 522.71 26.61 C 520.37 26.61 518.36 25.84 516.69 24.29 C 515.02 22.74 514.18 20.88 514.18 18.7 C 514.18 16.53 515.02 14.67 516.69 13.12 C 518.36 11.57 520.37 10.8 522.71 10.8 C 525.08 10.8 527.09 11.57 528.74 13.12 C 530.41 14.67 531.25 16.53 531.25 18.7 C 531.25 20.88 530.41 22.74 528.74 24.29 C 527.09 25.84 525.08 26.61 522.71 26.61 Z"/><path id="g8" d="M 559.01 80.73 C 553.78 80.73 549.3 79.69 545.57 77.62 C 541.85 75.53 539 72.62 537.01 68.89 C 535.02 65.15 534.02 60.8 534.02 55.87 C 534.02 50.93 535.02 46.6 537.01 42.87 C 539 39.13 541.85 36.22 545.57 34.15 C 549.3 32.05 553.78 31.01 559.01 31.01 C 564.24 31.01 568.71 32.05 572.44 34.15 C 576.16 36.22 579.02 39.13 581.01 42.87 C 583 46.6 583.99 50.93 583.99 55.87 C 583.99 60.8 583 65.15 581.01 68.89 C 579.02 72.62 576.16 75.53 572.44 77.62 C 568.71 79.69 564.24 80.73 559.01 80.73 Z M 559.13 67.92 C 560.59 67.92 561.86 67.43 562.93 66.45 C 564 65.46 564.82 64.06 565.41 62.24 C 566 60.42 566.29 58.25 566.29 55.74 C 566.29 53.21 566 51.04 565.41 49.25 C 564.82 47.43 564 46.02 562.93 45.04 C 561.86 44.05 560.59 43.56 559.13 43.56 C 557.59 43.56 556.25 44.05 555.15 45.04 C 554.04 46.02 553.19 47.43 552.61 49.25 C 552.02 51.04 551.73 53.21 551.73 55.74 C 551.73 58.25 552.02 60.42 552.61 62.24 C 553.19 64.06 554.04 65.46 555.15 66.45 C 556.25 67.43 557.59 67.92 559.13 67.92 Z"/><path id="g9" d="M 603.93 52.73 L 603.93 79.85 L 586.6 79.85 L 586.6 31.64 L 603.04 31.64 L 603.04 40.8 L 603.55 40.8 C 604.59 37.75 606.43 35.35 609.07 33.61 C 611.73 31.88 614.82 31.01 618.36 31.01 C 621.77 31.01 624.73 31.79 627.24 33.36 C 629.77 34.91 631.73 37.05 633.11 39.77 C 634.51 42.48 635.2 45.59 635.18 49.09 L 635.18 79.85 L 617.86 79.85 L 617.86 52.73 C 617.88 50.34 617.27 48.47 616.04 47.11 C 614.82 45.75 613.13 45.07 610.95 45.07 C 609.53 45.07 608.29 45.38 607.22 46.01 C 606.17 46.62 605.37 47.5 604.8 48.65 C 604.23 49.78 603.95 51.14 603.93 52.73 Z"/><path id="g10" d="M 207.54 99.74 L 244.73 99.74 L 244.73 105.02 L 207.54 105.02 Z M 207.54 105.02 L 213.41 105.02 L 213.41 129.21 L 207.54 129.21 Z M 207.54 129.21 L 241.81 129.21 L 241.81 134.49 L 207.54 134.49 Z M 207.54 134.49 L 213.41 134.49 L 213.41 164.02 L 207.54 164.02 Z"/><path id="g11" d="M 281.35 145.6 L 281.35 115.81 L 286.94 115.81 L 286.94 164.02 L 281.35 164.02 L 281.35 156.02 L 280.91 156.02 C 279.78 158.49 277.99 160.55 275.55 162.2 C 273.1 163.84 270.11 164.65 266.57 164.65 C 263.5 164.65 260.77 163.98 258.38 162.64 C 255.99 161.28 254.12 159.29 252.76 156.68 C 251.4 154.06 250.72 150.85 250.72 147.04 L 250.72 115.81 L 256.31 115.81 L 256.31 146.7 C 256.31 150.46 257.42 153.5 259.63 155.8 C 261.85 158.08 264.7 159.22 268.17 159.22 C 270.35 159.22 272.44 158.7 274.45 157.65 C 276.46 156.61 278.11 155.08 279.41 153.07 C 280.7 151.04 281.35 148.55 281.35 145.6 Z"/><path id="g12" d="M 316.8 165.03 C 312.3 165.03 308.41 163.98 305.12 161.89 C 301.84 159.78 299.3 156.86 297.5 153.13 C 295.72 149.39 294.83 145.08 294.83 140.2 C 294.83 135.35 295.72 131.04 297.5 127.27 C 299.3 123.48 301.78 120.52 304.93 118.39 C 308.12 116.23 311.79 115.16 315.95 115.16 C 318.57 115.16 321.09 115.64 323.52 116.6 C 325.94 117.54 328.12 118.99 330.04 120.96 C 331.99 122.91 333.53 125.37 334.66 128.34 C 335.79 131.29 336.35 134.78 336.35 138.82 L 336.35 141.58 L 298.69 141.58 L 298.69 136.66 L 330.64 136.66 C 330.64 133.56 330.01 130.77 328.75 128.3 C 327.52 125.82 325.8 123.85 323.58 122.41 C 321.38 120.96 318.84 120.24 315.95 120.24 C 312.89 120.24 310.21 121.05 307.89 122.69 C 305.56 124.32 303.74 126.47 302.43 129.15 C 301.13 131.83 300.47 134.76 300.45 137.94 L 300.45 140.89 C 300.45 144.72 301.11 148.07 302.43 150.93 C 303.77 153.78 305.66 155.99 308.11 157.56 C 310.55 159.13 313.45 159.91 316.8 159.91 C 319.08 159.91 321.08 159.55 322.79 158.84 C 324.53 158.13 325.98 157.18 327.16 155.99 C 328.35 154.77 329.25 153.45 329.86 152 L 335.16 153.73 C 334.43 155.76 333.22 157.63 331.55 159.35 C 329.89 161.06 327.82 162.45 325.34 163.49 C 322.87 164.52 320.02 165.03 316.8 165.03 Z"/><path id="g13" d="M 344.24 99.74 L 349.83 99.74 L 349.83 164.02 L 344.24 164.02 Z"/></g>
        </defs>
    
        <g id="liCamW">
        <g id="liBaseW">
          <g id="liFuelGhosts" fill="#fff" filter="url(#liZoomSoft)" display="none"></g>
          <g id="word"><g id="L-g0"><use id="Lg-g0" class="glow" href="#g0" fill="#fff" filter="url(#bloom)" opacity="0"/><use id="Ls-g0" href="#g0" fill="#fff" opacity="0"/></g><g id="L-g1"><use id="Lg-g1" class="glow" href="#g1" fill="#fff" filter="url(#bloom)" opacity="0"/><use id="Ls-g1" href="#g1" fill="#fff" opacity="0"/></g><g id="L-g2"><use id="Lg-g2" class="glow" href="#g2" fill="#fff" filter="url(#bloom)" opacity="0"/><use id="Ls-g2" href="#g2" fill="#fff" opacity="0"/></g><g id="L-g3"><use id="Lg-g3" class="glow" href="#g3" fill="#fff" filter="url(#bloom)" opacity="0"/><use id="Ls-g3" href="#g3" fill="#fff" opacity="0"/></g><g id="L-g4"><use id="Lg-g4" class="glow" href="#g4" fill="#fff" filter="url(#bloom)" opacity="0"/><use id="Ls-g4" href="#g4" fill="#fff" opacity="0"/></g><g id="L-g5"><use id="Lg-g5" class="glow" href="#g5" fill="#fff" filter="url(#bloom)" opacity="0"/><use id="Ls-g5" href="#g5" fill="#fff" opacity="0"/></g><g id="L-g6"><use id="Lg-g6" class="glow" href="#g6" fill="#fff" filter="url(#bloom)" opacity="0"/><use id="Ls-g6" href="#g6" fill="#fff" opacity="0"/></g><g id="L-g7"><use id="Lg-g7" class="glow" href="#g7" fill="#fff" filter="url(#bloom)" opacity="0"/><use id="Ls-g7" href="#g7" fill="#fff" opacity="0"/></g><g id="L-g8"><use id="Lg-g8" class="glow" href="#g8" fill="#fff" filter="url(#bloom)" opacity="0"/><use id="Ls-g8" href="#g8" fill="#fff" opacity="0"/></g><g id="L-g9"><use id="Lg-g9" class="glow" href="#g9" fill="#fff" filter="url(#bloom)" opacity="0"/><use id="Ls-g9" href="#g9" fill="#fff" opacity="0"/></g><g id="L-g10"><use id="Lg-g10" class="glow" href="#g10" fill="#fff" filter="url(#bloom)" opacity="0"/><use id="Ls-g10" href="#g10" fill="#fff" opacity="0"/></g><g id="L-g11"><use id="Lg-g11" class="glow" href="#g11" fill="#fff" filter="url(#bloom)" opacity="0"/><use id="Ls-g11" href="#g11" fill="#fff" opacity="0"/></g><g id="L-g12"><use id="Lg-g12" class="glow" href="#g12" fill="#fff" filter="url(#bloom)" opacity="0"/><use id="Ls-g12" href="#g12" fill="#fff" opacity="0"/></g><g id="L-g13"><use id="Lg-g13" class="glow" href="#g13" fill="#fff" filter="url(#bloom)" opacity="0"/><use id="Ls-g13" href="#g13" fill="#fff" opacity="0"/></g></g>
        </g>
        <g id="liGlintW" display="none"></g>
        </g>
      </svg>

      <div class="hi-prop">
        <svg viewBox="-6 -6 179 185" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" focusable="false">
          <defs>
          <radialGradient id="reveal" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="1">
            <stop offset="0" stop-color="#fff"/>
            <stop offset="0.55" stop-color="#fff"/>
            <stop offset="1" stop-color="#fff" stop-opacity="0"/>
          </radialGradient>
          <radialGradient id="revealRim" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="1">
            <stop offset="0" stop-color="#fff"/>
            <stop offset="0.5" stop-color="#fff"/>
            <stop offset="0.62" stop-color="#fff" stop-opacity="0"/>
          </radialGradient>
          <radialGradient id="revealCut" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="1">
            <stop offset="0" stop-color="#000"/>
            <stop offset="0.5" stop-color="#000"/>
            <stop offset="0.62" stop-color="#000" stop-opacity="0"/>
          </radialGradient>
          <mask id="gapMask" maskUnits="userSpaceOnUse" x="-15" y="-15" width="200" height="203">
            <rect x="-15" y="-15" width="200" height="203" fill="#fff"/>
            <path id="gapCut" d="M 63.02 1.14 C 55.52 2.58 47.26 5.99 41.64 9.97 C 37.48 12.91 31.8 19.31 29.67 23.44 C 22.01 38.3 25.87 49.36 43.53 63.11 C 46.99 65.81 50.27 68.18 50.81 68.38 C 51.35 68.58 52.54 69.28 53.45 69.93 C 55.59 71.46 69.61 78.83 73.47 80.45 C 75.1 81.14 76.43 81.89 76.43 82.12 C 76.43 83.38 61.36 83.75 52.73 82.7 C 45.04 81.77 36.72 79.9 33.08 78.29 C 26.36 75.31 24.14 74.2 18.68 71.08 C 9.72 65.96 8.71 65.59 6.86 66.61 C 5.16 67.55 3.36 71 1.79 76.31 C 1.03 78.86 0.74 82.3 0.73 88.85 C 0.71 99.02 1.85 104.62 5.5 112.32 C 8.1 117.79 14.21 124.52 18.96 127.14 C 22.25 128.95 23.21 129.17 27.87 129.17 C 37.04 129.17 45.17 125.23 57.64 114.76 C 62.46 110.71 71.92 101.28 76.27 96.18 C 79.82 92.03 80.41 91.74 79.88 94.41 C 78.11 103.34 73.35 116.27 68.81 124.46 C 63.87 133.37 60.69 137.29 49.71 148.04 C 43.63 154 43.04 155 44.21 157.35 C 46.97 162.88 55.07 167.71 67.39 171.18 C 69.3 171.72 73.64 172.05 78.62 172.04 C 85.36 172.02 87.46 171.77 91.07 170.53 C 99.32 167.72 105.92 161.86 108.06 155.46 C 112.07 143.4 106.81 123.44 92.96 98.21 C 91.42 95.39 90.16 92.95 90.16 92.77 C 90.16 92.11 92.46 93.36 97.02 96.48 C 103.83 101.17 107.22 104.11 113.86 111.07 C 120.55 118.09 125.88 125.95 129.53 134.2 C 134.8 146.1 135.95 147.88 138.37 147.86 C 142.35 147.82 149.85 141.81 155.27 134.33 C 159.02 129.14 160.6 126.09 162.83 119.75 C 165.2 112.99 166.06 105.66 165.07 100.54 C 163.56 92.68 161.86 89.1 157.94 85.53 C 155.34 83.17 154.37 82.55 150.66 80.92 C 140.79 76.57 121.61 76.78 99.82 81.46 C 98.11 81.84 95.93 82.3 94.99 82.5 C 92.34 83.07 92.95 82.05 97.5 78.33 C 110.32 67.87 122.59 61.33 135.07 58.34 C 141.61 56.77 148.59 55.64 152.08 55.6 C 153.53 55.59 155.7 55.07 156.9 54.47 C 158.88 53.47 159.11 53.09 159.28 50.34 C 159.72 43.21 154.24 32.68 145.43 23.7 C 137.86 16 131.59 12.62 122.2 11.18 C 109.41 9.21 100.71 16.07 94.02 33.38 C 91.93 38.8 88.91 50.89 87.75 58.54 C 86.03 69.79 85.79 71.69 85.79 73.91 C 85.79 78.47 84.56 76.64 81.29 67.24 C 77.52 56.36 75.81 46.15 75.81 34.43 C 75.81 26.43 76.11 22.98 77.35 16.64 C 79.91 3.54 79.77 2.6 75.04 1.14 C 71.3 -0.01 68.98 -0.01 63.02 1.14 Z" fill="none" stroke="url(#revealCut)" stroke-width="2" stroke-linejoin="round"/>
          </mask>
          <!-- the outline's bright drawing tip and glowing tail, and the flare where the tips meet at the hub -->
          <filter id="liTailBlur" x="-8%" y="-8%" width="116%" height="116%"><feGaussianBlur stdDeviation="0.7"/></filter>
          <radialGradient id="liSparkGrad">
            <stop offset="0" stop-color="#fff"/>
            <stop offset="0.14" stop-color="#fff" stop-opacity="0.95"/>
            <stop offset="0.38" stop-color="#fff" stop-opacity="0.28"/>
            <stop offset="1" stop-color="#fff" stop-opacity="0"/>
          </radialGradient>
          <radialGradient id="liFlareGrad">
            <stop offset="0" stop-color="#fff" stop-opacity="0.9"/>
            <stop offset="0.2" stop-color="#fff" stop-opacity="0.5"/>
            <stop offset="0.5" stop-color="#fff" stop-opacity="0.13"/>
            <stop offset="1" stop-color="#fff" stop-opacity="0"/>
          </radialGradient>
          <!-- softens the stack of motion-blur copies into one smooth smear -->
          <filter id="liGhostSoft" x="-4%" y="-4%" width="108%" height="108%"><feGaussianBlur stdDeviation="0.55"/></filter>
          </defs>

        <g id="liCamM">
        <g id="liBaseM">
          <g id="liGhosts" filter="url(#liGhostSoft)" display="none"></g>
          <g id="propLines" mask="url(#gapMask)">
            <g id="propRim" fill="none" stroke="url(#revealRim)" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"></g>
            <g id="propOutline" fill="none" stroke="#fff" stroke-width="1" stroke-linecap="round" stroke-linejoin="round"></g>
          </g>
          <path id="propFill" d="M 63.02 1.14 C 55.52 2.58 47.26 5.99 41.64 9.97 C 37.48 12.91 31.8 19.31 29.67 23.44 C 22.01 38.3 25.87 49.36 43.53 63.11 C 46.99 65.81 50.27 68.18 50.81 68.38 C 51.35 68.58 52.54 69.28 53.45 69.93 C 55.59 71.46 69.61 78.83 73.47 80.45 C 75.1 81.14 76.43 81.89 76.43 82.12 C 76.43 83.38 61.36 83.75 52.73 82.7 C 45.04 81.77 36.72 79.9 33.08 78.29 C 26.36 75.31 24.14 74.2 18.68 71.08 C 9.72 65.96 8.71 65.59 6.86 66.61 C 5.16 67.55 3.36 71 1.79 76.31 C 1.03 78.86 0.74 82.3 0.73 88.85 C 0.71 99.02 1.85 104.62 5.5 112.32 C 8.1 117.79 14.21 124.52 18.96 127.14 C 22.25 128.95 23.21 129.17 27.87 129.17 C 37.04 129.17 45.17 125.23 57.64 114.76 C 62.46 110.71 71.92 101.28 76.27 96.18 C 79.82 92.03 80.41 91.74 79.88 94.41 C 78.11 103.34 73.35 116.27 68.81 124.46 C 63.87 133.37 60.69 137.29 49.71 148.04 C 43.63 154 43.04 155 44.21 157.35 C 46.97 162.88 55.07 167.71 67.39 171.18 C 69.3 171.72 73.64 172.05 78.62 172.04 C 85.36 172.02 87.46 171.77 91.07 170.53 C 99.32 167.72 105.92 161.86 108.06 155.46 C 112.07 143.4 106.81 123.44 92.96 98.21 C 91.42 95.39 90.16 92.95 90.16 92.77 C 90.16 92.11 92.46 93.36 97.02 96.48 C 103.83 101.17 107.22 104.11 113.86 111.07 C 120.55 118.09 125.88 125.95 129.53 134.2 C 134.8 146.1 135.95 147.88 138.37 147.86 C 142.35 147.82 149.85 141.81 155.27 134.33 C 159.02 129.14 160.6 126.09 162.83 119.75 C 165.2 112.99 166.06 105.66 165.07 100.54 C 163.56 92.68 161.86 89.1 157.94 85.53 C 155.34 83.17 154.37 82.55 150.66 80.92 C 140.79 76.57 121.61 76.78 99.82 81.46 C 98.11 81.84 95.93 82.3 94.99 82.5 C 92.34 83.07 92.95 82.05 97.5 78.33 C 110.32 67.87 122.59 61.33 135.07 58.34 C 141.61 56.77 148.59 55.64 152.08 55.6 C 153.53 55.59 155.7 55.07 156.9 54.47 C 158.88 53.47 159.11 53.09 159.28 50.34 C 159.72 43.21 154.24 32.68 145.43 23.7 C 137.86 16 131.59 12.62 122.2 11.18 C 109.41 9.21 100.71 16.07 94.02 33.38 C 91.93 38.8 88.91 50.89 87.75 58.54 C 86.03 69.79 85.79 71.69 85.79 73.91 C 85.79 78.47 84.56 76.64 81.29 67.24 C 77.52 56.36 75.81 46.15 75.81 34.43 C 75.81 26.43 76.11 22.98 77.35 16.64 C 79.91 3.54 79.77 2.6 75.04 1.14 C 71.3 -0.01 68.98 -0.01 63.02 1.14 Z" fill="url(#reveal)" fill-opacity="0"/>
          <g id="liSparks" display="none">
            <g id="liTails" fill="none" stroke="#fff" stroke-linecap="round" filter="url(#liTailBlur)"></g>
            <g id="liTips"></g>
          </g>
          <circle id="liFlare" r="22" fill="url(#liFlareGrad)" opacity="0" display="none"/>
        </g>
        <g id="liGlintM" display="none"></g>
        </g>
        </svg>
      </div>
      </div>
  </div>
  <div class="hi-tag" aria-hidden="true"></div>
  <span class="hi-hint" aria-hidden="true">Scroll</span>"""


# The opening's tagline (home-intro.js) is a copy of the h1, one span per word, written into the page rather than
# built by the script: Lighthouse takes this line as the page's largest paint (19 Dec 2026), so it must be in the
# first frame. The words stay transparent until the opening brings them in. Kept in step with the h1 automatically.
def _tagline(body):
    import html as _html, re as _re
    m = _re.search(r'<h1 id="home-h1">([^<]+)</h1>', body)
    assert m, "front-page h1 not found"
    words = _html.unescape(m.group(1)).split()
    spans = " ".join(f"<span>{_html.escape(w)}</span>" for w in words)
    empty = '<div class="hi-tag" aria-hidden="true"></div>'
    assert empty in body, "tagline placeholder not found"
    return body.replace(empty, f'<div class="hi-tag" aria-hidden="true">{spans}</div>')


HOME_BODY = _tagline(HOME_BODY)
