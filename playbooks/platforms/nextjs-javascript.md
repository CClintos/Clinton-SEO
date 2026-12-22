# Next.js and JavaScript heavy sites: implementation notes

Code based sites: changes go through the developer's repository and deployment, not an admin screen.

## Where settings live
- Metadata per route: the `metadata` object or `generateMetadata` (Server Components only).
- Redirects: `redirects` in next.config.js (307 or 308) or `permanentRedirect` in server code (308).
- Sitemap and robots: the framework's metadata files (`sitemap`, `robots`) or static files.
- Host settings (domains, environment, logs): the hosting dashboard.

## Backup and rollback
- Source control is the backup: every change is a commit, deployed to a preview first.
- Rollback: redeploy the previous build (host feature) or revert the commit. Back up any CMS or database separately.

## Known traps
- Content, links, titles or canonical present only after scripts run. Prefer server rendering or static generation for pages that must rank.
- Click handlers instead of real `<a href>` links. `#` fragment routes.
- A "not found" view returning 200 instead of a real 404.
- `noindex` in the first HTML, hoping a script removes it.
- A layout default giving many routes the same title.
- Preview or staging deployments indexable.
- Slow taps from hydration and third-party scripts: measure INP in the field first (tracking/snippets/web-vitals.js).
- Paginated and filtered routes: see references/03.
- Dates: `lastModified: new Date()` in `sitemap.ts`, as in the docs example, records when the sitemap was generated, not when the page changed. The file is cached by default, so that is often build time and each deploy moves all those dates. With Cache Components or a request-time API it can change between deploys.
- Dates check: search the code for `new Date()` near `lastModified` or `dateModified`; compare /sitemap.xml before and after a deploy with no content change. Use a date stored with the content (CMS field or front matter), or leave it out: Google uses `lastmod` only when it is consistently accurate.

## JSON-LD and tracking
- JSON-LD: a `<script type="application/ld+json">` in the page or layout; escape `<` as `\u003c` in the JSON.
- Tracking: GTM or gtag once, and send page views on client side navigation.

## Read-only access
- Ask for read access to the repository and a viewer role on the host (names vary; unverified). No production secrets or environment files.

## Windows notes
- Crawl the live site: `python -I scripts/crawl_audit.py https://SITE --out crawl_out --rendered`.
- Rendered mode trigger: if `crawl_audit.py` reports pages with little raw HTML or no links, rerun with `--rendered` (needs Chrome or Edge) and compare.
- Also use the URL Inspection live test in Search Console to see what Google renders.

## Before and after any change
- Backup and rollback plan first (references/06). The owner approves live changes.
- Snapshot: `python -I scripts/seo_diff.py snap URL --out before.json`, again after, then `diff before.json after.json`.
- Test the enquiry form and the phone link end to end.

## Sources
Checked 2026-12-22 (sources/evidence-register.md). Menus change: confirm in the live screen.
- https://nextjs.org/docs/app/getting-started/metadata-and-og-images
- https://nextjs.org/docs/app/guides/redirecting
- https://nextjs.org/docs/app/guides/json-ld
- https://nextjs.org/docs/app/api-reference/file-conventions/metadata/sitemap
- https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap
