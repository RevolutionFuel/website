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
        <div id="contextChoices"></div>
        <label class="check consent"><input type="checkbox" name="consent" required> <span>{CONSENT} <span class="req" aria-hidden="true">*</span></span></label>
        <label class="hp" aria-hidden="true">Leave this empty <input name="website" tabindex="-1" autocomplete="off"></label>
        <p id="formError" class="warning" role="alert" hidden></p>
      </fieldset>
"""

UNITS = ["Litres", "Cubic metres (m³)", "US gallons", "Imperial gallons", "Metric tonnes"]

PRODUCTS = [
    "Marine gas oil (MGO)", "Auto gas oil (AGO) to EN 590", "Ultra-low sulphur diesel (ULSD)",
    "Gasóleo Recreo (Spain)", "Low sulphur diesel (LSD)", "HVO renewable diesel",
    "Petrol / gasoline", "Jet A-1 (helicopter)", "Not sure: please advise", "Other",
]

ENQUIRY_BODY = f"""  <main class="form-page">
    <section class="form-head">
      <h1>Make a fuel enquiry</h1>
      <p>Tell us where and when the yacht needs fuel. We will come back with prices, delivery options and the tax position for that location. It takes about three minutes; only the starred questions are essential.</p>
      <noscript><p class="warning">This form needs JavaScript. Please email <a href="mailto:fuel@revolutionfuel.com">fuel@revolutionfuel.com</a> or call <a href="tel:+442073837072">+44 20 7383 7072</a>.</p></noscript>
    </section>
    <div id="contextBanner" class="context-banner" hidden></div>
    <form id="rfForm" class="rf-form" data-kind="enquiry" novalidate>
      <ol class="progress" id="progress"></ol>
{step("Delivery", "Where and when", "",
    text("location", "Port, marina or anchorage", req=True, contact="location", send_label="Delivery location",
         attrs='list="placeList" autocomplete="off"', hint="Start typing to choose from our locations. Not settled yet? Name the area or the options you are considering.", wide=True),
    '<datalist id="placeList"></datalist>',
    row(text("dateFrom", "Delivery date", kind="date", contact="date", send_label="Delivery date (earliest)"),
        text("dateTo", "Latest date, if flexible", kind="date", send_label="Latest date")),
    text("timing", "Preferred time or other timing notes", hint="For example: morning, before guests arrive on the 14th, or as soon as possible.", wide=True),
    choices("position", "Where will the yacht be for fuelling?", ["Alongside a berth", "At anchor", "At a fuel dock", "In a shipyard", "Not sure yet"], cols=3),
    text("berth", "Berth or anchorage details", hint="For example: the quay or berth number, or where she will anchor.", wide=True),
    '<p class="group-label">Yacht agent <span class="hint">(if one is appointed)</span></p>',
    row(text("agentName", "Agent name or company", send_label="Agent"),
        text("agentEmail", "Agent email", kind="email"),
        text("agentPhone", "Agent phone", kind="tel"), cls="three"),
)}
{step("Fuel", "Fuel and quantity", "",
    choices("product", "Fuel grade", PRODUCTS, multi=True, req=True, cols=2,
            hint="Tick all that apply. If you are not sure which grades are available there, we will advise."),
    '<div data-show-if="product=Other">' + text("productOther", "Other product", wide=True) + "</div>",
    row(text("quantity", "Quantity", kind="number", attrs='min="0" step="any" inputmode="decimal" data-unit="qtyUnit"'),
        select("qtyUnit", "Unit", UNITS, placeholder=None, attrs='data-nosend')),
    '<label class="check"><input type="checkbox" name="fill" data-label="Fill the tanks" value="Yes"> <span>Fill the tanks (we confirm the quantity nearer the time)</span></label>',
    row(text("capacity", "Usable tank capacity", kind="number", attrs='min="0" step="any" inputmode="decimal" data-unit="qtyUnit"'),
        text("onBoard", "Fuel on board now", kind="number", attrs='min="0" step="any" inputmode="decimal" data-unit="qtyUnit"')),
    text("technical", "Pumping rate, bunker connections or other technical notes", kind="textarea", send_label="Technical notes", wide=True,
         hint="For example: the maximum rate the yacht can take, filling point locations, or sample requirements."),
    text("otherProducts", "Lubricants, fluids or other products", kind="textarea", wide=True),
)}
{step("Yacht", "The yacht", "",
    row(text("yachtName", "Yacht name", req=True, contact="yacht"),
        select("vesselType", "Type", ["Motor yacht", "Sailing yacht", "Support vessel", "Other"])),
    row(text("loa", "Length overall (m)", kind="number", attrs='min="0" step="any" inputmode="decimal"', send_label="LOA (m)"),
        text("gt", "Gross tonnage", kind="number", attrs='min="0" step="any" inputmode="decimal"'),
        text("imo", "IMO number", attrs='inputmode="numeric"', send_label="IMO"), cls="three"),
    row(text("flag", "Flag"), text("nextPort", "Next port after fuelling", hint="Helps us check duty-free eligibility.")),
    choices("use", "How is the yacht used?", ["Private", "Commercial (charter)", "Not sure"], cols=3),
    '<div data-show-if="use=Commercial (charter)">'
    + choices("onCharter", "Will she be operating commercially when the fuel is delivered?", ["Yes", "No", "Not sure"], cols=3) + "</div>",
    select("customs", "VAT or customs status, if known", ["EU VAT paid", "Temporary admission", "Commercial / VAT exempt", "Not sure"]),
)}
{step("Billing", "Invoicing and payment", "",
    text("invoiceCompany", "Company to invoice", contact="company", hint="Usually the yacht's owning or management company.", wide=True),
    text("invoiceAddress", "Invoice address", kind="textarea", wide=True),
    row(text("vatNumber", "VAT or company number"), text("poNumber", "Purchase order number, if needed", send_label="PO number")),
    choices("payment", "Payment", ["Prepayment before delivery", "We have a Revolution Fuel credit account", "We would like to apply for credit", "Not sure"], req=True, cols=2),
    '<p class="note" data-show-if="payment=We would like to apply for credit">You can <a href="credit-application.html" target="_blank" rel="noopener">apply for a credit account</a> now (it opens in a new tab, and this enquiry stays as it is), or we will send you the form.</p>',
    select("currency", "Preferred currency", ["EUR", "USD", "GBP", "No preference"]),
)}
{step("Contact", "Your details", "",
    row(text("name", "Your name", req=True, contact="name", attrs='autocomplete="name"'),
        select("role", "Your role", ["Captain", "Chief engineer", "Engineer", "Yacht manager", "Owner's representative", "Purser", "Yacht agent", "Other"])),
    row(text("email", "Email", kind="email", req=True, contact="email", attrs='autocomplete="email"'),
        text("phone", "Phone or WhatsApp", kind="tel", attrs='autocomplete="tel"', hint="With the country code.")),
    choices("prefer", "Best way to reach you", ["Email", "Phone", "WhatsApp"], cols=3),
    text("notes", "Anything else we should know?", kind="textarea", send_label="Notes", wide=True),
)}
{REVIEW.replace("{CONSENT}", "I agree to Revolution Fuel using these details to reply to this enquiry.")}
      <div class="form-nav">
        <button type="button" class="btn btn-outline" id="backBtn">Back</button>
        <button type="button" class="btn" id="nextBtn">Next</button>
        <button type="submit" class="btn btn-gold" id="sendBtn">Send enquiry</button>
      </div>
      <p class="hint autosave">Your answers are kept in this browser tab until you send them, so you can leave the page and come back.</p>
    </form>
    <section id="done" class="form-done" hidden tabindex="-1"></section>
  </main>"""


CREDIT_BODY = f"""  <main class="form-page">
    <section class="form-head">
      <h1>Apply for a credit account</h1>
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
{step("Yachts", "Yachts and ownership", "",
    text("yachts", "Yachts the account will cover", kind="textarea", req=True, wide=True, contact="yacht",
         hint="For each yacht: name, IMO number and flag."),
    text("directors", "Directors", kind="textarea", req=True, wide=True, hint="Full names."),
    text("owners", "Ultimate beneficial owners (25% or more)", kind="textarea", req=True, wide=True,
         send_label="Beneficial owners", hint="Full names. Write &ldquo;as directors&rdquo; if they are the same people."),
    text("manager", "Management company, if any", hint="Name and contact.", wide=True),
)}
{step("Credit", "Credit requested", "",
    row(text("limit", "Credit limit requested", kind="number", req=True, attrs='min="0" step="any" inputmode="decimal" data-unit="limitCurrency"'),
        select("limitCurrency", "Currency", ["EUR", "USD", "GBP"], placeholder=None, attrs="data-nosend")),
    choices("terms", "Payment terms requested", ["7 days", "14 days", "30 days"], req=True, cols=3),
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
    '<label class="check"><input type="checkbox" name="decTerms" data-label="Credit at Revolution Fuel&rsquo;s discretion, on its terms of sale" value="Accepted" required> <span>I understand that any credit is granted at Revolution Fuel&rsquo;s discretion and that deliveries are made on Revolution Fuel&rsquo;s terms and conditions of sale. <span class="req" aria-hidden="true">*</span></span></label>',
)}
{REVIEW.replace("{CONSENT}", "I agree to Revolution Fuel using these details to assess this application.")}
      <div class="form-nav">
        <button type="button" class="btn btn-outline" id="backBtn">Back</button>
        <button type="button" class="btn" id="nextBtn">Next</button>
        <button type="submit" class="btn btn-gold" id="sendBtn">Send application</button>
      </div>
      <p class="hint autosave">Your answers are kept in this browser tab until you send them, so you can leave the page and come back.</p>
    </form>
    <section id="done" class="form-done" hidden tabindex="-1"></section>
  </main>"""
