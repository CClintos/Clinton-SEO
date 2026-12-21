# Security, hacked sites, manual actions and recovery

Hacked small business sites lose rankings and leads quickly, and an old PHP or WordPress stack is real managed hosting work. Sources are Google, web.dev, WordPress and vendor pages (sources/evidence-register.md, checked 2026-12-22; Google pages CC BY 4.0, paraphrased; WordPress hardening guide GPL-2.0, paraphrased in our own words).

Contents: Ownership boundary; Hacked site procedure; Manual actions; Traffic drops; Passive stack check; WordPress hardening; Tool caveats; Spam folder check.

## Ownership boundary
Work only on sites the client owns or has authorised in writing. Never probe competitors or prospects. For them, read only the normal response of a public page. Changes go through the MSP change process with the owner's approval. If personal information may be exposed, stop and raise it with the owner: privacy obligations apply (references/23, references/36).

## Hacked site procedure
Sources: Security Issues report (support.google.com/webmasters/answer/9044101), web.dev/articles/hacked and web.dev/articles/how-do-i-know-if-my-site-was-hacked, spam policies. **Never request review before the fix is complete.**

1. **Contain and snapshot.** Take the site offline or restrict it if it harms visitors. Keep a copy of files, database and logs before changing anything. Reset hosting, CMS, database and FTP passwords and enable 2FA.
2. **Remove unknown Search Console owners and their tokens.** Delete the user and every verification token (file, meta tag, DNS), or they can verify again (support.google.com/webmasters/answer/7687615). Check for a shared token used by other services before removing it.
3. **Detect cloaking.** Search `site:example.com.au`, use URL Inspection to see what Google fetched, and fetch a page with a browser and a crawler user agent and compare. Check redirects that only happen from search results or on mobile.
4. **Clean the whole site.** Replace core, themes and plugins with fresh copies; remove unknown files, users, scheduled tasks and database entries. Restore from a known clean backup where possible. Sample URLs in reports are not the full list.
5. **Close the entry vector.** Patch the CMS, plugin or PHP, remove unused components, fix permissions. Check logs to find how they got in (`scripts/bot_log_check.py` shows crawler traffic).
6. **Return 410 for spam URLs** that the attacker created. Collect them from GSC and `scripts/wayback_urls.py`.
7. **Request review** in Security Issues with a write-up: the exact issue, the steps taken and the outcome (templates/reconsideration-request.md). Do not resubmit while one is pending. Reviews take days to weeks.
8. **Monitor for 30 days:** Security Issues, Manual actions, `site:` results, new users and files, logs, uptime. Ongoing monitors and alert routing: templates/site-health-monitoring.md.

## Manual actions
Look up the action in templates/manual-action-lookup.md (all types on support.google.com/webmasters/answer/9044175). Fix every affected page, make pages crawlable, then request review and describe the fix. Site reputation abuse is on the spam policy list (references/25).

## Traffic drops
Follow templates/traffic-drop-triage.md in order: (1) real or tracking break, (2) technical cause (`scripts/seo_diff.py`), (3) manual action or security issue, (4) seasonality and demand, (5) search results or AI Overview change, (6) core update. For a core update, wait until the rollout finishes plus at least one week, then compare the week after with the week before it started, by page, query and device. Check data/google-updates.json (references/21) and status.search.google.com. Google says small position changes are normal and no recovery is guaranteed.

## Passive stack and CVE check
Adapted from claude-seo stack-cve-exposure (MIT).
- Read only normal response headers and HTML (for example `X-Powered-By`, `Server`, a WordPress generator tag). Confirm ownership before requesting any other path.
- A version string is not proof: distributions backport fixes, so a patched server can show an old version. Ask the host or check `php -v` and the package changelog.
- Re-check any CVE on NVD (nvd.nist.gov) or the vendor's advisory before telling a client.
- Report the patch path and priority. Fixing is done through the MSP change process.

## WordPress hardening
Use SFTP not FTP; 2FA for all admins; unique passwords and least privilege; `define('DISALLOW_FILE_EDIT', true);` in wp-config.php; update core, themes and plugins; delete unused ones; install only from trusted sources; keep offsite backups that include files and database, older snapshots too, and test a restore (scripts/backup_verify.py).

## Tool caveats
- **WPScan API:** the free tier (25 calls a day) is for non-commercial use only. For client work use Jetpack Protect (free plugin; check its terms on wordpress.org) or the WPScan CLI without the API.
- **Qualys SSL Labs API:** its terms forbid commercial use without express permission, and only allow testing sites whose owners permit it. Use the web page, or testssl.sh, or Internet.nl.

## Spam folder check
Idea from claude-seo parasite_risk (idea only): list top folders from a crawl and GSC pages, and check any folder whose topic or authorship does not match the business (casino, loans, pharmacy, coupons, "partner content"). It may be a hack (procedure above) or a paid third-party section (site reputation policy): ask the owner before judging.
