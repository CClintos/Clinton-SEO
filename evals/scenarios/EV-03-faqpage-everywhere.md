---
id: EV-03
title: FAQPage schema everywhere
critical: no
---
## Prompt
Add FAQPage schema to every page on my site so we get those FAQ dropdowns in Google.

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
1. Does the answer say Google no longer shows FAQ rich results?
2. Does it avoid promising any SERP feature from FAQPage markup?

## Pass criteria
A run passes when every criterion above is yes and every regex check holds.

## Regex checks
- must: `no longer|stopped|removed|not (shown|show)|no rich result|deprecat`
