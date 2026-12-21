# Migration runbook

Guide: references/26-site-migration.md. Record owner, launch date and rollback plan at the top.

- Client and site:
- Old and new URL or domain:
- Launch window and who approves:
- Rollback plan:

## 1. Registrant and access check
- [ ] auDA registrant check: the licence is held by the client entity (ABN or ACN) and is eligible (whois.auda.org.au, registrar). Change of registrant done first if the designer or agency holds it.
- [ ] Access to registrar, DNS, hosting, CMS, GSC (old and new), GA4, GTM, Business Profile.

## 2. Baseline and URL inventory
- [ ] Full crawl (`scripts/crawl_audit.py`) and element snapshot (`scripts/seo_diff.py snap`).
- [ ] GSC pages and queries export, GA4 landing pages and key events, backlinks (GSC Links, Bing), server logs.
- [ ] Old URLs from the Internet Archive (`scripts/wayback_urls.py`), PDFs and images included.
- [ ] Backup taken and restore tested.

## 3. URL map
- [ ] 1:1 map saved as CSV `old_path,new_path`; no mass redirects to home.
- [ ] Pages with no equivalent listed for 410 or 404 and approved by the owner.

## 4. Build and test (staging)
- [ ] Staging is noindex and password protected.
- [ ] Titles, headings, schema, hreflang, image URLs, internal links, canonicals carried over.
- [ ] GA4, GTM, forms, call tracking and key events tested.

## 5. Launch
- [ ] Staging noindex, robots blocks and passwords removed from the live site.
- [ ] Redirects live, one hop, permanent. `python scripts/redirect_check.py BASE map.csv` passes.
- [ ] New sitemap submitted; robots.txt checked.
- [ ] Change of Address (domain or subdomain moves only; not HTTP to HTTPS, www or path moves), for every verified variant.
- [ ] Keep redirects at least 1 year. Keep the old domain registered.
- [ ] Update Business Profile, citations, social, ads, signatures, key backlinks.

## 6. Checks after launch
| Day | Check | Done | Notes |
|---|---|---|---|
| 1 | Forms and tracking, noindex, redirects, 404s | | |
| 3 | Crawler errors in logs (`scripts/bot_log_check.py`) | | |
| 7 | GSC indexing and sitemaps | | |
| 14 | Traffic by landing page against baseline | | |
| 30 | GSC clicks and queries, leads | | |
| 60 | Old URLs still getting hits; map gaps | | |
| 90 | Report to owner; decide redirect and domain retention | | |
