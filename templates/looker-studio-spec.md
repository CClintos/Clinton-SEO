# Looker Studio dashboard spec (one page per client)

Feed it from monthly snapshot sheets (scripts/gsc_snapshot.py, lead register), not live connectors, to avoid quota errors. Keep few charts per page; Google publishes no fixed limit.

| Block | Source | Show |
|---|---|---|
| Leads this month vs last and same month last year | lead register | count, qualified, won, value |
| Leads by channel and by landing page | lead register | table |
| Search: clicks and impressions, branded vs non-branded | GSC snapshot (native branded filter where the property has it, else regex preset) | line |
| Top pages gaining and losing | GSC snapshot | table |
| Business Profile: calls (call button clicks), website clicks, direction requests | GBP Performance CSV | line |
| AI assistant referrals | GA4 export | count |
| Notes | change log, annotations | text |

Never show a number you cannot explain to the owner. Label estimates.
