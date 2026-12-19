# Squarespace: implementation notes

- Page settings hold SEO title and description; site wide defaults in SEO settings.
- URL mappings handle redirects.
- Blog and collection pages generate tag and category archives: noindex or limit if thin.
- Limited schema control: use code injection for JSON-LD where necessary, then validate.
- Test form delivery and tracking.

## Always
- Backup and rollback plan first (references/06). Owner approves live changes.
- Snapshot before and after: scripts/seo_diff.py.
- Test the enquiry form end to end after any change.
