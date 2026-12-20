"""Yacht bunkering checklist (bunkering-checklist/): a web page a crew can tick through on screen or print,
and a PDF made from the same page by tools/policy-pdf/make.mjs (run it after changing the checklist; the PDF
is committed). Written for Revolution Fuel, 20 Dec 2026, from the steps in the guide's chapters 8 and 9.

Each list item is one check. Keep items short enough to read at the manifold, and keep the wording our own."""

from html import escape

PDF = "revolution-fuel-yacht-bunkering-checklist.pdf"
BDN = "bunker-delivery-note-template.pdf"      # tools/bdn-template/bdn.html, printed by tools/policy-pdf/make.mjs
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
        <a class="btn btn-gold" href="{PDF}" download>Download the PDF</a>
        <button type="button" class="btn btn-outline" data-print>Print this page</button>
      </div>
      <p class="hint"><strong>No bunker delivery note from the supplier?</strong> Download our <a href="{BDN}" download>blank bunker delivery note</a> (one A4 page, unbranded), with every item MARPOL Annex VI requires, for the supplier&rsquo;s representative to complete and sign.</p>
      <p class="hint">Ticks and notes made on screen print with the page, but they are not saved when you leave it. The steps behind each check are explained in the guide: <a href="{P}guide/08-yacht-bunkering-procedures-and-best-practices/">bunkering procedures</a> and <a href="{P}guide/09-bunkering-disputes-fuel-quality-and-quantity-claims/">bunkering disputes</a>.</p>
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
        <p class="cl-unit">Unit for the table (circle one): &nbsp;litres &nbsp;&middot;&nbsp; m&sup3; &nbsp;&middot;&nbsp; tonnes</p>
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

      <footer class="cl-foot">
        <p><strong>Revolution Fuel, 24 hours a day:</strong> +44 20 7383 7072 &middot; fuel@revolutionfuel.com &middot; www.revolutionfuel.com</p>
        <p>General guidance only. Follow the yacht&rsquo;s own procedures and the requirements of its flag state, the port and the delivery operator. Revolution Fuel (Marine) Limited, registered in England and Wales, company number 10142387. Registered office: Silverstream House, 45 Fitzroy Street, London W1T&nbsp;6EB, United Kingdom.</p>
      </footer>
    </article>
  </main>"""


def pages():
    return {"bunkering-checklist/index.html": dict(
        current="Bunkering checklist",
        title="Yacht Fuel Bunkering Delivery Checklist (Free PDF) | Revolution Fuel",
        desc="A free yacht fuel bunkering delivery checklist for crews: ordering, the bunkering plan, checks before, during and after transfer, samples, the BDN and sign-off. Plus a blank MARPOL bunker delivery note template.",
        body=body(),
        script="assets/js/checklist.js",
    )}
