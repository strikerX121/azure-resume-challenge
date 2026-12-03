// Exact contiguous sentence from the attributed December 2, 2026 walkthrough
// transcript (speaker Leslie, VTT cue 00:00:03.680-00:00:12.400). No ASR repair,
// paraphrase or splice. Public use and this attribution were confirmed by the
// owner on December 3, 2026 ("Yes she's fine with her testimonial").
// These are NOT the three reviews of the accounting practice on its website.
// Keep raw transcripts, private correspondence and handover PDFs out of public/.
export const ltAccountingTestimonial = {
  permission: 'approved',
  wording: 'exact-source',
  sourceReference: 'December 2, 2026 walkthrough transcript, speaker Leslie, cue 00:00:03.680-00:00:12.400',
  attribution: 'Leslie Thomas, LT Accounting Services',
  paragraphs: ["I'm so proud of our website."],
};

export function canPublishTestimonial(value) {
  return Boolean(
    value && value.permission === 'approved' && value.wording === 'exact-source'
    && typeof value.sourceReference === 'string' && value.sourceReference.trim()
    && typeof value.attribution === 'string' && value.attribution.trim()
    && Array.isArray(value.paragraphs) && value.paragraphs.length > 0
    && value.paragraphs.every(text => typeof text === 'string' && text.trim())
  );
}
