# WooCommerce: implementation notes

A shop on WordPress: read wordpress.md too. The ecommerce traps below are where most stores lose crawl budget and sales data.

## Where settings live
- Cart, Checkout, My Account and Shop pages: WooCommerce > Settings > Advanced > Page setup.
- Product and category titles, descriptions and schema: the SEO plugin plus each product and category screen.
- Product slugs and category base: Settings > Permalinks. Changing them needs redirects.
- Product list export and import: Products > All Products > Export or Import.

## Backup and rollback
- Database and files before plugin, theme or bulk price changes. Orders live in the database, so a full restore loses orders taken since the backup: restore on staging and copy only what is needed.
- Export products to CSV before bulk edits.

## Known traps
- Filter and sort parameters (`?filter_...`, `?orderby=`, price sliders) creating endless URLs: keep them out of the index and sitemap.
- Cart, checkout, account and `?add-to-cart=` links indexed or crawled.
- Product tag and attribute archives: thin duplicates of categories.
- Variations: one product page with clear options, not near-identical products.
- Manufacturer descriptions copied onto many stores; write your own.
- Discontinued or out of stock: keep with an alternative, or redirect to the closest product, not the home page.
- Price or stock in schema or the Merchant Center feed not matching the page.
- Purchase events counted twice (two plugins, or a reloaded thank-you page).

## JSON-LD and tracking
- Product schema: from WooCommerce, the theme or the SEO plugin. Use one source and run `schema_validate.py` on a product URL.
- Track GA4 ecommerce events with revenue through one plugin or GTM. Test with a low value order and check it appears once.

## Read-only access
- The Shop manager role can change products and orders; it is not read-only. Prefer exports and GA4 and Search Console view access.
- Order and customer exports are personal information: do not take them for SEO work (references/36).

## Windows notes
- `python -I scripts/schema_validate.py https://SITE/product/NAME`
- Crawl the live site: `python -I scripts/crawl_audit.py https://SITE --out crawl_out`.
- Open product CSVs as UTF-8 so names are not corrupted.

## Before and after any change
- Backup and rollback plan first (references/06). The owner approves live changes.
- Snapshot: `python -I scripts/seo_diff.py snap URL --out before.json`, again after, then `diff before.json after.json`.
- Test the enquiry form and the phone link end to end.

## Sources
Checked 2026-12-22 (sources/evidence-register.md). Menus change: confirm in the live screen.
- https://woocommerce.com/document/woocommerce-pages/
- https://woocommerce.com/document/product-csv-importer-exporter/
