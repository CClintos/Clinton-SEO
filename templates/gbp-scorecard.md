# Google Business Profile scorecard

Adapted from claude-seo's GBP completeness checklist (AgriciDaniel, MIT; credited in THIRD_PARTY_NOTICES.md). It is an **upstream completeness heuristic, not a Google score**: Google publishes no profile score and no ranking weights. Use it to make gaps visible to the owner, then fix the biggest ones. Looking at the live profile (or the owner's screen share) is the source; nothing here is scored from memory.

How to score: each field is 2 (present and optimised), 1 (present), 0 (missing) or NA (does not apply). Enter the results in a CSV (number,field,score; see examples/gbp-scorecard-example.csv) and run `python scripts/gbp_score.py scorecard.csv --type sab|storefront|hybrid`. The score is points earned over points possible across applicable fields only, times 100, so NA fields never hurt the profile.

First decide the business type (templates/business-profile.md): storefront (customers visit), service-area business (SAB: you travel to them) or hybrid. A SAB hides its address, so field 4 is NA and "missing address" is never a finding for a SAB. A storefront has no service area to define, so field 15 is NA.

Industry multipliers: not used. The upstream checklist adds multipliers per industry (for example photos x2 for real estate) with no stated evidence, and they make scores hard to compare between clients. Decision (documented here): flat 2/1/0 for every client, and the industry playbook decides which gaps matter most.

## Critical fields (1 to 8)
| # | Field | 2 points when |
|---|---|---|
| 1 | Primary category | The most specific category that matches the main service (for example "Cosmetic dentist" not "Dentist"); check what the top local competitors use |
| 2 | Additional categories | A few relevant ones (upstream suggests 3 to 5; Google says use the fewest that describe the core business) |
| 3 | Business name | The real trading name used on signage and the website, no keywords added |
| 4 | Physical address | Storefront: complete and identical to the website. SAB: NA (hide it). Hybrid: shown only if customers visit |
| 5 | Phone number | A number that reaches the business and matches the website. A 1300 or 1800 number is fine in Australia |
| 6 | Website URL | Goes to the most relevant page (often the home page for one location, the location page for several) |
| 7 | Business hours | Complete, with special and holiday hours |
| 8 | Verified status | Verified and active |

## Important fields (9 to 16)
| # | Field | 2 points when |
|---|---|---|
| 9 | Business description | Honest, specific, mentions the main service and area. Google's limit is 750 characters. The upstream 250-character minimum is a heuristic, not a Google rule. No offers with an end date, prices or "call now" lines (references/17) |
| 10 | Services list | All core services listed with short descriptions |
| 11 | Products | Key products or packages listed with prices only if the owner confirms them (never invent prices); NA if not relevant |
| 12 | Photos | 10 or more real photos across types (work, team, premises, vehicles); never stock |
| 13 | Photo recency | At least one new photo in the last 30 days |
| 14 | Attributes | The relevant ones set (payments, accessibility, identity, amenities) |
| 15 | Service areas | SAB or hybrid: the places actually served, up to 20, no radius. Storefront: NA |
| 16 | Services or menu link | A link to the services page (or menu) |

## Supporting fields (17 to 25)
| # | Field | 2 points when |
|---|---|---|
| 17 | Posts | Active posting, owner approved (a rhythm the owner can keep) |
| 18 | Post recency | A post within the last 7 days (upstream heuristic) |
| 19 | Booking link | An appointment or quote link configured, if the business takes bookings. Press every booking button on a phone; hide any provider the owner does not use |
| 20 | Social profiles | Linked, and the same name and details as everywhere else |
| 21 | Logo | A clear square logo |
| 22 | Cover photo | On-brand and sharp |
| 23 | Videos | At least one real video |
| 24 | Owner responses | Most reviews answered (upstream target: 80% or more); no clinical detail in health replies (references/23) |
| 25 | Q&A | NA. Google replaced profile Q&A with an AI "Ask" feature in Dec 2025 and closed the Q&A API on 3 Nov 2025 (references/17). Check website FAQ coverage instead |

## Where the profile sits in a whole-of-local score (heuristic)
If you give the client one overall local figure, the upstream skill weights it: Business Profile 25, reviews 20, local on-page 20, NAP consistency 15, schema 10, links 10 (total 100). That is an upstream heuristic with no published evidence behind the weights; prefer reporting each part separately with its evidence rather than a blended number.

## Output for the owner
Score, the three or four biggest gaps in plain English with the lead impact, and what needs the owner's approval. Every profile edit is owner-approved (references/17). Record the date and score in the client brief history log and re-score after the changes.
