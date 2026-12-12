import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { canPublishTestimonial, ltAccountingTestimonial } from '../src/data/lt-accounting-testimonial.mjs';

// Synthetic validation tokens, NOT a client quotation or proposed testimonial.
const fixture = {permission:'approved', wording:'exact-source', sourceReference:'TEST-ONLY', attribution:'TEST-ONLY', paragraphs:['TEST-ONLY']};
test('owner-approved testimonial is the exact reviewed excerpt and attribution only', () => {
  assert.equal(canPublishTestimonial(ltAccountingTestimonial), true);
  assert.deepEqual(ltAccountingTestimonial.paragraphs, ["I'm so proud of our website."]);
  assert.equal(ltAccountingTestimonial.attribution, 'Leslie Thomas, LT Accounting Services');
  assert.equal(ltAccountingTestimonial.permission, 'approved');
  assert.equal(ltAccountingTestimonial.wording, 'exact-source');
});
test('publication requires exact wording, source and explicit permission', () => {
  assert.equal(canPublishTestimonial(fixture), true);
  for (const key of Object.keys(fixture)) {
    const candidate = {...fixture};
    delete candidate[key];
    assert.equal(canPublishTestimonial(candidate), false, key);
  }
  for (const permission of ['pending', 'declined', undefined]) {
    assert.equal(canPublishTestimonial({...fixture, permission}), false);
  }
  for (const paragraphs of [[], [''], ['   '], [null]]) {
    assert.equal(canPublishTestimonial({...fixture, paragraphs}), false);
  }
  assert.equal(canPublishTestimonial({...fixture, wording:'paraphrase'}), false);
});
test('component escapes source text and does not invent ratings or attribution', () => {
  const component = readFileSync(new URL('../src/components/ClientTestimonial.astro', import.meta.url), 'utf8');
  assert.ok(component.includes('publish && testimonial'));
  assert.ok(component.includes('{paragraph}'));
  assert.ok(component.includes('{testimonial.attribution}'));
  assert.ok(!component.includes('set:html'));
  assert.ok(!component.includes('ReviewRating'));
});
test('emitted case study contains the approved quote once and the approved Revision 3 copy', () => {
  const raw = readFileSync(new URL('../dist/work/accounting-practice-website/index.html', import.meta.url), 'utf8');
  const html = raw.replace(/&#39;|&#x27;|&apos;/g, "'");
  assert.equal(html.split("I'm so proud of our website.").length - 1, 1);
  assert.equal(html.split('Leslie Thomas, LT Accounting Services').length - 1, 1);
  assert.equal(html.split('id="client-feedback-heading"').length - 1, 1);
  assert.ok(html.includes('The published delivery'));
  assert.ok(html.includes('Four reviews supplied by the practice'));
  assert.ok(html.includes('a Client Centre with a live Stripe payment link so clients can pay their balance directly'));
  assert.ok(html.includes('Four client reviews are published on the site.'));
  assert.ok(html.includes('Closeout documentation, design and technical, was delivered as part of project handover.'));
  // Stale status and walkthrough narrative must not return.
  assert.ok(!/Three reviews|still pending|still in progress|remaining work|client walkthrough|December 2, 2026 client/i.test(html));
  // Screenshot caption carries month and year only, no day-level date anywhere on the page.
  assert.ok(html.includes('Screenshot of the public homepage, captured December 2026.'));
  assert.ok(!/\b(January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}, \d{4}\b/.test(html));
  // No individual reviewer names on this page.
  assert.ok(!/Dichelle|L\. John|Chantelle|Gail Augustus/i.test(html));
  assert.ok(!html.includes('I am very happy.'));
  assert.ok(!html.includes('nicest website'));
  assert.ok(!/private review|permission pending|not approved for public use|00:00:03|walkthrough transcript/i.test(html));
  assert.ok(!/TEST-ONLY|sourceReference|fully closed|fully paid|accepted by|handover complete/i.test(html));
});
