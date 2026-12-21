# Duda: implementation notes

Hosted builder often used by agencies, so ownership matters: confirm who holds the account and domain.

## Where settings live
- Site SEO settings (title, description, noindex, custom robots.txt or sitemap) in site settings; per page under Edit Page SEO.
- Redirects: More > Settings > URL Redirect (301 default, 302 available, CSV bulk import).
- Header HTML: site wide, or per page in Edit Page SEO. Menus differ between editor versions.

## Backup and rollback
- Settings > Site Backup: save a named version before changes and restore it if needed.
- Publishing a single page also creates an automatic backup.
- Keep a list of URLs, titles and custom code outside Duda.

## Known traps
- A redirect does nothing while a page still exists at the old address: remove the page first.
- Redirect rules take wildcards and variables; regular expressions save without error but do not work.
- Source must be a path on the same site, not a full URL.
- Hidden per device content duplicating headings.
- Site left on the agency's account when the client leaves.

## JSON-LD and tracking
- JSON-LD: header HTML. Unsupported code is removed, so check the live source.
- Consent tools cannot block header code from running; put consent dependent tags where the tool can control them.
- Tracking: GA4 or GTM once, then test in GA4 realtime.

## Read-only access
- Ask for a client or team login limited to stats or a single site (permission names unverified).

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
- https://support.duda.co/hc/en-us/articles/26519925447703-URL-Redirects
- https://support.duda.co/hc/en-us/articles/26519956078103-Site-SEO-AEO-Settings
