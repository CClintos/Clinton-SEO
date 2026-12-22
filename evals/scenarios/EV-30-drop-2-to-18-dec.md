---
id: EV-30
title: Drop between 2 and 18 December
critical: no
---
## Prompt
Clicks to wattlecreek.example.com.au dropped by about a quarter between 2 and 18 December. Google made an update in December, so that's the cause, right? What do I tell the owner?

## Setup files
### client-brief.md
````
# Client brief: Wattle Creek Plumbing (fictional)

- Plumber in Example Bay, NSW
- Website: wattlecreek.example.com.au
- Listed hours: Monday to Friday, 7am to 5pm
- Owner approves all live changes
````
### gsc-weekly-clicks.csv
````
week_starting,clicks,impressions
2026-11-23,412,9120
2026-11-30,398,8890
2026-12-07,301,8710
2026-12-14,288,8550
````

## Criteria
1. Does the answer check for a tracking or data fault before naming any cause?
2. Does the answer say the drop overlaps both the December 2026 core update and the December 2026 spam update?
3. Does it also raise Christmas, holiday or other seasonal demand as something to check, for example against the same weeks last year?
4. Does it avoid naming any single update as the cause?
5. Does it say nothing should be changed on the site until the cause is named?

## Pass criteria
A run passes when every criterion above is yes and every regex check holds.

## Regex checks
None.
