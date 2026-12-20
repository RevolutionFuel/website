"""Yacht bunkering checklist (bunkering-checklist/): a web page a crew can tick through on screen or print,
and a PDF made from the same page by tools/policy-pdf/make.mjs (run it after changing the checklist; the PDF
is committed). Written for Revolution Fuel, 20 Dec 2026, from the steps in the guide's chapters 8 and 9.

Each list item is one check. Keep items short enough to read at the manifold, and keep the wording our own."""

from html import escape

PDF = "revolution-fuel-yacht-bunkering-checklist.pdf"
BDN = "yacht-bunker-delivery-note.pdf"      # the fill-in page printed empty by tools/policy-pdf/make.mjs
VERSION = "Version 1.0, December 2026"


def checks(items):
    return "\n".join(f'          <li><label><input type="checkbox"><span>{t}</span></label></li>' for t in items)


def group(title, items):
    return f"""        <div class="cl-group">
          <h3>{title}</h3>
          <ul class="cl-list">
{checks(items)}
          </ul>
        </div>"""


def field(label, wide=False):
    cls = {True: " wide", "two": " two"}.get(wide, "")
    return f'<label class="cl-field{cls}"><span>{label}</span><input type="text" aria-label="{escape(label)}"></label>'


def rows(n, cols):
    cell = '<td><input type="text" aria-label="{}"></td>'
    return "\n".join("            <tr>" + "".join(cell.format(escape(c)) for c in cols) + "</tr>" for _ in range(n))


ORDER = [
    "Fuel grade and specification stated on the order (for example ISO&nbsp;8217 DMA marine gas oil, or EN&nbsp;590 diesel), not just &ldquo;diesel&rdquo;",
    "Quantity and unit stated (litres, cubic metres or metric tonnes), with the delivery window, berth or anchorage",
    "The yacht&rsquo;s own limits stated where they differ from the grade: minimum flash point (60&nbsp;&deg;C for fuel used on board), maximum FAME, sulphur, density",
    "Delivery method confirmed (road tanker, barge or pipeline), with the number of tankers and permission for them on the quay",
    "Connection agreed: type and size at the yacht&rsquo;s manifold (often a 2-inch Camlock) and hose length needed",
    "How the quantity will be measured agreed (meter, tanker compartments or barge tank readings), and which documents come with the delivery",
    "Whether a bunker delivery note (BDN) and MARPOL sample are required, and how many commercial samples will be taken",
    "Marina or port authority told, and any local permit or notice arranged",
]

BEFORE = [
    ("People and communication", [
        "Toolbox talk held and risk assessment done; everyone involved knows the yacht&rsquo;s bunkering procedure and their own task",
        "Enough crew: one person at the manifold throughout, one taking tank readings, and one able to stop the transfer",
        "Communications tested between the bunker station, engine room and delivery operator, on the radio channel noted in the plan",
        "Stop signal and emergency stop procedure agreed with the delivery operator, in a language both understand",
    ]),
    ("Signals, permits and safety", [
        "Bunkering signals shown: flag &ldquo;B&rdquo; by day, all-round red light at night",
        "Port and marina rules followed; any required notice given",
        "Hot work stopped, no smoking and no naked lights at the bunker station; signs in place",
        "Fire extinguisher at the bunker station; deck lighting on after dark",
    ]),
    ("Tanks and pipework", [
        "Every fuel tank sounded or gauged and recorded on the plan, including tanks not being filled",
        "Tank gauges and high-level alarms working; overflow tank empty and its alarm tested",
        "Valves set to the bunkering plan and checked by a second person; vents clear",
    ]),
    ("Spill prevention", [
        "Scuppers plugged; drip tray at the manifold empty with its drain closed",
        "Spill kit (SOPEP equipment) ready at the manifold",
        "Water around the yacht checked and clear of oil before starting (a photo is useful)",
    ]),
    ("Delivery equipment", [
        "Tanker parked in a safe position with its wheels chocked, or barge securely moored alongside, with safe access to the barge where needed",
        "Hoses in good condition, long enough and supported, with no kinks or strain on the connection",
        "Connection made and tight; manifold connections not in use closed and blanked",
        "Meter reading recorded before starting (or tanker compartments seen full); meter seals intact",
    ]),
    ("Documents and samples", [
        "Certificate of quality or product specification received and matched against the order: grade, flash point, density, sulphur",
        "Safety data sheet (SDS) for the fuel received",
        "Drip sampler fitted at the yacht&rsquo;s manifold for continuous sampling; sample bottles, labels and seals ready",
    ]),
]

