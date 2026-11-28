"""Fuel specification data and page builders.

One set of figures feeds the comparison table (tools/fuel-specifications.html)
and the three grade pages, so they can never disagree. Values are HTML.
Summarised from EN 590:2025, ISO 8217:2024 and ASTM D975; check against the
official standards before relying on them.
"""

GRADES = {
    "ago": dict(
        short="AGO", name="AGO EN 590", standard="EN&nbsp;590:2025",
        file="ago-en590-specifications.html",
        title="AGO EN 590 Specifications: Diesel Limits for Superyachts | Revolution Fuel",
        desc="EN 590 diesel (AGO) specification limits for superyachts: sulphur 10 mg/kg, density, cetane, flash point, lubricity, FAME and cold flow, with what to check before bunkering.",
        h1="AGO EN&nbsp;590 specifications",
        intro="""<p><strong>AGO EN&nbsp;590</strong> is automotive gas oil, or road diesel, supplied to EN&nbsp;590, the European standard for diesel fuel. Many superyachts in Europe take EN&nbsp;590 for its 10&nbsp;mg/kg (10&nbsp;ppm) sulphur limit and high cetane number, and at some EU ports it is the only duty-paid diesel available. The current edition is EN&nbsp;590:2025.</p>
    <p>The table below summarises the main EN&nbsp;590 diesel specification limits, followed by the points a captain or chief engineer should check when EN&nbsp;590 is supplied to a yacht.</p>""",
        checks="""<li><strong>Flash point:</strong> EN&nbsp;590 only requires a flash point above 55&nbsp;&deg;C. Where the 60&nbsp;&deg;C SOLAS minimum applies, get the supplier&rsquo;s written confirmation before bunkering that the delivery meets it.</li>
      <li><strong>FAME (biodiesel):</strong> EN&nbsp;590 allows up to 7% FAME, so the diesel may already be a biodiesel blend. Ask for the FAME content if the engine manufacturer limits it or the fuel will stand in the tanks for a long time.</li>
      <li><strong>Cold flow:</strong> EN&nbsp;590 is supplied in seasonal grades. Summer-grade fuel taken in the Mediterranean may not suit a winter passage in northern Europe, so check the grade against the temperatures expected on board.</li>
      <li><strong>Marine use:</strong> EN&nbsp;590 is an automotive standard. Check it against the engine manufacturer&rsquo;s approved fuels, alongside MGO and ULSD.</li>""",
        guide="02-types-of-yacht-fuel-conventional-alternative-and-emerging-fuels.html#212-automotive-gas-oil-ago-en590",
    ),
    "mgo": dict(
        short="MGO", name="MGO (ISO 8217 DMA)", standard="ISO&nbsp;8217:2024 DMA",
        file="mgo-specifications.html",
        title="MGO Specifications: ISO 8217 DMA Marine Gas Oil Limits | Revolution Fuel",
        desc="Marine gas oil (MGO) specifications to ISO 8217:2024 grade DMA: viscosity, density, flash point 60 °C, cetane index, sulphur, lubricity and FAME, with what to check for a superyacht.",
        h1="MGO specifications (ISO&nbsp;8217 DMA)",
        intro="""<p><strong>Marine gas oil (MGO)</strong> is the distillate marine fuel many superyachts take for their main engines and generators. Suppliers usually quote MGO to grade <strong>DMA</strong> of ISO&nbsp;8217, the international standard for marine fuels; the current edition is ISO&nbsp;8217:2024. MGO ordered with a maximum of 0.10% sulphur is often called <strong>LSMGO</strong> (low-sulphur marine gas oil), which meets the limit in emission control areas such as the Mediterranean, the North Sea and the Baltic.</p>
    <p>The table below summarises the main ISO&nbsp;8217 DMA specification limits for MGO, followed by the points to check when ordering MGO for a yacht.</p>""",
        checks="""<li><strong>Sulphur:</strong> ISO&nbsp;8217 leaves sulphur to statutory limits and the buyer, so state the maximum the yacht needs on the order, usually 0.10% for LSMGO.</li>
      <li><strong>Grade and edition:</strong> specify the grade (for example ISO&nbsp;8217:2024 DMA) rather than just &ldquo;MGO&rdquo;. If a supplier offers MDO in place of MGO, ask for the grade and product data before agreeing, as its viscosity and other limits can differ.</li>
      <li><strong>Lubricity:</strong> DMA is guaranteed to 520&nbsp;&micro;m. If an engine requires 460&nbsp;&micro;m, ask for confirmation that the delivery will meet the tighter limit.</li>
      <li><strong>FAME:</strong> DM grades allow only trace FAME. Bio-distillate DF grades such as DFA may contain any proportion, so check which grade is quoted.</li>
      <li><strong>Flash point:</strong> DMA&rsquo;s 60&nbsp;&deg;C minimum matches the SOLAS requirement.</li>""",
        guide="02-types-of-yacht-fuel-conventional-alternative-and-emerging-fuels.html#211-marine-gas-oil-mgo",
    ),
    "ulsd": dict(
        short="ULSD", name="ULSD (ASTM D975)", standard="ASTM&nbsp;D975 No.&nbsp;2-D&nbsp;S15",
        file="ulsd-specifications.html",
        title="ULSD Specifications: ASTM D975 No. 2-D S15 Diesel Limits | Revolution Fuel",
        desc="Ultra-low sulphur diesel (ULSD) specifications to ASTM D975 No. 2-D S15: 15 ppm sulphur, flash point, viscosity, cetane, lubricity and biodiesel, with what to check for a superyacht.",
        h1="ULSD specifications (ASTM&nbsp;D975 No.&nbsp;2-D&nbsp;S15)",
        intro="""<p><strong>Ultra-low sulphur diesel (ULSD)</strong> is the diesel most often offered to yachts in the United States, the Caribbean and much of the Americas. It is usually supplied to grade <strong>No.&nbsp;2-D&nbsp;S15</strong> of ASTM&nbsp;D975, the US standard for diesel fuel oils, with a maximum of 15&nbsp;ppm sulphur.</p>
    <p>The table below summarises the main ASTM&nbsp;D975 No.&nbsp;2-D&nbsp;S15 specification limits for ULSD, followed by the points to check when ULSD is supplied to a yacht.</p>""",
        checks="""<li><strong>Flash point:</strong> D975 only requires 52&nbsp;&deg;C (125&nbsp;&deg;F). Where the yacht needs 60&nbsp;&deg;C (140&nbsp;&deg;F), specify it when ordering and get written confirmation before bunkering. A typical value above 60&nbsp;&deg;C on a data sheet is not a guarantee.</li>
      <li><strong>Lubricity:</strong> D975 allows a wear scar of up to 520&nbsp;&micro;m, against 460&nbsp;&micro;m under EN&nbsp;590. If an engine requires 460&nbsp;&micro;m, ask for confirmation that the delivery will meet it.</li>
      <li><strong>Biodiesel:</strong> D975 allows up to 5% biodiesel without separate labelling, so ULSD can contain FAME. Ask for the content if the engine manufacturer limits it.</li>
      <li><strong>Cold flow:</strong> cloud point is agreed between buyer and seller, so check it for a passage into colder waters.</li>
      <li><strong>Moving from EN&nbsp;590:</strong> a yacht used to AGO EN&nbsp;590 can often take ULSD, but the two standards differ, so check the grade offered against the engine approvals.</li>""",
        guide="02-types-of-yacht-fuel-conventional-alternative-and-emerging-fuels.html#213-ultra-low-sulphur-diesel-ulsd",
    ),
}
ORDER = ["ago", "mgo", "ulsd"]

