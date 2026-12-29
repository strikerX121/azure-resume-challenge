# Security response headers

Status (2026-12-29): **specified, not yet served.** Owner approved adding these
headers. They cannot be shipped from this repository, see "Where headers are
set" below.

## Where headers are set

Requests to `www.antoniocumberbatch.com` and `antoniocumberbatch.com` go through
the Cloudflare Worker `portfolio-origin-proxy` (response header
`x-proxied-by: cf-worker-portfolio-origin-proxy`) to the Azure Blob Storage
static website (`$web`). Nothing in this repo controls response headers other
than `Cache-Control`:

- **Blob Storage** static website hosting only stores a fixed set of blob
  properties (`Cache-Control`, `Content-Type`, `Content-Encoding`,
  `Content-Language`, `Content-Disposition`, `Content-MD5`). It cannot serve
  arbitrary headers such as HSTS or CSP.
- **The Worker source is not in this repository** (or any local repo). It is
  managed in the Cloudflare dashboard. `deploy.yml` only purges the Cloudflare
  cache; it does not deploy the Worker.
- A `<meta http-equiv>` tag is not a substitute: browsers ignore
  `Content-Security-Policy-Report-Only`, `Strict-Transport-Security`,
  `X-Content-Type-Options`, `Permissions-Policy` and `frame-ancestors` when set
  by meta.

So the headers must be added at the Cloudflare layer, by one of:

1. **Edit the `portfolio-origin-proxy` Worker** to set them on the proxied
   response (requires Workers edit access and the current Worker source), or
2. **A Transform Rule, "Modify Response Header"**, on the zone, matching both
   hostnames (requires Zone > Transform Rules edit). This needs no Worker
   change and is the smaller blast radius.

Either is a Cloudflare configuration change, owned by `cloud-ops` / the owner,
and is not reverted by a git revert of this repo.

Note: on 2026-12-29 the live responses carried **no** `Referrer-Policy` or
`X-Frame-Options` header (checked with `curl` GET and HEAD, browser user agent,
on `/`, `/blog/`, `/contact/`, `/favicon.png`, apex and www). If those were
expected, they are not currently being served either; add them in the same
change.

## Headers to add

Set on every response from both hostnames (HTML and assets):

| Header | Value |
|---|---|
| `Strict-Transport-Security` | `max-age=31536000; includeSubDomains` (no `preload`) |
| `X-Content-Type-Options` | `nosniff` |
| `Permissions-Policy` | `camera=(), microphone=(), geolocation=()` |
| `Referrer-Policy` | `same-origin` (keep / restore) |
| `X-Frame-Options` | `SAMEORIGIN` (keep / restore) |
| `Content-Security-Policy-Report-Only` | see below |

`includeSubDomains` applies HSTS to every subdomain of `antoniocumberbatch.com`.
Confirm no subdomain is served over plain HTTP before enabling it.

### CSP (report-only first)

```
default-src 'self'; script-src 'self' 'unsafe-inline' https://www.googletagmanager.com https://cdn.onesignal.com https://static.cloudflareinsights.com; style-src 'self' 'unsafe-inline' https://onesignal.com; img-src 'self' data: https://www.googletagmanager.com https://*.google-analytics.com https://*.onesignal.com; font-src 'self'; connect-src 'self' https://*.google-analytics.com https://*.analytics.google.com https://www.googletagmanager.com https://www.google.com https://onesignal.com https://*.onesignal.com https://cloudflareinsights.com; worker-src 'self'; manifest-src 'self'; frame-src 'self' https://onesignal.com; form-action 'self' https://api.follow.it; base-uri 'self'; object-src 'none'; frame-ancestors 'self'
```

Built from what `dist/` actually loads (2026-12-29 build) plus what a headless
browser observed on the live site:

| Source | Why |
|---|---|
| `'unsafe-inline'` scripts | Astro emits inline `<script type="module">` blocks (nav, reveal, counters, analytics wrapper) and the inline gtag bootstrap. Hashes would change on every build; move to hashes or nonces before enforcing if desired. JSON-LD blocks are data, not executed, and are not affected by `script-src`. |
| `'unsafe-inline'` styles | Astro scoped `<style>` blocks and many `style=""` attributes. |
| `www.googletagmanager.com`, `*.google-analytics.com`, `*.analytics.google.com` | GA4 `gtag.js` and its `/g/collect` beacons. |
| `connect-src https://www.google.com` | GA4 also sends `/g/collect` to `www.google.com` (seen in the 2026-12-29 post-deploy probe on `/` and `/links/`). |
| `cdn.onesignal.com`, `onesignal.com`, `api.onesignal.com` | OneSignal v16 SDK, its stylesheet and API calls (loaded after first interaction). |
| `worker-src 'self'` | `/OneSignalSDKWorker.js` service worker. |
| `static.cloudflareinsights.com`, `cloudflareinsights.com` | Cloudflare Web Analytics beacon, injected by Cloudflare at the edge (not in `dist/`). |
| `form-action https://api.follow.it` | Blog subscribe form posts to follow.it. |
| `font-src 'self'` | Fonts are self-hosted under `_astro/`; there is no Google Fonts request. |

No Azure Functions call is made by the current Astro site (the visit counter is
from the retired static template), so no `*.azurewebsites.net` entry is needed.
Add one if a page starts calling the Functions API.

The CSP has no `report-uri`/`report-to`, so violations show only in the
browser console. Add a reporting endpoint if you want field data before
enforcing.

### Enforcing later

After a review period with no unexpected violations, rename the header to
`Content-Security-Policy` with the same value. Re-run the headless probe
against `/`, `/links/`, `/blog/<post>/`, `/contact/` first.
