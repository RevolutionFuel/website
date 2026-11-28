# Database changes

Schema changes to the Revolution Fuel Website Supabase project are applied as named migrations (Supabase dashboard > Database > Migrations lists them all).

| Date | Migration | What it does |
|---|---|---|
| 2026-11-28 | `create_reference_tables` | Reference tables copied from the trade system (see the handover doc) |
| 2026-11-28 | `ports_transit_hubs` | Adds `ports.transit_hub`; marks Gibraltar, Balboa, Cristóbal, Santa Cruz de Tenerife, Horta, Mindelo, Singapore, Male, Mahé and Cape Town (39 more marked the same day by data edit; 49 in total, one per place). The fuel calculator always suggests these when near the route |
| 2026-11-28 | `products_public_catalogue` | Adds `public_visible`, `public_name`, `public_group`, `public_family`, `public_sort` and `canonical_id` to `products`; marks the website catalogue; points duplicates and local names at the product they represent; limits public read to visible products and their aliases |

## Editing the products page

In the Supabase Table Editor, `products`:
- **Show or hide** a product: `public_visible`.
- **Name on the website:** `public_name` (blank uses `name`).
- **Section:** `public_group`, one of: Marine and diesel fuels, Alternative fuels, Petrol / Gasoline, Aviation fuels, Lubricants and greases, Fluids and additives.
- **Lubricant range heading:** `public_family`.
- **Order within a section:** `public_sort` (lower first; blank sorts alphabetically after).
- **Duplicate / local name:** set `canonical_id` to the product it represents and leave `public_visible` off.

Update `updated_at` when editing; there is no trigger.
