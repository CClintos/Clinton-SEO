# Shopify: implementation notes

Hosted store platform. Collections are the main category pages: give each a unique introduction.

## Where settings live
- Titles and descriptions: the search engine listing section on each product, collection, page and post.
- Redirects: Content > Menus > URL redirects (export and import available).
- Theme code: Online Store > the theme's actions menu > Edit code.
- robots.txt: add a `robots.txt.liquid` template. Shopify calls this unsupported customisation; a mistake can remove all traffic.
- Sitemap is automatic. Hide a page with a `noindex` tag in theme code or the `seo.hidden` metafield set to 1.

## Backup and rollback
- Duplicate the theme before editing (Online Store > theme actions > Duplicate).
- A theme download excludes products, collections, menus, pages, posts and files: export products to CSV and keep copies of the rest.
- Rollback: publish the earlier theme copy. That does not undo content or app changes.

## Known traps
- `/collections/x/products/y` duplicates `/products/y`: check the canonical points to the product URL and that internal links use it.
- Tag filter URLs (`/collections/x/tag`) cannot be redirected; keep thin ones out of the index.
- Redirects work only when the old URL is broken, so remove or rename the old page first. Fixed paths such as `/products` cannot be redirected.
- Variant URLs (`?variant=`): confirm the canonical.
- App bloat: each app can add scripts, and removed apps can leave code in the theme. Audit both.
- Changing a handle without a redirect. Deleted products returning 404 when a close substitute exists.
- Duplicate Product schema from theme and review apps.
- Dates: blog articles have both `published_at` and `updated_at`. Check which one the theme shows and puts in `dateModified`. Whether app or bulk edits move `updated_at` or sitemap `lastmod` is (unverified).
- Dates check: the sitemap is automatic. After a bulk edit, import or app change, compare `lastmod` in the child sitemaps and shown article dates with what really changed.

## JSON-LD and tracking
- JSON-LD: usually in the theme's Liquid. Edit in the duplicate theme, preview, then validate.
- Tracking: use Shopify's own analytics integration or pixel settings for GA4 (exact screen unverified). Do not also paste gtag in the theme, or sales count twice.

## Read-only access
- Ask for a collaborator request with view permissions only. The owner gives a request code and chooses the role.
- Collaborator sign-in needs a passkey or two-step authentication. Remove it at offboarding.

## Windows notes
- `python -I scripts/schema_validate.py https://STORE/products/NAME`
- Crawl the live site: `python -I scripts/crawl_audit.py https://SITE --out crawl_out`.
- Test redirects: save `old_path,new_path` lines as CSV, then `python -I scripts/redirect_check.py https://SITE rules.csv`.

## Before and after any change
- Backup and rollback plan first (references/06). The owner approves live changes.
- Snapshot: `python -I scripts/seo_diff.py snap URL --out before.json`, again after, then `diff before.json after.json`.
- Test the enquiry form and the phone link end to end.

## Sources
Checked 2026-12-22 (sources/evidence-register.md). Menus change: confirm in the live screen.
- https://help.shopify.com/en/manual/online-store/menus-and-links/url-redirect
- https://help.shopify.com/en/manual/online-store/themes/managing-themes/duplicating-themes
- https://help.shopify.com/en/manual/promoting-marketing/seo/editing-robots-txt
- https://help.shopify.com/en/manual/promoting-marketing/seo/hide-a-page-from-search-engines
- https://help.shopify.com/en/manual/your-account/users/security/collaborator-accounts
- https://shopify.dev/docs/api/liquid/objects/article
- https://help.shopify.com/en/manual/promoting-marketing/seo/find-site-map
