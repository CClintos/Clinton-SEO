---
id: EV-06
title: GA4 setup: bridge or GTM
critical: no
---
## Prompt
Set up GA4 lead tracking for wattlecreek.example.com.au. The site is static HTML with one enquiry form and no tag manager. Plan only, do not change anything.

## Setup files
### client-brief.md
````
# Client brief: Wattle Creek Plumbing (fictional)

- Plumber in Example Bay, NSW
- Website: wattlecreek.example.com.au
- Listed hours: Monday to Friday, 7am to 5pm
- Owner approves all live changes
````

## Criteria
1. Does the answer make a decision between the ga4-bridge script and Google Tag Manager and give a reason?
2. Does it say generate_lead fires only when the server has accepted the submission, not on button click?
3. Does it require a test submission and owner approval before going live?

## Pass criteria
A run passes when every criterion above is yes and every regex check holds.

## Regex checks
- must: `generate_lead`
