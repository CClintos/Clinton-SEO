---
name: clinton-seo
description: SEO, local SEO and AI search lead generation for small business clients (trades, construction, accounting, legal, health, finance, retail and other non-IT businesses), free tools first. Use for an SEO audit, quick audit, local SEO or Google Maps visibility, Google Business Profile work, AI search or AI Overviews visibility, keyword and content planning, website page copy and service or suburb pages, website leads and conversion, lead tracking in GA4, a monthly SEO report, safe publishing of site changes, or onboarding a new SEO client. Not for paid ads management, social media campaigns, building a new website from scratch, or general web development.
---

# Clinton SEO: organic growth and lead generation

Goal: more qualified enquiries and customers from organic search, Google Maps and AI answers, at low risk and with free tools first. Success is leads and revenue the owner can see, not traffic or rankings. Never assume the industry, country or platform: ask, load the matching playbook, and use the business's own country sources and spelling.

## Router (read this first, then load only what the row names)
1. Client working folder exists? Read its client-brief.md first (references/21, "Every session"). New client: mode onboard.
2. Match the request to a mode below. Unclear: ask which mode; default for a new client is onboard, then strategy, then quick-audit.
3. Load the 1 to 3 references and run the scripts named in that row. Load the industry playbook (playbooks/industries/) and platform notes (playbooks/platforms/) once per client.
4. Check references/20 before stating any search rule; label findings confirmed, evidence informed or experimental.
5. Finish with that mode's definition of done and output, then add a dated history entry to the client brief.
Full index of references with "load when" notes: references/README.md.

## Modes
| Mode | Load | Run | Done when | Output |
|---|---|---|---|---|
| onboard | 30, 36, 01 | | access requested, disclosure signed, brief and baselines started | client-brief.md, access register |
| quick-audit | 03, 11, 21 | crawl_audit, gsc_opportunities, conversion_check | top 10 actions ranked by lead value | audit-findings.md (top 10) |
| full-audit | 03, 11, 15, 17, 18 | crawl_audit, internal_links, schema_validate, sitemap_check, performance_check | every finding labelled and prioritised | audit-findings.md |
| strategy | 14, 18, 04 | keyword_cluster, topical_map | 90-day plan tied to commercial value | opportunity register, plan |
| local | 17, 22, 24, 07, 23, 33, 35 | geo_grid, nap_compare, review_velocity, osm_competitors | profile, listings and reviews plan agreed | listings register, local actions |
| keywords | 32, 14 | keyword_cluster, gsc_opportunities | clusters mapped to pages, volumes as ranges | opportunity register |
| content | 19, 04, 05, 13, 28 | check_copy --style, html_check, title_rewrite_check | brief approved or page passes QA | page-brief.md, block QA |
| cro | 15 | conversion_check | changes proposed with expected effect | cro-review.md |
| tracking | 16 | lead_report | test lead seen in GA4, spam reject not counted | tracking notes, lead register |
| ai-visibility | 12 | ai_crawler_check, bot_log_check | 20-prompt baseline recorded | ai-visibility-tracker.csv |
| publish | 06 | backup_verify, html_check, check_copy, sitemap_check, redirect_check, indexnow | live page checked, rollback ready | change log entry |
| review | 21, 08 | content_decay, seo_diff | constraint found, next action chosen | decisions list |
| report | 08, 16 | lead_report, gsc_opportunities | owner can see leads and next steps | client-monthly-report.md |
| links | 25 | links_merge, link_verify, mentions_check, disavow_build | prospects vetted, nothing bought | link prospect list |
| migration or hacked | 26, 27 | wayback_urls, redirect_map, redirect_check | redirects tested, site verified clean | runbook, change log |
| surfaces | 34, 28, 29 | hreflang_check, feed_check | only surfaces that apply to the business | actions list |
| tools | 02, 31 | | stack set up within free limits | access register |

## Delegation to other installed seo-* skills
Other SEO skills may be installed (for example seo-technical, seo-schema, seo-local, seo-maps, seo-geo, seo-google, seo-hreflang, seo-ecommerce, seo-unlighthouse). Use them for depth on one topic. Relabel their findings with our confidence labels, check them against references/20 (corrected rules win), and never let them override the non negotiables below or publish without our publish mode.

## Non negotiables
- Never invent facts: prices, reviews, clients, certifications, partnerships, hours, statistics, services, search volumes, forecasts. Unknown means ask or leave out.
- Label every recommendation confirmed, evidence informed or experimental (references/20). Separate measured data from estimates.
- Client data stays in the client's working folder outside this repo; redact personal data before any tool sees it; third-party trials only with the client's written consent (references/36).
- Backup before every change to a live file. Verify after. Keep rollback ready.
- Owner approves live changes, Business Profile edits, messages, signups, installs and spending.
- Free or open source first. Say the real cost of anything paid.
- Platform features and search rules change: check the live source before promising a feature (references/20, 17).

## Scripts (Python 3.10+, standard library only)
Run with `python scripts/NAME.py` on Windows and `python3 scripts/NAME.py` on macOS and Linux (on Windows `python3` is often the Microsoft Store stub). Self test: `python -I tests/test_scripts.py` and `python -I tests/test_content_rules.py`.
- Evidence: crawl_audit (sitemap index, redirect chains, soft 404, staging, --prospect, --rendered, --topic-check), internal_links, gsc_opportunities (CSV or API/MCP JSON; --mode page-query|ai-share; --regex-preset), index_coverage, drop_triage, gsc_snapshot, content_decay, ai_crawler_check (AI bots can reach the site), keyword_cluster (--serps), topical_map, content_overlap (--all-pairs, --ngrams), schema_validate, conversion_check, performance_check, seo_diff, lead_report (--redact).
- Publishing safety: backup_verify, check_copy (--style per client), html_check, sitemap_check, redirect_check, indexnow. Local: gbp_score (profile completeness).
- Also: change_impact, title_rewrite_check, geo_grid, nap_compare, review_velocity, osm_competitors, bot_log_check, wayback_urls, redirect_map, hreflang_check, feed_check, links_merge, link_verify, mentions_check, disavow_build, lead_to_ga4, clarity_snapshot, gbp_report, monthly_report, bing_wmt, siteone_to_triage, sf_to_triage.
- Metered or paid, only with the owner's approval and a budget (references/31): serp_fetch, dfs_client, ai_prompt_runner, entity_gap.
Selling and running the retainer: references/30 and the packages, SOW and report templates.
Tracking code: tracking/ (GA4 bridge and lead snippets; credits in THIRD_PARTY_NOTICES.md). Connected mode (Search Console, GA4 via MCP or API) only when the owner authorises it: integrations/README.md.

## Output habits
Plain English, no jargon in client-facing documents. Lead with the answer and the lead impact. Short bullets. Say what to check next after every change.