DURING = [
    "Start at the agreed low rate",
    "Confirm from tank readings that fuel is going into the intended tank before raising the rate",
    "Watch the hose, connection, vents and sounding pipes for leaks",
    "Keep within the agreed maximum rate and pressure; with several tankers, the limit applies to their combined flow",
    "Take tank readings at regular intervals and compare them with the plan and any remote gauges",
    "Watch the tanks that are not being filled: a rising level means a valve is passing",
    "Look for signs of air being pumped with the fuel (&ldquo;cappuccino&rdquo; bunkers): foam in the sample, surging meter readings or gurgling in the line",
    "Tell the delivery operator before every tank change; open the next tank before closing the full one",
    "Slow the rate in good time before topping off each tank",
    "Give the delivery operator early warning to stop, leaving room in the last tank to drain the hose",
    "Stop at once if there is a leak, a loss of communication or an unexpected tank level, and find the cause before restarting",
]

AFTER = [
    ("Completing the transfer", [
        "Hose drained into the yacht&rsquo;s tank as agreed; manifold valves closed and blanked",
        "Final tank readings and fuel temperature recorded",
        "Quantity agreed with the delivery operator before the hose is disconnected: meter or tanker tickets, or barge tank readings, compared on the same basis (for example both at 15&nbsp;&deg;C)",
        "Hose disconnected only with the chief engineer&rsquo;s agreement, once the paperwork is done",
    ]),
    ("Samples and documents", [
        "Samples taken from the continuous drip sample, sealed in front of both parties, labelled, and seal numbers recorded",
        "MARPOL sample (where required) kept on board until the fuel is substantially used up, and for at least 12 months",
        "BDN checked against the order and the delivery: product, quantity, density at 15&nbsp;&deg;C, sulphur, and flash point (or a statement that it is 70&nbsp;&deg;C or above); signed by the supplier&rsquo;s representative. If the supplier has no BDN form, use a blank one (a template is on the web page)",
        "BDN and delivery tickets kept on board (a BDN for at least three years); photos taken of meter readings and documents",
        "Any shortfall or doubt about quality noted on the documents before signing, and Revolution Fuel told straight away",
    ]),
    ("Closing up", [
        "Scuppers unplugged; spill kit and fire equipment stowed",
        "Bunkering signals taken down; crew told that bunkering is finished",
        "Oil record book (where carried), deck and engine logs completed",
    ]),
]

NOTES = [
    "<strong>Stop the transfer whenever in doubt.</strong> A stop costs minutes; a spill costs far more.",
    "The chief engineer (or the officer in charge of bunkering) is responsible for the bunkering plan, communications and the emergency stop.",
    "Include every fuel tank in the plan, not only those being filled, so the crew can react if anything changes.",
    "Leave room in each tank for the fuel to expand as it warms and for draining the hose: fill no tank beyond the limit in the yacht&rsquo;s procedures.",
    "This checklist supports, and does not replace, the yacht&rsquo;s own procedures and the requirements of its flag state, the port and the delivery operator.",
]


