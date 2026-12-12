# Phase 1: Copilot readiness resource candidate

This is a local-tested release candidate, not a deployed release. Governing copy is the December 12, 2026 Antonio Portfolio Phase Ledger and Phase 1 Content Package. Phase 0 intake and sanitized evidence live under the client-apps profile:

`C:/Users/anton/AppData/Local/hermes/profiles/client-apps/artifacts/portfolio-phase1-20261212/`

## Source and artifact

- Intake base: `5dae232a316d1586da3434040c138542df60085e`, fresh `origin/main`.
- Approved master: `src/content/resources/copilot-staff-readiness.md`, normalized SHA256 `1ede5186da941cd6c8151a9969e1cc77c1d9c5f5929c354e7fc56a2a5ea4a4d6`.
- PDF: `public/resources/ai-copilot-staff-readiness-checklist.pdf`, 10 pages, 62525 bytes, SHA256 `536fccbcd1e7955f562409c936c56d3b3fc51db034c0c09c7ae86b5221e9d7e4`.
- Static HTML: `/resources/ai-copilot-staff-readiness-checklist/`, self-canonical, rendered from that same approved master.
- PDF export is deliberately separate from the normal build. In an isolated Python environment install `reportlab==5.1.3`, then run `python scripts/export-readiness-pdf.py`. It uses bundled Vera fonts and no network. The generator checks the approved master hash and cannot write either CV alias.
- `src/data/readiness-pdf.json` records the exported PDF hash. Resource availability is checked during the build. A missing or changed/unvalidated PDF produces the approved temporary-unavailable notice and the independently rendered HTML link, not a broken PDF link. A later browser/PDF-viewer/network failure is not detectable by an ordinary anchor; no delivery state is invented.

## Tests

```
npm ci
npm run build
npm test
npm run verify
node --test tests/lt-accounting-testimonial.test.mjs
python scripts/test-release-prechecks.py
python scripts/test-portfolio-batch-a.py
python scripts/test-portfolio-catalogue-expansion.py
```

Local evidence builds use `TZ=UTC` to match the existing Linux deployment runner. The initial Windows baseline exposed an existing locale-only home-card date shift; no date-rendering source was broadened into this scope. Use `TZ=UTC npm run build` on Windows for matching local output.

`npm run verify` includes the eight Phase 1 static/unit tests. Browser QA requires Playwright Chromium and local `npm run preview -- --host 127.0.0.1 --port 4331`:

```
python scripts/test-phase1-browser.py --artifacts <evidence-directory>/browser
python scripts/test-emr-referral.py --artifacts <evidence-directory>/existing-emr
python scripts/test-portfolio-batch-a-browser.py --artifacts <evidence-directory>/existing-portfolio-browser
```

The existing contact-funnel transport checker additionally requires a read-only download of the actual gtag library at its artifacts `gtag.js`, as its existing documentation describes. Every browser checker intercepts external/write traffic; do not run these synthetic journeys on production. No live forms, leads, subscriptions, bookings or payments are authorized.

Two historical preservation assertions were updated narrowly: Batch A now protects the actual intake main rather than a pre-yellow-fever release; the EMR test permits only the approved Copilot contact URL's trailing slash. Catalogue preservation ignores only the named additive Copilot context section, leaving form, fields, scripts and booking targets exact. The contact context sits after the form so the form remains in its original initial-screen position.

## Deliberate scope exceptions and release blockers

1. Section 6C requires checking the governing LT client record before editing. Its December 4 release evidence supersedes the proposed Stripe-pending replacement. Both LT status blocks are unchanged pending marketing-approved refreshed wording through default. No financial or private handover details are included here. This means the full Phase 1 exact-copy/P1-10 condition is not yet satisfied.
2. The cloud placeholder is removed from source and local output, with local 404 recovery. Azure upload-batch does not delete existing blobs. A later authorized release needs cloud-ops, routed by default, to confirm exact-blob retirement or an approved existing-edge unavailable response, purge and apex/www readback. Do not claim the live old PDF has disappeared. No deployment workflow, Azure resource or Cloudflare configuration was changed in this candidate.
3. P1-12 is intentionally deferred. Antonio must approve this exact candidate, including the dated personal certificate-collection update, before any merge or deployment. Main push publishes immediately; there is no staging gate, PR CI, branch protection or required review observed at intake.

The shared SASSI snippet and llms account use approved team-delivery/status language. Protected resume and the out-of-scope capabilities page retain older client-reported count wording; those are separately reported for review, not silently rewritten. In the corrected SASSI article, the old growing-SaaS-product cost clause was removed as a directly contradictory product implication. The existing static-frontend/App Service architecture paragraph was retained in the architecture section. No new architecture or security claim was added.

## Safe rollback

Use a reviewed scoped revert/follow-up on fresh main, not a reset or historical whole-site rollback. Do not restore either email gate, placeholder PDF, webhook handler or false inbox/delivery claim. If the Copilot asset must be withdrawn, keep the approved unavailable notice, contact link and only independently validated reading access. Newly introduced reading-route blobs would also require explicit retirement if withdrawn after publication. The existing Azure upload, cache overrides, Cloudflare purge and public cache/CV readback remain the deployment mechanism; no live command was run here. Both CV aliases and the inert credential-compatibility stub must remain protected.
