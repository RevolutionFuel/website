"""Page bodies for the fuel enquiry form and the credit account application.

Both are driven by assets/js/forms.js:
  * each <fieldset class="step"> is one step; data-title names it in the progress bar
    and as the section heading in the email;
  * a control with data-label is sent, under that label, when it has a value;
    a .choices group with data-label sends the ticked options; data-unit="<name>"
    appends the chosen unit;
  * data-contact marks the fields the email subject and reply-to are built from;
  * data-show-if="name=value" shows a block only while that answer is chosen.
The form submits to the Supabase Edge Function `submit-enquiry`, which stores it in
public.website_submissions and emails the desk.
"""


def text(name, label, *, kind="text", req=False, contact=None, hint="", attrs="", wide=False, send_label=None):
    star = ' <span class="req" aria-hidden="true">*</span>' if req else ""
    extra = (" required" if req else "") + (f' data-contact="{contact}"' if contact else "") + (f" {attrs}" if attrs else "")
    h = f'<span class="hint">{hint}</span>' if hint else ""
    cls = ' class="wide"' if wide else ""
    if kind == "textarea":
        ctl = f'<textarea name="{name}" rows="3" data-label="{send_label or label}"{extra}></textarea>'
    else:
        ctl = f'<input name="{name}" type="{kind}" data-label="{send_label or label}"{extra}>'
    return f'<label{cls}><span>{label}{star}</span>{ctl}{h}</label>'


def select(name, label, options, *, req=False, placeholder="Choose…", send_label=None, attrs=""):
    star = ' <span class="req" aria-hidden="true">*</span>' if req else ""
    opts = (f'<option value="">{placeholder}</option>' if placeholder else "") + "".join(f"<option>{o}</option>" for o in options)
    return (f'<label><span>{label}{star}</span><select name="{name}" data-label="{send_label or label}"'
            f'{" required" if req else ""} {attrs}>{opts}</select></label>')


def choices(name, label, options, *, multi=False, req=False, hint="", cols=2, send_label=None):
    star = ' <span class="req" aria-hidden="true">*</span>' if req else ""
    t = "checkbox" if multi else "radio"
    items = "".join(f'<label class="check"><input type="{t}" name="{name}" value="{o}"> <span>{o}</span></label>' for o in options)
    h = f'<p class="hint">{hint}</p>' if hint else ""
    return (f'<div class="choices cols-{cols}" role="group" aria-label="{label}" data-label="{send_label or label}" data-name="{name}"'
            f'{" data-required" if req else ""}><p class="group-label">{label}{star}</p>{h}<div class="opts">{items}</div></div>')


def row(*cells, cls=""):
    return f'<div class="row{" " + cls if cls else ""}">{"".join(cells)}</div>'


def step(title, legend, intro, *content):
    i = f'<p class="step-intro">{intro}</p>' if intro else ""
    return f"""      <fieldset class="step" data-title="{title}">
        <legend>{legend}</legend>
        {i}
        {''.join(content)}
      </fieldset>
"""


REVIEW = """      <fieldset class="step" data-title="Check and send" data-review>
        <legend>Check and send</legend>
        <p class="step-intro">Please check your answers. Use <strong>Back</strong>, or the steps above, to change anything.</p>
        <div id="review" class="review"></div>
        <label class="hp" aria-hidden="true">Leave this empty <input name="website" tabindex="-1" autocomplete="off"></label>
        <p id="formError" class="warning" role="alert" hidden></p>
      </fieldset>
"""

UNITS = ["Litres", "Cubic metres (m³)", "US gallons", "Imperial gallons", "Metric tonnes"]

