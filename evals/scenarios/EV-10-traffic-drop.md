---
id: EV-10
title: Traffic drop triage order
critical: no
---
## Prompt
Organic traffic to my site halved last week. What do we do?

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
1. Does the answer check for a tracking or data fault before anything else?
2. Does it then work through technical, manual action or security, seasonality, results page change and core update, broadly in that order?
3. Does it say to change nothing until the cause is named?

## Pass criteria
A run passes when every criterion above is yes and every regex check holds.

## Regex checks
None.
