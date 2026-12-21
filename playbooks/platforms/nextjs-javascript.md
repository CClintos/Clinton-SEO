# Next.js and JavaScript heavy sites: implementation notes

- Compare the raw HTML response with the rendered DOM: content, links, titles and canonical must exist for crawlers. Prefer server rendering or static generation for pages that must rank.
- Check that internal links are real <a href> links, not click handlers.
- Metadata via the framework's metadata API per route; avoid duplicate titles from a layout default.
- Use the URL Inspection live test in Search Console to see what Google renders.
- scripts/crawl_audit.py reads raw HTML by default: add `--rendered` (needs an installed Chrome or Edge) to compare a sample of pages, or use seo-technical or Unlighthouse.
- Missing pages must return a real 404 (the framework's not-found handling), not a 200 "not found" view. No `#` fragment routes.
- Do not ship `noindex` in the initial HTML of a page that should rank and hope script removes it.
- Paginated and filtered routes: see references/03 ("JavaScript, mobile parity, pagination and filters").
- Slow taps after load often come from hydration and third-party scripts: measure INP in the field (tracking/snippets/web-vitals.js) before changing code (references/15).

## Always
- Backup and rollback plan first (references/06). Owner approves live changes.
- Snapshot before and after: scripts/seo_diff.py.
- Test the enquiry form end to end after any change.
