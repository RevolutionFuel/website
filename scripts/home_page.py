"""The front page body (index.html), used by build_pages.py.

Sections, top to bottom: the hero (globe video, heading and a Brent crude strip
over its foot), then one section per part of the site, each giving a taste of the
page it leads to: fuel locations (search and map), the voyage planner and fuel
converter (working mini versions), products, the guide and glossary, and why
Revolution Fuel. The scripts are assets/js/home.js and assets/js/location-map.js.
"""

# Example destinations under the location search: busy places next to remote ones.
EXAMPLES = [
    ("Antibes", "france/antibes/"),
    ("Mallorca", "spain/mallorca/"),
    ("Mykonos", "greece/mykonos/"),
    ("Montenegro", "montenegro/"),
    ("Antigua", "antigua-and-barbuda/antigua/"),
    ("Bahamas", "bahamas/"),
    ("Canary Islands", "areas/canary-islands/"),
    ("Seychelles", "seychelles/"),
    ("Tahiti", "french-polynesia/tahiti/"),
    ("Fiji", "fiji/"),
]

PRODUCTS = [
    ("Marine gas oil (MGO)", "Distillate marine fuel to ISO 8217 DMA, the standard bunker grade for superyachts.", "tools/mgo-specifications.html"),
    ("AGO to EN&nbsp;590", "Auto gas oil, the road diesel specification, widely delivered by road tanker.", "tools/ago-en590-specifications.html"),
    ("Ultra-low sulphur diesel", "ULSD to ASTM D975 No.&nbsp;2-D S15, the diesel of the Americas.", "tools/ulsd-specifications.html"),
    ("Alternative fuels", "Renewable diesel (HVO) and other lower-carbon options, where they can be supplied.", "products.html"),
    ("Petrol and aviation fuel", "Petrol for tenders and toys, and jet fuel for helicopters.", "products.html"),
    ("Lubricants and fluids", "Engine oils, greases, coolants and additives, delivered with the fuel.", "products.html"),
]

CHAPTERS = [
    ("06", "Taxes, duties and exemptions", "When a yacht can take duty-free fuel, and what changes from country to country.", "guide/06-yacht-fuel-taxes-duties-and-exemptions-worldwide.html"),
    ("03", "Specifications and standards", "ISO 8217, EN&nbsp;590 and ASTM D975 explained, and why they matter to your engines.", "guide/03-yacht-fuel-specifications-and-standards.html"),
    ("08", "Bunkering procedures", "Preparing for a delivery, checks during it, and the paperwork afterwards.", "guide/08-yacht-bunkering-procedures-and-best-practices.html"),
    ("09", "Disputes and claims", "What to do when fuel quality or quantity is not what was ordered.", "guide/09-bunkering-disputes-fuel-quality-and-quantity-claims.html"),
]


def _examples():
    return "\n".join(f'          <li><a href="yacht-fuel/{path}">{name}</a></li>' for name, path in EXAMPLES)


def _products():
    return "\n".join(
        f'      <a class="prod-tile" href="{href}"><h3>{name}</h3><p>{text}</p><span class="tile-more">Specifications &rsaquo;</span></a>'
        if "specifications" in href else
        f'      <a class="prod-tile" href="{href}"><h3>{name}</h3><p>{text}</p><span class="tile-more">Products &rsaquo;</span></a>'
        for name, text, href in PRODUCTS)


def _chapters():
    return "\n".join(
        f'        <li><a href="{href}"><span class="ch-no">{no}</span><span><b>{title}</b><span>{text}</span></span></a></li>'
        for no, title, text, href in CHAPTERS)


