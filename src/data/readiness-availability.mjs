import { readFileSync, existsSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { resolve } from 'node:path';
// Build-time validation, not a claim to detect a later browser/network failure.
// Astro prerenders bundled modules, so resolve from the npm project root.
export function readinessPdfAvailable(root = process.cwd()) {
  const metadata = JSON.parse(readFileSync(resolve(root, 'src/data/readiness-pdf.json'), 'utf8'));
  const path = resolve(root, 'public/resources/ai-copilot-staff-readiness-checklist.pdf');
  if (!existsSync(path)) return false;
  const bytes = readFileSync(path);
  return createHash('sha256').update(bytes).digest('hex') === metadata.sha256;
}
