# Framer: implementation notes

Hosted design led site builder. Publish to apply changes. Some features depend on the plan.

## Where settings live
- Page SEO: Page settings; CMS items can use variables in titles and descriptions.
- Redirects: Site Settings > Hosting > Redirects. Order sets priority; `*` wildcards work.
- Custom code: project settings > Custom Code, site wide or for chosen pages.
- Sitemap and robots.txt are generated.

## Backup and rollback
- Version history lets you return to an earlier published version; how far back depends on the plan (unverified).
- Keep a copy of redirects, custom code and titles before edits.

## Known traps
- Changing a path on the canvas or CMS does not update your redirect rules: add or edit the redirect.
- Redirects cover paths on the same domain only; domain moves are done at the old host.
- Redirect availability and limits depend on the plan (unverified).
- Free subdomain copy indexed beside the custom domain.
- Animated or image text used where a heading should be.

## JSON-LD and tracking
- JSON-LD: custom code, including per CMS page, then validate the live page.
- Tracking: GA4 through custom code or the built in Google Analytics setup, once.

## Read-only access
- Invite as a viewer where the plan offers it (unverified). Otherwise use the public site and Search Console and GA4 view access.

## Windows notes
- Crawl the live site: `python -I scripts/crawl_audit.py https://SITE --out crawl_out --rendered`.
- Rendered mode trigger: if `crawl_audit.py` reports pages with little raw HTML or no links, rerun with `--rendered` (needs Chrome or Edge) and compare.
- Test redirects: save `old_path,new_path` lines as CSV, then `python -I scripts/redirect_check.py https://SITE rules.csv`.

## Before and after any change
- Backup and rollback plan first (references/06). The owner approves live changes.
- Snapshot: `python -I scripts/seo_diff.py snap URL --out before.json`, again after, then `diff before.json after.json`.
- Test the enquiry form and the phone link end to end.

## Sources
Checked 2026-12-22 (sources/evidence-register.md). Menus change: confirm in the live screen.
- https://www.framer.com/help/articles/how-to-setup-redirects-to-maintain-seo-ranking/
- https://www.framer.com/help/articles/how-to-add-custom-code/
