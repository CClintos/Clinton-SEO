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
