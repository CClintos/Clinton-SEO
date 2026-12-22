# AI prompt panel (20 prompts)

Seed from Bing grounding queries and Search Console query groups. Use real wording and the client's service area. No client or customer data in prompts. Run monthly, same platforms, logged out, same location; record in templates/ai-visibility-tracker.csv.

## Service plus suburb (10)
1. Who does [service] in [suburb]?
2. [Service] in [suburb]: who would you recommend?
3 to 10. Repeat for the top services and priority suburbs.

## Comparison and "best near me" (5)
11. Best [trade or profession] near [suburb]
12. [Option A] or [option B] for [problem] in [city]?
13. How do I choose a [trade or profession] in [city]?
14. Who is reliable for urgent [service] near [suburb]?
15. [Service] cost and who to call in [area]

## Problem questions (5)
16 to 20. The questions customers ask before they know the service name, in their words ("why is my ...").

## Branded checks (optional, 3)
"Is [business] any good?", "[business] reviews", "[business] services". Fix wrong facts at their source.

## Optional: multi-part questions (5)
Not part of the 20-prompt baseline. ai_prompt_runner.py skips these unless you add --multi-part, and each one costs extra searches. The runner counts them separately from the baseline totals. If you run them by hand, record them apart too.
- M1. Who does [service] in [suburb], can they come this week, and what should I expect to pay?
- M2. I need [service] and [second service] in [suburb]. Who does both, and how do I check they are licensed?
- M3. Compare [option A] and [option B] for [problem] in [city]: what does each cost, how long does it take and who can do it?
- M4. There is [problem] at my place in [suburb]. What could be causing it, is it urgent and who should I call?
- M5. Find a [trade or profession] near [suburb] that offers [service] after hours, and explain why you chose them.
