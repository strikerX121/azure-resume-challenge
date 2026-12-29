// Local review build: renders unpublished drafts for review without any
// external requests. Writes to dist-review/, never dist/, so nothing here can
// reach the deploy pipeline (deploy.yml uploads dist/ only).
//
//   npm run build:review
//   python -m http.server 4329 --bind 127.0.0.1 --directory dist-review
//
// What it does:
//   1. Builds with THAI_VISA_PREVIEW=1 so the draft IDs in
//      src/data/review-gate.ts get routes and listing cards. RSS and the
//      sitemap still exclude them.
//   2. Post-processes every page: removes the GA tag-manager script, repoints the deferred OneSignal SDK
//      to a missing same-origin path, adds a
//      Content-Security-Policy that blocks every third-party origin (GA,
//      OneSignal, follow.it, any form submission off-site), adds noindex and a
//      visible LOCAL REVIEW banner.
//
// BaseLayout.astro is pinned byte-for-byte by test:portfolio, so review-only
// behaviour lives here rather than in the layout.

import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const OUT = 'dist-review';
const env = { ...process.env, THAI_VISA_PREVIEW: '1' };
const astro = path.join('node_modules', 'astro', 'bin', 'astro.mjs');

fs.rmSync(OUT, { recursive: true, force: true });
const run = spawnSync(process.execPath, [astro, 'build', '--outDir', OUT], { stdio: 'inherit', env });
if (run.status !== 0) process.exit(run.status ?? 1);

const CSP = [
  "default-src 'self'",
  "script-src 'self' 'unsafe-inline'",
  "style-src 'self' 'unsafe-inline'",
  "img-src 'self' data:",
  "font-src 'self'",
  "connect-src 'self'",
  "form-action 'self'",
  "frame-src 'none'",
].join('; ');

const GA_TAG = /<script async src="https:\/\/www\.googletagmanager\.com\/gtag\/js\?id=G-B7EJB7Y1HL"><\/script>/g;
const ONESIGNAL_SDK = 'https://cdn.onesignal.com/sdks/web/v16/OneSignalSDK.page.js';
const BANNER = '<aside data-review-banner style="position:relative;z-index:40;padding:.6rem 1.25rem;border-bottom:1px solid var(--color-border);background:var(--color-surface-2);color:var(--color-text-muted);font-size:.8rem;text-align:center;">LOCAL REVIEW BUILD. Unpublished draft content. Analytics, push and subscriptions are blocked.</aside>';

const walk = (dir) => fs.readdirSync(dir, { withFileTypes: true }).flatMap((e) => (e.isDirectory() ? walk(path.join(dir, e.name)) : [path.join(dir, e.name)]));
let pages = 0;
for (const file of walk(OUT).filter((f) => f.endsWith('.html'))) {
  let html = fs.readFileSync(file, 'utf8');
  if (html.includes('http-equiv="refresh"')) continue;
  html = html.replace(GA_TAG, '');
  // The push SDK loads on first interaction. Point it at a same-origin path
  // that does not exist, so a review session never contacts OneSignal.
  html = html.replaceAll(ONESIGNAL_SDK, '/review-blocked/onesignal.js');
  if (!/<meta charset="UTF-8"\s*\/?>/i.test(html)) throw new Error(`${file}: no charset meta to anchor the CSP`);
  const robots = /<meta name="robots"/i.test(html) ? '' : '<meta name="robots" content="noindex, nofollow, noarchive">';
  html = html.replace(/<meta charset="UTF-8"\s*\/?>/i, (m) => `${m}<meta http-equiv="Content-Security-Policy" content="${CSP}">${robots}`);
  const mains = html.match(/<main\b[^>]*>/g) ?? [];
  if (mains.length !== 1) throw new Error(`${file}: expected one <main>, found ${mains.length}`);
  html = html.replace(/<main\b[^>]*>/, (m) => `${m}${BANNER}`);
  if (html.includes('googletagmanager.com/gtag/js')) throw new Error(`${file}: GA tag survived`);
  if (html.includes('cdn.onesignal.com')) throw new Error(`${file}: OneSignal SDK URL survived`);
  fs.writeFileSync(file, html);
  pages++;
}
console.log(`build-review: ${pages} pages gated in ${OUT}/ (CSP, noindex, banner, GA tag removed)`);
