// Exact transcript is verified; public-use permission is NOT established.
// The private review and source excerpt live outside this repo and its build.
// These are NOT the three reviews of the accounting practice on its website.
// Keep raw transcripts, private correspondence and handover PDFs out of public/.
export const ltAccountingTestimonial = null;

export function canPublishTestimonial(value) {
  return Boolean(
    value && value.permission === 'approved' && value.wording === 'exact-source'
    && typeof value.sourceReference === 'string' && value.sourceReference.trim()
    && typeof value.attribution === 'string' && value.attribution.trim()
    && Array.isArray(value.paragraphs) && value.paragraphs.length > 0
    && value.paragraphs.every(text => typeof text === 'string' && text.trim())
  );
}
