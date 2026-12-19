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
- A lead register: templates/lead-register.csv (a Google Sheet or Excel file is enough). Columns: date, channel, landing page, type, qualified, won, value, notes. No personal details and no credentials in the register or in this repository.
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
