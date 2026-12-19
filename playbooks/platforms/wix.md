# Wix: implementation notes

- Use the SEO panel per page for titles, descriptions, canonical and social data.
- Limited control of server level items: redirects via the Redirect Manager, no direct robots or htaccess edits (use the SEO settings).
- Check rendered content and mobile layout, and image size.
- Structured data can be added per page in the SEO tools.
- Test speed on key templates; reduce heavy apps.

## Always
- Backup and rollback plan first (references/06). Owner approves live changes.
- Snapshot before and after: scripts/seo_diff.py.
- Test the enquiry form end to end after any change.
