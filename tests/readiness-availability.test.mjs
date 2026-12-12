import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, mkdirSync, writeFileSync, rmSync } from 'node:fs';
import { join } from 'node:path';
import { createHash } from 'node:crypto';
import { readinessPdfAvailable } from '../src/data/readiness-availability.mjs';
import { renderChecklist } from '../src/data/render-checklist.mjs';

test('missing or unvalidated PDF cannot be advertised as ready', () => {
  // Hermes supplies a profile-local scratch directory. Do not use system temp.
  const scratch = process.env.TMPDIR || process.cwd() + '/.astro';
  mkdirSync(scratch, { recursive: true });
  const root = mkdtempSync(join(scratch, 'readiness-test-'));
  try {
    mkdirSync(join(root, 'src/data'), { recursive: true });
    mkdirSync(join(root, 'public/resources'), { recursive: true });
    const bytes = Buffer.from('unit-test-only PDF bytes');
    writeFileSync(join(root, 'src/data/readiness-pdf.json'), JSON.stringify({ sha256: createHash('sha256').update(bytes).digest('hex') }));
    assert.equal(readinessPdfAvailable(root), false);
    const pdf = join(root, 'public/resources/ai-copilot-staff-readiness-checklist.pdf');
    writeFileSync(pdf, 'invalid or stale asset');
    assert.equal(readinessPdfAvailable(root), false);
    writeFileSync(pdf, bytes);
    assert.equal(readinessPdfAvailable(root), true);
  } finally { rmSync(root, { recursive: true }); }
});

test('renderer preserves check numbers, links, blank fields and escapes markup', () => {
  const html = renderChecklist('# Title\n\n26. Final check.\nEvidence: A & B\n\nCheck number: ____  Status: ____\n\nhttps://example.com/path/\n\n<script>not markup</script>');
  assert.ok(html.includes('<h3>26. Final check.</h3>'));
  assert.ok(html.includes('Check number: ____  Status: ____'));
  assert.ok(html.includes('href="https://example.com/path/"'));
  assert.ok(html.includes('A &amp; B'));
  assert.ok(html.includes('&lt;script&gt;'));
  assert.ok(!html.includes('<script>'));
});
