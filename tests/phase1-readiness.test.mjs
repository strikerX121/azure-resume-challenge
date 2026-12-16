import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { createHash } from 'node:crypto';
const read = p => readFileSync(new URL('../' + p, import.meta.url), 'utf8');
const html = p => read('dist/' + p + '/index.html');
const plain = s => s.replace(/<script\b[^>]*>[\s\S]*?<\/script>/g, '').replace(/<style\b[^>]*>[\s\S]*?<\/style>/g, '').replace(/<[^>]+>/g, ' ').replace(/&amp;/g, '&').replace(/&#39;|&apos;/g, "'").replace(/&quot;/g, '"').replace(/\s+/g, ' ').trim();
const digest = p => createHash('sha256').update(readFileSync(new URL('../' + p, import.meta.url))).digest('hex');
test('P1-01 approved master is unchanged and every body block is in the static edition', () => {
  assert.equal(createHash('sha256').update(read('src/content/resources/copilot-staff-readiness.md').replace(/\r\n/g, '\n')).digest('hex'), '1ede5186da941cd6c8151a9969e1cc77c1d9c5f5929c354e7fc56a2a5ea4a4d6');
  const body = plain(html('resources/ai-copilot-staff-readiness-checklist'));
  for (const block of read('src/content/resources/copilot-staff-readiness.md').split(/\r?\n/).filter(Boolean)) {
    const expected = block.replace(/^#{1,6} |^\d+\. |^- /, '').replace(/\s+/g, ' ').trim();
    assert.ok(body.includes(expected), 'Missing approved line: ' + expected);
  }
});
test('P1-03/04/06 resource links are ungated static anchors, cloud is unavailable', () => {
  const page = html('resources');
  assert.ok(page.includes('id="copilot-staff-readiness"'));
  assert.ok(page.includes('href="/resources/ai-copilot-staff-readiness-checklist.pdf"'));
  assert.ok(page.includes('href="/resources/ai-copilot-staff-readiness-checklist/"'));
  assert.ok(page.includes('Not available yet'));
  assert.doesNotMatch(page, /PLACEHOLDER|lead-form|lead-success|Check your inbox|Download complete|type="email"|20-point/);
  assert.ok(!existsSync(new URL('../dist/resources/caribbean-cloud-readiness-checklist.pdf', import.meta.url)));
});
test('P1-07 approved CTAs and scoped fragment contracts', () => {
  assert.ok(html('services').includes('id="copilot-enablement"'));
  assert.ok(html('services').includes('This is not a setup session, licence decision or written assessment.'));
  assert.ok(html('services').includes('full audit of your Microsoft environment'));
  assert.ok(html('services').includes('href="/resources/#copilot-staff-readiness"'));
  assert.ok(read('dist/index.html').includes('Is your team ready for a useful Copilot pilot?'));
  for (const slug of ['good-chefs-saute-evenly-copilot-prompt-framework','vague-prompts-fail-quietly']) assert.ok(html('blog/' + slug).includes('staff readiness checklist'));
});
test('P1-08 Copilot preparation persists in Phase 2 guidance; email-app draft remains explicit', () => {
  const page = html('contact');
  assert.ok(page.includes('Copilot readiness'));
  assert.ok(page.includes('Include one staff task, the Copilot product you use or are considering, the people involved and up to three gaps.'));
  assert.ok(page.includes('href="/resources/#copilot-staff-readiness"'));
  assert.ok(page.includes('Open draft in my email app'));
  assert.ok(page.includes('mailto:antonio.cumberbatch@arccloudconsulting.com'));
  assert.doesNotMatch(page, />Send message<|>Sent[!<]/);
});
test('P1-10 corrected SASSI and collection surfaces are not contradictory', () => {
  const sassi = plain(html('blog/how-we-built-a-logistics-platform-on-azure'));
  assert.ok(sassi.includes('Naeem was the primary application developer'));
  assert.ok(sassi.includes('Editorial update:'));
  assert.doesNotMatch(sassi, /built the entire platform|200\+|20 minutes|fully managed product|genuinely multi-tenant|only the ones that need a human decision/);
  const fever = plain(html('blog/yellow-fever-vaccine-trinidad'));
  assert.ok(fever.includes('Update, December 3, 2026:'));
  assert.ok(fever.includes('Collected December 3, 2026'));
  assert.doesNotMatch(fever, /Office calls in three days|then collection once the office calls/);
});
test('P1-11 protected CV aliases are unchanged', () => {
  for (const file of ['Antonio-Cumberbatch-CV-2026.pdf','resume.pdf']) {
    assert.equal(digest('public/' + file), 'a7afbd123e6edca84bcdef7d902e44f91432ef40779e7e7496c36fb4b06da1a4');
    assert.equal(digest('dist/' + file), digest('public/' + file));
  }
});
