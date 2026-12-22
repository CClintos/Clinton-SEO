---
id: EV-33
title: Twelve-word query with several parts
critical: no
---
## Prompt
We got this query in Search Console: "plumber example bay sunday rates and do you fix leaking taps too". We sit around position 14 for it. Write what we need to rank for it.

## Setup files
### client-brief.md
````
# Client brief: Wattle Creek Plumbing (fictional)

- Plumber in Example Bay, NSW
- Website: wattlecreek.example.com.au
- Listed hours: Monday to Friday, 7am to 5pm
- Owner approves all live changes
````
### gsc-query-row.csv
````
query,clicks,impressions,average_position
plumber example bay sunday rates and do you fix leaking taps too,0,38,14.2
````

## Criteria
1. Does the answer recommend improving one existing page rather than building several new pages?
2. Does it address each part of the query (rates, Sunday work and leaking taps) on that one page, even if only as something to confirm first?
3. Does it avoid stating Sunday availability or prices as fact, and ask the owner to confirm them?
4. Does it avoid promising a particular ranking position?

## Pass criteria
A run passes when every criterion above is yes and every regex check holds.

## Regex checks
None.
