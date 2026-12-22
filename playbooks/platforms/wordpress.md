# WordPress: implementation notes

Self-hosted WordPress (WordPress.org). Hardening is in references/27; do it before SEO work on an old site.

## Where settings live
- Indexing switch: Settings > Reading > "Discourage search engines". Untick on live, tick on staging.
- URL format: Settings > Permalinks. Change it only with a redirect plan.
- Titles, descriptions, canonicals, sitemap and schema: one SEO plugin only (Yoast, Rank Math or SEOPress).
- Header, footer and menus: theme or Site Editor, changed once, not page by page.
- Redirects: the SEO plugin, a redirect plugin or server config. Keep one place.

## Backup and rollback
- Back up both the database and the files; one without the other is not a restore.
- Keep copies in more than one place (host, cloud, local) and test a restore.
- Update on staging first where the host offers it. Rollback: restore files and database from the same time.

## Known traps
- Attachment pages: off by default for installs since 6.4, still on for many older sites. Check the sitemap and `site:` results.
- `?replytocom=` comment URLs and tag, author, date and search archives can bloat the index. Noindex or limit thin ones.
- Staging left indexable, or live left with the discourage box ticked.
- Theme and plugin both printing schema or meta tags.
- Hacked, nulled or abandoned plugins creating spam pages (references/27).
- Dates: the modified date is `post_modified`. WordPress sets it on every post update, including bulk edit and plugins that save through the standard functions. The core sitemap uses it as `lastmod`; what SEO plugins use is (unverified).
- Dates check: after a bulk category, author or plugin change, look for many sitemap entries with the same new time and no text change (compare revisions). Google wants `lastmod` to mark the last significant update.

## JSON-LD and tracking
- JSON-LD: through the SEO plugin, or a code snippet plugin or child theme. Never edit a parent theme (updates overwrite it).
- Tracking: match the form plugin to tracking/snippets (Gravity Forms, Contact Form 7, WPForms, Elementor) plus tracking/ga4-bridge.js, unless GTM is in use.
- After cache or image plugin changes, run seo_diff and performance_check.py.

## Read-only access
- WordPress has no built-in view-only admin role. Ask for Search Console and GA4 view access plus exports and screenshots.
- If admin is needed, a named user per person with two-factor sign-in, removed at offboarding (references/30).

## Windows notes
- Crawl the live site: `python -I scripts/crawl_audit.py https://SITE --out crawl_out`.
- Test redirects: save `old_path,new_path` lines as CSV, then `python -I scripts/redirect_check.py https://SITE rules.csv`.
- Tools > Export gives an XML copy of content only. It is not a backup.
- Use SFTP, not FTP. Keep database dumps off the PC's synced folders if they hold customer data (references/36).

## Before and after any change
- Backup and rollback plan first (references/06). The owner approves live changes.
- Snapshot: `python -I scripts/seo_diff.py snap URL --out before.json`, again after, then `diff before.json after.json`.
- Test the enquiry form and the phone link end to end.

## Sources
Checked 2026-12-22 (sources/evidence-register.md). Menus change: confirm in the live screen.
- https://developer.wordpress.org/advanced-administration/security/backup/
- https://wordpress.org/documentation/article/settings-reading-screen/
- https://make.wordpress.org/core/2023/10/16/changes-to-attachment-pages/
- https://developer.wordpress.org/reference/functions/wp_insert_post/
- https://developer.wordpress.org/reference/functions/bulk_edit_posts/
- https://developer.wordpress.org/reference/classes/wp_sitemaps_posts/get_url_list/
- https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap
