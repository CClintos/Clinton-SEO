# WooCommerce: implementation notes

- Category and product schema through the SEO plugin; ensure price and stock match visible page.
- Noindex cart, checkout, account; avoid indexing filter and sort parameter URLs.
- Unique product descriptions; variation handling to avoid duplicates.
- Track GA4 ecommerce events and revenue.
- Handle discontinued products with redirect or messaging.

## Always
- Backup and rollback plan first (references/06). Owner approves live changes.
- Snapshot before and after: scripts/seo_diff.py.
- Test the enquiry form end to end after any change.
