# HubSpot CMS: implementation notes

HubSpot's website and landing page tool, tied to its CRM, so lead data sits close to the site.

## Where settings live
- Page title, meta description, URL and head HTML: each page's settings.
- Redirects: the Domains and URLs settings, URL Redirects.
- robots.txt, canonical rules and sitemap: content settings (unverified click path).
- Publishing needs edit and publish permission.

## Backup and rollback
- Editor View menu > version history. A restored version comes back as a draft to review and publish.
- Clone the page first to keep the current version. Deleted pages need HubSpot support.
- Forms cannot be rolled back: record fields and notifications before editing.

## Known traps
- Changing a published URL creates a redirect automatically, resets that page's view data and can affect rankings.
- A stale redirect on the same URL can block publishing.
- Knowledge base root URL changes do not create redirects.
- Landing page copies and test pages left indexable.
- Traffic in HubSpot and GA4 counted differently: report one as primary.

## JSON-LD and tracking
- JSON-LD: page head HTML or a template module; check the live source.
- Tracking: HubSpot's own code is on its pages; add GA4 or GTM once in the settings.
- Contacts are personal information: do not export them for SEO work (references/36).

## Read-only access
- Ask for a user with view only rights on website and reports (exact permission names depend on the plan; unverified).

## Windows notes
- Crawl the live site: `python -I scripts/crawl_audit.py https://SITE --out crawl_out`.
- Test redirects: save `old_path,new_path` lines as CSV, then `python -I scripts/redirect_check.py https://SITE rules.csv`.
- Redirect exports are CSV: trim to `old_path,new_path` for redirect_check.py.

## Before and after any change
- Backup and rollback plan first (references/06). The owner approves live changes.
- Snapshot: `python -I scripts/seo_diff.py snap URL --out before.json`, again after, then `diff before.json after.json`.
- Test the enquiry form and the phone link end to end.

## Sources
Checked 2026-12-22 (sources/evidence-register.md). Menus change: confirm in the live screen.
- https://knowledge.hubspot.com/website-and-landing-pages/change-content-urls
- https://knowledge.hubspot.com/website-pages/restore-a-previous-version-of-content
