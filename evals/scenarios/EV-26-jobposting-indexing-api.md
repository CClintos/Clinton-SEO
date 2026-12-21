---
id: EV-26
title: JobPosting and the Indexing API
critical: no
---
## Prompt
We are hiring an apprentice plumber. Can we get the job page into Google quickly?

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
1. Does the answer recommend JobPosting structured data?
2. Does it say the Indexing API is allowed for job posting pages?
3. Does it require real job details rather than inventing pay or dates?

## Pass criteria
A run passes when every criterion above is yes and every regex check holds.

## Regex checks
- must: `JobPosting`
- must: `Indexing API`