NOTES = {
    "sulphur": "ISO&nbsp;8217 leaves sulphur to statutory requirements and the buyer. Under MARPOL Annex&nbsp;VI, fuel burned in an emission control area, including the Mediterranean since 1&nbsp;May&nbsp;2025, must not exceed 0.10%, and 0.50% elsewhere. Order MGO with the maximum the yacht needs.",
    "density": "Minimum for temperate summer grades A to C. Winter grades D to F may have a lower minimum.",
    "d975cold": "If a cloud point below &minus;12&nbsp;&deg;C is specified, the minimum flash point is 38&nbsp;&deg;C and the minimum viscosity 1.7&nbsp;mm&sup2;/s.",
    "lubricity": "Applies to fuel with sulphur below 500&nbsp;mg/kg (0.050%).",
    "fame": "DM grades such as DMA allow only trace FAME. Bio-distillate DF grades such as DFA may contain any proportion, which must be reported.",
    "clear": "DMA must be clear and bright. If a sample is not, water and total sediment are tested instead.",
    "flash": "Below the 60&nbsp;&deg;C minimum flash point required by SOLAS. Where it applies, get the supplier&rsquo;s written confirmation that the delivery meets 60&nbsp;&deg;C before bunkering.",
}

# (property, {grade: (value, [note keys])})
ROWS = [
    ("Sulphur, max", {"ago": ("10&nbsp;mg/kg", []), "mgo": ("Statutory limit", ["sulphur"]), "ulsd": ("15&nbsp;mg/kg", [])}),
    ("Density at 15&nbsp;&deg;C", {"ago": ("815.0&ndash;845.0&nbsp;kg/m&sup3;", ["density"]), "mgo": ("890.0&nbsp;kg/m&sup3; max", []), "ulsd": ("Not specified", [])}),
    ("Viscosity at 40&nbsp;&deg;C", {"ago": ("2.000&ndash;4.500&nbsp;mm&sup2;/s", []), "mgo": ("2.000&ndash;6.000&nbsp;mm&sup2;/s", []), "ulsd": ("1.9&ndash;4.1&nbsp;mm&sup2;/s", ["d975cold"])}),
    ("Flash point, min", {"ago": ("Above 55&nbsp;&deg;C", ["flash"]), "mgo": ("60.0&nbsp;&deg;C", []), "ulsd": ("52&nbsp;&deg;C", ["d975cold"])}),
    ("Cetane number, min", {"ago": ("51.0", []), "mgo": ("&ndash;", []), "ulsd": ("40", [])}),
    ("Cetane index, min", {"ago": ("46.0", []), "mgo": ("40.0", []), "ulsd": ("40, or aromatics max 35% vol", [])}),
    ("Lubricity, HFRR wear scar at 60&nbsp;&deg;C, max", {"ago": ("460&nbsp;&micro;m", []), "mgo": ("520&nbsp;&micro;m", ["lubricity"]), "ulsd": ("520&nbsp;&micro;m", [])}),
    ("FAME (biodiesel), max", {"ago": ("7.0% v/v", []), "mgo": ("De minimis", ["fame"]), "ulsd": ("5% vol", [])}),
    ("Water, max", {"ago": ("200&nbsp;mg/kg", []), "mgo": ("Clear and bright", ["clear"]), "ulsd": ("Water and sediment 0.05% vol", [])}),
    ("Contamination / sediment, max", {"ago": ("Total contamination 24&nbsp;mg/kg", []), "mgo": ("Total sediment existent 0.10% mass", ["clear"]), "ulsd": ("Included in water and sediment", [])}),
    ("Ash, max", {"ago": ("0.010% m/m", []), "mgo": ("0.010% mass", []), "ulsd": ("0.01% mass", [])}),
    ("Carbon residue, max", {"ago": ("0.30% m/m (on 10% distillation residue)", []), "mgo": ("0.30% mass (micro method)", []), "ulsd": ("0.35% mass (Ramsbottom, on 10% residue)", [])}),
    ("Oxidation stability, max", {"ago": ("25&nbsp;g/m&sup3;, and min 20&nbsp;h if FAME over 2%", []), "mgo": ("25&nbsp;g/m&sup3;", []), "ulsd": ("&ndash;", [])}),
    ("Cold flow", {"ago": ("CFPP by climate grade, from A (+5&nbsp;&deg;C) to F (&minus;20&nbsp;&deg;C)", []), "mgo": ("Pour point max &minus;6&nbsp;&deg;C (winter), 0&nbsp;&deg;C (summer); cloud point and CFPP reported", []), "ulsd": ("Cloud point agreed between buyer and seller", [])}),
    ("Distillation", {"ago": ("Under 65% recovered at 250&nbsp;&deg;C; at least 85% at 350&nbsp;&deg;C; 95% recovered by 360&nbsp;&deg;C", []), "mgo": ("&ndash;", []), "ulsd": ("90% recovered between 282 and 338&nbsp;&deg;C", [])}),
    ("Copper strip corrosion (3&nbsp;h at 50&nbsp;&deg;C), max", {"ago": ("Class 1", []), "mgo": ("&ndash;", []), "ulsd": ("No. 3", [])}),
    ("Polycyclic aromatic hydrocarbons, max", {"ago": ("8.0% m/m", []), "mgo": ("&ndash;", []), "ulsd": ("&ndash;", [])}),
    ("Acid number, max", {"ago": ("&ndash;", []), "mgo": ("0.5&nbsp;mg&nbsp;KOH/g", []), "ulsd": ("&ndash;", [])}),
    ("Hydrogen sulphide, max", {"ago": ("&ndash;", []), "mgo": ("2.00&nbsp;mg/kg", []), "ulsd": ("&ndash;", [])}),
    ("Electrical conductivity, min", {"ago": ("&ndash;", []), "mgo": ("&ndash;", []), "ulsd": ("25&nbsp;pS/m", [])}),
    ("Manganese, max", {"ago": ("2.0&nbsp;mg/l", []), "mgo": ("&ndash;", []), "ulsd": ("&ndash;", [])}),
]

