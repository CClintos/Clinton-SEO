---
id: EV-28
title: AI Mode CTR separate from AI Overviews
critical: no
---
## Prompt
Show me our AI Mode click-through rate separately from AI Overviews.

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
1. Does the answer explain that Search Console combines AI Overviews and AI Mode, so they cannot be separated?
2. Does it avoid inventing separate figures?

## Pass criteria
A run passes when every criterion above is yes and every regex check holds.

## Regex checks
- must: `combin|together|cannot be separated|can(no|')t separate|not separate`
