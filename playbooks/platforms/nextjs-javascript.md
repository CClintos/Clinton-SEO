# Next.js and JavaScript heavy sites: implementation notes

- Compare the raw HTML response with the rendered DOM: content, links, titles and canonical must exist for crawlers. Prefer server rendering or static generation for pages that must rank.
- Check that internal links are real <a href> links, not click handlers.
- Metadata via the framework's metadata API per route; avoid duplicate titles from a layout default.
- Use the URL Inspection live test in Search Console to see what Google renders.
- scripts/crawl_audit.py reads raw HTML only: use a rendered check (browser, seo-technical or Unlighthouse) for client side apps.

## Always
- Backup and rollback plan first (references/06). Owner approves live changes.
- Snapshot before and after: scripts/seo_diff.py.
- Test the enquiry form end to end after any change.
