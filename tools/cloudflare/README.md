# Publishing the website on Cloudflare (I2, decided 18 Dec 2026)

The live site is served by a Cloudflare Worker that only serves static files (no code, no secrets, no bindings).

- `wrangler.jsonc` (repository root): the Worker's settings. It publishes `dist/`.
- `tools/cloudflare/assemble.sh`: gathers ONLY the public files into `dist/`. Anything not listed there is never
  published (scripts, tools, Supabase functions, content notes, the brand pack apart from the logo, colours and pins).
  When a new top-level page folder is added, add it to the list in this script.
- `tools/cloudflare/_headers`: response headers. Until launch it sends `X-Robots-Tag: noindex` for every file.
- `tools/cloudflare/_redirects` (at launch): the old Webflow addresses.

## Connecting it (once, in the Cloudflare dashboard)

Workers & Pages → Create → Import a repository → GitHub → `RevolutionFuel/website`, branch `main`.

- Project name: `revolution-fuel-website`
- Build command: `bash tools/cloudflare/assemble.sh`
- Deploy command: `npx wrangler deploy`
- Root directory: `/`

Every push to `main` (including the hourly rebuild) then publishes automatically. No API token is stored anywhere.

## Separation from the trade system

The same Cloudflare account will also hold the trade system on a subdomain, behind Cloudflare Access.
This Worker must never get a route on that subdomain, any binding, secret or service link to the trade system,
or its database. The trade system has its own private repository, Worker and deployment.
