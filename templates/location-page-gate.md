# Location page gate

Use before publishing any new suburb, town or service-area page, and before a batch of them. It stops thin, near-identical pages, which Google treats as doorway pages (pages made to rank for similar searches that all lead to the same place) and, at scale, as scaled content abuse. This gate applies to new pages. Never rewrite existing location pages unless the owner asks (references/04); an existing page that is working is left alone.

The numbers below are an upstream heuristic, not Google numbers: Google publishes no page counts or percentages for location pages. They are a prompt to stop and think, nothing more. Adapted from claude-seo's quality gates (MIT, credited in THIRD_PARTY_NOTICES.md).

## 1. Is the page needed?
- [ ] Real demand: Search Console, Keyword Planner, Bing or Trends evidence for this place (scripts/topical_map.py keeps only evidenced combinations), or the owner confirms real work there.
- [ ] A different page cannot serve it: run scripts/keyword_cluster.py --serps on this place and the main service page. 70% or more shared results means one page, not two (references/14).
- [ ] The business genuinely serves this place (say how: depot, staff based there, regular jobs). Do not name places the business does not serve.

## 2. Unique data points (3 or more required)
Tick at least three that are true for this place and add the actual detail. No invented facts; each needs a source or the owner's word.
- [ ] A local job (what, roughly when, with the client's permission to mention it)
- [ ] A local review (real, with the reviewer's name or initials as shown publicly; no health testimonials, references/23)
- [ ] Callout fee, travel time or response time for this place
- [ ] A council or local rule that matters (permits, water restrictions, heritage overlays, parking)
- [ ] Staff or a depot based there
- [ ] A photo taken in that area
- [ ] Other (local housing stock, common local problem, a supplier nearby), with the source:

Fewer than three: do not write or publish a page, and do not hand over a swap-the-name layout for it. List the place on the locations hub instead (with one real line where there is one), and ask the owner for the missing evidence.

## 3. Uniqueness check
Run `python scripts/content_overlap.py DRAFTS_FOLDER --all-pairs` on the draft and the sibling location pages (save drafts as HTML, or check the live pages). It prints a uniqueness figure for each pair: the share of each page's 5-word phrases that are not on the other page. A rough proxy only; the real test is whether a reader learns something place-specific.
- Primary location (head office or main service area): aim for 60% unique or more (upstream heuristic, not Google numbers).
- Secondary location: aim for 40% or more (upstream heuristic, not Google numbers).
- If the only difference is the suburb name swapped in, stop: that is the pattern doorway rules describe.

## 4. Launch batch (5-10 pages, review after 4-6 weeks)
- Batch size (5 to 10 pages, highest evidence first):
- Pages in the batch:
- Review date (4 to 6 weeks after publishing): check indexing in Search Console, impressions, and enquiries that name the place. Publish the next batch only if the first is indexed and earning impressions.

## 5. Scale warnings (upstream heuristic, not Google numbers)
- 30 or more location pages on the site (upstream heuristic, not Google numbers): stop and review every page against sections 1 to 3.
- 50 or more (upstream heuristic, not Google numbers): do not publish more without a written justification from the owner (real presence in each place, unique content for each).
- Programmatic generation (hundreds of pages from a template and a data feed) is a different, higher-risk job with its own checks (a separate 500-page threshold applies in that tool). Not for typical small business sites.

## 6. Sign-off
- [ ] Sections 1 to 4 done, unique data points recorded in the client brief history log
- [ ] Owner approved the page
- [ ] Page added to the sitemap and linked from the locations hub and the main service page
