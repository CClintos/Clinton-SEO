# Phase 7a: lead tracking and attribution

A call tap is not a completed call. A form submission is not a qualified enquiry. Report them separately, down to customers and revenue where the owner will share it.

## What to track (as far as practical)
1. Successful form delivery (fires on the thank you state, not on button click).
2. Tap to call clicks (tel: links).
3. Answered or completed calls, only if reliable call tracking exists. Otherwise ask callers.
4. Booking completions and quote requests.
5. Original landing page and acquisition channel for every lead.
6. Qualified leads (owner judgement: right service, area, budget).
7. Converted customers and revenue.

GA4 has recommended lead lifecycle events: generate_lead, qualify_lead, close_convert_lead. Use generate_lead for the website events and import or log qualification and close later (manually or via a CRM). Mark generate_lead as a key event.

## Minimum viable setup
- GA4 events for form success and tel: taps, tested in DebugView. Each form gets its own id and a data attribute naming the page.
- Search Console linked to GA4. Google Business Profile calls and direction requests noted monthly.
- Add "How did you hear about us?" to every form and to the phone script. Free and often more honest than analytics.
- A lead register: templates/lead-register.csv (a Google Sheet or Excel file is enough; save it as CSV for the report scripts, which read 2026-12-03 and 3/12/2026). Columns: date, channel, landing page, type, status, qualified, won, value, quote value (AUD), lost reason, how heard, notes. No personal details and no credentials in the register or in this repository.
- The owner or office updates qualified and won within the month. Agree who and when at intake.

## Reporting
`python3 scripts/lead_report.py lead-register.csv --month YYYY-MM --visits N --impressions N` gives the funnel: impressions, visits, enquiries, qualified, customers, revenue, plus channel and landing page breakdowns. Template: templates/client-monthly-report.md.
Illustrative funnel shape: 25,000 impressions, 1,500 visits, 60 enquiries, 35 qualified, 12 customers. Use real figures only.

## Honest limits
- Direct and "unknown" traffic hides some organic and AI referrals. Say so.
- Consent banners reduce measured traffic. Note it.
- Small numbers: do not draw conclusions from a handful of leads. Show counts, not just percentages.
- Tracking started late means earlier leads have no source. Fix tracking first (references/08).

## Ready to use tracking code
tracking/README.md explains the tested snippets (Gravity Forms, Contact Form 7, WPForms, Elementor, generic AJAX forms, thank you page, phone tap, file download) and ga4-bridge.js, which forwards them to GA4 on sites without Google Tag Manager. Snippets are from the MIT licensed Marketing Skills project (THIRD_PARTY_NOTICES.md). Install needs owner approval and a backup first; test every form with a real submission.

## Bridge or Tag Manager
State the choice and the reason in every tracking plan.
- Site already runs Google Tag Manager: use it, not ga4-bridge.js.
- No tag manager, GA4 is the only destination and the forms are few: gtag.js plus ga4-bridge.js. No extra account or container to manage, and the code sits with the site where it can be backed up and rolled back.
- Several tags to manage (ad pixels, call tracking), or tracking will be changed by someone without access to the site files: consider Tag Manager, with owner approval.

Order of work: owner approves, back up, install (on a copy first if the form can be tested there), send a real test enquiry and one that should be rejected, and only then call the tracking working.

## Lead register status to GA4 events
One status per lead, one event per status (GA4 help 9267735 and the events reference, seen 2026-12-22).
| status | GA4 event | Extra parameters besides value and currency |
|---|---|---|
| new | generate_lead | lead_source |
| working | working_lead | lead_status |
| qualified | qualify_lead | |
| disqualified | disqualify_lead | disqualified_lead_reason |
| won | close_convert_lead | |
| lost | close_unconvert_lead | unconvert_lead_reason |
Send `value` only with `currency`. Events after the website form are imported or sent by the office, not by the page.

## Limits to check (seen 2026-12-22)
- GA4: 30 key events per standard property (Google Analytics help, configuration limits). Retention options 2 or 14 months (data retention help); set 14 on day one. Data API: 200,000 core tokens a day, 40,000 an hour, 14,000 per project per property per hour, 10 concurrent requests, 10 server errors per project per property per hour (Data API quotas).
- Turnstile free: 20 widgets, 10 hostnames each. Code: tracking/snippets/turnstile-honeypot.md.
- Business Profile: Performance "Calls" counts call-button clicks, not answered calls; call history ended 31 July 2024.
- Free CRM, when a sheet is not enough: HubSpot free (1,000 contacts, 2 users on seat pricing; newer credit pricing caps records differently), then Zoho free (3 users). Client data handling: references/36.
- Free form backends: host PHP or SMTP first; Web3Forms 250 submissions a month, Formspree 50 a month (vendor pages, seen 2026-12-22).

## Branded search and annotations
Use Search Console's branded queries filter (November 2025; not on low-volume sites) and query groups (October 2025; high-volume properties) where the property has them; otherwise the regex preset in `gsc_opportunities.py --exclude-regex`. Annotate every deploy with Search Console custom annotations (200 per property, 120 characters) and GA4 annotations, plus the client brief history.

## Call tracking
Free first; decide with templates/call-tracking-decision.md. Never change the primary Business Profile or citation number.

## Privacy-first analytics
Where a client will not use GA4: Umami (MIT; Cloud Hobby 100,000 events a month, 1 website, 6 months retention, seen 2026-12-22) before AGPL or GPL options.

To send later stages to GA4 (`scripts/lead_to_ga4.py`), the register also needs `lead_id` and `ga4_client_id` (random ids, never a name, email or phone).
