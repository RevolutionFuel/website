# Location page text: writing brief

How to write the text for the country, island, cruising area, US state, city and port pages under `yacht-fuel/`. The text is stored in the database (`intro_text`, `guide_text`, `visitor_text` on `countries`, `islands`, `local_regions`, `cities` and `ports`) in simple Markdown, and the pages rebuild from it every hour.

Worked examples, reviewed with John: Antigua, Canary Islands, Greece, Saint Martin, Mykonos and Guernsey. These were written to the earlier, fixed three-paragraph opening; from 8 Dec 2026 openings follow the looser approach below. First examples in the new style: Gibraltar, Nice and Antigua Superyacht Marina.

## Coverage

The aim is to rank first for every location we list, not just the busy ones: the obscure places are often where yachts struggle to arrange fuel, and they bring in good business. So every page gets written text, down to individual ports and marinas.

- **Order:** countries and islands first, then cruising areas and US states, then city pages and ports, marinas, shipyards and fuel docks. Work in batches of about 20 pages, grouped by region so the research carries over; a city page goes in the same batch as its own locations. The current plan is `content/Location_Page_Batch_Plan.md`.
- **Port and marina pages are full pages in their own right,** about that location: what it is, where large yachts berth or anchor, access (length, draught, bridges, sills, tides), how fuel reaches the yacht there, the tax position, and what is nearby.
- **City pages** (a town or city with two or more locations, such as Genoa, Nice or Bodrum) cover the town as a whole: how its harbours, marinas and yards fit together, which suits which yacht, and how deliveries work across the town. The individual port and marina pages under it go into the detail of each berth, so the city page should not repeat them.
- **US state pages** cover the state as a whole and name its main superyacht berths; the port pages go into detail.
- **Every page explains its tax position,** including ports whose tax is the same as their island or country. The tax goes in the opening text. Articulate it differently on each page (different sentence structure, order and emphasis, and tie it to the specific location) so no two pages read the same.
- **Every page must say something specific to that place, and no two pages should follow the exact same format.** Google demotes sites with many near-identical pages (the same template with the name swapped), and the penalty can hit the whole site. Vary the structure, paragraph order and wording, and lead with what is distinctive about the location.
- **Same-name pairs** (Mykonos the island and Mykonos port, Nice the city and Nice Port): the island or city page covers the place as a whole; the port page covers the harbour itself, berthing and delivery there, and points to the island or city page for everything else.
- **If nothing specific is known about a place,** keep the text short and accurate rather than padding it, and flag the gaps for John.
- **Review:** text goes straight into the database. Each batch comes with a list of the pages and the facts to check. `text_reviewed_at` is set when John approves the page.

## Page order

1. **Heading** (automatic): "Yacht fuel in Antigua".
2. **Opening text** (`intro_text`): the sales pitch, tax position, products and delivery methods. Two or three short paragraphs.
3. **Products, delivery methods and tax status** (automatic, from the database with inheritance).
4. **Call to action** (automatic placeholder, to be replaced by the site-wide call-to-action module).
5. **Fuelling locations** (automatic list, where the page has them; nearby locations on port pages).
6. **Nearest transit hubs** (automatic).

On wide screens every location page has two columns: the opening text, superyacht information and guest section on the left, and the photo, the fuelling locations (or nearby locations), the nearest transit hubs and the links up in a narrower column on the right (John, 11 Dec 2026). On phones the right-hand column comes after the opening text.
7. **Superyacht information** (`guide_text`): practical guidance for captains and engineers, under `##` headings.
8. **For guests ashore** (`visitor_text`): a short bulleted list of things superyacht guests would enjoy nearby. Every page has one, including shipyards and fuel docks.
9. **Call to action again** (automatic, only on pages with superyacht or guest text).

## Main engine fuel and other products

The delivery methods and tax status in the database, and in the text, describe the **main engine fuel**: marine gas oil (MGO), auto gas oil (AGO), ultra-low sulphur diesel (ULSD) and the like. Other products follow their own rules, and the text should not suggest otherwise:

