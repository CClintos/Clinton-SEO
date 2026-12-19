# Shopify: implementation notes

- Collections are the main category pages: write unique intros.
- Duplicate URLs under /collections/x/products/y are canonicalised by Shopify: verify canonical tags.
- Edit titles and descriptions per page in the admin; theme code in Liquid for templates.
- Use Shopify's built in sitemap and redirects (URL redirects tool).
- Apps add weight and script: audit them. Product schema is usually in the theme: validate with scripts/schema_validate.py.

## Always
- Backup and rollback plan first (references/06). Owner approves live changes.
- Snapshot before and after: scripts/seo_diff.py.
- Test the enquiry form end to end after any change.
