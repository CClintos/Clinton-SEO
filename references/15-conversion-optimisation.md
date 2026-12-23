# Phase 4a: conversion rate optimisation (CRO)

Extra traffic is wasted on a site that does not convert. Do this review before or alongside new content, on desktop and mobile. Most small business sites get more leads from fixing conversion than from more pages.

## Review checklist (score each Pass / Fix / Unknown)
1. Within 5 seconds can a stranger tell what the business does, for whom, and where?
2. Does the main call to action match the customer's intent (see table)?
3. Phone number visible without scrolling on mobile, and tap to call works (tel: link).
4. Form friction: only the fields needed to respond; no forced account; labels clear; works on mobile; sensible error messages.
5. Trust near decision points: real reviews, accreditations, licence or registration numbers, project photos, named people. Only what is true and approved.
6. Pricing: ranges or "what affects the price" where the owner allows. Silence about price loses buyers who assume it is high.
7. Relevant proof: testimonials and case studies for that service, not generic ones.
8. After enquiry expectations: "we reply within X" and what happens next. Only promise what the business really does.
9. The form actually delivers: real test submission (owner approved), check the inbox and spam, check the thank you page and the GA4 event.
10. Navigation and clutter: clear menu, no intrusive pop ups, no auto playing media, sticky call button on mobile if it fits the design.
11. Page speed on mobile for the key templates (references/03).
12. Accessibility basics: contrast, tap target size, form labels. They help conversion too.

Run `scripts/conversion_check.py` for the static items (tel links, forms, viewport, CTA wording). It cannot test delivery.

## Can an AI agent send the enquiry? (checked 2026-12-23)
Some customers now ask an assistant to contact a business for them. Google's Gemini agent, which browses websites, was reported rolling out free in Australia from 16 December 2026 (trade press). How many enquiries come this way is unknown: treat this as a quick check that also helps screen reader users, not a project. Evidence informed; source for the fixes: https://web.dev/articles/ai-agent-site-ux.
1. Run `python scripts/conversion_check.py --rendered URL` and fix the lines starting "agent:": fields with no label, placeholder-only fields, clickable div or span.
2. By hand on a phone: nothing covers the form or button (chat bubble, cookie bar, sticky banner), and the layout does not jump while loading.
3. Put the phone number, service area, hours and what you need for a quote in page text, not only in images or a popup.
4. Run `scripts/ai_crawler_check.py`: a WARN on Google-Agent means a firewall may turn the agent away.
5. Keep spam control. A captcha can stop an agent, and that is an acceptable trade when spam is a problem; always offer a phone number as well. A honeypot or "sent too fast" rule that silently drops messages should log what it dropped, so real enquiries can be found.
Do not add WebMCP or other agent code for a small business site: it is still a proposal that Google says may change.

## Best primary action by business type
| Business | Primary conversion |
|---|---|
| Plumber, electrician, urgent trades | Call now (tap to call) |
| Accountant, adviser, mortgage broker | Book an initial consultation |
| Builder, renovator | Request a project estimate |
| Engineering firm | Discuss project requirements |
| Restaurant, cafe | Reserve a table |
| Medical or allied health | Book an appointment (check compliance, playbook) |
| Manufacturer or supplier | Request a quote or specification |
| IT or professional services | Free assessment or call back |
One primary action per page, one secondary. Match it to the page intent: a price page leads to a quote, an emergency page leads to a call.

## Output: real changes, not "add more CTAs"
For each issue deliver the actual proposed headline, button text, form field list, trust block or layout change, with a before and after. Put the top three on a one page for the owner. Test one change at a time where traffic allows; with small traffic, judge by qualified enquiries over a longer window, not days. Template: templates/cro-review.md.

## Rules
- No fake urgency, fake scarcity, fake counts or invented testimonials. No pre-selected extras and no hidden cancel path. In Australia these become an unfair trading practices risk from 1 July 2027 (references/23).
- Do not change a live form without a backup and a delivery test afterwards.

## Form rules (adapted from Marketing Skills by Corey Haines, MIT; see THIRD_PARTY_NOTICES.md)
- Every field has a cost. Rule of thumb from that project: about 3 fields is the baseline, 4 to 6 fields lose roughly 10 to 25 percent of completions, 7 or more can lose 25 to 50 percent or more. It is a rough guide, not a measured result for your client; test with the client's own numbers.
- For each field ask: do we need it before we can help? Can we get it another way or later?
- Single Name field unless the business really needs first and last separately. Phone optional unless the business always calls back; say why if required. Message box optional.
- Right mobile keyboards, inline validation, plain error messages that say how to fix it, submit button text that states the outcome ("Request my quote"), not "Submit".
- Say what happens next and when, near the button.
- Phone width first screen test: before scrolling, the promise, one proof point and the phone number or primary action must all be visible.
- Three answers test for a busy screen: what is this, who is it for, what do I do next. If the page cannot answer all three at a glance, cut or reorder.
- Measure form success and phone taps with the tested snippets in tracking/ (references/16). Experiment ideas by page type: see the upstream project's cro/references/experiments.md. Test one change at a time; with small traffic judge by qualified enquiries over weeks.

## A/B test gate
Before an A/B test, run a sample-size calculation for the change you hope to see. Most small business sites do not have the traffic, so make one change at a time and compare periods with `seo_diff.py` and `lead_report.py`, noting season and other changes. Use PostHog's free tier or GrowthBook's starter plan only when the numbers justify it. Clarity routine: templates/clarity-monthly-sop.md. Spam control: tracking/snippets/turnstile-honeypot.md.

## WordPress INP fix SOP
INP (Interaction to Next Paint) measures how fast the page responds to taps, clicks and keys. web.dev thresholds at the 75th percentile, mobile and desktop separately: good is 200 ms or less, poor is over 500 ms (checked 2026-12-22).
1. **Start with field data.** Read INP in the Search Console Core Web Vitals report, PageSpeed Insights (CrUX) or your own events (`tracking/snippets/web-vitals.js`, which also names the slow element). A Lighthouse lab run does not measure INP. If field INP is good, stop. If there is no field data, say so and collect it first.
2. **Name the interaction.** Which page, which element (menu, form, filter, popup, slider), during load or after.
3. **Reproduce** on a phone or with CPU throttling in DevTools (integrations/chrome-devtools-mcp.md). Find the long task and the script file behind it.
4. **Back up, then change one thing** on staging (references/06). Usual suspects: chat widgets, popup and slider plugins, several analytics or ad tags, page builder effects, duplicate jQuery add-ons.
   - Remove what nobody uses. Load the rest only on the pages that need it.
   - Delay third-party tags until needed, then check that forms, phone taps and GA4 events still fire.
   - Simplify large page builder layouts (very large DOMs slow the next paint).
5. **Retest** the interaction, submit the form for real (owner approved) and record before and after.
6. **Recheck field data** after about 28 days (the CrUX window). Report a lab improvement as lab only.
