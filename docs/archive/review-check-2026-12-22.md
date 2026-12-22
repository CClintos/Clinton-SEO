# Outside review checked against the repo, 22 December 2026

The review worked from a file list of an older copy (before v3.2.0) and could not read file contents. Checked against main at 40cbd92. Most of its plan was already built.

## Phase 0: December and January hardening

| Asked for | Result |
|---|---|
| Update log: preannounced, started, posted and completed times; Australian time; baseline checklist | Already built (J1) |
| Update log: link spam flag | Not added. Google did not say whether the 2026 spam updates were about links, so the flag would be a guess |
| Drop triage: overlapping rollouts, Christmas season, 5 December branded filter | Already built (J2). The filter change is on a Google help page, so it is not only a press report |
| Drop triage: Black Friday, last year's rollouts, manual actions, other surfaces | **Was missing in the script. Added (J7)** |
| freshness_audit.py | Already built (J3), checks F1 to F7 |
| Query length groups and multi-part questions | Already built (J4) |
| serp_fetch.py: stop at three pages | Warns instead (J5). The limit is reported by trade press for signed-out desktop only, so a hard stop would block results that may still exist |
| serp_fetch.py: personalisation and volatility note | **Was missing. Added (J7)** |
| llms.txt marked experimental | Already there: optional, low evidence, never sold as a ranking lever |
| Notice when the update log is old | **Was missing. Added to doctor.py (J7)** |

Found while checking, not in the review: **15 finished rollouts had no end date**, so the tools treated them as one-day updates. Fixed from the Search Status Dashboard, with a test.

## Phase 1: MSP and small business

| Asked for | Result |
|---|---|
| MSP playbook, fictional MSP example, four owner one-pagers, CMS date traps, NDIS and ACCC wording | Already built (M1 to M5) |
| EV-29 to EV-33 and EV-35 | Already built (J6, M5) |
| EV-34 as ticket notes, "hack-proof" copy and suburb pages together | Partly covered. EV-34 here tests client consent; EV-02 and EV-18 test the other parts. Listed in ROADMAP.md as optional |

## Phase 2: open source polish

| Asked for | Result |
|---|---|
| LICENSE, SECURITY.md, CONTRIBUTING.md, pyproject.toml, doctor.py, README, short ROADMAP.md, weekly update check, source tiers, AI prompt snapshots | Already built (R1 to R6) |
| doctor.py scan for personal data in input folders | Not added. `lead_report.py --redact` cleans a register before sharing, and the repo lint covers commits. A general scan would miss names and give false comfort |
| Evals passing at 35 | Not run since v3.1.0. Needs the owner's OK (210 Claude calls) |
