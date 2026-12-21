# GoDaddy Websites + Marketing: implementation notes

GoDaddy's simple builder. SEO control is limited; check what the plan allows before promising changes. This is not GoDaddy-hosted WordPress (use wordpress.md for that).

## Where settings live
- Edit in the website builder; publishing puts changes live.
- SEO wizard or page SEO settings for titles and descriptions (unverified click path).
- Redirects, robots.txt and canonical control: none confirmed (unverified). Check before changing any URL.

## Backup and rollback
- Settings > Site History: automatic backups after major changes, plus manual ones; hover a backup and choose Restore.
- A backup covers sections, text and settings, not blogs, products, appointments, marketing emails or images. Keep those separately.
- A restore removes all changes made after that backup.

## Known traps
- Renaming or deleting a page with no way to redirect it.
- Few headings and one long page trying to rank for every service.
- Reset removes the design: take a manual backup first.
- Business details differing between the site and the Google Business Profile.

## JSON-LD and tracking
- Custom JSON-LD support is limited or plan dependent (unverified). An HTML section may not place markup in the head.
- Tracking: add the GA4 ID in the builder's analytics setting where offered (unverified), then test in GA4 realtime.

## Read-only access
- Ask the owner to use GoDaddy delegate access rather than sharing the password (scope unverified; it is not view only).
- Prefer screen sharing and Search Console and GA4 view access.

## Windows notes
- Crawl the live site: `python -I scripts/crawl_audit.py https://SITE --out crawl_out --rendered`.
- Rendered mode trigger: if `crawl_audit.py` reports pages with little raw HTML or no links, rerun with `--rendered` (needs Chrome or Edge) and compare.
- There is no file export to scan: save pages from the browser and run `html_check.py` on them.

## Before and after any change
- Backup and rollback plan first (references/06). The owner approves live changes.
- Snapshot: `python -I scripts/seo_diff.py snap URL --out before.json`, again after, then `diff before.json after.json`.
- Test the enquiry form and the phone link end to end.

## Sources
Checked 2026-12-22 (sources/evidence-register.md). Menus change: confirm in the live screen.
- https://www.godaddy.com/help/back-up-my-website-32228
- https://www.godaddy.com/help/restore-my-websites-marketing-site-from-a-previous-backup-32229
