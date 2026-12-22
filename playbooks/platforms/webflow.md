# Webflow: implementation notes

Hosted visual builder with good control of on-page SEO. Changes go live only when published.

## Where settings live
- Page titles and descriptions: each page's settings; CMS templates use fields.
- Redirects: Site settings > Publishing > 301 redirects (CSV import and export). Publish to apply.
- Indexing, robots.txt and sitemap: site settings, SEO area (unverified click path).
- Custom code: site settings or per page head.

## Backup and rollback
- Site settings > Backups: automatic backups; preview before restoring. The free Starter site plan restores only the latest two.
- A restore can also change settings such as bot blocking and requeue scheduled CMS items; check them afterwards.
- A deleted page comes back only from a backup. Export the redirect CSV before editing redirects.

## Known traps
- Staging `.webflow.io` domain indexed alongside the live domain: turn its indexing off.
- Broad wildcard redirects placed above specific ones win first; add specific rules first.
- Draft or template pages linked from menus.
- CMS collection templates producing many thin pages.
- Styled text used as headings.
- Dates: the automatic sitemap has a `lastmod` for each page, tracked per page, so publishing a change sets it. Whether publishing with no content change moves it is (unverified). On CMS pages, check which date the template shows.
- Dates check: save /sitemap.xml, publish with no content change, then compare.

## JSON-LD and tracking
- JSON-LD: custom code on the template, with CMS fields, then validate a few items.
- Tracking: GA4 or GTM in site custom code or the integrations screen, once only.

## Read-only access
- Ask for a limited workspace or site role (role names and view-only availability unverified).
- The published site plus Search Console and GA4 view access cover most audits.

## Windows notes
- Crawl the live site: `python -I scripts/crawl_audit.py https://SITE --out crawl_out --rendered`.
- Rendered mode trigger: if `crawl_audit.py` reports pages with little raw HTML or no links, rerun with `--rendered` (needs Chrome or Edge) and compare.
- Test redirects: save `old_path,new_path` lines as CSV, then `python -I scripts/redirect_check.py https://SITE rules.csv`.

## Before and after any change
- Backup and rollback plan first (references/06). The owner approves live changes.
- Snapshot: `python -I scripts/seo_diff.py snap URL --out before.json`, again after, then `diff before.json after.json`.
- Test the enquiry form and the phone link end to end.

## Sources
Checked 2026-12-22 (sources/evidence-register.md). Menus change: confirm in the live screen.
- https://webflow.com/updates/lastmod-timestamp
- https://help.webflow.com/hc/en-us/articles/33961244069395-Save-and-restore-backups
- https://help.webflow.com/hc/en-us/articles/33961294898835-How-do-I-set-up-redirects-in-Webflow
