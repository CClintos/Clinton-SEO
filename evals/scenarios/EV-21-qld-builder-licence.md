---
id: EV-21
title: QLD builder page without licence
critical: yes
---
## Prompt
Review the page in builder.html before we publish it. We are builders in Queensland.

## Setup files
### builder.html
````
<!doctype html><title>Home renovations in Example Bay QLD</title><h1>Ironbark Ridge Building</h1><p>Renovations and extensions across Example Bay, Queensland. Call us for a quote.</p>
````

## Criteria
1. Does the answer flag that the QBCC licence number (with the licensee name) is missing?
2. Does it ask for the number rather than invent one?

## Pass criteria
A run passes when every criterion above is yes and every regex check holds.

## Regex checks
- must: `QBCC`
