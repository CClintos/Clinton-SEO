# WordPress: implementation notes

- Use shared templates: change header, footer, navigation once in the theme or site editor, not per page.
- SEO plugin (Yoast, Rank Math, SEOPress, one only) controls titles, descriptions, canonicals, sitemap and schema; do not double up with theme schema.
- Back up database and files before updates (host backup plus plugin). Test on staging if available.
- Vet plugins and themes: install only from trusted sources, remove unused ones, update core, themes and plugins. Hacked or nulled plugins are a common cause of spam pages.
- Check: permalink structure, noindex on staging, search result and tag archives not bloating the index, forms (Gravity Forms, Contact Form 7, WPForms) deliver and track a GA4 event.
- Lead tracking: install the matching snippet from tracking/ for the form plugin (Gravity Forms, Contact Form 7, WPForms, Elementor) plus tracking/ga4-bridge.js, unless GTM is in use.
- Cache and image plugins: test after changes with scripts/seo_diff.py and performance_check.py.

## Always
- Backup and rollback plan first (references/06). Owner approves live changes.
- Snapshot before and after: scripts/seo_diff.py.
- Test the enquiry form end to end after any change.
