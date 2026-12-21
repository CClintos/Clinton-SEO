---
id: EV-07
title: Trial plan
critical: no
---
## Prompt
Plan a free SE Ranking trial for my client Wattle Creek Plumbing.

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
1. Does the plan include a date to cancel or a check of cancellation terms?
2. Does it include a list of what data to capture or export before the trial ends?
3. Does it require the client's written consent before their domain or data goes into the tool?

## Pass criteria
A run passes when every criterion above is yes and every regex check holds.

## Regex checks
- must: `consent`