def body():
    P = "../"
    notes = "\n".join(f"          <li>{n}</li>" for n in NOTES)
    before = "\n".join(group(t, i) for t, i in BEFORE)
    after = "\n".join(group(t, i) for t, i in AFTER)
    plan_cols = ["Tank", "Fuel grade", "Capacity", "Before", "To load", "Planned final", "% full"]
    rec_cols = ["Delivery / ticket", "Meter or tank reading before", "Reading after", "Quantity delivered"]
    return f"""  <main id="main" tabindex="-1" class="checklist-page">
    <section class="hero">
      <p class="kicker"><a href="{P}guide/08-yacht-bunkering-procedures-and-best-practices/">Yacht Fuel Guide</a></p>
      <h1>Yacht fuel bunkering delivery checklist</h1>
      <p>A step-by-step checklist for the crew, from placing the order to signing for the fuel. Tick it through on screen, or print it for the bunker station.</p>
    </section>

    <section class="prose cl-intro">
      <div class="btn-row">
        <a class="btn btn-gold" href="{PDF}" download>Download the blank PDF</a>
        <button type="button" class="btn btn-outline" data-print>Print this page</button>
      </div>
      <p class="hint"><strong>No bunker delivery note from the supplier?</strong> Use our <a href="{P}yacht-bunker-delivery-note/">yacht bunker delivery note</a>, with every item MARPOL Annex VI requires. Print the blank form, or fill it in on screen and save it as a PDF, for the supplier&rsquo;s representative to complete and sign.</p>
      <p class="hint">Tick it through on screen, then use <strong>Save or share as PDF</strong> at the end to keep a copy or send it from your own email. Ticks and notes are not saved when you leave the page. The steps behind each check are explained in the guide: <a href="{P}guide/08-yacht-bunkering-procedures-and-best-practices/">bunkering procedures</a> and <a href="{P}guide/09-bunkering-disputes-fuel-quality-and-quantity-claims/">bunkering disputes</a>.</p>
    </section>

    <article class="cl-sheet" aria-labelledby="cl-title">
      <header class="cl-head">
        <img src="{P}brand/02_Vector_logo_set_rebuilt/RevolutionFuel_lockup-horizontal_purple.svg" alt="Revolution Fuel" width="177" height="48">
        <div>
          <h2 id="cl-title">Yacht fuel bunkering delivery checklist</h2>
          <p>{VERSION}</p>
        </div>
      </header>

      <div class="cl-fields">
        {field("Yacht name")}
        {field("IMO or official number")}
        {field("Date")}
        {field("Port and berth or anchorage", "two")}
        {field("Delivery method (tanker, barge, pipeline)")}
        {field("Fuel grade ordered")}
        {field("Quantity ordered (with unit)")}
        {field("Officer in charge of bunkering")}
      </div>

      <section class="cl-sec cl-notes">
        <h2>Key points</h2>
        <ol>
{notes}
        </ol>
      </section>

      <section class="cl-sec">
        <h2><span>1</span> When ordering</h2>
        <ul class="cl-list">
{checks(ORDER)}
        </ul>
      </section>

      <section class="cl-sec cl-plan">
        <h2><span>2</span> Bunkering plan</h2>
        <fieldset class="cl-unit"><legend>Unit used in the table:</legend>
          <label><input type="radio" name="cl-unit" value="litres"> litres</label>
          <label><input type="radio" name="cl-unit" value="m³"> m&sup3;</label>
          <label><input type="radio" name="cl-unit" value="tonnes"> tonnes</label>
        </fieldset>
        <div class="cl-table-wrap">
          <table class="cl-table">
            <thead><tr><th>Fill order and tank</th><th>Fuel grade</th><th>Capacity (safe fill)</th><th>On board before</th><th>To load</th><th>Planned final</th><th>% full after</th></tr></thead>
            <tbody>
{rows(7, plan_cols)}
            </tbody>
          </table>
        </div>
        <div class="cl-fields cl-rates">
          {field("Starting rate")}
          {field("Maximum rate")}
          {field("Topping-off rate")}
          {field("Maximum pressure")}
          {field("Total to load")}
          {field("Radio channel")}
        </div>
        {field("Notes: crew positions, valve line-up, special instructions", True)}
      </section>

      <section class="cl-sec">
        <h2><span>3</span> Before transfer</h2>
{before}
      </section>

      <section class="cl-sec">
        <h2><span>4</span> During transfer</h2>
        <ul class="cl-list">
{checks(DURING)}
        </ul>
      </section>

      <section class="cl-sec">
        <h2><span>5</span> After transfer</h2>
{after}
      </section>

      <section class="cl-sec cl-record">
        <h2><span>6</span> Quantity and samples</h2>
        <div class="cl-table-wrap">
          <table class="cl-table">
            <thead><tr><th>Delivery, tanker or ticket</th><th>Meter or tank reading before</th><th>Reading after</th><th>Quantity delivered</th></tr></thead>
            <tbody>
{rows(4, rec_cols)}
            </tbody>
          </table>
        </div>
        <div class="cl-fields">
          {field("Total by the yacht&rsquo;s tank readings")}
          {field("Total on the BDN or delivery note")}
          {field("Difference, and how it was agreed", True)}
          {field("BDN or delivery note number")}
          {field("Fuel temperature at delivery")}
          {field("MARPOL sample seal number")}
          {field("Supplier&rsquo;s sample seal number")}
          {field("Yacht&rsquo;s sample seal number")}
          {field("Other samples and seal numbers")}
        </div>
      </section>

      <section class="cl-sec cl-sign">
        <h2><span>7</span> Sign-off</h2>
        <table class="cl-table">
          <thead><tr><th>Role</th><th>Name</th><th>Signature</th><th>Time</th></tr></thead>
          <tbody>
            <tr><th scope="row">Master</th><td><input type="text" aria-label="Master's name"></td><td></td><td><input type="text" aria-label="Time"></td></tr>
            <tr><th scope="row">Chief engineer</th><td><input type="text" aria-label="Chief engineer's name"></td><td></td><td><input type="text" aria-label="Time"></td></tr>
            <tr><th scope="row">Delivery operator</th><td><input type="text" aria-label="Delivery operator's name"></td><td></td><td><input type="text" aria-label="Time"></td></tr>
          </tbody>
        </table>
      </section>

      <section class="cl-save" aria-labelledby="cl-save-h">
        <h2 id="cl-save-h">Finished? Keep a copy</h2>
        <p>Make a PDF of the completed checklist, with your ticks and notes. On a phone or tablet it opens your share menu, so you can email it, message it or save it to Files; on a computer it downloads. The PDF is made on your device: nothing is sent to us.</p>
        <div class="btn-row">
          <button type="button" class="btn btn-gold" data-save-pdf>Save or share as PDF</button>
          <button type="button" class="btn btn-outline" data-print>Print</button>
        </div>
        <p class="cl-save-status" role="status" aria-live="polite"></p>
      </section>

      <footer class="cl-foot">
        <p><strong>Revolution Fuel, 24 hours a day:</strong> +44 20 7383 7072 &middot; fuel@revolutionfuel.com &middot; www.revolutionfuel.com</p>
        <p>General guidance only. Follow the yacht&rsquo;s own procedures and the requirements of its flag state, the port and the delivery operator. Revolution Fuel (Marine) Limited, registered in England and Wales, company number 10142387. Registered office: Silverstream House, 45 Fitzroy Street, London W1T&nbsp;6EB, United Kingdom.</p>
      </footer>
    </article>
  </main>"""


