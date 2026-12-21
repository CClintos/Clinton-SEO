# Snapshot for {business}

Prepared {date} by {msp_name}. Site: {site_url}. Suburb and service checked: {service} in {suburb}.

## Rules for this document
- **Public pages only.** No logins, private data, forms submitted or trial accounts.
- **Deleted 90 days after the pitch if not signed** (due {delete_date}).
- Findings are opportunities with a source, not faults. We promise no position.

## Checks (free only)
1. `python scripts/crawl_audit.py {site_url} --prospect --out prospect_out`
2. `python scripts/ai_crawler_check.py {site_url} --max-urls 1`
3. `python scripts/performance_check.py {site_url}` and Google's Rich Results Test.
4. A few manual local search views (references/17).
5. Ahrefs free AI visibility checker: https://ahrefs.com/ai-visibility-checker

## Opportunities
| Opportunity | What we saw | Source or check | Effort |
|---|---|---|---|
| {opportunity_1} | {seen_1} | {source_1} | {effort_1} |
| {opportunity_2} | {seen_2} | {source_2} | {effort_2} |
| {opportunity_3} | {seen_3} | {source_3} | {effort_3} |

## What we could not see
Search Console, analytics, enquiry numbers and the Business Profile's private figures. A public snapshot cannot show them.

## Next step
{next_step}
