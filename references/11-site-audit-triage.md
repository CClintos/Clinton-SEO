# Free site audit triage (Ahrefs Webmaster Tools, Semrush, others)

Free audits (for example Ahrefs Webmaster Tools Site Audit on a verified site) list hundreds of rows. Most are noise. Triage them.

## Fix (real)
- Title or description missing, duplicated or clearly truncated (over about 60 and 155 characters are display guidelines, low priority unless the message is cut off). Keep og: and twitter: tags in step.
- Missing or duplicate H1, missing canonical, canonical mismatch.
- Broken internal or external links (replace dead external links with the current official page).
- Orphan pages or pages with one internal link: add links from hubs and related guides.
- Missing schema or dates on guides (Article with datePublished and dateModified).
- 4xx on pages people really request (see 404 workflow below).
- Slow pages, oversized images.

## Usually ignore
- "Changed" or "new" rows, redirect rows for redirects you made on purpose, the IndexNow row, noindex on an intentional subdomain (for example a remote access portal), nofollow on official external links, text to HTML ratio on short pages, one tool's unminified CSS/JS warnings (fix only if free and safe).
- Security headers warnings that conflict with a deliberate CSP: read first.

## Process
1. Export the issue list. Group by issue type, then by page.
2. Write the exact before and after for each change (title lengths in characters) in a change file and get approval.
3. Fix in one batch with backups. Bump dateModified only on pages really changed.
4. Re-crawl and compare. Record scores before and after.

## Dates and freshness
Audit tools miss dates that mislead readers. Run `python scripts/freshness_audit.py --sitemap https://example.com.au/sitemap.xml --history DIR --gsc EXPORT`, then:
- F1 to F3 (date moved without a change, dates that disagree, future dates): fix first. They mislead readers, and rater guidelines rate fake dates Low or Lowest.
- F4 and F7 (old year on a current page, unchanged and ranking 4 to 12 with high impressions): check the facts, then make a real update or remove the claim. If nothing is wrong, leave the page alone. Old news, dated posts and case studies are fine (`--archive-pattern` for other archive paths).
- F5 (one date on most pages): look for a build step, plugin or bulk save that writes dates. It can be genuine after a real site-wide rewrite or a new launch.
- F6: replace dead sources and name the real author. "Could not check" (403, 429, timeout) is not broken: open those by hand.
- The 98%, 80%, 7-day and 12-month figures are our own heuristics. Read each finding before acting.
- "Not enough history" means no earlier snapshot with a text fingerprint: run `seo_diff.py snap --history DIR` now and check again after the next change.

## 404 and "Page Not Found" workflow (GA4)
1. In GA4, filter page title to the site's 404 title (for example "Page Not Found") and list the page paths and sources. Direct traffic to old URLs means old links, bookmarks, printed material or a past site version.
2. Ignore junk: spam probes, hacked leftovers (return 410), random query strings.
3. For every real old URL choose the best live target page; write the 301 rules in a draft file; check every source is truly dead, every target returns 200, no chains or loops.
4. Back up .htaccess (or the server config), add rules, test with curl -I on all of them plus the homepage and an unrelated page.
5. Soft 404s (for example ?p=123 URLs showing the homepage) need a proper 404 or redirect decision. Preview before live.
6. Recheck GA4 in a week.

## Why does this page not rank? (single page)
Work in order and stop at the first failure: 1. crawlable; 2. indexable (no noindex, not blocked); 3. canonical chosen as intended (URL Inspection); 4. intent: does the page type match what ranks (templates/sxo-check.md); 5. quality and original value; 6. internal and external links; 7. results page features or AI answers taking the click. For a page stuck at positions 8 to 20, compare page types before rewriting copy. (Order idea from Aleyda Solis's checklist; page types and personas adapted from claude-seo seo-sxo, MIT; the numbers are heuristics.)