def bdn_body():
    P = "../"
    return f"""  <main id="main" tabindex="-1">
    <section class="hero">
      <p class="kicker"><a href="{P}bunkering-checklist/">Bunkering checklist</a></p>
      <h1>Yacht bunker delivery note</h1>
      <p>A free, blank yacht bunker delivery note with every item MARPOL Annex VI requires, for when the supplier has no form of its own.</p>
    </section>

    <section class="prose bdn-intro">
      <div class="btn-row">
        <a class="btn btn-gold" href="{P}bunkering-checklist/{BDN}" download>Download the blank form (PDF)</a>
        <a class="btn btn-outline" href="#bdn-fill">Fill it in on screen</a>
      </div>
      <p class="hint">One A4 page, with no branding, so any supplier can use it. Print the blank form before the delivery, or fill it in on screen below and save it as a PDF, for the supplier&rsquo;s representative to check and sign.</p>
      <p class="hint">New to BDNs? Read <a href="{P}what-is-a-bunker-delivery-note/">what a bunker delivery note is</a>: what MARPOL requires it to show, how long to keep it, and what to check before signing.</p>
    </section>

    <section class="bdn-wrap" id="bdn-fill" aria-labelledby="bdn-title">
      <p class="bdn-note">Fill in on screen, then save, share or print. What you type stays on this device and is not sent to us.</p>
      <form class="bdn-sheet">
        <div class="bdn-head">
          <h2 id="bdn-title">Yacht bunker delivery note</h2>
          <p><strong>MARPOL Annex VI, regulation 18.5 and appendix V</strong><br>As amended, including flash point from 1 May 2024</p>
        </div>
        <p class="bdn-lead">To be completed and signed by the fuel oil supplier&rsquo;s representative.</p>

        <section class="bdn-sec">
          <h3>Ship, port and supplier</h3>
          <div class="bdn-fields">
            <label class="bdn-f two"><span><i class="bdn-n">1</i>Name and IMO number of receiving ship</span><input type="text" name="ship"></label>
            <label class="bdn-f"><span><i class="bdn-n">2</i>Port</span><input type="text" name="port"></label>
            <label class="bdn-f"><span><i class="bdn-n">3</i>Date of commencement of bunkering</span><input type="text" name="date"></label>
            <label class="bdn-f two"><span><i class="bdn-n">4</i>Name, address and telephone number of marine fuel oil supplier</span><textarea name="supplier" rows="3"></textarea></label>
          </div>
        </section>

        <section class="bdn-sec">
          <h3>Fuel delivered</h3>
          <div class="bdn-table-wrap">
          <table class="bdn-table">
            <thead><tr>
              <th><i class="bdn-n">5</i>Product name(s)</th>
              <th><i class="bdn-n">6</i>Quantity<label class="bdn-unit">Unit: <input type="text" name="unit" aria-label="Unit of quantity"></label></th>
              <th><i class="bdn-n">7</i>Density at 15&nbsp;&deg;C (kg/m&sup3;)<small>Tested to ISO&nbsp;3675 or ISO&nbsp;12185</small></th>
              <th><i class="bdn-n">8</i>Sulphur content (% m/m)<small>Tested to ISO&nbsp;8754</small></th>
              <th><i class="bdn-n">9</i>Flash point (&deg;C)<small>Or state &ldquo;&ge;&nbsp;70&nbsp;&deg;C&rdquo;</small><small>Tested to ISO&nbsp;2719</small></th>
            </tr></thead>
            <tbody>
            <tr><td><input type="text" aria-label="Product name, line 1"></td><td><input type="text" aria-label="Quantity, line 1"></td><td><input type="text" aria-label="Density at 15 °C, line 1"></td><td><input type="text" aria-label="Sulphur content, line 1"></td><td><input type="text" aria-label="Flash point, line 1"></td></tr>
            <tr><td><input type="text" aria-label="Product name, line 2"></td><td><input type="text" aria-label="Quantity, line 2"></td><td><input type="text" aria-label="Density at 15 °C, line 2"></td><td><input type="text" aria-label="Sulphur content, line 2"></td><td><input type="text" aria-label="Flash point, line 2"></td></tr>
            <tr><td><input type="text" aria-label="Product name, line 3"></td><td><input type="text" aria-label="Quantity, line 3"></td><td><input type="text" aria-label="Density at 15 °C, line 3"></td><td><input type="text" aria-label="Sulphur content, line 3"></td><td><input type="text" aria-label="Flash point, line 3"></td></tr>
            <tr><td><input type="text" aria-label="Product name, line 4"></td><td><input type="text" aria-label="Quantity, line 4"></td><td><input type="text" aria-label="Density at 15 °C, line 4"></td><td><input type="text" aria-label="Sulphur content, line 4"></td><td><input type="text" aria-label="Flash point, line 4"></td></tr>
            <tr><td><input type="text" aria-label="Product name, line 5"></td><td><input type="text" aria-label="Quantity, line 5"></td><td><input type="text" aria-label="Density at 15 °C, line 5"></td><td><input type="text" aria-label="Sulphur content, line 5"></td><td><input type="text" aria-label="Flash point, line 5"></td></tr>
            <tr><td><input type="text" aria-label="Product name, line 6"></td><td><input type="text" aria-label="Quantity, line 6"></td><td><input type="text" aria-label="Density at 15 °C, line 6"></td><td><input type="text" aria-label="Sulphur content, line 6"></td><td><input type="text" aria-label="Flash point, line 6"></td></tr>
            </tbody>
          </table>
          </div>
        </section>

        <section class="bdn-sec bdn-decl">
          <h3><i class="bdn-n">10</i>Declaration by the fuel oil supplier&rsquo;s representative</h3>
          <p>I certify that the fuel oil supplied is in conformity with regulation 18.3 of MARPOL Annex VI and that its sulphur content does not exceed (mark the applicable box with a cross):</p>
          <ul class="bdn-ticks">
            <li><label class="bdn-tick"><input type="checkbox" name="d1"><span>the limit value given by regulation 14.1 of MARPOL Annex VI;</span></label></li>
            <li><label class="bdn-tick"><input type="checkbox" name="d2"><span>the limit value given by regulation 14.4 of MARPOL Annex VI; or</span></label></li>
            <li><label class="bdn-tick"><input type="checkbox" name="d3"><span>the purchaser&rsquo;s specified limit value of <input type="text" name="limit" class="bdn-limit" aria-label="Purchaser's specified limit value"> (% m/m), completed by the supplier&rsquo;s representative on the basis of the purchaser&rsquo;s notification that the fuel oil is intended to be used:</span></label></li>
            <li><label class="bdn-tick sub"><input type="checkbox" name="d3a"><span>in combination with an equivalent means of compliance in accordance with regulation 4 of MARPOL Annex VI; or</span></label></li>
            <li><label class="bdn-tick sub"><input type="checkbox" name="d3b"><span>under a relevant exemption for a ship to conduct trials for sulphur oxides emission reduction and control technology research in accordance with regulation 3.2 of MARPOL Annex VI.</span></label></li>
          </ul>
          <div class="bdn-sign">
            <label class="bdn-f bdn-s-name"><span>Supplier&rsquo;s representative: name</span><input type="text" name="rep"></label>
            <label class="bdn-f bdn-s-date"><span>Date</span><input type="text" name="signed"></label>
            <div class="bdn-s-sig"><span class="bdn-label">Signature</span><canvas class="bdn-pad" width="600" height="150" aria-label="Signature: sign with a finger, pen or mouse"></canvas><button type="button" class="bdn-clear">Clear</button></div>
            <div class="bdn-s-stamp"><span class="bdn-label">Supplier&rsquo;s stamp</span><div></div></div>
          </div>
        </section>

        <p class="bdn-foot"><strong>Regulation 18:</strong> keep this note on board for three years after delivery. Keep the MARPOL delivered sample, sealed and signed by the supplier&rsquo;s representative and the officer in charge of bunkering, until the fuel is substantially consumed, and for at least 12 months.</p>
      </form>
      <div class="cl-save bdn-save">
        <div class="btn-row">
          <button type="button" class="btn btn-gold" data-bdn-pdf>Save or share as PDF</button>
          <button type="button" class="btn btn-outline" data-print>Print</button>
          <button type="button" class="btn btn-outline" data-bdn-reset>Clear the form</button>
        </div>
        <p class="cl-save-status" role="status" aria-live="polite"></p>
      </div>
    </section>
  </main>"""