NOTICE = """<div class="notice" role="note">
      <strong>For guidance only.</strong> These are the limits published in each standard, summarised. They are not a guarantee of what any delivery will contain. A supplier&rsquo;s guaranteed specification can differ from the standard and between editions of it, so check the product data sheet or certificate of quality for every delivery, and confirm any additional limits the yacht needs, such as a 60&nbsp;&deg;C minimum flash point, in writing before bunkering.
    </div>"""

DISCLAIMER = """<p class="disclaimer">Summary prepared from the published requirements of EN&nbsp;590:2025, ISO&nbsp;8217:2024 and ASTM&nbsp;D975, and provided for general information. The standards themselves, and the specification guaranteed by the supplier for each delivery, take precedence.</p>"""


def _numberer(grades, special=None):
    """Number notes in order of first use across the given grades.
    `special` maps (grade, note) to an anchor that replaces the numbered note."""
    special = special or {}
    order = []
    for _, vals in ROWS:
        for g in grades:
            for n in vals[g][1]:
                if (g, n) not in special and n not in order:
                    order.append(n)
    return order


def _cell(g, value, notes, order, special):
    links = []
    for n in notes:
        if (g, n) in special:
            links.append(f'<a class="note-ref" href="#{special[(g, n)]}">(see&nbsp;note)</a>')
        else:
            i = order.index(n) + 1
            links.append(f'<a class="note-ref" href="#note-{i}">(see&nbsp;note&nbsp;{i})</a>')
    return value + ("" if not links else " " + " ".join(links))


