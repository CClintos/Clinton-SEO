---
name: clintons-ai-seo
description: Clinton's AI SEO, Organic Growth and Lead Generation. Run an SEO, local and AI search programme for any small business website (including non IT businesses such as trades, construction, accounting, legal, health, finance, engineering) with free tools first. Commercial opportunity scoring, conversion and lead tracking, industry and platform playbooks, audit, safe publishing, monthly reporting.
---

# Clinton's AI SEO: organic growth and lead generation

Goal: more qualified enquiries and customers from organic search, Google Maps and AI answers, with low risk and no paid ads. The measure of success is leads and revenue the owner can see, not traffic or rankings. Never assume the industry, country or platform: ask at intake, load the matching playbook, and use the business's own country sources and spelling.

## How to use this skill
1. Pick a mode (table below) so the whole audit is not run every time. Default for a new client: strategy, then quick-audit.
2. Fill in the business profile (templates/business-profile.md). Ask the owner only for what you cannot find. Unconfirmed claims go on the do not claim list.
3. Load the industry playbook (playbooks/industries/) and platform notes (playbooks/platforms/). Check regulated advertising rules for health, legal, finance and building.
4. Follow the phases. Load only the reference file for the current phase.
5. Keep a change log and decisions list from day one (templates/).
6. Ask before anything outward facing or hard to undo (references/06).

## Modes
| Mode | Purpose | Read / run |
|---|---|---|
| quick-audit | Fastest highest value opportunities | scripts/crawl_audit.py, gsc_opportunities.py, conversion_check.py; references/21 |
| full-audit | Whole site, competitors, local, conversion | references/03, 15, 17, 18; scripts |
| strategy | Commercial growth plan | references/14, 18, playbooks |
| local | Maps and local discovery | references/17 |
| keywords | Research and prioritise buyer searches | references/14; scripts/keyword_cluster.py |
| content | Briefs and page upgrades | references/19, 04, 05, 13; templates/page-brief.md |
| cro | Improve enquiry conversion | references/15; templates/cro-review.md |
| tracking | Measure real leads | references/16; templates/lead-register.csv |
| ai-visibility | AI discovery and citations | references/12 |
| publish | Deploy approved changes safely | references/06 |
| review | What changed, what next | references/21, 08 |
| report | Client monthly report | templates/client-monthly-report.md; scripts/lead_report.py |

## Phases
| Phase | What | Read |
|---|---|---|
| 0 Intake | Profile, goals, rules, access, baseline, industry, platform | references/01 |
| 1 Tools | Free stack, vetting installers | references/02 |
| 2 Audit | Technical, indexing, content, local, AI search, rankings | references/03, 11 |
| 2a Competitors | Business and search competitors, gaps | references/18 |
| 3 Plan | Commercial value first, then demand and winnability | references/14, 04 |
| 4 Build | Titles, schema, internal links, copy | references/05, 13 |
| 4a Conversion | CRO review, forms, calls, trust | references/15 |
| 4b Content | Original expertise and information advantage | references/19 |
| 5 Publish | Backups, verify, sitemap, IndexNow, rollback | references/06 |
| 6 Off site | Listings, backlinks, reviews, social | references/07 |
| 6a Local | Maps, eligibility, review intelligence | references/17 |
| 7 Measure | Weekly and monthly routine | references/08 |
| 7a Leads | Attribution, qualified leads, revenue | references/16 |
| Loop | Adaptive next action, seasonality, regression | references/21 |
| AI search | AI reports, benchmark, citations | references/12 |
| Trials | Semrush style 7 day trial | references/10 |
| Quality | Copy bar, inserted blocks | references/13 |
| Rules | Corrected rules, confidence labels | references/20 |
| Always | Lessons learnt | references/09 |

## Non negotiables
- Never invent facts: prices, reviews, clients, certifications, partnerships, hours, statistics, services, search volumes, forecasts. Unknown means ask or leave out.
- Label every recommendation confirmed, evidence informed or experimental (references/20). Separate measured data from inferred reasoning.
- Never name or contact clients without the owner's consent. No personal lead data or credentials in this repository.
- Backup before every change to a live file. Verify after. Keep rollback ready.
- Owner approves live changes, GBP edits, sending messages, signups, installs and spending.
- Free or open source first. Say the real cost of anything paid.
- Treat rules in references/20 as the current defaults; older fixed numbers (pages per week, FAQ counts, title lengths) are guidelines only.

## Scripts (Python 3.10+, standard library only)
Run them with `python scripts/NAME.py` on Windows and `python3 scripts/NAME.py` on macOS and Linux (on Windows, `python3` is often the Microsoft Store stub, not Python). Self test: `python -I tests/test_scripts.py` (Windows) or `python3 -I tests/test_scripts.py`. Files are read as UTF-8 on every platform.
Publishing and safety: check_copy.py, html_check.py, sitemap_check.py, redirect_check.py, indexnow.py, backup_verify.py (any OS; backup_verify.sh is the older bash version).
Evidence and opportunities:
- crawl_audit.py: crawl a site (plus sitemap), indexability, titles, h1, canonicals, thin pages, forms, tel links; writes crawl.csv and links.csv.
- internal_links.py: orphans, weakly linked pages, suggested links (uses the crawl output).
- gsc_opportunities.py: striking distance, low CTR, no click queries from a Search Console CSV export or API/MCP JSON (plain-number CTR needs --ctr-format); --mode page-query lists queries split across URLs.
- keyword_cluster.py: group keywords by topic, classify buyer intent (never invents volume).
- content_overlap.py: cannibalisation and duplicate content candidates.
- schema_validate.py: JSON-LD parse, required properties, visible FAQ match, risky review markup.
- conversion_check.py: tel links, forms, viewport, CTA wording, what happens next.
- seo_diff.py: snapshot and diff key elements before and after a change.
- performance_check.py: PageSpeed Insights spot check by template, with compare.
- content_decay.py: pages or queries losing clicks between two exports; missing rows show as "not in export".
- lead_report.py: funnel from a lead register: enquiries, qualified, customers, revenue by channel and page.
Tracking code: tracking/ (GA4 lead event snippets plus ga4-bridge.js, with credits in THIRD_PARTY_NOTICES.md). Optional tools: SiteOne Crawler and Lighthouse CI (references/02, integrations/).
Two modes: free standalone (CSV exports, crawls, public data) and connected (Search Console, GA4 and similar via MCP or API, when the owner authorises it). See integrations/README.md.

## Output habits
Plain, high level, no jargon in client facing documents. Lead with the answer and the lead impact. Short bullets. State what to check next after every change.
