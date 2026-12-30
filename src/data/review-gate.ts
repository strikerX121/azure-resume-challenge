// Local review gate for unpublished drafts.
//
// A draft post stays out of every ordinary build: no route, no blog listing,
// no RSS item, no sitemap entry. Setting THAI_VISA_PREVIEW=1 (done only by
// scripts/build-review.mjs, which writes to dist-review/, never dist/) makes
// the exact draft IDs below routable and listable for local review. RSS keeps
// its plain `!data.draft` filter and the sitemap filter excludes these slugs,
// so a review build still never advertises them.
//
// To publish a reviewed draft: set `draft: false` in its frontmatter, remove
// its ID from REVIEW_DRAFT_IDS and remove it from the sitemap filter in
// astro.config.mjs.
//
// No draft is under review right now: thailand-tourist-visa-trinidad-tobago
// was published on 2026-12-30. To review a new draft, add its ID below and its
// slug to the sitemap filter, then run `npm run build:review`.

export const LOCAL_REVIEW =
  import.meta.env.THAI_VISA_PREVIEW === '1' || process.env.THAI_VISA_PREVIEW === '1';

export const REVIEW_DRAFT_IDS: string[] = [];

/** True when a post may have a route and appear in on-site listings. */
export function isRoutablePost(post: { id: string; data: { draft?: boolean } }): boolean {
  if (!post.data.draft) return true;
  return LOCAL_REVIEW && REVIEW_DRAFT_IDS.includes(post.id);
}
