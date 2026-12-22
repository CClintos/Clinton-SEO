# Squarespace: implementation notes

Hosted builder. There is no full site export, so keep your own records.

## Where settings live
- SEO title and description: each page's settings; site defaults in SEO settings (menu names unverified).
- Redirects: Developer tools > URL mappings. Rules run top to bottom; the field holds about 400 KB (around 2,500 lines).
- robots.txt: cannot be edited. Use the page's noindex option to keep a page out of search.
- Custom code: code injection, on paid plans that include it.

## Backup and rollback
- No full site export or backup. The XML export is for WordPress and leaves out style, custom CSS, drafts, product blocks and all but one blog page.
- Export products to CSV. Before changes, save page text, URLs, titles, injected code and URL mappings to the client folder.
- Rollback means pasting the old values back by hand, so record them first.

## Known traps
- Blog tag and category archives: thin pages; limit tags or keep them out of search where the option exists.
- You cannot redirect away from the home page `/`.
- An old page still live at the source address defeats a redirect.
- Disabled or cover pages left linked, and large unoptimised banner images.
- Dates: the sitemap updates automatically when content is added or removed and cannot be edited. Where its `lastmod` comes from, and what moves it, is not documented (unverified).
- Dates check: open /sitemap.xml and compare `lastmod` and shown post dates with your own change log. Do not re-date posts to look fresh.

## JSON-LD and tracking
- JSON-LD: code injection or a code block, then validate. Check the template does not already output the same type.
- Tracking: connect GA4 in the external services settings or by code injection, not both (menu unverified).

## Read-only access
- Invite a contributor. Permissions are per role, not per page, and code injection is a separate administrator level right.
- For audits, ask for Search Console and GA4 view access instead.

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
- https://support.squarespace.com/hc/en-us/articles/205815308-URL-mappings
- https://support.squarespace.com/hc/en-us/articles/206566687-Exporting-your-site
- https://support.squarespace.com/hc/en-us/articles/216107348-Code-based-customizations
- https://support.squarespace.com/hc/en-us/articles/206537297-Contributor-roles-and-permissions
- https://support.squarespace.com/hc/en-us/articles/206543547-View-your-site-map