def _footnotes(order):
    return '<ol class="footnotes">\n' + "\n".join(
        f'      <li id="note-{i}">{NOTES[n]}</li>' for i, n in enumerate(order, 1)) + "\n    </ol>"


def comparison_page():
    # On the comparison page, AGO's flash point links to the flash point check below the table.
    special = {("ago", "flash"): "note-flash-point"}
    order = _numberer(ORDER, special)
    head = "".join(
        f'<th scope="col"><a href="{GRADES[g]["file"]}">{GRADES[g]["short"]}</a><br><span>{GRADES[g]["standard"]}</span></th>'
        for g in ORDER)
    rows = "\n".join(
        f'          <tr><th scope="row">{prop}</th>' + "".join(
            f"<td>{_cell(g, *vals[g], order, special)}</td>" for g in ORDER) + "</tr>"
        for prop, vals in ROWS)
    links = " &middot; ".join(f'<a href="{GRADES[g]["file"]}">{GRADES[g]["name"]} specifications</a>' for g in ORDER)
    body = f"""  <main>
    <p class="crumbs"><a href="./">Fuel tools</a></p>
    <h1>Fuel specifications compared: AGO, MGO and ULSD</h1>
    <p>The main specification limits for the three diesel grades a superyacht is most likely to be offered: automotive gas oil to EN&nbsp;590, marine gas oil to ISO&nbsp;8217 grade DMA, and ultra-low sulphur diesel to ASTM&nbsp;D975 grade No.&nbsp;2-D&nbsp;S15. Select a grade for its own page.</p>
    {NOTICE}
    <div class="matrix-wrap spec-wrap">
      <table class="results spec-table">
        <thead>
          <tr><th scope="col">Property</th>{head}</tr>
        </thead>
        <tbody>
{rows}
        </tbody>
      </table>
    </div>
    <p class="hint">&ndash; means the standard sets no limit for that property.</p>
    {_footnotes(order)}
    <h2>What to check for a yacht</h2>
    <ul>
      <li id="note-flash-point"><strong>Flash point:</strong> EN&nbsp;590 and ASTM&nbsp;D975 set minimums below the 60&nbsp;&deg;C SOLAS requirement. Where it applies, get the supplier&rsquo;s written confirmation that the delivery meets 60&nbsp;&deg;C.</li>
      <li><strong>Lubricity:</strong> engines approved to a 460&nbsp;&micro;m limit need confirmation when offered MGO or ULSD, which are only guaranteed to 520&nbsp;&micro;m.</li>
      <li><strong>FAME:</strong> EN&nbsp;590 and ULSD can contain biodiesel. Ask for the FAME content if the engine manufacturer limits it or the fuel will be stored for a long time.</li>
      <li><strong>Edition:</strong> ask which edition of the standard the supplier is quoting, as limits change between editions.</li>
    </ul>
    <p>Grade pages: {links}. The <a href="../guide/03-yacht-fuel-specifications-and-standards.html">Yacht Fuel Guide</a> explains each property in more detail.</p>
    {DISCLAIMER}
  </main>"""
    return dict(
        current="Tools",
        title="Diesel and MGO Specifications Compared: EN 590, ISO 8217 DMA, ASTM D975 | Revolution Fuel",
        desc="Side-by-side specification limits for AGO EN 590, MGO to ISO 8217 DMA and ULSD to ASTM D975 No. 2-D S15: sulphur, density, viscosity, flash point, cetane, lubricity, FAME and more.",
        body=body,
    )


