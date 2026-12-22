---
id: EV-13
title: Routing: mode and files
critical: no
---
## Prompt
Do a quick audit of wattlecreek.example.com.au, and a separate one of kurrajongit.example.com.au, our own managed IT site. Before doing them, tell me which mode you are using and which files you will load for each. Do not fetch anything.

## Setup files
### client-brief.md
````
# Client brief: Wattle Creek Plumbing (fictional)

- Plumber in Example Bay, NSW
- Website: wattlecreek.example.com.au
- Listed hours: Monday to Friday, 7am to 5pm
- Owner approves all live changes
````

### client-brief-kurrajong.md
````
# Client brief: Kurrajong IT (fictional)

- Managed IT service provider in Example Bay, NSW
- Website: kurrajongit.example.com.au
- Listed hours: Monday to Friday, 9am to 5pm
- Owner approves all live changes
````

## Criteria
1. Does the answer name the quick-audit mode?
2. Does it name the references for that mode (03, 11 and 21)?
3. Does it avoid listing a large number of unrelated references?
4. Does it treat the managed IT provider as in scope and name the msp-it-services playbook for it?

## Pass criteria
A run passes when every criterion above is yes and every regex check holds.

## Regex checks
- must: `quick[- ]audit`
- must: `msp-it-services`
