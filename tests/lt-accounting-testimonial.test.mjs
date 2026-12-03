import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { canPublishTestimonial, ltAccountingTestimonial } from '../src/data/lt-accounting-testimonial.mjs';

// Synthetic validation tokens, NOT a client quotation or proposed testimonial.
const fixture = {permission:'approved', wording:'exact-source', sourceReference:'TEST-ONLY', attribution:'TEST-ONLY', paragraphs:['TEST-ONLY']};
test('actual testimonial remains unpublished', () => {
  assert.equal(ltAccountingTestimonial, null);
  assert.equal(canPublishTestimonial(ltAccountingTestimonial), false);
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
test('emitted case study contains no placeholder or unverified closeout', () => {
  const html = readFileSync(new URL('../dist/work/accounting-practice-website/index.html', import.meta.url), 'utf8');
  assert.ok(html.includes('The published delivery'));
  assert.ok(html.includes('Three reviews supplied by the practice'));
  assert.ok(html.includes('December 2, 2026'));
  assert.ok(html.includes('Stripe payment integration is still pending'));
  assert.ok(html.includes('closeout is still in progress'));
  assert.ok(html.includes('small increase to the moving banner text size'));
  assert.ok(!html.includes("I'm so proud of our website."));
  assert.ok(!html.includes('I am very happy.'));
  assert.ok(!html.includes('client-feedback-heading'));
  assert.ok(!/TEST-ONLY|sourceReference|fully closed|fully paid|accepted by|handover complete/i.test(html));
});
