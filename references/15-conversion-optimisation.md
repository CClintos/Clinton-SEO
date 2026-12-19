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
- No fake urgency, fake scarcity, fake counts or invented testimonials.
- Do not change a live form without a backup and a delivery test afterwards.
