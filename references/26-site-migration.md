# Site migration

For domain changes, redesigns, replatforms (Wix, Squarespace, WordPress rebuild) and URL changes. A redesign with no redirect map is a common way to lose leads. Work through templates/migration-runbook.md. Sources: Google site move and Change of Address pages (CC BY 4.0, paraphrased) and auDA rules (sources/evidence-register.md, checked 2026-12-22). Checklist ideas checked against public migration lists (ideas only).

Contents: Before you start; Domain registrant; URL inventory and map; Redirects; Change of Address; After launch; Git-backed sites; Top failures.

## Before you start
- One change at a time where possible: move the domain first, then change the design.
- Record a baseline: GSC clicks and queries, GA4 landing pages and key events, rankings, crawl (`scripts/crawl_audit.py`), page elements (`scripts/seo_diff.py snap`), AI visibility prompts (references/12).
- Owner signs off the plan, the URL map and the launch window. Take a backup and test the restore (scripts/backup_verify.py).

## Domain registrant (auDA)
Before any domain move or new `.au` purchase:
1. Look up the registrant on the auDA WHOIS (whois.auda.org.au) and ask which registrar holds it.
2. The licence must be held by the client entity (matching ABN or ACN) and meet the auDA licensing rules (Australian presence; for .com.au the eligibility and name rules in references/23).
3. If a web designer or old agency is the registrant, ask for a change of registrant through the registrar first. auDA rules: request in writing, the new holder must be eligible, signs a new licence agreement and pays a new licence fee.
4. **Never migrate a domain the client does not hold.**

Buying a used domain: templates/domain-purchase-check.md (compare Internet Archive topic history with the planned use). Creation dates may be missing for .com.au in WHOIS.

## URL inventory and map
Collect every old URL from: a full crawl, XML sitemaps, GSC pages, GA4 landing pages, backlinks (references/25), server logs, and the Internet Archive (`scripts/wayback_urls.py`). Include PDFs and images.
- Map 1:1 to the closest equivalent page. **No mass redirects to home.**
- A page with no equivalent returns 410 or 404 and is listed for the owner.
- Keep schema, titles, headings, internal links, GA4 and GTM events, hreflang and image URLs unless a change is planned.

## Redirects
- Use permanent redirects (301 or 308), one hop. Google can follow up to 10 hops but says to go direct; keep any chain to 3 or fewer.
- Test before and after with `python scripts/redirect_check.py https://example.com.au map.csv` (map.csv is `old_path,new_path`). Retired pages are checked separately for 410.
- Keep redirects generally **at least 1 year**, longer if the old URLs still get traffic.
- Keep the old domain registered (Google recommends at least a year; keeping it indefinitely is our advice) so nobody else can take it.
- Keep the old domain's email (MX) working if mail uses it.

## Change of Address (Search Console)
(support.google.com/webmasters/answer/9370220)
- Use for moves between domains or subdomains, after the redirects work. Do not use it for HTTP to HTTPS, www to non-www on the same domain, path moves or hosting changes.
- Verify and submit every old variant (www, non-www, subdomains in use) with the same Google account.
- Signals carry over for 180 days. Cancel only within that window.
- Also use the Bing Webmaster Tools equivalent if offered (check the live screen, unverified).

## After launch
- Remove staging noindex and robots blocks. Check robots.txt, sitemaps, canonicals, hreflang and HTTPS mixed content.
- Submit the new sitemap. Check server logs for crawler errors (`scripts/bot_log_check.py`).
- Update Business Profile, citations, social profiles, ads, email signatures and key backlinks.
- Monitor at day 1, 3, 7, 14, 30, 60 and 90 (the runbook). A medium site can take weeks to be recrawled; compare by page before calling it a loss.

## Git-backed sites
Adapted from claude-seo seo-publish (MIT): work on a branch, never push to the default branch, open a pull request only after the owner says yes, and let the owner merge.

## Top failures
1. Staging noindex or password left on after launch.
2. No URL map, or everything redirected to home.
3. Lost GA4 or GTM events and form tracking.
4. Old domain lapsed or registered to someone else.
