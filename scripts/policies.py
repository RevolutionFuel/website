"""Company policies (policies/<slug>/): each is a web page plus a PDF made from it by
tools/policy-pdf/make.mjs (run it after changing a policy; the PDFs are committed).
The terms of sale and the privacy notice have their own pages (terms/, privacy/) and are
listed on the policies index too."""

# Policies approved by John. Body: HTML sections (h2 + paragraphs/lists) for the page's .legal block.
POLICIES = {
    "anti-bribery": dict(
        title="Anti-bribery and corruption policy",
        short="Anti-bribery and corruption",
        summary="Our zero-tolerance approach to bribery, facilitation payments and secret commissions, and how we handle gifts, hospitality, agents and conflicts of interest.",
        desc="Revolution Fuel's anti-bribery and corruption policy: no bribes, facilitation payments or secret commissions, and how gifts, hospitality, agents and other traders are handled.",
        version="December 2026",
        approved="Approved by the directors of Revolution Fuel (Marine) Limited, 19 December 2026.",
        body="""
      <h2>1. Our commitment</h2>
      <p>Revolution Fuel (Marine) Limited does not offer, pay, request or accept bribes, in any form, anywhere in the world. This policy applies to our directors and to everyone who acts for us, including agents, brokers, other traders, suppliers and subcontractors. We comply with the UK Bribery Act 2010 and the anti-corruption laws of every country where we deliver fuel.</p>

      <h2>2. What is not allowed</h2>
      <ul>
        <li>Giving, offering or promising anything of value (payments, gifts, hospitality, rebates or favours) to anyone to win or keep business, or to get them to act improperly.</li>
        <li>Requesting or accepting anything of value in return for awarding business or acting improperly.</li>
        <li>Giving anything of value to a public, port or customs official to influence them.</li>
        <li><strong>Facilitation payments:</strong> small unofficial payments to speed up a routine action, such as a customs clearance or a berth permit. We do not make them, and we expect our suppliers not to make them. The only exception is a payment demanded under threat to someone&rsquo;s safety; it must be reported to the directors at once and recorded.</li>
        <li><strong>Secret commissions:</strong> paying, or giving anything of value to, a vessel&rsquo;s captain, crew, manager or agent in return for placing an order, without the knowledge and written agreement of the vessel&rsquo;s owner or manager.</li>
      </ul>

      <h2>3. Gifts and hospitality</h2>
      <p>Gifts and hospitality are a normal part of building relationships with clients and suppliers, including taking clients for meals while we are working with them. They are allowed if they are reasonable and proportionate, given openly, and are not cash or vouchers. They must never be offered or accepted in return for, or on condition of, a particular decision, such as accepting an offer.</p>
      <p>Anything worth more than &pound;250 a person, given or received, is recorded in our gifts and hospitality register and agreed with the other director. Nothing is given to a public official without the agreement of both directors.</p>

      <h2>4. Agents, brokers, other traders and suppliers</h2>
      <p>We may pay commissions or fees to brokers, agents and other traders who help us arrange a delivery. Before working with a new supplier, agent, broker or trader, we check who owns it, its reputation, and any sanctions or corruption concerns, and we expect it to follow our <a href="../supplier-code/">supplier and partner code of conduct</a>.</p>
      <p>Commissions and fees are paid only for a genuine service, under an agreement in writing (an email is enough), at a rate in line with the market, against an invoice, and into a bank account in the name of the party providing the service. We never pay a fee to a customer&rsquo;s own employees or representatives without the customer&rsquo;s knowledge.</p>

      <h2>5. Conflicts of interest</h2>
      <p>A director must tell the other director about any personal interest that could affect a business decision, such as a family connection with a supplier or an investment in a customer or competitor. The interest is recorded and the other director makes the decision.</p>

      <h2>6. Fraud and accurate records</h2>
      <p>We do not misstate quantities, quality, prices or delivery details, or issue or accept false invoices or delivery notes. Our books and records show every transaction accurately.</p>

      <h2>7. Donations</h2>
      <p>We make no political donations. Charitable donations need the agreement of both directors and are recorded.</p>

      <h2>8. Raising concerns</h2>
      <p>Anyone who suspects bribery or other wrongdoing connected with Revolution Fuel, including customers, suppliers, agents and crew, can report it to the directors at <a href="mailto:fuel@revolutionfuel.com">fuel@revolutionfuel.com</a>. We look into every report, and we will not penalise anyone for raising a concern in good faith.</p>

      <h2>9. Breaches</h2>
      <p>A breach of this policy by a supplier, agent, trader or customer may lead to us ending the relationship and, where appropriate, reporting the matter to the authorities. Customers are also bound by the anti-bribery clause (clause 19) of our <a href="{P}terms/">terms and conditions of sale</a>.</p>

      <h2>10. Responsibility and review</h2>
      <p>The director responsible for compliance, currently John Sipson, is responsible for this policy. The directors review it every year, and whenever our business or the law changes.</p>""",
    ),
    "supplier-code": dict(
        title="Supplier and partner code of conduct",
        short="Supplier and partner code of conduct",
        summary="The standards we require of our suppliers, delivery operators, agents, brokers and other traders: integrity, sanctions, quality, safety, people, confidentiality and insurance.",
        desc="Revolution Fuel's supplier and partner code of conduct: the standards required of suppliers, delivery operators, agents, brokers and traders who help us deliver fuel.",
        version="December 2026",
        approved="Approved by the directors of Revolution Fuel (Marine) Limited, 19 December 2026.",
        pdf="revolution-fuel-supplier-and-partner-code-of-conduct.pdf",
        body="""
      <h2>1. Who this applies to</h2>
      <p>This code applies to everyone who supplies goods or services to Revolution Fuel (Marine) Limited (&ldquo;Revolution Fuel&rdquo;, &ldquo;we&rdquo;) or helps us arrange deliveries, including physical suppliers, barge and truck operators, terminals, agents, brokers and other traders (&ldquo;partners&rdquo;). Partners must make sure that their own subcontractors follow it too.</p>

      <h2>2. How it applies</h2>
      <p>Every order or nomination we place, and every service we accept, is subject to this code unless we have agreed otherwise in writing. Where this code and a partner&rsquo;s own terms differ, the stricter standard applies.</p>

      <h2>3. Business integrity</h2>
      <ul>
        <li>Partners must not offer, pay, request or accept bribes, facilitation payments or secret commissions, including to a vessel&rsquo;s captain, crew or managers, port or customs officials, or our own directors.</li>
        <li>Partners must comply with the UK Bribery Act 2010 and local anti-corruption laws.</li>
        <li>Partners must refuse unofficial payment demands, and tell us if one is made in connection with our business.</li>
        <li>Partners must keep accurate records and issue truthful invoices and delivery documents.</li>
      </ul>
      <p>Our own standards are set out in our <a href="../anti-bribery/">anti-bribery and corruption policy</a>.</p>

      <h2>4. Sanctions, money laundering and tax</h2>
      <ul>
        <li>Partners must comply with UK, UN, EU and US sanctions, and tell us at once if they, their owners, or any vessel or party involved in our business becomes the subject of sanctions.</li>
        <li>Partners must not help anyone evade tax or duty, including by misdescribing duty-free or tax-free fuel or supplying it to a vessel that is not entitled to it.</li>
        <li>Partners must take and receive payments only through accounts held in their own name.</li>
      </ul>

      <h2>5. Quality, quantity and documents</h2>
      <ul>
        <li>Partners must deliver product that meets the agreed specification (for example ISO 8217 or EN 590) and is free of contamination and adulteration, in the full quantity stated on the delivery note.</li>
        <li>Partners must take, seal and keep representative samples in line with recognised industry practice, and keep them for at least 90 days.</li>
        <li>Partners must issue a complete and accurate bunker delivery note or equivalent document.</li>
        <li>Partners must give us copies of samples, test results, meter or tank readings and documents on request.</li>
      </ul>

      <h2>6. Safety and the environment</h2>
      <p>Partners must comply with MARPOL, local port and environmental rules, and recognised safety standards for fuel transfers. They must use trained and competent crews and drivers and equipment in good, certified condition, and have spill prevention and response arrangements in place. Any spill, accident or near miss during one of our deliveries must be reported to us at once.</p>

      <h2>7. People</h2>
      <p>Partners must comply with the Modern Slavery Act 2015 and, where it applies, the Maritime Labour Convention 2006. They must use no forced, bonded or child labour, and must pay at least legal wages.</p>

      <h2>8. Confidentiality and non-circumvention</h2>
      <p>Information about our customers, vessels, prices and business is confidential, and partners must not use it except to carry out our order. For 24 months after any delivery that the partner has helped us arrange for a customer or vessel, the partner must not, directly or through others, offer to supply or deal with that customer or vessel without our written agreement. A partner that does so must pay us the profit we would reasonably have made on that business.</p>

      <h2>9. Insurance</h2>
      <p>Partners must hold insurance with reputable insurers that is enough to meet their liabilities under this code and under local law, and must give us evidence of it on request. For physical suppliers and delivery operators, this must include third-party, product and pollution liability cover enough to pay the full cost of the fuel and the losses a vessel or its owner could realistically suffer from off-specification or contaminated fuel, a short delivery or a spill, such as engine damage, fuel removal and cleaning, loss of use, and pollution clean-up.</p>

      <h2>10. Responsibility for losses</h2>
      <p>A partner is responsible for, and must indemnify Revolution Fuel against, all losses, claims, costs (including legal costs), fines and penalties arising from product that is off-specification, contaminated or short-delivered; a spill, accident or damage caused during its part of a delivery; or any breach of this code by the partner or its subcontractors. This includes claims made against us by our customers.</p>

      <h2>11. Data protection</h2>
      <p>Partners must use any personal data we share with them only to carry out our order, keep it secure, and comply with data protection law.</p>

      <h2>12. Checks, reporting and breaches</h2>
      <p>We may ask partners to confirm that they comply with this code and to provide supporting information. Concerns can be reported to <a href="mailto:fuel@revolutionfuel.com">fuel@revolutionfuel.com</a>, and we will not penalise anyone for raising a concern in good faith. If a partner breaches this code, we may suspend or end the relationship and any open order without liability, withhold payments connected with the breach, and report the matter to the authorities.</p>""",
    ),
}