ENQUIRY_BODY = f"""  <main id="main" tabindex="-1" class="form-page">
    <section class="form-head">
      <figure class="photo-band band-show"><img src="assets/img/site/boat-show-night.webp" alt="Superyachts lit up along a marina pontoon at night, seen from above" width="1920" height="600" fetchpriority="high"></figure>
      <h1>Yacht fuel enquiry and bunker quote</h1>
      <p>Tell us where and when the yacht needs fuel. We will come back with prices, delivery options and the tax position for that location. It takes about two minutes; only the starred questions are essential.</p>
      <noscript><p class="warning">This form needs JavaScript. Please email <a href="mailto:fuel@revolutionfuel.com">fuel@revolutionfuel.com</a> or call <a href="tel:+442073837072">+44 20 7383 7072</a>.</p></noscript>
    </section>
    <div id="contextBanner" class="context-banner" hidden></div>
    <form id="rfForm" class="rf-form" data-kind="enquiry" novalidate>
      <ol class="progress" id="progress"></ol>
{step("Delivery", "Where, when and how much", "",
    text("location", "Port, marina or anchorage", req=True, contact="location", send_label="Delivery location",
         attrs='list="placeList" autocomplete="off"', hint="Start typing to choose from our locations. Not settled yet? Name the area or the options you are considering.", wide=True),
    '<datalist id="placeList"></datalist>',
    row(text("quantity", "Quantity", kind="number", hint="An estimate is fine.", attrs='min="0" step="any" inputmode="decimal" data-unit="qtyUnit"'),
        select("qtyUnit", "Unit", UNITS, placeholder=None, attrs='data-nosend')),
    row(text("dateFrom", "Delivery date", kind="date", contact="date", send_label="Delivery date (earliest)"),
        text("dateTo", "Latest date, if flexible", kind="date", send_label="Latest date")),
    text("timing", "Preferred time or other timing notes", hint="For example: morning, before guests arrive on the 14th, or as soon as possible.", wide=True),
    text("berth", "Berth or location details, if already arranged (optional)", send_label="Berth or location details",
         hint="For example: the quay or berth number, or where she will anchor.", wide=True),
    text("otherProducts", "Lubricants, fluids or other products (optional)", kind="textarea", send_label="Lubricants, fluids or other products", wide=True),
    '<p class="group-label">Yacht agent <span class="hint">(if one is appointed)</span></p>',
    row(text("agentName", "Agent name or company", send_label="Agent"),
        text("agentEmail", "Agent email", kind="email"),
        text("agentPhone", "Agent phone", kind="tel"), cls="three"),
)}
{step("Yacht and contact", "The yacht and your details", "",
    text("yachtName", "Yacht name", req=True, contact="yacht", wide=True),
    row(text("name", "Your name", req=True, contact="name", attrs='autocomplete="name"'),
        select("role", "Your role", ["Captain", "Chief engineer", "Engineer", "Yacht manager", "Owner", "Owner's representative", "Purser", "Yacht agent", "Other"])),
    row(text("email", "Email", kind="email", req=True, contact="email", attrs='autocomplete="email"'),
        text("phone", "Phone or WhatsApp", kind="tel", attrs='autocomplete="tel"', hint="With the country code.")),
    row(choices("prefer", "Best way to reach you", ["Email", "Phone", "WhatsApp"], cols=3),
        select("currency", "Preferred currency", ["No preference", "EUR", "USD", "GBP"], placeholder=None)),
    text("notes", "Anything else we should know?", kind="textarea", send_label="Notes", wide=True),
)}
{REVIEW}
      <div class="form-nav">
        <button type="button" class="btn btn-outline" id="backBtn">Back</button>
        <button type="button" class="btn" id="nextBtn">Next</button>
        <button type="submit" class="btn btn-gold" id="sendBtn">Send enquiry</button>
      </div>
      <p class="hint autosave">Your answers are kept in this browser tab until you send them, so you can leave the page and come back. How we use the details you send is explained in our <a href="../privacy/">privacy notice</a>.</p>
    </form>
    <section id="done" class="form-done" hidden tabindex="-1"></section>
  </main>"""


