# Phase 2: audit process

Run in this order. Record each finding as measured or inferred, with a fix, an owner decision needed (Y/N) and effort.

1. Indexing and crawl: GSC coverage, sitemap status, pages discovered but not indexed, spam or hacked URLs (return 410 for removed junk), robots.txt (do not block useful AI or search crawlers without a reason; blocking is a choice for the owner), canonical tags, redirects (no chains, no double slash), HTTPS, www vs non www.
2. Technical: Lighthouse mobile on every page (performance, SEO, accessibility), render blocking scripts (defer analytics), image formats and sizes, security headers and CSP.
3. On page: unique title (about 50 to 60 characters, key phrase first, brand last), meta description with a reason to click, one H1 matching the search intent, headings, internal links, alt text, a call to action above the fold and a working mobile call button.
4. Content: thin or duplicate pages (merge with 301, see lessons), pages that match intent, E-E-A-T signals (named author, dates, "reviewed" date, real address, about page, proof), readability.
5. Local: name, address, phone consistency, Business Profile completeness (categories, services, hours, photos, products, posts, Q&A), reviews count and recency, location pages (see 04), service area claims that are true.
6. Schema: LocalBusiness or a subtype with a stable @id, Service, Article for guides, FAQPage matching visible FAQs, BreadcrumbList. Validate JSON parses and test in the Rich Results Test.
7. AI search: does the site answer questions directly near the top of each page, are facts consistent, dated and attributed, is the business mentioned on third party sites, is llms.txt present (optional, helps some tools), are AI crawlers allowed.
8. Rankings and click gaps (from GSC, last 28 days): pages with many impressions and no clicks (fix title and description), positions 8 to 20 (push with content and links), queries with no matching page (new page), brand vs non brand split.
9. Conversion: GA4 lead events work, forms work on mobile, Clarity recordings of mobile visits, page speed, trust signals (reviews, proof) near the form.
10. Competitors: for the 3 to 5 businesses that win the searches that matter, read their pages: page types, angle, proof, FAQs, how they use dates and authors, third party profiles, backlinks (free checker). Copy structure that is honest. Do not copy claims you cannot back.

Deliver: a prioritised list (quick wins this week, one to four weeks, later), a baseline table, and a short decisions list for the owner.
