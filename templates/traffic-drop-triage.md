# Traffic drop triage

Work in order and write the answer for each step before moving on. Do not change anything until the cause is named. Use the same order when telling the owner what to check.

- Client, site, date noticed, size of drop, pages or whole site:
- Which surface fell: web / images / Discover / AI features / Maps (Maps is in Business Profile performance, not Search Console):

1. **Real or tracking break?** GA4 or GTM still firing, consent banner changes, GSC data anomalies page. GSC clicks against GA4 and leads.
2. **Technical?** `scripts/seo_diff.py diff` against the last snapshot; robots.txt, noindex, canonicals, redirects, outages, Page indexing and Crawl stats, recent migration.
3. **Manual action or security issue?** Both reports in Search Console. If yes, references/27.
4. **Seasonality or demand?** 16 month view, same period last year, Google Trends. 20 December to 31 January is usually quieter for Australian businesses, so compare with the same weeks last year (`scripts/drop_triage.py --year-ago`). Compare windows of equal length with the same weekdays.
   - Public holidays in either window:
   - Office or shop closure:
   - Ad spend paused or cut:
   - Stock or booking limits:
5. **Results page or AI Overview change?** Impressions steady but clicks down means look at the live results for the lost queries and the AI data in GSC (references/21).
6. **Core update?** `python scripts/updates_check.py START END` and status.search.google.com. Wait until the rollout finishes plus at least one week, then compare the week after with the week before rollout, by page, query and device (`scripts/drop_triage.py`).

Finding:
Evidence (files):
Action and owner approval:
Review date:
