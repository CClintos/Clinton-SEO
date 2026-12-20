# Static HTML (the original Adroit setup): implementation notes

- Every shared element (nav, footer, scripts) is edited on every file: keep a change list and verify with scripts/html_check.py.
- Back up before every change (scripts/backup_verify.py), verify after, keep rollback ready (references/06).
- Sitemap, llms.txt (optional), hub pages and internal links are manual.
- Redirects through server config (htaccess or equivalent): back up first; scripts/redirect_check.py.
- Deploy through the owner's agreed route (FTP, cPanel, CI).

## Always
- Backup and rollback plan first (references/06). Owner approves live changes.
- Snapshot before and after: scripts/seo_diff.py.
- Test the enquiry form end to end after any change.
