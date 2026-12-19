# Webflow: implementation notes

- Full control over titles, meta, canonical, redirects (301 rules) and sitemap in settings.
- CMS collection templates produce many pages: make each genuinely useful and unique.
- Clean semantic structure: one H1 and proper heading order; use the Designer's tags.
- Custom code for JSON-LD per template, with dynamic fields; validate.
- Check image compression and lazy loading.

## Always
- Backup and rollback plan first (references/06). Owner approves live changes.
- Snapshot before and after: scripts/seo_diff.py.
- Test the enquiry form end to end after any change.
