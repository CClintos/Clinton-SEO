# Static HTML (the original Adroit setup): implementation notes

Plain files on a web host. Nothing is shared automatically, so consistency is the work.

## Where settings live
- Titles, descriptions, canonicals and schema: inside each HTML file.
- Redirects and headers: server config (.htaccess or equivalent).
- robots.txt and sitemap.xml: files in the web root. llms.txt is optional.
- Deploy route: the one the owner approves (SFTP, cPanel, CI).

## Backup and rollback
- `python -I scripts/backup_verify.py PATH TAG` makes a copy and checks its hash.
- Keep a change log and a full download or repository copy. Rollback: put the backup file back.
- Back up .htaccess first; one bad line can take the whole site down.

## Known traps
- Nav, footer and script edits missed on some files.
- Sitemap, hub pages and internal links not updated with a new page.
- Old `.bak`, test or draft files publicly reachable.
- Soft 404s: a missing page returning 200.
- Both `.html` and clean URLs, or www and non-www, serving the same page.

## JSON-LD and tracking
- JSON-LD: paste from templates/jsonld-snippets.html, edit, then run schema_validate.py.
- Tracking: GA4 or GTM snippet on every page plus tracking/ga4-bridge.js unless GTM is in use.

## Read-only access
- A downloaded copy of the files is enough for an audit. Ask for that before any FTP or cPanel login.

## Windows notes
- `python -I scripts/html_check.py SITEFOLDER` and `python -I scripts/check_copy.py SITEFOLDER`.
- `python -I scripts/schema_validate.py SITEFOLDER`
- Test redirects: save `old_path,new_path` lines as CSV, then `python -I scripts/redirect_check.py https://SITE rules.csv`.
- Watch for CRLF or encoding changes when editing on Windows: keep UTF-8.

## Before and after any change
- Backup and rollback plan first (references/06). The owner approves live changes.
- Snapshot: `python -I scripts/seo_diff.py snap URL --out before.json`, again after, then `diff before.json after.json`.
- Test the enquiry form and the phone link end to end.

## Sources
Checked 2026-12-22 (sources/evidence-register.md). Menus change: confirm in the live screen.
- https://developers.google.com/search/docs/crawling-indexing/301-redirects