HOME_BODY = f"""  <main class="home">

    <section class="home-hero" aria-labelledby="home-h1">
      <video class="hh-video" autoplay muted loop playsinline preload="auto" poster="assets/img/hero-poster.jpg" aria-hidden="true" tabindex="-1">
        <source src="brand/04_Animated_logo/hero.mp4" type="video/mp4">
      </video>
      <div class="hh-shade" aria-hidden="true"></div>
      <div class="wrap hh-inner">
        <div class="hh-text">
          <h1 id="home-h1">Worldwide superyacht fuel and bunkering</h1>
          <p>Revolution Fuel helps captains, chief engineers, yacht managers and owners plan where to take fuel and arrange superyacht fuel delivery around the yacht&rsquo;s programme, at <span class="stat">more than 600 ports and marinas worldwide</span>.</p>
          <p>Diesel grades including MGO, AGO EN&nbsp;590 and ULSD, delivered by fuel dock, road tanker or bunker barge, with duty-free supply where the yacht qualifies.</p>
          <div class="btn-row"><a class="btn btn-gold" href="enquiry.html">Make a fuel enquiry</a><a class="btn btn-on-dark" href="#plan">Plan a voyage</a></div>
        </div>
      </div>
      <div class="hh-market" aria-label="Oil market: Brent crude">
        <div class="wrap mk-strip">
          <a class="mk-title" href="tools/market-prices.html"><span class="mk-name">Brent crude</span><span class="mk-sub">The oil price yacht fuel follows</span><span class="mk-more">Market prices &rsaquo;</span></a>
          <div class="mk-tile"><span class="mk-label">24 hours</span><div data-mini="1D"></div></div>
          <div class="mk-tile mk-week"><span class="mk-label">Week</span><div data-mini="5D"></div></div>
          <a class="mk-tile mk-gauge" href="tools/market-prices.html" aria-label="Brent crude: market direction today">
            <span class="mk-label">Direction today</span><div id="miniGauge"></div>
            <span class="mk-key"><span class="k-down">Red (left): falling</span> <span class="k-up">Blue (right): rising</span></span>
          </a>
        </div>
      </div>
    </section>

    <section class="home-sec hs-locations" aria-labelledby="h-locations">
      <div class="wrap hs-split">
        <div class="hs-copy">
          <p class="kicker">Fuel locations</p>
          <h2 id="h-locations">Where do you need fuel?</h2>
          <p>We arrange yacht fuel and superyacht bunker deliveries at ports, marinas, fuel docks, anchorages and shipyards in 115 countries: the busy Mediterranean and Caribbean harbours, and the remote islands where fuel is hardest to arrange. Every location has its own page with the products available, how fuel reaches the yacht, and the tax position.</p>
          <div class="home-search">
            <label for="homeSearch" class="visually-hidden">Find a location</label>
            <input id="homeSearch" type="search" placeholder="Port, marina, island or country" autocomplete="off" aria-controls="homeResults">
            <ul id="homeResults" class="home-results" hidden></ul>
          </div>
          <p class="examples-label">Popular and further afield:</p>
          <ul class="examples">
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
      <div class="wrap plan-grid">
        <div class="plan-card">
          <p class="kicker">Voyage planner</p>
          <h2>Plan the passage</h2>
          <p>Enter where the yacht is leaving from and where it is heading. The planner works out a sea route around land, then the fuel and cost for the passage using the yacht&rsquo;s own figures.</p>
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
        <div class="plan-card">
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
            <label class="mc-dens">Fuel <select id="mcDens">
              <option value="845">AGO EN 590 diesel (845 kg/m&sup3;)</option><option value="860">Marine gas oil (860 kg/m&sup3;)</option><option value="840">ULSD (840 kg/m&sup3;)</option><option value="780">HVO renewable diesel (780 kg/m&sup3;)</option>
            </select></label>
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
        </div>
        <aside class="gloss-card" aria-labelledby="h-gloss">
          <p class="kicker">Glossary</p>
          <h3 id="h-gloss">Plain-English fuel terms</h3>
          <dl id="glossTerm" class="gloss-term">
            <dt>Bunker delivery note (BDN)</dt>
            <dd>The supplier&rsquo;s record of a delivery: the product, quantity, density, sulphur content and where and when it was delivered, signed by both sides.</dd>
          </dl>
          <a class="text-link" href="glossary.html">Browse the glossary &rsaquo;</a>
        </aside>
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
            <li><b>115</b> countries supplied</li>
            <li><b>600+</b> ports and marinas covered</li>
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

    <div class="wrap">
    <section class="cta-panel home-cta">
      <div>
        <p class="cta-title">Need fuel for your next passage?</p>
        <p>Tell us where and when the yacht needs fuel, and we will come back with prices, delivery options and the tax position for that location.</p>
      </div>
      <div class="btn-row">
        <a class="btn btn-gold" href="enquiry.html">Make a fuel enquiry</a>
      </div>
    </section>
    </div>
  </main>"""