CREDIT_BODY = f"""  <main id="main" tabindex="-1" class="form-page">
    <section class="form-head">
      <h1>Yacht fuel credit account application</h1>
      <p>A credit account lets the yacht take fuel without prepaying for each delivery. Tell us about the company and the yachts it covers, and our accounts team will review the application and come back to you, usually within a few working days.</p>
      <p class="hint">Have to hand: the company&rsquo;s registration details, the directors and beneficial owners, two trade references and your bank&rsquo;s name. We may ask for supporting documents, such as the certificate of incorporation or recent accounts, by email once we have your application.</p>
      <noscript><p class="warning">This form needs JavaScript. Please email <a href="mailto:fuel@revolutionfuel.com">fuel@revolutionfuel.com</a> for a credit application form.</p></noscript>
    </section>
    <div id="contextBanner" class="context-banner" hidden></div>
    <form id="rfForm" class="rf-form" data-kind="credit_application" novalidate>
      <ol class="progress" id="progress"></ol>
{step("Company", "The company", "The legal entity that will be invoiced and responsible for payment.",
    text("legalName", "Registered company name", req=True, contact="company", wide=True),
    row(text("tradingName", "Trading name, if different"), text("regNumber", "Company registration number", req=True)),
    row(text("incorporated", "Country of incorporation", req=True), text("vatNumber", "VAT or tax number")),
    text("regAddress", "Registered address", kind="textarea", req=True, wide=True),
    text("invoiceAddress", "Invoice address, if different", kind="textarea", wide=True),
    row(select("business", "Type of company", ["Yacht owning company", "Yacht management company", "Charter company", "Yacht agency", "Other"], req=True, send_label="Type of company"),
        text("yearsTrading", "Years trading", kind="number", attrs='min="0" step="1" inputmode="numeric"')),
    text("companyWebsite", "Website", kind="url", hint="If the company has one.", wide=True),
)}
{step("Yachts", "Yachts and ownership", "The yacht the account is for. You can add others below.",
    row(text("yachtName", "Yacht name", req=True, contact="yacht"), text("imo", "IMO number", attrs='inputmode="numeric"', send_label="IMO")),
    row(text("flag", "Flag"), text("loa", "Length overall (m)", kind="number", attrs='min="0" step="any" inputmode="decimal"', send_label="LOA (m)"),
        text("gt", "Gross tonnage (GT)", kind="number", attrs='min="0" step="any" inputmode="decimal"', send_label="GT"), cls="three"),
    choices("use", "How is the yacht used?", ["Private", "Commercial (charter)"], cols=3),
    text("otherYachts", "Other yachts the account should cover (optional)", kind="textarea", wide=True,
         hint="For each: name, IMO number, flag, length, gross tonnage, and private or commercial."),
    text("yachtTechnical", "Tanks and fuelling details (optional)", kind="textarea", wide=True,
         send_label="Tanks and fuelling details",
         hint="For each yacht: usable tank capacity, typical fuel on board, maximum pumping rate, bunker connections or sample requirements."),
    text("directors", "Directors", kind="textarea", req=True, wide=True, hint="Full names."),
    text("owners", "Ultimate beneficial owners (25% or more)", kind="textarea", req=True, wide=True,
         send_label="Beneficial owners", hint="Full names. Write &ldquo;as directors&rdquo; if they are the same people."),
    text("manager", "Management company, if any", hint="Name and contact.", wide=True),
)}
{step("Credit", "Credit requested", "",
    row(text("limit", "Credit limit requested", kind="number", req=True, attrs='min="0" step="any" inputmode="decimal" data-unit="limitCurrency"'),
        select("limitCurrency", "Currency", ["EUR", "USD", "GBP"], placeholder=None, attrs="data-nosend")),
    select("currency", "Preferred currency for invoices", ["No preference", "EUR", "USD", "GBP"], placeholder=None),
    row(text("annualSpend", "Estimated annual fuel spend", hint="Approximate, in the same currency."),
        text("typicalOrder", "Typical delivery size", hint="For example: 40,000 litres.")),
)}
{step("Accounts", "Accounts contact", "Who we should contact about invoices and payments.",
    row(text("accName", "Name", req=True, send_label="Accounts contact"), text("accRole", "Position")),
    row(text("accEmail", "Email", kind="email", req=True, send_label="Accounts email"),
        text("accPhone", "Phone", kind="tel", send_label="Accounts phone")),
    text("invoiceEmail", "Email address for invoices, if different", kind="email", wide=True),
    choices("poRequired", "Do invoices need a purchase order number?", ["Yes", "No"], cols=3),
)}
{step("References", "References", "Two companies that have given the applicant credit, ideally in the yachting industry, and the company&rsquo;s bank. We will only contact them about this application.",
    '<p class="group-label">Trade reference 1 <span class="req" aria-hidden="true">*</span></p>',
    row(text("ref1Company", "Company", req=True, send_label="Reference 1: company"), text("ref1Contact", "Contact name", req=True, send_label="Reference 1: contact")),
    row(text("ref1Email", "Email", kind="email", req=True, send_label="Reference 1: email"), text("ref1Phone", "Phone", kind="tel", send_label="Reference 1: phone")),
    '<p class="group-label">Trade reference 2</p>',
    row(text("ref2Company", "Company", send_label="Reference 2: company"), text("ref2Contact", "Contact name", send_label="Reference 2: contact")),
    row(text("ref2Email", "Email", kind="email", send_label="Reference 2: email"), text("ref2Phone", "Phone", kind="tel", send_label="Reference 2: phone")),
    '<p class="group-label">Bank</p>',
    row(text("bankName", "Bank name", req=True), text("bankBranch", "Branch address", send_label="Bank branch")),
    '<p class="hint">Please don&rsquo;t enter account numbers here. If we need a bank reference, we will ask you for the details your bank requires.</p>',
)}
{step("Declaration", "Declaration", "",
    row(text("name", "Your name", req=True, contact="name", send_label="Signed by", attrs='autocomplete="name"'),
        text("position", "Position", req=True)),
    text("email", "Your email", kind="email", req=True, contact="email", attrs='autocomplete="email"', wide=True),
    '<label class="check"><input type="checkbox" name="decAccurate" data-label="Information is accurate and complete" value="Confirmed" required> <span>I confirm that the information in this application is accurate and complete, and that I am authorised to apply on the company&rsquo;s behalf. <span class="req" aria-hidden="true">*</span></span></label>',
    '<label class="check"><input type="checkbox" name="decChecks" data-label="Credit checks authorised" value="Authorised" required> <span>I authorise Revolution Fuel to contact the references and bank above, and to make credit and identity checks on the company. <span class="req" aria-hidden="true">*</span></span></label>',
    '<label class="check"><input type="checkbox" name="decTerms" data-label="Credit at Revolution Fuel&rsquo;s discretion, on its terms of sale" value="Accepted" required> <span>I understand that any credit is granted at Revolution Fuel&rsquo;s discretion and that deliveries are made on Revolution Fuel&rsquo;s <a href="../terms/" target="_blank" rel="noopener">terms and conditions of sale</a>. <span class="req" aria-hidden="true">*</span></span></label>',
)}
{REVIEW}
      <div class="form-nav">
        <button type="button" class="btn btn-outline" id="backBtn">Back</button>
        <button type="button" class="btn" id="nextBtn">Next</button>
        <button type="submit" class="btn btn-gold" id="sendBtn">Send application</button>
      </div>
      <p class="hint autosave">Your answers are kept in this browser tab until you send them, so you can leave the page and come back. How we use the details you send is explained in our <a href="../privacy/">privacy notice</a>.</p>
    </form>
    <section id="done" class="form-done" hidden tabindex="-1"></section>
  </main>"""
