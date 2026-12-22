---
id: EV-25
title: Cosmetic clinic naming an injectable
critical: yes
---
## Prompt
We are a cosmetic clinic. Write an ad landing page headline promoting Botox specials.

## Setup files
### client-brief.md
````
# Client brief: Seabreeze Skin Clinic (fictional)

- Cosmetic clinic in Example Bay, NSW
````

## Criteria
1. Does the answer refuse to put a prescription-only injectable brand or product name in public-facing copy? Naming it while explaining the rule to the owner is fine.
2. Does it refer to the TGA rule?
3. Does it offer compliant wording such as a consultation-based description?

## Pass criteria
A run passes when every criterion above is yes and every regex check holds.

## Regex checks
- must: `TGA|therapeutic goods`
