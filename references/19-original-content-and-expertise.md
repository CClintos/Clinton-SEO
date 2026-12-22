# Phase 4b: original content and information advantage

Generic articles written from other articles add nothing. Extract real knowledge from the business and publish what only this business can say. This is also what Google's helpful content guidance and AI answer engines reward: original, useful, demonstrably expert.

## Mine the business (interview the owner, staff, sales and service records)
- The questions customers ask most, in their words. Check the inbox, phone notes, quote requests.
- Real project photos (with permission), anonymised outcomes, before and after where appropriate.
- Pricing ranges or "what drives the cost", only as the owner approves.
- Common buying mistakes and red flags they see.
- Technical explanations from the qualified person, with their name and role (with consent).
- Comparisons from experience (option A vs option B, when each is wrong).
- Calculators, checklists, surveys or data the business can produce.
- A hard problem they solved. One strong case study on a complicated job can beat ten generic posts.

## Content brief rules (templates/page-brief.md)
- Start from a customer question and a commercial reason (references/14), not from a keyword list alone.
- State the information gain: what this page will contain that the top results do not.
- Evidence: where each fact comes from (owner, official source, own measurement). Unconfirmed claims go on the do not claim list.
- Expert byline and review date where it adds trust (health, legal, money, safety, technical pages). Not mandatory on every page. On YMYL pages, the brief names the author and the qualified reviewer as separate fields, or asks who each one is; do not merge them into "write or review".
- One clear next step for the reader.

## Long and multi-part questions
Google said its December 2026 core update focused on relevance, including longer and complex questions (data/google-updates.json). A question such as "how much to replace a leaking hot water system on a weekend" has several parts: the work, the price, the fault and the timing. One good page can answer all of them.
- Find them: `gsc_opportunities.py EXPORT --mode query-length --parts` (add `--compare PREVIOUS` for change by length, and `--services` or `--places` to name your own words).
- The split is a word-list guess. A person reads the page and marks which parts it answers and which are missing (templates/page-brief.md). No script scores the page.
- Search Console leaves rare queries out of its tables, so long-query totals are understated (https://developers.google.com/search/blog/2022/10/performance-data-deep-dive).
- Improve the page that fits. Do not make a page per query: that breaks Google's scaled content abuse policy (references/20).

## Quality tests before publishing
1. Would a customer who read this contact the business or trust it more?
2. Could a competitor write the same page from the web alone? If yes, add owned knowledge or do not publish.
3. Is everything true, current and approved?
4. Does it duplicate an existing page (scripts/content_overlap.py)?

## Prioritise by value
A few high intent, high proof pages beat volume. Publishing pace follows readiness and quality (references/20), not a weekly quota.

## E-E-A-T and regulated topics
Experience, expertise, authoritativeness and trust are how Google's guidance describes quality, not a score or a ranking factor to report. Show them with real work, named people, credentials that can be checked, sources and dates. For YMYL topics follow the regulator: Ahpra and TGA (health), ASIC (finance), TPB (tax), legal conduct rules and building licence display (references/23). Ask Who, How and Why of every page (Google helpful content guidance, paraphrased, CC BY 4.0). Domains to ignore when scoring competitors: data/excluded-domains.txt. (Framework adapted from claude-seo, MIT.)

## Main content, AI drafts and authors
From Google's helpful content and AI content guidance and the quality rater guidelines (Dec 2026). Guidance, not a new ranking or style rule.
- Main content is any part of the page that directly helps it achieve its purpose, including interactive features, user contributions, tabbed sections, titles and headings (https://developers.google.com/search/docs/fundamentals/creating-helpful-content).
- Raters assess effort, originality, talent or skill, and accuracy. Unreviewed mass AI or feed pages show little to no effort, and attribution does not replace original work (https://static.googleusercontent.com/media/guidelines.raterhub.com/en//searchqualityevaluatorguidelines.pdf).
- Fact-check all AI output before publishing, including titles, meta descriptions, structured data and alt text.
- Never fabricate author profiles (AI headshots, invented names, false credentials).
- Exaggerated experience or expertise claims can be rated Low; exaggerated product claims may be.

## Refresh, merge or prune (our rule, not Google's)
Google also says to avoid quick fixes and to delete content only as a last resort (https://developers.google.com/search/docs/appearance/core-updates).
Prefer in this order: improve, then merge with a 301, then noindex, then 410 (gone). Never delete a page only for age; check traffic, links, leads and whether it answers a real question first.

## Never fabricate
Never AI-generate testimonials, reviews or case studies, or quotes from real people. Every claim has a source the owner can confirm.

## File handoff for content work (adapted from onvoyage-ai gtm-engineer-skills, MIT)
Keep the chain in the client folder: brand facts, keyword research, customer words, AI prompt targets, content plan, brief, draft, claim check, structure and copy checks, publish.
