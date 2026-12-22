# Elementor and page builders: implementation notes

A builder on top of WordPress: read wordpress.md too. These notes cover only what the builder changes.

## Where settings live
- Heading level: chosen per widget (HTML tag). Confirm one H1 per page and real headings, not styled text.
- Header, footer and archive layouts: Theme Builder templates, where the licence includes it.
- Global colours, fonts and widgets: site settings, so one change applies everywhere.
- Mobile and tablet have their own display settings: check the tap to call button and form on a phone.

## Backup and rollback
- Take the WordPress backup (database and files) first; builder layouts live in the database.
- Revision history in the editor can undo a page edit (unverified for every plan and version). It is not a backup.
- Export key templates before redesigning. Safe Mode helps tell a builder fault from a theme or plugin conflict.

## Known traps
- Text hidden per device still ships in the HTML, often twice, including a second H1.
- Popups covering content on mobile.
- Widget and add-on bloat slows pages: limit add-on packs, compress images, disable unused features.
- Template or library post types showing in the sitemap: exclude them.
- Editing generated CSS files by hand: they are rebuilt.
- Dates: builder pages are WordPress posts, so the date traps in wordpress.md apply. Whether saving a page with no visible change, or re-saving a shared template, moves page dates is (unverified).
- Dates check: the Post Info widget help describes the publication date only, so confirm where any "Updated" line comes from. On staging, note the sitemap `lastmod`, re-save the template, then compare.

## JSON-LD and tracking
- JSON-LD: prefer the SEO plugin. An HTML widget works for page-specific markup; validate it and do not duplicate the plugin's.
- Tracking: tracking/snippets/elementor-forms.js for Elementor forms, plus tracking/ga4-bridge.js unless GTM is in use.

## Read-only access
- Editing needs a WordPress login with builder access; there is no view-only mode to rely on (unverified).
- For an audit, the public site, Search Console and GA4 view access are usually enough.

## Windows notes
- Crawl the live site: `python -I scripts/crawl_audit.py https://SITE --out crawl_out`.
- `python -I scripts/html_check.py saved_page.html` on a page saved from the browser checks headings, tags and images.

## Before and after any change
- Backup and rollback plan first (references/06). The owner approves live changes.
- Snapshot: `python -I scripts/seo_diff.py snap URL --out before.json`, again after, then `diff before.json after.json`.
- Test the enquiry form and the phone link end to end.

## Sources
Checked 2026-12-22 (sources/evidence-register.md). Menus change: confirm in the live screen.
- https://elementor.com/help/
- https://elementor.com/help/post-info-widget/
