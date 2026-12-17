"""Fuel specification data and page builders.

One set of figures feeds the comparison table (tools/fuel-specifications.html)
and the three grade pages, so they can never disagree. Values are HTML.
Summarised from EN 590:2025, ISO 8217:2024 and ASTM D975; check against the
official standards before relying on them.
"""
from site_chrome import cta_panel

GRADES = {
    "ago": dict(
        short="AGO", name="AGO EN 590", standard="EN&nbsp;590:2025",
        file="ago-en590-specifications.html",
        title="AGO EN 590 Diesel Specifications for Yachts | Revolution Fuel",
        desc="EN 590 diesel (AGO) specification limits for superyachts: sulphur 10 mg/kg, density, cetane, flash point, lubricity, FAME and cold flow, with what to check before bunkering.",
        h1="AGO EN&nbsp;590 diesel specifications for yachts",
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
        title="MGO Specifications: ISO 8217 DMA Marine Gas Oil | Revolution Fuel",
        desc="Marine gas oil (MGO) specifications to ISO 8217:2024 grade DMA: viscosity, density, flash point 60 °C, cetane index, sulphur, lubricity and FAME, with what to check for a superyacht.",
        h1="Marine gas oil (MGO) specifications: ISO&nbsp;8217 DMA",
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
        title="ULSD Specifications: ASTM D975 S15 Diesel | Revolution Fuel",
        desc="Ultra-low sulphur diesel (ULSD) specifications to ASTM D975 No. 2-D S15: 15 ppm sulphur, flash point, viscosity, cetane, lubricity and biodiesel, with what to check for a superyacht.",
        h1="ULSD specifications: ASTM&nbsp;D975 S15 diesel",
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

# Comparison rows, in display order: (key, label).
PROPS = [
    ("sulphur", "Sulphur"),
    ("density", "Density at 15&nbsp;&deg;C"),
    ("viscosity", "Viscosity at 40&nbsp;&deg;C"),
    ("flash", "Flash point"),
    ("cn", "Cetane number"),
    ("ci", "Cetane index"),
    ("lubricity", "Lubricity, HFRR wear scar at 60&nbsp;&deg;C"),
    ("fame", "FAME (biodiesel)"),
    ("water", "Water"),
    ("sediment", "Contamination / sediment"),
    ("ash", "Ash"),
    ("carbon", "Carbon residue"),
    ("oxstab", "Oxidation stability"),
    ("cold", "Cold flow"),
    ("distillation", "Distillation"),
    ("copper", "Copper strip corrosion (3&nbsp;h at 50&nbsp;&deg;C)"),
    ("pah", "Polycyclic aromatic hydrocarbons"),
    ("acid", "Acid number"),
    ("h2s", "Hydrogen sulphide"),
    ("conductivity", "Electrical conductivity"),
    ("manganese", "Manganese"),
]


def R(key, label, unit, mn=None, mx=None, method="", notes=(), text=None, compare=None):
    """One spec-sheet row. `text` replaces min/max with a description (e.g. 'Report').
    `compare` overrides the comparison-table wording; '' hides the row there."""
    return dict(key=key, label=label, unit=unit, min=mn, max=mx, method=method,
                notes=list(notes), text=text, compare=compare)


# Spec sheets: the single source for both the grade pages and the comparison table.
SHEETS = {
    "ago": [
        R("cn", "Cetane number", "&ndash;", "51.0", None, "EN ISO 5165"),
        R("ci", "Cetane index", "&ndash;", "46.0", None, "EN ISO 4264"),
        R("density", "Density at 15&nbsp;&deg;C", "kg/m&sup3;", "815.0", "845.0", "EN ISO 3675 / EN ISO 12185", ["density"]),
        R("pah", "Polycyclic aromatic hydrocarbons", "% m/m", None, "8.0", "EN 12916"),
        R("sulphur", "Sulphur", "mg/kg", None, "10.0", "EN ISO 20846 / EN ISO 20884 / EN ISO 13032"),
        R("manganese", "Manganese", "mg/l", None, "2.0", "EN 16576"),
        R("flash", "Flash point", "&deg;C", "Above 55", None, "EN ISO 2719", ["flash"], compare="Above 55&nbsp;&deg;C"),
        R("carbon", "Carbon residue (on 10% distillation residue)", "% m/m", None, "0.30", "EN ISO 10370",
          compare="max 0.30% m/m (on 10% distillation residue)"),
        R("ash", "Ash", "% m/m", None, "0.010", "EN ISO 6245"),
        R("water", "Water", "mg/kg", None, "200", "EN ISO 12937"),
        R("sediment", "Total contamination", "mg/kg", None, "24", "EN 12662", compare="Total contamination max 24&nbsp;mg/kg"),
        R("copper", "Copper strip corrosion (3&nbsp;h at 50&nbsp;&deg;C)", "rating", None, "Class 1", "EN ISO 2160", compare="Class 1"),
        R("fame", "FAME content", "% v/v", None, "7.0", "EN 14078"),
        R("oxstab", "Oxidation stability", "g/m&sup3;", None, "25", "EN ISO 12205",
          compare="max 25&nbsp;g/m&sup3;, and min 20&nbsp;h if FAME over 2%"),
        R("oxstab", "Oxidation stability, if FAME over 2% v/v", "h", "20.0", None, "EN 15751", compare=""),
        R("lubricity", "Lubricity, corrected wear scar at 60&nbsp;&deg;C", "&micro;m", None, "460", "EN ISO 12156-1"),
        R("viscosity", "Viscosity at 40&nbsp;&deg;C", "mm&sup2;/s", "2.000", "4.500", "EN ISO 3104"),
        R("distillation", "Recovered at 250&nbsp;&deg;C", "% v/v", None, "under 65", "EN ISO 3405",
          compare="Under 65% recovered at 250&nbsp;&deg;C; at least 85% at 350&nbsp;&deg;C; 95% recovered by 360&nbsp;&deg;C"),
        R("distillation", "Recovered at 350&nbsp;&deg;C", "% v/v", "85", None, "EN ISO 3405", compare=""),
        R("distillation", "95% recovered at", "&deg;C", None, "360", "EN ISO 3405", compare=""),
        R("cold", "Cold filter plugging point (CFPP), by climate grade", "&deg;C", None, "Grade A +5 to grade F &minus;20", "EN 116 / EN 16329",
          compare="CFPP by climate grade, from A (+5&nbsp;&deg;C) to F (&minus;20&nbsp;&deg;C)"),
    ],
    "mgo": [
        R("viscosity", "Viscosity at 40&nbsp;&deg;C", "mm&sup2;/s", "2.000", "6.000", "ISO 3104"),
        R("density", "Density at 15&nbsp;&deg;C", "kg/m&sup3;", None, "890.0", "ISO 3675 / ISO 12185"),
        R("ci", "Cetane index", "&ndash;", "40.0", None, "ISO 4264"),
        R("sulphur", "Sulphur", "% m/m", text="Statutory limit", method="ISO 8754 / ISO 14596", notes=["sulphur"], compare="Statutory limit"),
        R("flash", "Flash point", "&deg;C", "60.0", None, "ISO 2719"),
        R("h2s", "Hydrogen sulphide", "mg/kg", None, "2.00", "IP 570"),
        R("acid", "Acid number", "mg KOH/g", None, "0.5", "ASTM D664"),
        R("sediment", "Total sediment existent", "% m/m", None, "0.10", "ISO 10307-1", ["clear"],
          compare="Total sediment existent max 0.10% m/m"),
        R("oxstab", "Oxidation stability", "g/m&sup3;", None, "25", "ISO 12205"),
        R("fame", "FAME content", "% v/v", text="De minimis", method="EN 14078", notes=["fame"], compare="De minimis"),
        R("carbon", "Carbon residue (micro method)", "% m/m", None, "0.30", "ISO 10370", compare="max 0.30% m/m (micro method)"),
        R("cold", "Cloud point", "&deg;C", text="Report", method="ISO 3015",
          compare="Pour point max &minus;6&nbsp;&deg;C (winter), 0&nbsp;&deg;C (summer); cloud point and CFPP reported"),
        R("cold", "Cold filter plugging point (CFPP)", "&deg;C", text="Report", method="IP 309 / IP 612", compare=""),
        R("cold", "Pour point, winter quality", "&deg;C", None, "&minus;6", "ISO 3016", compare=""),
        R("cold", "Pour point, summer quality", "&deg;C", None, "0", "ISO 3016", compare=""),
        R("water", "Appearance", "&ndash;", text="Clear and bright", method="Visual", notes=["clear"], compare="Clear and bright"),
        R("water", "Water", "% v/v", text="Tested if not clear and bright", method="ISO 3733", notes=["clear"], compare=""),
        R("ash", "Ash", "% m/m", None, "0.010", "ISO 6245"),
        R("lubricity", "Lubricity, corrected wear scar at 60&nbsp;&deg;C", "&micro;m", None, "520", "ISO 12156-1", ["lubricity"]),
    ],
    "ulsd": [
        R("flash", "Flash point", "&deg;C", "52", None, "ASTM D93", ["d975cold"]),
        R("water", "Water and sediment", "% vol", None, "0.05", "ASTM D2709", compare="Water and sediment max 0.05% vol"),
        R("distillation", "Distillation, 90% recovered", "&deg;C", "282", "338", "ASTM D86", compare="90% recovered between 282 and 338&nbsp;&deg;C"),
        R("viscosity", "Viscosity at 40&nbsp;&deg;C", "mm&sup2;/s", "1.9", "4.1", "ASTM D445", ["d975cold"]),
        R("ash", "Ash", "% mass", None, "0.01", "ASTM D482"),
        R("sulphur", "Sulphur", "mg/kg", None, "15", "ASTM D5453"),
        R("copper", "Copper strip corrosion (3&nbsp;h at 50&nbsp;&deg;C)", "rating", None, "No. 3", "ASTM D130", compare="max No. 3"),
        R("cn", "Cetane number", "&ndash;", "40", None, "ASTM D613"),
        R("ci", "Cetane index", "&ndash;", "40", None, "ASTM D976 / ASTM D4737", compare="min 40, or aromatics max 35% vol"),
        R("ci", "or aromatics", "% vol", None, "35", "ASTM D1319 / ASTM D5186", compare=""),
        R("carbon", "Ramsbottom carbon residue (on 10% residue)", "% mass", None, "0.35", "ASTM D524",
          compare="max 0.35% mass (Ramsbottom, on 10% residue)"),
        R("lubricity", "Lubricity, HFRR wear scar at 60&nbsp;&deg;C", "&micro;m", None, "520", "ASTM D6079 / ASTM D7688"),
        R("conductivity", "Electrical conductivity", "pS/m", "25", None, "ASTM D2624 / ASTM D4308"),
        R("cold", "Cloud point", "&deg;C", text="Agreed between buyer and seller", method="ASTM D2500 / D4539 / D6371",
          compare="Cloud point agreed between buyer and seller"),
        R("fame", "Biodiesel content", "% vol", None, "5", "ASTM D7371"),
    ],
}

# Comparison-only wording where a grade has no row for a property.
COMPARE_EXTRA = {
    ("ulsd", "density"): "Not specified",
    ("ulsd", "sediment"): "Included in water and sediment",
}


def _auto(row):
    unit = "" if row["unit"] in ("&ndash;", "rating") else ("" if row["unit"].startswith("%") else "&nbsp;") + row["unit"]
    if row["min"] and row["max"]:
        return f'{row["min"]}&ndash;{row["max"]}{unit}'
    if row["min"]:
        return f'min {row["min"]}{unit}'
    if row["max"]:
        return f'max {row["max"]}{unit}'
    return row["text"] or "&ndash;"


def compare_cell(g, key):
    """(text, [note keys]) for the comparison table."""
    rows = [r for r in SHEETS[g] if r["key"] == key]
    if not rows:
        return COMPARE_EXTRA.get((g, key), "&ndash;"), []
    texts, notes = [], []
    for r in rows:
        t = r["compare"] if r["compare"] is not None else _auto(r)
        if t:
            texts.append(t)
        for n in r["notes"]:
            if n not in notes:
                notes.append(n)
    return "; ".join(texts), notes


NOTICE = """<div class="notice" role="note">
      <strong>For guidance only.</strong> These are the limits published in each standard, summarised. They are not a guarantee of what any delivery will contain. A supplier&rsquo;s guaranteed specification can differ from the standard and between editions of it, so check the product data sheet or certificate of quality for every delivery, and confirm any additional limits the yacht needs, such as a 60&nbsp;&deg;C minimum flash point, in writing before bunkering.
    </div>"""

DISCLAIMER = """<p class="disclaimer">Summary prepared from the published requirements of EN&nbsp;590:2025, ISO&nbsp;8217:2024 and ASTM&nbsp;D975, and provided for general information. The standards themselves, and the specification guaranteed by the supplier for each delivery, take precedence.</p>"""


def _numberer(grades, special=None):
    """Number notes in order of first use across the given grades.
    `special` maps (grade, note) to an anchor that replaces the numbered note."""
    special = special or {}
    order = []
    for key, _ in PROPS:
        for g in grades:
            for n in compare_cell(g, key)[1]:
                if (g, n) not in special and n not in order:
                    order.append(n)
    return order


def _sheet_order(g):
    order = []
    for r in SHEETS[g]:
        for n in r["notes"]:
            if n not in order:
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
        f'          <tr><th scope="row">{label}</th>' + "".join(
            f'<td data-label="{GRADES[g]["short"]}">{_cell(g, *compare_cell(g, key), order, special)}</td>' for g in ORDER) + "</tr>"
        for key, label in PROPS)
    links = " &middot; ".join(f'<a href="{GRADES[g]["file"]}">{GRADES[g]["name"]} specifications</a>' for g in ORDER)
    body = f"""  <main>
    <p class="crumbs"><a href="../products.html">Products and specifications</a></p>
    <h1>Marine fuel specifications compared: AGO, MGO and ULSD</h1>
    <p>The main specification limits for the three diesel grades a superyacht is most likely to be offered: automotive gas oil to EN&nbsp;590, marine gas oil to ISO&nbsp;8217 grade DMA, and ultra-low sulphur diesel to ASTM&nbsp;D975 grade No.&nbsp;2-D&nbsp;S15. Select a grade for its own page.</p>
    {NOTICE}
    <div class="matrix-wrap spec-wrap">
      <table class="results spec-table spec-compare">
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
{cta_panel("../", "Need fuel to a particular specification?", "Tell us the port, the dates, the quantity and any limits the engine manufacturer sets, and we will confirm what we can supply there.")}
    {DISCLAIMER}
  </main>"""
    return dict(
        current="Products and specs",
        title="MGO vs EN 590 vs ULSD: Specifications Compared | Revolution Fuel",
        desc="Side-by-side specification limits for AGO EN 590, MGO to ISO 8217 DMA and ULSD to ASTM D975 No. 2-D S15: sulphur, density, viscosity, flash point, cetane, lubricity, FAME and more.",
        body=body,
    )


def grade_page(g):
    info = GRADES[g]
    order = _sheet_order(g)

    def value_cells(r):
        refs = _cell(g, "", r["notes"], order, {}).strip()
        if r["text"]:
            return f'<td colspan="2" class="v-text">{r["text"]} {refs}</td>'.replace(" </td>", "</td>")
        mn = r["min"] or "&ndash;"
        mx = r["max"] or "&ndash;"
        return f'<td class="v">{mn}</td><td class="v">{mx}{(" " + refs) if refs else ""}</td>'

    rows = "\n".join(
        f'          <tr><th scope="row">{r["label"]}</th><td class="u">{r["unit"]}</td>{value_cells(r)}<td class="m">{r["method"]}</td></tr>'
        for r in SHEETS[g])
    others = " &middot; ".join(
        f'<a href="{GRADES[o]["file"]}">{GRADES[o]["name"]} specifications</a>' for o in ORDER if o != g)
    body = f"""  <main>
    <p class="crumbs"><a href="../products.html">Products and specifications</a> &rsaquo; <a href="fuel-specifications.html">Fuel specifications</a></p>
    <h1>{info["h1"]}</h1>
    {info["intro"]}
    {NOTICE}
    <div class="matrix-wrap spec-wrap">
      <table class="results spec-table spec-sheet">
        <caption>{info["name"]}: {info["standard"]}</caption>
        <thead><tr><th scope="col">Characteristic</th><th scope="col">Unit</th><th scope="col">Min</th><th scope="col">Max</th><th scope="col">Test method</th></tr></thead>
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
{cta_panel("../", "Need " + info["short"] + " delivered to a yacht?", "Tell us the port, the dates and roughly how much, and we will come back with prices, delivery options and the specification we can supply there.")}
    {DISCLAIMER}
  </main>"""
    return dict(current="Products and specs", title=info["title"], desc=info["desc"], body=body)


def pages():
    out = {"tools/fuel-specifications.html": comparison_page()}
    for g in ORDER:
        out["tools/" + GRADES[g]["file"]] = grade_page(g)
    return out