# Shown on the policies index alongside the policies above.
OTHER = [
    ("terms/", "Terms and conditions of sale", "The terms on which we sell and deliver marine fuels and lubricants."),
    ("privacy/", "Privacy notice", "How we collect, use, share and keep personal data, and your rights."),
]


def pdf_name(slug):
    return POLICIES[slug].get("pdf") or f"revolution-fuel-{slug}-policy.pdf"


def page(slug, p):
    P = "../../"
    body = p["body"].replace("{P}", P)
    return dict(
        current="Company policies",
        title=f"{p['title'].capitalize()} | Revolution Fuel",
        desc=p["desc"],
        body_class="policy-page",
        body=f"""  <main id="main" tabindex="-1">
    <section class="hero">
      <img class="print-logo" src="../../brand/02_Vector_logo_set_rebuilt/RevolutionFuel_lockup-horizontal_purple.svg" alt="Revolution Fuel" width="177" height="48">
      <p class="kicker"><a href="../">Company policies</a></p>
      <h1>{p['title'][0].upper() + p['title'][1:]}</h1>
      <p>Revolution Fuel (Marine) Limited</p>
    </section>

    <section class="prose legal policy">
      <p class="updated">Version: {p['version']}. {p['approved']}</p>
      <p class="pdf-link"><a class="btn btn-outline" href="{pdf_name(slug)}" download>Download as PDF</a></p>
{body}
      <p class="terms-end">Revolution Fuel (Marine) Limited, registered in England and Wales, company number 10142387. Registered office: Silverstream House, 45 Fitzroy Street, London W1T&nbsp;6EB, United Kingdom.</p>
    </section>
  </main>""",
    )


def index_page():
    items = [(f"{s}/", p["short"], p["summary"]) for s, p in POLICIES.items()] + [("../" + h, t, d) for h, t, d in OTHER]
    # the card titles are the headings under the page's h1 (h2: an h3 straight after the h1 skips a level)
    cards = "\n".join(f'        <a class="card" href="{h}"><h2>{t}</h2><p>{d}</p></a>' for h, t, d in items)
    return dict(
        current="Company policies",
        title="Company Policies | Revolution Fuel",
        desc="Revolution Fuel's company policies: anti-bribery and corruption, terms and conditions of sale, and privacy notice.",
        body=f"""  <main id="main" tabindex="-1">
    <section class="hero">
      <h1>Company policies</h1>
      <p>How Revolution Fuel (Marine) Limited does business: our commitments to customers, suppliers and partners.</p>
    </section>
    <section class="policy-list">
      <div class="cards">
{cards}
      </div>
    </section>
  </main>""",
    )


def pages():
    out = {"policies/index.html": index_page()}
    for slug, p in POLICIES.items():
        out[f"policies/{slug}/index.html"] = page(slug, p)
    return out
