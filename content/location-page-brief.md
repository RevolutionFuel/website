# Location page text: writing brief

How to write the text for the country, island, cruising area and port pages under `yacht-fuel/`. The text is stored in the database (`intro_text`, `guide_text`, `visitor_text` on `countries`, `islands`, `local_regions` and `ports`) in simple Markdown, and the pages rebuild from it every hour.

Worked examples, reviewed with John: Antigua, Canary Islands, Greece, Saint Martin, Mykonos and Guernsey.

## Coverage

The aim is to rank first for every location we list, not just the busy ones: the obscure places are often where yachts struggle to arrange fuel, and they bring in good business. So every page gets written text, down to individual ports and marinas.

- **Order:** countries and islands first, then cruising areas, then ports, marinas, shipyards and fuel docks. Work in batches of about 20 pages, grouped by region so the research carries over.
- **Port and marina pages are full pages in their own right,** about that location: what it is, where large yachts berth or anchor, access (length, draught, bridges, sills, tides), how fuel reaches the yacht there, the tax position, and what is nearby.
- **Every page explains its tax position,** including ports whose tax is the same as their island or country. Articulate it differently on each page (different sentence structure, order and emphasis, and tie it to the specific location) so no two pages read the same.
- **Every page must say something specific to that place, and no two pages should follow the exact same format.** Google demotes sites with many near-identical pages (the same template with the name swapped), and the penalty can hit the whole site. Vary the structure, paragraph order and wording, and lead with what is distinctive about the location.
- **Same-name pairs** (Mykonos the island and Mykonos port): the island page covers the island as a whole; the port page covers the harbour itself, berthing and delivery there, and points to the island page for everything else.
- **If nothing specific is known about a place,** keep the text short and accurate rather than padding it, and flag the gaps for John.
- **Review:** each batch comes with a list of the pages and the facts to check. `text_reviewed_at` is set when John approves the page.

## Page order

1. **Heading** (automatic): "Yacht fuel in Antigua".
2. **Opening text** (`intro_text`): the sales pitch, tax position, products and delivery methods. Two or three short paragraphs.
3. **Products, delivery methods and tax status** (automatic, from the database with inheritance).
4. **Call to action** (automatic placeholder, to be replaced by the site-wide call-to-action module).
5. **Fuelling locations** (automatic list, where the page has them).
6. **Nearest transit hubs** (automatic).
7. **Superyacht information** (`guide_text`): practical guidance for captains and engineers, under `##` headings.
8. **For guests ashore** (`visitor_text`): a short bulleted list of things superyacht guests would enjoy nearby.
9. **Call to action again** (automatic, only on pages with superyacht or guest text).

## Search phrases: vary the wording

People search in many different ways, and each page should use the main phrasings naturally at least once. For a place called *X*, cover:

- **yacht fuel X** and **superyacht fuel X**
- **yacht bunkers X**, **superyacht bunkering X**, **bunker delivery**
- **refuel / refuelling** (a yacht, a superyacht)
- **marine fuel**, **diesel**, plus the product names and abbreviations that apply: marine gas oil (MGO), auto gas oil (AGO), ultra-low sulphur diesel (ULSD), low sulphur diesel (LSD), Gasóleo Recreo in Spain

Product wording: write "auto gas oil (AGO) to EN 590 specifications", not "diesel to the EN 590 standard (AGO)".
- **duty-free yacht fuel X** or **tax-free yacht fuel X**, wherever the tax status allows it
- the place's other names, local spellings and codes where they exist (St Maarten / Sint Maarten / SXM / Saint-Martin, Gran Canaria / Las Palmas). Lead with the name most people search for: on Saint Martin most deliveries are on the Dutch side, so the page leads with "St Maarten (SXM)".

Where the name people search for differs from the database name, set `seo_name` on the country, island, cruising area or port (e.g. "St Maarten (SXM) and Saint Martin"). It replaces the name in the page title, heading and Google description.

How to use them:

- **Opening sentence:** pair two phrasings, e.g. "Revolution Fuel arranges yacht fuel and superyacht bunkering throughout Antigua…" Don't repeat the same opening across pages word for word; vary it ("yacht fuel and superyacht bunker deliveries", "duty-free yacht fuel and superyacht bunkering").
- **Tax sentence:** put "duty-free yacht fuel" or "tax-free yacht fuel" in the bold line, where it applies.
- **Later paragraphs:** work in "refuel", "bunkers" or "marine fuel" where they read naturally.
- **Superyacht information:** vary the headings ("Superyacht bunkering in X", "Where to refuel in X", "Other yacht fuel options nearby").
- **Keep it natural.** Each phrase once or twice per page is enough. Stuffing keywords reads badly and Google penalises it.

The page titles, search descriptions and section headings are generated by `scripts/build_locations.py` and already vary the wording ("Yacht Fuel X | Duty-free Superyacht Fuel Bunkers", "Yacht fuel and superyacht bunkers in X: duty-free AGO by road tanker…"). The text should complement them, not copy them.

## Opening text (`intro_text`)

- **Paragraph 1:** what we do there and where (the main ports and marinas by name), then the products and how they are delivered (road tanker, bunker barge, pipeline). Say if yachts must be alongside.
- **Paragraph 2:** the tax position in **bold**, in plain words, with what it means for the yacht: paperwork, customs warrants, approval times. Use `tax_guidance` as source material; it is not trade-desk text and is not shown as-is.
- **Paragraph 3:** the season, busy periods and a reason to book early or plan ahead. "Booking early is the best way to secure your preferred delivery slot" works; avoid corny lines.
- **Wording:** "Revolution Fuel arranges … deliveries" (plural).

## Superyacht information (`guide_text`)

Practical points: where large yachts berth or anchor, access limits (bridges, sills, draught, tides), clearing in, cruising taxes, seasons, regattas and shows, weather (hurricane season, meltemi). Two to four `##` sections.

## For guests ashore (`visitor_text`)

A heading "## For guests ashore in X", then five to seven bullets: one bold name and a one-line description each. Pick what superyacht guests would actually go to: dining, beaches, heritage, day trips by tender.

## Rules

- Never tell readers to contact local suppliers directly; customers always come to Revolution Fuel.
- Don't say whether Revolution Fuel acts as trader or broker.
- Don't mention where staff are based, or suggest offices other than the London head office.
- Only state facts we are confident of. Mark anything uncertain for John to check, and leave `text_reviewed_at` empty until John has approved the page.
- British English. Short sentences. No "no surprises", no hype.
- Products, delivery methods and tax in the text must match the database (they also show in the chips below the text).
