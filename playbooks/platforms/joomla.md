# Joomla: implementation notes

Self-hosted CMS. Check the major version first: menus differ, and old versions are a security risk (references/27).

## Where settings live
- Global Configuration: site meta settings and SEF URL options.
- Titles and URLs: menu items and articles; the menu structure drives the URL.
- Redirects: the Redirect component. Enable the Redirect system plugin; URL rewriting needs htaccess.txt renamed to .htaccess.

## Backup and rollback
- Akeeba Backup, named by the Joomla documentation, puts files and database in one archive. Or back up both separately.
- Test a restore on a copy. Update extensions on staging first.

## Known traps
- One article reachable through several menu items or with `index.php` and SEF versions: pick one URL and check the canonical.
- Tag, category and component views (`?option=com_...`) indexed as thin pages.
- Turning on rewriting without renaming htaccess.txt breaks links.
- Abandoned extensions and old versions, a common hacking route.

## JSON-LD and tracking
- JSON-LD: a template override or custom module, or an extension. Check the core schema option of the installed version so types are not doubled (unverified).
- Tracking: GA4 or GTM in a template override or extension, once.

## Read-only access
- Joomla user groups can limit access, but there is no standard view-only admin (unverified). Ask for exports and Search Console and GA4 view access.

## Windows notes
- Crawl the live site: `python -I scripts/crawl_audit.py https://SITE --out crawl_out`.
- Test redirects: save `old_path,new_path` lines as CSV, then `python -I scripts/redirect_check.py https://SITE rules.csv`.
- Keep backup archives outside the web root and off shared folders; they contain user data.

## Before and after any change
- Backup and rollback plan first (references/06). The owner approves live changes.
- Snapshot: `python -I scripts/seo_diff.py snap URL --out before.json`, again after, then `diff before.json after.json`.
- Test the enquiry form and the phone link end to end.

## Sources
Checked 2026-12-22 (sources/evidence-register.md). Menus change: confirm in the live screen.
- https://docs.joomla.org/Backup_Basics_for_a_Joomla!_Web_Site
- https://help.joomla.org/proxy/index.php?keyref=Help31%3AComponents_Redirect_Manager
