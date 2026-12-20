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