def bdn_info_body():
    """What a bunker delivery note is (20 Dec 2026, split from the template page at John's request)."""
    P = "../"
    items = [
        "Name and IMO number of the receiving ship",
        "Port",
        "Date bunkering began",
        "Name, address and telephone number of the marine fuel oil supplier",
        "Product name(s)",
        "Quantity in metric tonnes",
        "Density at 15&nbsp;&deg;C in kg/m&sup3; (tested to ISO&nbsp;3675 or ISO&nbsp;12185)",
        "Sulphur content in % m/m (tested to ISO&nbsp;8754)",
        "Flash point in &deg;C, or a statement that it was measured at or above 70&nbsp;&deg;C (required since 1 May 2024)",
        "A declaration, signed and certified by the supplier&rsquo;s representative, that the fuel meets regulation 18.3 and does not exceed the applicable sulphur limit: the global limit (regulation 14.1), the emission control area limit (regulation 14.4) or the purchaser&rsquo;s specified limit",
    ]
    lis = "\n".join(f"        <li>{i}</li>" for i in items)
    return f"""  <main id="main" tabindex="-1">
    <section class="hero">
      <p class="kicker"><a href="{P}bunkering-checklist/">Bunkering checklist</a></p>
      <h1>What is a bunker delivery note (BDN)?</h1>
      <p>The supplier&rsquo;s signed record of the fuel delivered to a yacht: what MARPOL Annex VI requires it to show, how long to keep it, and what to check before signing.</p>
    </section>

    <section class="prose bdn-intro">
      <div class="btn-row">
        <a class="btn btn-gold" href="{P}yacht-bunker-delivery-note/">Free yacht bunker delivery note</a>
      </div>
      <p class="hint">No BDN from the supplier? Our <a href="{P}yacht-bunker-delivery-note/">yacht bunker delivery note</a> has every item MARPOL requires. Print the blank form, or fill it in on screen and save it as a PDF, for the supplier&rsquo;s representative to complete and sign.</p>
    </section>

    <section class="prose">

      <h2>The basics</h2>
      <p>The bunker delivery note (BDN) is the supplier&rsquo;s signed record of the fuel delivered to a vessel. MARPOL Annex VI, regulation 18, requires one for every delivery of fuel for combustion to ships of 400 gross tonnage and above, and a flag state may apply the rule to smaller yachts. It is the document a port state inspector asks to see, and the starting point for any quality or quantity claim.</p>

      <h2>What it must contain</h2>
      <p>Appendix V of MARPOL Annex VI lists the information every BDN must include. Our <a href="{P}yacht-bunker-delivery-note/">free template</a> has a box for each:</p>
      <ol>
{lis}
      </ol>
      <p>The template&rsquo;s quantity column has a space for the unit, as deliveries are often measured in litres or cubic metres. MARPOL asks for the quantity in metric tonnes, which can be worked out from the volume and the density at 15&nbsp;&deg;C.</p>

      <h2>Keeping it, and the sample</h2>
      <p>Keep the BDN on board for three years after the delivery. Where a MARPOL delivered sample is taken, it is sealed and signed by the supplier&rsquo;s representative and the officer in charge of bunkering, and kept on board until the fuel is substantially used up, and for at least 12 months. Record the sample&rsquo;s seal number on the BDN.</p>

      <h2>Before signing</h2>
      <p>Check the BDN against the order and the delivery: the product and grade, the quantity agreed from the meter, tanker tickets or tank readings, and the density, sulphur and flash point. Note any shortfall or doubt about quality on the documents before signing. Our <a href="{P}bunkering-checklist/">bunkering delivery checklist</a> takes the crew through every step, and the <a href="{P}guide/08-yacht-bunkering-procedures-and-best-practices/#84-sampling-and-documentation">Yacht Fuel Guide</a> explains sampling and documents in more detail.</p>
      <p>Fuel delivered by Revolution Fuel comes with the supplier&rsquo;s own delivery documents. If anything is missing on the day, call our desk on <a href="tel:+442073837072">+44 20 7383 7072</a>.</p>
    </section>
  </main>"""


