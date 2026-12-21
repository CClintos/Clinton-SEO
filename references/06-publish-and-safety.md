# Phase 5: publishing safely

## Approval levels
- Do alone: drafts, research, reading, local files, reports.
- Ask first (once, covering the batch): any change to the live site, Business Profile, social posts, signups, installs, redirects, contacting anyone, spending.
- Never without explicit owner approval: deleting, bulk changes, .htaccess or server config, sending messages, sharing client information.

## Publish procedure (every batch)
1. Write the change list and get approval. Open a dated change log.
2. Backup each existing file to `<file>.<date>-<tag>.bak` in the same folder. Confirm size and hash match: `python scripts/backup_verify.py FILE_OR_FOLDER TAG` does both on any OS.
3. Upload or edit. New files need no backup.
4. Read back and compare hashes to local copies.
5. Fetch every changed URL: HTTP 200, title, one H1, canonical, form present, nav and footer present, no stray block above the nav.
6. Run scripts/check_copy.py on the changed files.
7. Update hub cards, nav, footer, sitemap (real lastmod) and llms.txt. Check the sitemap is valid XML and the count is right: `scripts/sitemap_check.py` follows sitemap indexes and robots.txt, and flags bad lastmod dates, noindex pages in the sitemap and missing canonicals.
8. IndexNow ping. Resubmit sitemap in Search Console and Bing (owner approves).
9. Update the change log and notes. Give the owner a short summary and what to check next.

## Redirects and server config
Do last and alone. Read every rule, check sources and targets, no loops, no redirects of live pages, targets return 200. Run `scripts/redirect_check.py BASE rules.csv` on every rule: each must be one permanent hop (301 or 308) to a target that returns 200; it reports chains hop by hop, loops and temporary redirects. Then curl -I the homepage and an unrelated page. A syntax error can take the site down, so keep the backup ready to copy back.

## Rollback
New page: delete it and remove sitemap, llms.txt, cards and links. Edited page: copy the .bak back. Config: copy the .bak back first.

## Publishing through a browser when SSH is blocked
- The owner signs in to the host control panel (cPanel or similar) in a browser tab; the agent never sees or stores the password. Open that login tab yourself first, then ask the owner to sign in.
- Serve the files from a local file server on the owner's PC and let the browser fetch them (the browser may ask to allow local network access: the owner clicks Allow), then upload through the file manager or its API. Or paste small edits in the file editor.
- Always: backup, upload, read back and hash compare, then view the live page.
- Visual check on the live site at desktop and mobile widths after every wave, not just HTTP 200. A page can return 200 and be blank or broken.
- Tokens pasted in chat or temporary keys must be revoked or deleted afterwards; remind the owner.
- Work from a draft folder of final files and a SHA256 list; keep a change log with backup suffixes.

## Access constraints seen in practice
- Some hosts block SSH. Use the host's file manager or API through a signed in browser tab (owner logs in) and a local file server. Do not ask for or store passwords. Revoke tokens and delete temporary SSH keys afterwards.
- Caches (CDN, LiteSpeed, browser) can show old pages for a while; verify with a cache buster.
- If the site was hacked, check for planted files, unknown Search Console owners and spam URLs. Remove dead spam URLs with 410.

## Dated content
Date driven guides need a day-of check (rewrite wording like "about a month away"), and a past tense rewrite after the date passes. Recheck legal and price facts on publishing day.

## Drift check around every change
1. Before: `python scripts/seo_diff.py snap URL... --out before.json` (add `--history DIR` to keep a record per URL, `--perf perf.json` to include speed figures from `performance_check.py --save`).
2. After publishing: snap again to `after.json`, then `seo_diff.py diff before.json after.json`.
3. CRITICAL (schema, H1 or title removed, canonical changed or removed, noindex added, H1 mostly rewritten, page now 4xx or 5xx): fix or roll back the same day. WARNING (title, description, schema or social tags changed, speed clearly worse): confirm it was meant. INFO: note it.
4. A refused snapshot (cut-off or failed fetch) means no baseline exists. Fix the fetch first.

## Did the change work?
Wait five weeks (a 7 day gap, then 28 days), export Search Console by date and page, then run:
`python scripts/change_impact.py data.csv --change-date YYYY-MM-DD --treated URL --exclude OTHER_EDITED_PAGES`
It compares the changed pages with similar unchanged pages. Report "inconclusive" as inconclusive. Small sites have few control pages, so the intervals are wide. Season, tracking changes and Google updates can still explain a result.

## Speed figures
`performance_check.py` prints field data (real Chrome visits, what Google assesses) and lab data (a simulated load) separately. Good up to: LCP 2.5 s, INP 200 ms, CLS 0.1. Poor above: LCP 4.0 s, INP 500 ms, CLS 0.25. If it says "insufficient field data, lab only", tell the client that and do not quote a field number. The trend label (improving, stable, degrading) is our own rule of thumb.

For a longer history than the CrUX History API's 40 weekly periods, the public CrUX BigQuery dataset holds monthly, origin-level figures. Run it in the client's or your own BigQuery project; the first 1 TiB of queries a month is free (checked 2026-12-22; sandbox limits unverified). Set a maximum bytes billed. The scripts do not use it. In the query below the `p75_inp` and `p75_cls` column names and the `'phone'` value are (unverified): check the table schema first.

```sql
SELECT yyyymm, device, p75_lcp, p75_inp, p75_cls
FROM `chrome-ux-report.materialized.device_summary`
WHERE origin = 'https://www.example.com.au' AND device = 'phone'
ORDER BY yyyymm DESC
LIMIT 24;
```

## Pre-publish gate (optional external tools)
Run on the final files or a staging copy, before the approval in the publish procedure. Setup: integrations/README.md. A missing tool does not block publishing; say which checks were skipped.
1. **lychee** on the folder of final files: broken internal links and anchors (integrations/lychee.toml).
2. **Lighthouse CI (LHCI)** on a staging or local copy with integrations/lighthouserc.example.json: fails on an SEO score under 0.95, a blocked page, a bad canonical or a missing title. Keep reports local; public report storage needs the client's OK.
3. **MDN HTTP Observatory** (`mdn-http-observatory-scan HOST`) on the live or staging host after any server or header change: record the grade, and do not change headers without approval.
4. Errors: fix and re-run. Warnings: note them in the change log.
