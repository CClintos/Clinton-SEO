# Phase 7: measurement

## Weekly (30 minutes)
1. Search Console: errors, manual actions, security issues, indexing of new pages, clicks and impressions for changed pages.
2. GA4 and the lead register: enquiries by source and landing page, qualified and won (references/16, scripts/lead_report.py).
3. Business Profile: calls, directions, reviews added.
4. Log in the change log. Decide next wave. Pause new pages if problems show.

## Monthly
- Re-run the fixed list of buyer questions in AI tools and record who is named. Check Bing AI citations and Search Console AI reports if present.
- Review top queries: impressions with no clicks, positions 8 to 20, new queries without pages.
- Competitor check: new pages, new links.
- Refresh dated pages. Re-check prices and facts.

## Expectations (be honest with the owner)
- New pages take weeks to index and months to rank. Early signs: impressions up, indexed pages up, average position improving.
- Local and AI are separate channels with their own drivers (distance, reviews and listings for maps; rankings and third party mentions for AI). Track each separately.
- Brand searches dominate early clicks. Non brand clicks appear later.
- Tracking started late means early leads have no source. Fix tracking first.

## Seasonality and the adaptive loop
Compare year on year for seasonal businesses. Pick the next action from the biggest constraint (references/21).

## Reports
Lead with the result. Table of before and now. Say what is measured, what is inferred, what is unknown. Name next three actions. Template: templates/weekly-routine.md.

GA4 check: templates/ga4-audit-checklist.md. Google AI clicks by page also show in GA4 once Search Console is linked and its report collection is published (references/12). Dashboard: templates/looker-studio-spec.md. Archive Search Console monthly (scripts/gsc_snapshot.py) so year-on-year reports survive the history limit.

Branded and non-brand figures: from 5 December 2026 Search Console classifies branded queries more precisely, so clicks and impressions under the branded filter may fall. Google says Search itself did not change (https://support.google.com/webmasters/answer/6211453). Note the date on any brand against non-brand comparison that crosses it.

## Bing Webmaster Tools and IndexNow
The Bing index feeds Copilot. Set up Bing Webmaster Tools (it can import from Search Console), then:
- Weekly: crawl issues and query data (`scripts/bing_wmt.py crawl SITE`, `queries SITE`). The API key comes from BING_WEBMASTER_API_KEY, one key per user, verified sites only.
- Monthly: inbound links (`bing_wmt.py links SITE`, then `--url PAGE`; merge exports with `scripts/links_merge.py`). Check AI Performance citations in the web screen.
- Backlinks compare: the web screen lets you view backlinks to other sites and compare against up to 2 other sites (per research; this single wording is used everywhere in the skill). Confirm the limit in the live screen. It is a manual export: the API covers verified sites only.
- After publishing: `scripts/indexnow.py HOST KEY --diff before.json after.json` (or `--sitemap URL --since DATE`). Send only changed, canonical, 200 pages. It does not notify Google. Up to 10,000 URLs a POST. 200 accepted, 202 key check pending, 403 key file wrong or missing, 422 URL not on the host or key mismatch, 429 too many requests.
- Key file: 8 to 128 letters, digits or dashes, saved as KEY.txt in the site root, holding only the key.
- URL Submission API limits vary by site: read the live figure with `bing_wmt.py quota SITE`.
- Microsoft's notice retires the legacy SOAP and XML (POX) APIs on 31 August 2026. The script uses the JSON endpoint.

## Rank tracking
Free option: SerpBear, self-hosted, fed by a licensed SERP API (integrations/serpbear.md).
- Track only the top 5 to 10 money keywords, weekly. 10 keywords weekly is about 43 searches a month per client. The SerpApi free plan (250 a month across all clients) covers about 5 clients, with nothing left for clustering.
- Never use SerpBear's proxy mode or direct scraping of Google.
- Its searches share the free quota in the usage ledger (`CLINTON_SEO_LEDGER`, templates/api-usage-ledger.csv): add the month's figure there.
- Past position 30: rank trackers may show sudden drops from about 16 December 2026, because Google is reported to ask signed-out desktop searches to sign in after three pages (trade press; no Google documentation; could change). Check Search Console before acting. Write "not checked beyond position 30", never that the keyword has dropped out. `scripts/serp_fetch.py` warns above `--depth 30` and records `depth_checked`.
- Reports: Search Console average position and clicks come first. A tracked position is one sample from one place and device. Map pack visibility is a geo grid job.