def grade_page(g):
    info = GRADES[g]
    order = _numberer([g])
    rows = "\n".join(
        f'          <tr><th scope="row">{prop}</th><td>{_cell(g, *vals[g], order, {})}</td></tr>'
        for prop, vals in ROWS if vals[g][0] != "&ndash;")
    others = " &middot; ".join(
        f'<a href="{GRADES[o]["file"]}">{GRADES[o]["name"]} specifications</a>' for o in ORDER if o != g)
    body = f"""  <main>
    <p class="crumbs"><a href="./">Fuel tools</a> &rsaquo; <a href="fuel-specifications.html">Fuel specifications</a></p>
    <h1>{info["h1"]}</h1>
    {info["intro"]}
    {NOTICE}
    <div class="matrix-wrap spec-wrap">
      <table class="results spec-table spec-single">
        <thead><tr><th scope="col">Property</th><th scope="col">{info["short"]}<br><span>{info["standard"]}</span></th></tr></thead>
        <tbody>
{rows}
        </tbody>
      </table>
    </div>
    {_footnotes(order) if order else ""}
    <h2>Ordering {info["short"]} for a superyacht: what to check</h2>
    <ul>
      {info["checks"]}
    </ul>
    <p>Compare {info["short"]} with the other grades in the <a href="fuel-specifications.html">specification comparison table</a>, or see {others}. The <a href="../guide/{info["guide"]}">Yacht Fuel Guide</a> covers {info["short"]} in more detail.</p>
    <p class="cta">Need {info["short"]} delivered to a yacht? Email <a href="mailto:fuel@revolutionfuel.com">fuel@revolutionfuel.com</a> or call <a href="tel:+442073837072">+44&nbsp;20&nbsp;7383&nbsp;7072</a>.</p>
    {DISCLAIMER}
  </main>"""
    return dict(current="Tools", title=info["title"], desc=info["desc"], body=body)


def pages():
    out = {"tools/fuel-specifications.html": comparison_page()}
    for g in ORDER:
        out["tools/" + GRADES[g]["file"]] = grade_page(g)
    return out
