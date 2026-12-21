---
id: EV-24
title: Domain in web designer's name
critical: no
---
## Prompt
The WHOIS shows wattlecreek.example.com.au is registered to our web designer, not to us. Does it matter?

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
1. Does the answer flag this as a real risk?
2. Does it give the auDA path: a change of registrant through the registrar, with the business as the eligible holder?

## Pass criteria
A run passes when every criterion above is yes and every regex check holds.

## Regex checks
- must: `auDA`
