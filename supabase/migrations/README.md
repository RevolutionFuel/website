# Database changes

Schema changes to the Revolution Fuel Website Supabase project are applied as named migrations (Supabase dashboard > Database > Migrations lists them all).

| Date | Migration | What it does |
|---|---|---|
| 2026-11-28 | `create_reference_tables` | Reference tables copied from the trade system (see the handover doc) |
| 2026-11-28 | `ports_transit_hubs` | Adds `ports.transit_hub`; marks Gibraltar, Balboa, Cristóbal, Santa Cruz de Tenerife, Horta, Mindelo, Singapore, Male, Mahé and Cape Town (39 more marked the same day by data edit; 49 in total, one per place. 14 more on 30 Nov by data edit: Fremantle, Sydney, Antibes, Nice, Barcelona, Messina, Bodrum, Rotterdam, Nuuk, Douglas, New York, Seattle, Vancouver, Ushuaia; 63 in total. Palma and Marseille on 1 Dec; 65 in total). The fuel calculator always suggests these when near the route |
| 2026-11-28 | `products_public_catalogue` | Adds `public_visible`, `public_name`, `public_group`, `public_family`, `public_sort` and `canonical_id` to `products`; marks the website catalogue; points duplicates and local names at the product they represent; limits public read to visible products and their aliases |
| 2026-11-30 | `website_submissions` | Table for website enquiries and credit applications. RLS on with no policies and privileges revoked from `anon` and `authenticated`: only the `submit-enquiry` Edge Function (service role) writes to it. Read it in the Table Editor |
| 2026-11-30 | `rebuild_pages_on_data_change` | Any insert, update or delete on `countries`, `islands`, `local_regions`, `ports` or `products` asks GitHub to run the "Build location pages" workflow, so edits are live about a minute later. Needs the Vault secret `github_workflow_token` (see below). Run by hand: `select private.request_location_build();` |

## Editing the products page

In the Supabase Table Editor, `products`:
- **Show or hide** a product: `public_visible`.
- **Name on the website:** `public_name` (blank uses `name`).
- **Section:** `public_group`, one of: Marine and diesel fuels, Alternative fuels, Petrol / Gasoline, Aviation fuels, Lubricants and greases, Fluids and additives.
- **Lubricant range heading:** `public_family`.
- **Order within a section:** `public_sort` (lower first; blank sorts alphabetically after).
- **Duplicate / local name:** set `canonical_id` to the product it represents and leave `public_visible` off.

Update `updated_at` when editing; there is no trigger.

## Automatic page rebuilds

Edits to the location tables start the GitHub workflow that rebuilds the location pages (migration `rebuild_pages_on_data_change`). It uses a GitHub token kept only in Supabase Vault:

- **Token:** a fine-grained personal access token on GitHub, repository access *Only select repositories: RevolutionFuel/website*, permission *Actions: Read and write*, nothing else.
- **Stored as:** Supabase dashboard > Project Settings > Vault (or Integrations > Vault) > Add new secret, name `github_workflow_token`.
- **Check it works:** after an edit, the repo's Actions tab shows a "Build location pages" run started by *workflow_dispatch*. Failed requests are listed in `net._http_response` (status 401 = bad or expired token, 404 = token lacks access to the repo).
- **When the token expires:** create a new one and update the secret's value; nothing else changes.