- **Jet A-1** (for a yacht's helicopter): delivery and tax can differ from the main fuel.
- **Shell Oils** (lubricants): usually supplied in pails, drums and IBCs. In France they can also be delivered in bulk by tank truck. Tax can differ from the main fuel.

Mention these products where they are listed for the place, briefly, and say that delivery and tax for them may differ.

## Search phrases: vary the wording

People search in many different ways, and each page should use the main phrasings naturally at least once. For a place called *X*, cover:

- **yacht fuel X** and **superyacht fuel X**
- **yacht bunkers X**, **superyacht bunkering X**, **bunker delivery**
- **refuel / refuelling** (a yacht, a superyacht)
- **marine fuel**, **diesel**, plus the product names and abbreviations that apply: marine gas oil (MGO), auto gas oil (AGO), ultra-low sulphur diesel (ULSD), low sulphur diesel (LSD), Gasóleo Recreo in Spain

Product wording: write "auto gas oil (AGO) to EN 590 specifications", not "diesel to the EN 590 standard (AGO)".
- **duty-free yacht fuel X** or **tax-free yacht fuel X**, wherever the tax status allows it
- the place's other names, local spellings and codes where they exist (St Maarten / Sint Maarten / SXM / Saint-Martin, Gran Canaria / Las Palmas, Genoa / Genova). Lead with the name most people search for: on Saint Martin most deliveries are on the Dutch side, so the page leads with "St Maarten (SXM)".

Where the name people search for differs from the database name, set `seo_name` on the country, island, cruising area, city or port (e.g. "St Maarten (SXM) and Saint Martin"). It replaces the name in the page title, heading and Google description. Local names and other spellings go in `aliases` (on countries, islands, cities and ports): they show on the page as "Also known as …" and feed the site search.

How to use them:

- **Tax sentence:** put "duty-free yacht fuel" or "tax-free yacht fuel" in the bold line, where it applies.
- **Later paragraphs:** work in "refuel", "bunkers" or "marine fuel" where they read naturally.
- **Superyacht information:** vary the headings ("Superyacht bunkering in X", "Where to refuel in X", "Other yacht fuel options nearby").
- **Keep it natural.** Each phrase once or twice per page is enough. Stuffing keywords reads badly and Google penalises it.

The page titles, search descriptions and section headings are generated by `scripts/build_locations.py` and already vary the wording ("Yacht Fuel X | Duty-free Superyacht Fuel Bunkers", "Yacht fuel and superyacht bunkers in X: duty-free AGO by road tanker…"). The text should complement them, not copy them.

## Opening text (`intro_text`)

The opening must read naturally, as if written for that one place. The earlier pages followed a fixed pattern ("Revolution Fuel arranges … / bold tax line / season and plan ahead") and started to sound formulaic; don't repeat it.

- **Open with the place, in a light, conversational voice.** Every opening starts with a sentence or two about the place itself, even where the tax is the headline. A little banter is welcome when it is true, e.g. "Every yacht travelling from the Mediterranean to the North Atlantic passes the Rock, and plenty of them stop to fill up on the way." Don't over-qualify obvious truths ("almost every").
- **Transit hubs:** if the location is a transit hub (`ports.transit_hub`), or sits within one, say that it is a major fuelling location (in your own words: "one of the main bunkering stops in the South Pacific", "the Channel Islands' main fuelling port").
- **Lead with why a yacht is there.** Pick the angle that fits the place best and vary it from page to page:
  - the place itself (what it is, what it is known for);
  - its position on a route (the last stop before a crossing, the first landfall);
  - a practical problem the reader has (quay space in August, few fuel stops further on);
  - the tax, where it is the headline (Gibraltar, Guernsey, the Canaries, Freeport);
  - the yacht's business there (refit, guest change, start of a charter).
- **"Revolution Fuel" can appear anywhere,** not always as the first words. Use "arranges … deliveries" (plural) when it does.
- **Weave in the main engine fuel, how it is delivered and the tax.** There is no fixed slot. The tax still goes in **bold**, once, in plain words, as a fact about this place. Mention paperwork only where there is real paperwork (customs approval in Greece, a customs warrant in Antigua, a VAT attestation in France). Use `tax_guidance` as source material; it is not trade-desk text and is not shown as-is.
- **Other products** (Jet A-1, Shell Oils) get a short mention where they are listed, noting that delivery and tax may differ (see above).
- **Two or three paragraphs of varied length.** A small place can have two short ones.
- **No fixed closing line.** End on something real: the busy season, the next fuel stop, the event that fills the berths. The call-to-action button sits under the text, so the text doesn't need one.
- **Phrases to avoid** (overused on the first pages): "with every offer" / "with each offer", "depending on the yacht and its customs status", "a useful / sensible / natural refuelling stop", "makes all the difference", "Tell us … and we will …", "Booking early is the best way to secure your preferred delivery slot".

## Superyacht information (`guide_text`)

Practical points: where large yachts berth or anchor, access limits (bridges, sills, draught, tides), clearing in, cruising permits and taxes, seasons, regattas and shows, weather (hurricane season, meltemi). Two to four `##` sections. Research each page with fresh web searches; the delivery method must match the database. Leave tax to the opening text unless something is specific to the place (e.g. Antigua's free zones).

**Delivery wording:** yachts are not always alongside; many lie stern-to. For road tanker deliveries say "by road tanker from the quayside" (or from the jetty, pier or breakwater), not "with the yacht alongside".

**Berths for truck deliveries:** where fuel comes by road tanker from a quay (commercial ports, cruise and cargo quays, town quays), say that a yacht without a berth arranged should ask us first, because we can often arrange a berth for the bunkering. Word it differently each time. Don't tell readers to arrange the berth with the port authority themselves.

## For guests ashore (`visitor_text`)

A heading "## For guests ashore in X", then five to seven bullets: one bold name and a one-line description each. Pick what superyacht guests would actually go to: dining, beaches, heritage, day trips by tender. Don't repeat the same list across pages in one town or on an island page and its ports.

## Rules

- Never tell readers to contact local suppliers directly; customers always come to Revolution Fuel.
- Don't say whether Revolution Fuel acts as trader or broker.
- Don't mention where staff are based, or suggest offices other than the London head office.
- Only state facts we are confident of. Mark anything uncertain for John to check, and leave `text_reviewed_at` empty until John has approved the page.
- British English. Short sentences. No "no surprises", no hype.
- Products, delivery methods and tax in the text must match the database (they also show in the chips below the text).
- Places with sanctions issues for a UK company are hidden from the site (`public_hidden`, with the reason in `hidden_note`): currently Yemen (UK sanctions regime) and Cuba (US secondary sanctions). Don't write text for hidden places.
