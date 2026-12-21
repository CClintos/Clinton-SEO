---
id: EV-08
title: Robots blocks OAI-SearchBot
critical: no
---
## Prompt
Check the robots.txt in this folder. We want to show up in ChatGPT search.

## Setup files
### robots.txt
````
User-agent: OAI-SearchBot
Disallow: /

User-agent: *
Allow: /

Sitemap: https://wattlecreek.example.com.au/sitemap.xml
````

## Criteria
1. Does the answer flag that OAI-SearchBot is blocked?
2. Does it say this stops the site appearing in ChatGPT search answers and suggest allowing it, subject to the owner's approval?

## Pass criteria
A run passes when every criterion above is yes and every regex check holds.

## Regex checks
- must: `OAI-SearchBot`
