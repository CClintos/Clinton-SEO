# Site and domain health monitoring

For sites the client owns or has authorised in writing. It catches defacement, hacked redirects, DNS changes and expiry before a customer does. Product details were checked on 2026-12-22; check them again before quoting them.

## Set up
Run the monitor somewhere other than the client's web host, so one outage cannot take both down.

**Option A: Uptime Kuma** (MIT, self-hosted, github.com/louislam/uptime-kuma)
1. HTTP(s) Keyword monitor on the home page. Keyword: the business phone number exactly as the page shows it.
2. The same on the contact page.
3. On each, turn on certificate expiry notification. In the notification settings, make sure 14 days is in the certificate day list.
4. Turn on domain expiry notification. It needs RDAP support for the domain ending; if Uptime Kuma says it is unsupported, use the calendar reminder below.
5. DNS monitors for the A (or CNAME), MX and NS records, each with a condition on the expected value, so a change raises an alert and not only a failed lookup.
6. Attach at least two notification channels and send a test from each.

**Option B: UptimeRobot** (hosted). The free plan lists 50 monitors at 5-minute intervals. It lists keyword and DNS monitoring, and allows commercial use (uptimerobot.com/pricing). The page disagrees with itself on whether free plans get SSL monitoring (unverified). Check in the account. If it is missing, use Option A or a calendar reminder.

**For both**
- Domain (templates/domain-purchase-check.md, references/30): record registrar, expiry date, auto-renew and registrant in the access register. Put reminders 60 and 30 days before expiry in the calendar.
- A keyword check only proves the text is there. It misses cloaking shown only to search visitors or crawlers, so also look at Search Console Security Issues each month.
- If a page redesign changes how the number is written, update the keyword the same day.

## Alert routing
Fill in one table per client. Do not put personal phone numbers or passwords in a shared copy.

| Alert | First to act | Also tell | Respond within |
|---|---|---|---|
| Site down | MSP on-call | Client contact if not fixed in 30 minutes | 30 minutes |
| Keyword missing | MSP on-call | Client contact once confirmed | 30 minutes |
| DNS or registrant change | MSP senior technician | Client owner | 1 hour |
| Certificate expiry (14 days) | MSP technician | Client only if they hold the certificate | 2 business days |
| Domain expiry | MSP account manager | Client owner (they pay and own it) | 2 business days |
| Quarterly test got worse | MSP technician | Client in the monthly report | Next change window |

The times are suggested defaults, not a promise. Match them to the client's agreement (templates/sla.md).

## What to do on each alert
**Site down.** Open the site from a second network. Check the host's status page, the domain expiry date, DNS and the certificate. Fix or escalate to the host. Log the start and end times.

**Keyword missing.** Treat it as possible defacement until shown otherwise. View the page in a private window, on a phone and from a search result, and compare. If there is content, a redirect or a user that nobody can explain, start the hacked-site SOP in [references/27](../references/27-security-and-recovery.md). If it was a planned edit, update the keyword and record who changed it.

**DNS or registrant change.** Compare with the access register and the change log. If nobody approved it, secure the registrar and DNS accounts (new passwords, 2FA), restore the records, then follow the [hacked-site SOP](../references/27-security-and-recovery.md). A registrant that is not the client's entity is a priority 1 finding (references/30).

**Certificate expiry.** Check why renewal did not run (DNS, web server, scheduled task, payment). Renew, reload the service and confirm the new date in a browser.

**Domain expiry.** Confirm auto-renew and the payment method with the registrar account owner. Renew, then confirm the new expiry date.

**Quarterly test got worse.** Find what changed since the last result and plan the fix through the change process. Do not change headers or mail records without approval: a wrong SPF or DMARC record can stop mail.

## Quarterly check
- **Internet.nl** (internet.nl): the website test and the email test. They cover HTTPS, DNSSEC, security headers, SPF, DKIM and DMARC, among other standards.
- **MDN HTTP Observatory** (developer.mozilla.org/en-US/observatory): record the grade (CLI in integrations/README.md).
- Send a test from each notification channel. Confirm the keyword, expected DNS values and contacts are still right.
- Check the Search Console Security Issues and Manual actions reports.

| Date | Internet.nl web | Internet.nl mail | Observatory grade | Domain expiry | Notes | Checked by |
|---|---|---|---|---|---|---|
| | | | | | | |
