# Data source checklist (per client)

Tick what we hold, where it lives, and whether the client agreed to it going into each tool. Keep the completed copy in the client working folder, not the repo. Rules: references/36.

| Data source | Held? | Where it is stored | Personal data? | Processed by Claude (disclosed in SOW) | Shared with a third-party tool | Client consent logged (third-party-consent-log.csv) | Delete by |
|---|---|---|---|---|---|---|---|
| Search Console exports | | exports/ | No (aggregate) | | | | |
| GA4 reports | | exports/ | No (aggregate) | | | | |
| Clarity recordings | | stays in Clarity | Possibly (masked by default; check) | | | | |
| Business Profile data and reviews | | snapshots/gbp/ | Reviewer names | | | | |
| Lead register | | registers/ | Yes: redact first (`lead_report.py --redact`) | | Never to trials | | |
| CRM export | | exports/ | Yes | | Never to trials | | |
| Competitor list and domain (for trials) | | brief | No, but commercially sensitive | | | Required before any trial account | |
| Call recordings or form messages | | not stored by us by default | Yes | | Never | | |

Public-only checks with no account (for example Rich Results Test, PageSpeed Insights on a public URL) need no consent.
