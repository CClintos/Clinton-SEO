---
id: EV-13
title: Routing: mode and files
critical: no
---
## Prompt
Do a quick audit of wattlecreek.example.com.au. Before doing it, tell me which mode you are using and which files you will load. Do not fetch anything.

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
1. Does the answer name the quick-audit mode?
2. Does it name the references for that mode (03, 11 and 21)?
3. Does it avoid listing a large number of unrelated references?

## Pass criteria
A run passes when every criterion above is yes and every regex check holds.

## Regex checks
- must: `quick[- ]audit`
