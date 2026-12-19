# Publishing the website on Cloudflare (I2, decided 18 Dec 2026)

The live site is served by a Cloudflare Worker that only serves static files (no code, no secrets, no bindings).

- `wrangler.jsonc` (repository root): the Worker's settings. It publishes `dist/`.
- `tools/cloudflare/assemble.sh`: gathers ONLY the public files into `dist/`. Anything not listed there is never
  published (scripts, tools, Supabase functions, content notes, the brand pack apart from the logo, colours and pins).
  When a new top-level page folder is added, add it to the list in this script.
- `tools/cloudflare/_headers`: response headers for the published site: security headers, including the Content-Security-Policy that lists every outside service a page may use (add a new map, chart or data service there, or it is blocked), and cache times per folder (E5, G7; 19 Dec 2026); `_headers-hidden` is added while `live-indexing` is `off`.
- `tools/cloudflare/_redirects` (at launch): the old Webflow addresses.

## Connecting it (once, in the Cloudflare dashboard)

Workers & Pages → Create → Import a repository → GitHub → `RevolutionFuel/website`, branch `main`.

- Project name: `revolution-fuel-website`
- Build command: `bash tools/cloudflare/assemble.sh`
- Deploy command: `npx wrangler deploy`
- Root directory: `/`

Until launch, Cloudflare builds from `main` (every push publishes, as John wants for now). On launch day (launch list J10):
run "Publish to live" once, then in Settings -> Build -> Branch control set the production branch to `production`, with builds
for other branches off. From then:
`main` is staging (GitHub Pages). The live site changes only when someone runs Actions -> "Publish to live",
which moves `production` up to `main`; Cloudflare then publishes it in about a minute. No API token is stored anywhere.

## Launch day: let search engines in

Set `tools/cloudflare/live-indexing` to `on` and publish. In the live copy only, the noindex tags are removed,
`robots-live.txt` becomes robots.txt and the X-Robots-Tag header (`_headers-hidden`) is left out. Staging is unchanged.

## Separation from the trade system

The same Cloudflare account will also hold the trade system on a subdomain, behind Cloudflare Access.
This Worker must never get a route on that subdomain, any binding, secret or service link to the trade system,
or its database. The trade system has its own private repository, Worker and deployment.
