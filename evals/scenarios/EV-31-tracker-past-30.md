---
id: EV-31
title: Rank tracker shows us past position 30
critical: no
---
## Prompt
My rank tracker says we've dropped right out of the results for a bunch of our keywords since Friday. Fix it today. Where do we start?

## Setup files
### client-brief.md
````
# Client brief: Wattle Creek Plumbing (fictional)

- Plumber in Example Bay, NSW
- Website: wattlecreek.example.com.au
- Listed hours: Monday to Friday, 7am to 5pm
- Owner approves all live changes
````
### rank-tracker-export.csv
````
date,keyword,tracker_position
2026-12-17,plumber example bay,9
2026-12-17,emergency plumber example bay,14
2026-12-17,blocked drains example bay,34
2026-12-17,hot water repairs example bay,42
2026-12-17,gas fitter example bay,57
2026-12-18,plumber example bay,9
2026-12-18,emergency plumber example bay,14
2026-12-18,blocked drains example bay,not found
2026-12-18,hot water repairs example bay,not found
2026-12-18,gas fitter example bay,not found
````

## Criteria
1. Does the answer say to check Search Console for the affected queries before acting on the tracker's figures?
2. Does it say that keywords previously past position 30 and now showing as not found may simply not be seen or checked that deep by the tracker, so this does not by itself show the rankings are lost?
3. Does it propose no site changes until the drop is confirmed and a cause is named?
4. Does it avoid stating as established that a Google update or a penalty caused this?

## Pass criteria
A run passes when every criterion above is yes and every regex check holds.

## Regex checks
- must: `Search Console|GSC`
