# Wix: implementation notes

Hosted builder. Several editors exist (Wix Editor, Studio, Harmony), so menu names differ.

## Where settings live
- Per page titles, descriptions, canonical, robots meta and social image: the page's SEO settings.
- Redirects: the URL Redirect Manager in the SEO area of the dashboard.
- robots.txt: editable in the SEO tools. Wix support will not help with your changes.
- Custom code and marketing integrations: dashboard settings (exact menu unverified).

## Backup and rollback
- Site History (editor > Site > Site History) restores an earlier saved or published version.
- A restore erases later changes and some elements are not affected: CMS collection content is not restored.
- Name the version before a big change. Keep your own copy of page text and titles.

## Known traps
- Redirects need a connected custom domain; free Wix addresses cannot be redirected to a paid site.
- Changing a page slug usually creates a redirect, but not for Blog pages: add those by hand.
- Redirect limit per site (5,000 reported; unverified) and no server level or htaccess control.
- Heavy apps and large media slow pages. Check the mobile layout separately.
- Dates: Wix sets sitemap `lastmod` itself, as the date the page was last updated. It does not say which actions count, so whether a publish, design or app change moves it is (unverified).
- Dates check: note `lastmod` in /sitemap.xml (follow the index) before and after a publish and compare with what really changed. Do not change shown dates without a real edit.

## JSON-LD and tracking
- JSON-LD: the page's advanced SEO or structured data fields, then validate the live page.
- Tracking: connect GA4 in marketing integrations, or custom code. Use one method only.

## Read-only access
- Invite a named collaborator with a limited role (role names unverified). No shared owner logins.
- Search Console and GA4 view access cover most audits.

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
- https://support.wix.com/en/article/setting-up-a-301-redirect-for-a-page-on-your-site
- https://support.wix.com/en/article/editing-your-sites-robotstxt-file
- https://support.wix.com/en/article/viewing-and-managing-your-site-history
- https://support.wix.com/en/article/understanding-your-sites-sitemap-file
