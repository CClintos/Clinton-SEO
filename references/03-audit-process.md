# Phase 2: audit process

Run in this order. Record each finding as measured or inferred, with a fix, an owner decision needed (Y/N) and effort.

1. Indexing and crawl: GSC coverage, sitemap status, pages discovered but not indexed, spam or hacked URLs (return 410 for removed junk), robots.txt (do not block useful AI or search crawlers without a reason; blocking is a choice for the owner), canonical tags, redirects (no chains, no double slash), HTTPS, www vs non www.
2. Technical: Lighthouse mobile on one page per template first (home, service, guide, contact), then only pages that matter (scripts/performance_check.py). A perfect score does not guarantee rankings, render blocking scripts (defer analytics), image formats and sizes, security headers and CSP.
3. On page: unique, accurate title (key phrase first, brand last; about 50 to 60 characters is a display guideline, not a rule), meta description with a reason to click, one H1 matching the search intent, headings, internal links, alt text, a call to action above the fold and a working mobile call button.
4. Content: thin or duplicate pages (merge with 301, see lessons), pages that match intent, E-E-A-T signals (named author, dates, "reviewed" date, real address, about page, proof), readability.
5. Local: name, address, phone consistency, Business Profile completeness (categories, services, hours, photos, products, posts, description; public Q&A was replaced by Google's AI "Ask" in Dec 2025, so put common questions on the website and in services and description), reviews count and recency, location pages (see 04), service area claims that are true.
6. Schema: LocalBusiness or a subtype with a stable @id, Service, Article for guides, FAQPage only if it matches visible FAQs (optional: FAQ rich results stopped in May 2026), BreadcrumbList. Validate JSON parses (scripts/schema_validate.py), test eligible types in the Rich Results Test and the rest in the Schema Markup Validator.
7. AI search: does the site answer questions directly near the top of each page, are facts consistent, dated and attributed, is the business mentioned on third party sites, llms.txt is optional and experimental (Google does not use it), are AI crawlers allowed.
8. Rankings and click gaps (from GSC, last 28 days): pages with many impressions and no clicks (fix title and description), positions 8 to 20 (push with content and links), queries with no matching page (new page), brand vs non brand split.
9. Conversion: GA4 lead events work, forms work on mobile, Clarity recordings of mobile visits, page speed, trust signals (reviews, proof) near the form.
10. Competitors: run references/18 for each key search cluster (business and search competitors); read their pages: page types, angle, proof, FAQs, how they use dates and authors, third party profiles, backlinks (free checker). Copy structure that is honest. Do not copy claims you cannot back.

Mark every finding confirmed, evidence informed or experimental (references/20). Add the commercial view (references/14), CRO review (15), lead tracking check (16) and advanced local (17). Automate evidence with scripts/crawl_audit.py, internal_links.py, conversion_check.py, schema_validate.py.

Deliver: a prioritised list (quick wins this week, one to four weeks, later), a baseline table, and a short decisions list for the owner.

## Local checks depend on the business type
Check the Business Profile type first (storefront, service-area or hybrid: templates/business-profile.md). A service-area business (a mobile tradie) hides its address on purpose, so SAB profiles skip the map-embed check and the address-consistency check: never report "missing address" for one. Instead check the service areas and that the phone and name match the website. Score the profile with templates/gbp-scorecard.md.

## Running the crawl (scripts/crawl_audit.py)
`python scripts/crawl_audit.py https://client.example.com.au --out crawl_out` crawls politely (0.5 s between requests; 429 and 503 retried with Retry-After), reads robots.txt with the crawler's own group, and finds pages through sitemap indexes (including .gz) as well as links. If it says no pages could be read (exit 2), there is no audit yet: fix the address or access first, and never report it as a clean site. What each flag is for:
| Need | Use |
|---|---|
| A prospect's site, before any agreement | `--prospect`: 1 request a second or slower, 200 page cap, normal pages only. Nothing else without the owner's go-ahead |
| Big site or a calendar or filter trap | `--max`, `--max-per-pattern`, `--include` and `--exclude` regexes; query-string URLs are counted, not crawled |
| Stopped part way | `--resume` in the same `--out` folder |
| Does JavaScript change what is on the page? | `--rendered` (uses an installed Chrome or Edge; skipped cleanly if none): title, canonical, H1, links, words and forms before and after |
| Phone, ABN, licence number consistency | `--extract phone,abn,licence` or `name=REGEX` |
| Hacked, injected or abused sections | `--topic-check`: off-topic folders, spam words, language mismatches (candidates only) |
Read the summary in this order: sitemap problems (listed but noindex, redirecting, 404, canonicalised elsewhere), redirect chains and loops, soft 404s, pages linked but missing from the sitemap, staging hosts, templated metadata. Then run `internal_links.py` (it resolves redirects first, so a page linked only through a redirect is not called an orphan). The script measures; you interpret, and every finding still gets a confidence label (references/20). Do not crawl a client's site while they are mid-migration or on weak hosting without agreeing a window.

## JavaScript, mobile parity, pagination and filters
Sources: Google Search Central JavaScript SEO basics, mobile-first, pagination and faceted navigation docs (CC BY 4.0, paraphrased; checked 2026-12-22).

**Raw against rendered.** Fetch the HTML without JavaScript and compare it with the rendered page (`crawl_audit.py --rendered`, or the URL Inspection live test). Google renders pages that return 200, but the render can be delayed.
- Title, canonical, main content and links should be in the raw HTML. A canonical added by script must match any canonical in the HTML, with only one on the page.
- A `noindex` in the raw HTML can stop rendering, so script cannot reliably remove it.
- Google finds links only in `<a href>`. Click handlers and `#/page` fragment links are not reliable: use real paths (History API).
- Single-page apps: a "not found" view that returns 200 is a soft 404. Send it to a URL that returns 404, or add `noindex` to that view.

**Mobile-first parity.** Google indexes the mobile version. Check it has the same main content, headings, title, description, image alt text, structured data and robots meta as desktop. Content that loads only after a tap, swipe or typing may not be seen. Do not block mobile CSS or JavaScript in robots.txt.

**Pagination.**
- Each page has its own URL (`?page=2`, not a `#` fragment) and its own self canonical. Never point the canonical of later pages at page 1.
- Link to the next page with `<a href>`. Google no longer uses `rel=next` and `rel=prev`.
- "Load more" and infinite scroll need crawlable page URLs behind them.

**Filters (faceted navigation).**
- Filtered views that should not rank: block them in robots.txt (canonical or `nofollow` are weaker).
- Filtered views that should rank: join parameters with `&`, keep path filter order the same every time, no repeated filters, and return 404 (not a redirect) for combinations with no results and for pages past the end.