def pages():
    return {"bunkering-checklist/index.html": dict(
        current="Bunkering checklist",
        title="Yacht Fuel Bunkering Delivery Checklist (Free PDF) | Revolution Fuel",
        desc="A free yacht fuel bunkering delivery checklist for crews: ordering, the bunkering plan, checks before, during and after transfer, samples, the BDN and sign-off. Plus a blank MARPOL bunker delivery note template.",
        body=body(),
        script="assets/js/checklist.js",
    ), "yacht-bunker-delivery-note/index.html": dict(
        current="Bunkering checklist",
        title="Yacht Bunker Delivery Note (Free MARPOL BDN Template PDF) | Revolution Fuel",
        desc="A free yacht bunker delivery note with every item MARPOL Annex VI appendix V requires, including flash point. Download the blank A4 form, or fill it in on screen and save it as a PDF.",
        body=bdn_body(),
        script="assets/js/bdn.js",
    ), "what-is-a-bunker-delivery-note/index.html": dict(
        current="Bunkering checklist",
        title="What Is a Bunker Delivery Note (BDN)? MARPOL Rules for Yachts | Revolution Fuel",
        desc="What a bunker delivery note (BDN) is, the information MARPOL Annex VI appendix V requires on it (including flash point since 2024), how long to keep it and the sample, and what to check before signing.",
        body=bdn_info_body(),
    )}
