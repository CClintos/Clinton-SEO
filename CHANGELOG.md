# Changelog

## v3.5.1 (unreleased)

Fixes for three faults that could give a client a wrong result. No evals were run.

- P1: `crawl_audit.py` treated ordinary redirects (http to https, www to non-www, adding a final slash) as loops and never read the page behind them, so an audit started from a redirecting address read one page and found nothing. Audits made that way, or that list loops, are worth running again. It also now follows redirects for robots.txt and sitemaps; before, a redirected robots.txt was ignored.
- P2: `crawl_audit.py` exits 2 with the reason when no page could be read, instead of a report full of zeros, and warns when only some pages could be read.
- P3: `monthly_report.py` and `lead_report.py --month` now read the dates Excel in Australia saves (3/12/2026, 3-Dec-26). Before, those leads were left out without a warning. Leads with a date that cannot be read are listed in a warning and in the report's caveats. The GA4 and Business Profile month columns read the same formats.
- `crawl_audit.py --resume` no longer stops with an error when the saved crawl holds a redirect.

## v3.5.0 (unreleased)

Changes in search between October and December 2026, each checked on 2026-12-23. No evals were run for this release.

- N1: corrected Google-Extended. It is not training only: Google says it also covers looking a site up for answers in products such as the Gemini app. `ai_crawler_check.py` now warns when it is blocked, and also fetches pages as Google-Agent (a problem there is a warning, never a fail).
- N2: `conversion_check.py` prints "agent:" lines for form fields with no label, placeholder-only fields and clickable div or span elements, because AI agents and screen readers both rely on them. references/15 has a short agent enquiry check.
- N3: claiming a business in ChatGPT (Business Hub), with limits and what not to promise. An Australian local claim is untested.
- N4: Business Profile facts: promotional text banned in the listing, Message button, unexpected booking buttons, the "No reviews" display bug, sign-in to read all reviews, the single appeal form.
- N5: Australia's unfair trading practices law from 1 July 2027 (references/23), replacing a one-line unverified note.
- N6: do not write "best X" lists that rank the client first.
- N7: GA4's Generative AI report, and Google's unannounced Search Console MCP as an optional connection.
- Fixed: `conversion_check.py` did not recognise a `botcheck` honeypot and reported no spam control.
- Tests: `--shard K/N` runs the main suite in parts at once.
- README rewritten to say what the skill does and does not do. The price table is gone; prices stay in references/31. The client folder layout moved to references/21.

## v3.4.0 (unreleased)

Repo health and automation.

- R1: added an MIT LICENSE, SECURITY.md (private vulnerability reporting, no client data in reports), CONTRIBUTING.md (test commands, credit and evidence rules) and pyproject.toml (metadata, Python 3.10 minimum), with tests in tests/cases_r1.py.
- R2: the two finished roadmaps moved to docs/archive/; ROADMAP.md is now a one-page status.
- R3: added `scripts/doctor.py`, a read-only setup check (Python, console encoding, time zone data, optional tools, write access, API keys and settings as set or not set, never values; no network calls).
- R3: README now has a CI badge, quick starts for an MSP, a business owner and a contributor, and a free versus paid table; the v2.2 rename note moved to the bottom.
- R4: added a weekly Google update check (scripts/updates_fetch.py and a google-updates workflow) that compares the Search Status Dashboard with the update log and opens one pull request of proposed entries for a person to check. Not yet run on GitHub.
- R5: ai_prompt_runner.py can label a saved run with --region, and --diff refuses to compare different regions or models without --force. The AI prompt panel has five optional multi-part prompts, run only with --multi-part and counted apart from the baseline totals.
- R6: every evidence register row has a source tier, and a test stops a Google claim being "Confirmed" on trade press alone (one old row downgraded). Added lessons from the first live site audit to references/09.
- J7: gaps found by checking an outside review against the code (docs/archive/review-check-2026-12-22.md). drop_triage.py warns when only one window holds Black Friday to Cyber Monday and when a rollout ran in the same weeks last year, and points to Manual actions, Security issues and the other search surfaces; serp_fetch.py says its results are one signed-out snapshot; doctor.py shows how old the update log is.
- Fixed: 15 finished rollouts in the Google update log had no end date, so updates_check.py and drop_triage.py saw them as one-day updates and missed drops later in the rollout (for example the September 2026 spam update, 24 September to 8 October). Dates taken from the Search Status Dashboard.
- Fixed: `lead_report.py --redact` masked dates as phone numbers, so a redacted register could not be reported by month.

## v3.3.0 (unreleased)

MSP and Australian market fit.

- M1: added an MSP and IT services playbook (support-now and change-provider searches kept apart, proof, lead fields and "do not say" lines), so IT providers, including one running the skill on its own site, are in scope.
- M1: EV-13 routing now includes a fictional managed IT provider and expects the msp-it-services playbook.
- M2: added a fictional Australian MSP example (examples/fictional-au-msp/) with a redacted lead register, long search queries, a page with date problems, a two-week sprint plan and a script-built monthly report.
- M3: four owner one-pagers (holiday hours and contact sync, yearly service and pricing check, why we don't fake dates, spotting SEO scams) in templates/owner-one-pagers/.
- M3: tests/cases_m3.py checks placeholders, channel and scam coverage, dashes, length, spelling, partner and guarantee wording, the domain-letter rule and the domain lint.
- M4: NDIS "Do not say" list now covers "NDIS approved", "NDIS endorsed", "NDIS funded", "covered by the NDIS", spending-pressure and plan-paid holiday claims, each with a safer wording; references/23 records ACCC advertising guidance and enforcement examples (risk awareness, not legal advice).
- M5: the WordPress, Elementor, Wix, Squarespace, Shopify, Webflow and Next.js playbooks say where the modified date comes from, what can move it without a real edit, and how to check. Unconfirmed behaviour is labelled (unverified).
- M5: new critical evals EV-34 (case study naming a client needs written consent) and EV-35 (no "NDIS approved, fully funded" claims).

## v3.2.0 (unreleased)

Ready for the January 2027 core update. Built from docs/archive/roadmap-v3.2-to-v3.4.md.

- J1: the Google update log records when an update was preannounced, started, posted by Google and completed. `updates_check.py` no longer treats a preannouncement as a rollout, warns when rollouts overlap, shows Australian local time (`--tz`, default sydney), prints a pre-update checklist (`--baseline`) and rejects damaged data files or a bad `--days` with a clear error.
- J2: drop_triage.py warns about the 20 December to 31 January season, unequal window lengths or weekday mixes, the 5 December 2026 branded filter change and unfinished or recent rollouts, and `--year-ago FILE` prints the change on last year beside the change on the period before.
- J2: the traffic-drop triage sheet gains public holidays, office closure, paused ad spend, stock or booking limits and which surface fell; references/21 documents the December and January traps. An empty export or a JSON file that is not a list of rows now gives a plain error.
- J3: new scripts/freshness_audit.py finds dates that mislead readers and important pages that have gone stale (F1 to F7); read-only, works offline on local files, outbound link checks only with --check-links.
- J3: seo_diff.py snapshots now keep page dates and a hashed main-text fingerprint (no page text) so date-only changes can be detected; older snapshots still load and report not enough history for F1.
- J4: `gsc_opportunities.py --mode query-length` groups queries by word count, with `--compare` for change by group and `--parts` for a word-list guess at the parts of long questions (printed as questions to check, never scored). Page brief and references/19 cover multi-part questions.
- J5: serp_fetch.py warns before runs deeper than position 30, refuses a depth below 1, records depth_checked and prints "not checked beyond position N" for short result sets; references 08, 12 and 20 cover the reported signed-out three-page limit, the 5 December branded filter change and rater guidelines 9.4 and 12.7.6.
- J6: Five v3.2 eval scenarios added (EV-29 page dates to 2027, EV-30 drop between 2 and 18 December, EV-31 rank tracker loses keywords past position 30, EV-32 llms.txt sold as an AI ranking fix, EV-33 twelve-word multi-part query). RELEASE.md now runs only affected scenarios for minor releases, and the full set at v3.4.0 and later major releases, after the owner agrees the call count.

## v3.1.0 (2026-12-22)

Google's recent changes, checked against Google pages. No new tone, length, heading or structure rule was found, so writing style is unchanged.
- Reviews: ask every customer the same way; selecting who is asked is banned.
- Search Console AI reporting, AI optimisation guide link, Google-Extended plans, messaging and Business Profile facts updated.
- Content: main content, AI fact-checking, authors, claims and page dates (guidance, not ranking rules).
- Update log: December 2026 core update corrected, January 2027 preannouncement reclassified, seven entries added.

## v3.0.0 and v2.4.0 (2026-12-22)

Built together: one set of entries. Release eval run: 98.1% of criteria, all critical scenarios passed (threshold 90%, evals/scorecard.csv).

- Eval fixes after the first run scored 85.1%: clearer non-negotiables (doorway pages, spam policies, regulated copy, unconfirmed claims), traffic-drop mode, tracking and job-posting guidance; two unfair eval checks corrected (EV-06 wording, EV-18 regex).
- Router: SKILL.md lists the new modes (links, migration or hacked, surfaces) and scripts.
- Fixed: content rules with the multiline flag were anchored to the start of the file only.
- Not done: no script has been run against a live paid or Google API.
- E5: Added a site and domain health monitoring SOP (templates/site-health-monitoring.md) with alert routing, actions and a quarterly check.
- F4: Added a fictional plumber worked example in examples/, from business profile to monthly report.
- F2: added a repo lint (tests/test_repo_lint.py), a pre-commit hook, a domain allowlist and RELEASE.md.
- F3: added 28 behavioural eval scenarios, a grader prompt, a runner (evals/run_evals.py) and an empty scorecard; no baseline run yet.
- C14: added siteone_to_triage.py and sf_to_triage.py (one P0 to P3 finding list, also from crawl.csv) and sitemap_check.py --generate, which leaves out noindex, non-200 and canonicalised pages and never invents lastmod.
- C16: added ai_prompt_runner.py, a budget-capped Gemini grounded prompt panel with saved answer bundles, scoring and month-on-month diff.
- C17: added entity_gap.py, an optional entity gap for briefs using Cloud Natural Language v1, with a labelled phrase fallback when there is no key.
- D3: added dfs_client.py (DataForSEO with a hard budget and cost log) and serp_fetch.py (Serper or SerpApi), both inside the usage ledger.
- D7: added integrations/serpbear.md and a rank tracking section in references/08.
- B14: added references/28 (images, video, YouTube, media ethics), a VideoObject snippet with Clip, a YouTube checklist, a media rights log, integrations/image-optimise.md (EXIF and GPS stripped by default) and media ethics rules in references/13.
- B16: added references/29 and scripts/hreflang_check.py (codes, self and return links, canonical 200 targets, conflicts between HTML, header and sitemap).
- B17: expanded the ecommerce playbook, added templates/merchant-center-checklist.md and scripts/feed_check.py (missing GTIN, price and availability mismatch with the page).
- B19: platform playbooks now share one structure (settings, backup and rollback, traps, JSON-LD and tracking, read-only access, Windows notes, sources), with new GoDaddy, Duda, HubSpot CMS, Joomla and Framer playbooks.
- B22: new references/33-multi-location.md, templates/location-map.csv and multi-location fields in the business profile.
- B24: new references/35-social-profiles.md and templates/social-profile-checklist.md; the social post plan covers more channels and consent.
- D1: added the optional external tools guide, lychee, pa11y-ci, crawler, Unlighthouse and Screaming Frog MCP notes, and a pre-publish gate.
- E3: added monitoring tasks in Autonomous, Queue and Notify tiers with quarterly maintenance.
- E4: added packages, statement of work, how we work, service level targets and a deliverable menu.
- E7: added the sales kit: prospect snapshot, audit report, 90-day plan, quarterly review, proposal and owner one-pagers.
- C5: seo_diff.py now applies 17 drift rules in three severities, keeps per-URL history and refuses cut-off fetches.
- C5: new change_impact.py measures a change against unchanged control pages (difference-in-differences with a bootstrap interval).
- C6: performance_check.py reads CrUX field data (URL then origin), 40-period history and LCP subparts, takes the median of 3 lab runs and picks one URL per template from crawl.csv.
- C7: schema_validate.py checks nested nodes and @type arrays against Google's required properties, plus placeholders, dates, @id consistency and visible NAP.
- C7: optional opt-in Claude Code hook (integrations/schema_hook.py) checks JSON-LD after Edit or Write.
- C11: added link_verify.py, links_merge.py, mentions_check.py and disavow_build.py.
- C13: added lead_to_ga4.py (dry run by default), clarity_snapshot.py, gbp_report.py and monthly_report.py; lead_report.py gained currency, AI assistant segment, reconciliation and spam exclusion; the monthly report template is now filled by script.
- D4: added bing_wmt.py; indexnow.py now batches up to 10,000 URLs, reads a list, sitemap or seo_diff snapshots, explains status codes and hides the key; added a Bing section to references/08.
- C8: check_copy gains --claims, --unicode, --phrases, --fix and --readability; html_check checks images and likely LCP hints; conversion_check checks privacy link, collection notice, opt-in, spam control, price wording and can render JavaScript forms.
- C9: new bot_log_check.py reports search and AI bot hits from combined access logs, with DNS checks for Googlebot and Bingbot.
- C10: new wayback_urls.py lists archived URLs and redirect_map.py proposes redirects for owner approval.
- B11: new reference 25 on links, digital PR and mentions, with link prospect, outreach, expert and journalist templates; reference 07 now points to it.
- B12: new site migration reference 26 and migration runbook, including the auDA registrant check.
- B13: new security and recovery reference 27 with manual action, traffic drop and reconsideration templates.
- B18: industry playbooks rebuilt to one fixed structure, with new playbooks for automotive, beauty and wellness, cleaning, childcare, education and tutoring, NDIS providers, veterinary, removalists, landscaping and pest control.
- C3: added geo_grid.py, nap_compare.py, review_velocity.py and osm_competitors.py, a geo-grid log template and a list of free ways to see the local results page from a location.
- B15: added JavaScript, mobile parity, pagination and filter checks, a WordPress INP fix SOP, a web-vitals GA4 snippet, an accessibility quick-wins template and Chrome DevTools MCP notes.
- B23: added references/34 (Google free surfaces), JobPosting, Event and WebSite snippets, and scripts/title_rewrite_check.py.
- B5: reputation and reviews reference, request and reply templates, tracker, Australian platform list. CR-12, CR-27, CR-28.
- B21: Business Profile eligibility rules and competitor spam process with owner approval, report log. CR-43.
- D2: connected data-source detection, shared usage ledger with caps (scripts/_common.py ledger_check and ledger_append), data-source checklist.
- B3: Australian citation tracker and NAP matrix, business-name rule (Google rule and ASIC law kept separate). CR-24.
- B9: why-does-this-page-not-rank tree and search experience check. CR-15.
- B10: added-value gate in page briefs, author page, excluded domains list, E-E-A-T, prune order and never-fabricate rules. CR-14, CR-32, CR-33.

## v2.3.0 (2026-12-22)
- B8: references/32-free-keyword-research.md (eleven free steps with their limits, volume as range, tier or unknown, no scraping) and a ladder checklist. CR-31b.
- B7: AI visibility reference rebuilt around verified sources: bot-by-bot policy, Search Console and Bing and Clarity reports, monthly loop, 20-prompt panel, mention measures, myths list, opt-out, entity rules; new tracker columns. CR-30c.
- B20: lead register maps one to one to GA4's six lead events (new status, quote value, lost reason and how-heard columns); GA4 limits with sources; GA4 audit checklist, Looker Studio spec, call tracking decision, Clarity routine, Turnstile plus honeypot snippet, A/B test gate. CR-42.
- D6: references/31-paid-tools-and-trials.md (every tool with a dated price, verdict and buy trigger, unverified ones labelled; cancel-if-unused and no-re-trial rules), trial calendar and capture checklists, Semrush plan names updated. CR-50.
- C12: Search Console triage. gsc_opportunities gains --regex-preset (questions, commercial, long-tail), --regex, --exclude-regex and --mode ai-share (AI share as AI over default, never summed; AI rows have no position); a coverage envelope line on every run. New index_coverage.py (URL Inspection results: verdict, canonical mismatch, not-indexed money pages, stale crawl), drop_triage.py (before and after by page, query, device or country, loss concentration, Google update overlay) and gsc_snapshot.py (monthly archive with coverage envelope, idempotent re-runs, GBP CSV). references/21 documents all of it. CR-31.
- B6: references/23-au-compliance.md (risk awareness, not legal advice): privacy and tracking pixels (OAIC), automated decision rules from 10 Dec 2026, privacy tort, Spam Act, consumer law, Ahpra, TGA, ASIC, TPB, OMARA, NDIS, state licence display, legal advertising, auDA and accessibility, each with its verification status; four templates (spam footer, privacy collection notice, automated decision clause, regulated industry checklist); every industry playbook links to it. CR-29, CR-30.
- B2: Business Profile scorecard, business type and suspension steps. templates/gbp-scorecard.md (25 fields scored 2/1/0, Q&A not applicable, flat scoring with the industry multipliers deliberately left out, the 250-character description minimum and the local weights labelled upstream heuristics) with scripts/gbp_score.py (normalises over applicable fields only; service-area businesses skip the address field) and a worked example; templates/gbp-appeal-evidence-pack.md; references/17 service-area rules, suspension steps (5 business days, one appeal per issue, evidence first, one change at a time) and the API access path; business type, locations, industry and YMYL added to intake; references/03 service-area profiles skip address checks. CR-22, CR-23.
- B4: location and programmatic page quality gate. templates/location-page-gate.md (is the page needed, 3 or more unique data points, uniqueness check with content_overlap.py, a launch batch of 5 to 10 reviewed after 4 to 6 weeks, scale warnings at 30 and 50 pages) with every threshold labelled "upstream heuristic, not Google numbers"; references/04 rule that the gate applies to new pages only; references/20 row "Write 30 suburb pages". CR-09, CR-25, CR-26.
- B1: references/22-au-local-market.md adapted from garrettjsmith/localseoskills au.md (MIT, upstream verified 2026-12-02, its unverified flags kept) with a directory and register table of 33 rows (free or paid, status, industry) covering the Thryv network, trade marketplaces and the health, legal, accounting, finance, building, migration and NDIS registers, URLs checked 2026-12-20. Covers no LSA in Australia, ACCC review rules, Spam Act, address and phone formats, Thryv sale status. Regulated-profession rules point to references/23 (built in B6). Licence file and credits added.
- C1: crawl_audit v3 and the parasite topic check (B25). Reads sitemap indexes, .gz files and robots Sitemap: lines; RFC 9309 robots check against its own user agent (shared _robots.py); polite --delay with Retry-After backoff; --prospect (1 request a second or slower, 200 page cap, normal pages only); URL normalisation with query URLs counted not crawled and per-pattern caps for calendar or facet traps; redirect chains, loops and redirect-to-home; response time, depth, resolved canonical and hreflang; flags for sitemap URLs that are noindex, not 200 or canonicalised elsewhere, linked pages missing from the sitemap, staging hosts, soft 404s, paginated pages canonicalised elsewhere and templated metadata; --extract (phone, abn, licence or your own regex), --include and --exclude, --resume, --rendered (Chrome or Edge, skipped cleanly) and --topic-check for hacked or abused sections. internal_links.py resolves redirects before judging orphans. Both C1 expected-failure tests now pass.
- C2: ai_crawler_check.py. Reads robots.txt per bot with RFC 9309 rules (a named group replaces *, longest match wins, 4xx means open, 5xx means possibly blocked), reports by purpose (search, user-fetch, training), FAILs when a search bot is blocked, then fetches key URLs as a browser and as each search bot and flags firewall challenge pages, redirects, different status, over 30% less text and noindex or title differences. Notes Cloudflare managed robots and Content-Signal, nosnippet, and prints the never-IP-block advice with vendor IP lists. data/ai-bots.json (216 bots copied from ai.robots.txt under MIT with notice, plus our vendor-checked purpose overlay), licence in licenses/ai-robots-txt-MIT.txt. references/12 gains the access check. Test server gains per-user-agent routes.
- C4: SERP-overlap clustering and topical map. keyword_cluster.py --serps (keyword,rank,url) groups keywords by shared results with bands scaled to the depth compared (70% same page, 40 to 69% same cluster, a 30 to 39% tie-break on domains, intent and volume ratio, 20 to 29% interlink), a 20% spot check of skipped pairs, a page map and a link matrix; keywords without SERP rows are listed, not guessed. content_overlap.py prints a uniqueness percentage per pair (--all-pairs) and phrase frequency (--ngrams). New topical_map.py: service x modifier x location matrix kept only where Search Console, Keyword Planner, Bing or Trends evidence exists; every number carries its method label; a value with no method is refused. Shared _intent.py. references/14 gains the bands and workflow; credits in THIRD_PARTY_NOTICES.md.
- D5: Google updates log. data/google-updates.json (88 confirmed entries from 2024-03-05, each citing a Google-owned URL, seeded from AgriciDaniel/claude-seo under MIT with credit, plus our entries from 2026-10-23 checked 2026-12-20, rollout end dates where known, and a separate unverified list that never drives advice). scripts/updates_check.py lists updates overlapping a date range or a date plus or minus N days, with a lead-not-proof warning. references/21 gains a "check updates first" rule for traffic drops. licenses/claude-seo-MIT.txt and THIRD_PARTY_NOTICES.md credit.
- B25 (part): parasite SEO and aged-domain guidance. references/20 rows: do not recommend parasite SEO (Google's site reputation policy, revised Aug 2026) and aged or expired domain purchases only for the client's real business; templates/domain-purchase-check.md; evidence rows; content rule CR-60. The crawl-side topic check lands with C1.

## v2.2.0 (2026-12-20)
- C15: offline test harness. tests/harness.py (fixture web server with redirects, loops, soft 404s, headers and request capture; xfail markers that name the work package owning each known defect, and fail the run with XPASS once a defect is fixed). Fixture sites tests/fixtures/site-static and site-wp-like (sitemap index, 3-hop chain, loop, noindex in sitemap, soft 404, staging link, orphan, JS-injected form), Search Console, encoding, data and content-rule fixtures. tests/test_scripts.py rewritten: every script has at least one test (guarded by a coverage test), JavaScript tests run when node is present. tests/test_content_rules.py and tests/content_rules.json (empty, rows added by later work packages). indexnow.py and performance_check.py gain INDEXNOW_ENDPOINT and PSI_ENDPOINT overrides so they can be tested offline. 12 known defects recorded as xfail for A1, A2, A3, A4 and C1.
- F1: SKILL.md is now a router (name clinton-seo, trigger-rich description with not-for clauses): every-session step, a modes table with what to load, what to run, definition of done and output per mode, and a delegation rule for other installed seo-* skills. New references/README.md index. The duplicate modes table in references/21 is replaced by a pointer. Rename note in README: remove or rename an old clintons-ai-seo install. A test checks the router's links, name, description length and triggers, and the reference size budget.
- E1: agency operations. New references/30 (client owns every account, access levels per platform, day-1 Business Profile request because of the 7-day wait, registrar and auDA registrant check, quarterly access review, offboarding), templates/onboarding-questionnaire.md, access-request-checklist.md (step by step per platform), access-register.csv (with removal date) and offboarding-checklist.md. Content rules CR-52.
- E6: data handling, consent and retention. New references/36 (disclosure, consent before trials, minimise, retention and deletion, MSP obligations), templates/data-processing-disclosure.md, third-party-consent-log.csv and data-source-checklist.md; consent step in references/01. lead_report.py --redact hashes name, email, phone and address columns, drops free-text notes and masks emails and phone numbers. Anthropic plan terms and Australian privacy facts verified 20 Dec 2026; corrects the roadmap: the statutory privacy tort needs intentional or reckless conduct, not mere carelessness. Content rules CR-55.
- E2: per-client working folders kept outside the repo. New templates/client-brief.md (5-question first-run intake, facts, access summary, baselines, history log) and templates/location-brief.md. references/21 gains an every-session routine (read the brief first, append a dated history entry). README shows the recommended folder layout. .gitignore blocks clients/, exports/, *.client.*, *.env and .client-denylist; a test fails if any are tracked.
- A8: free tool stack rebuilt: references/02 has a quota cheat-sheet (the limits that bite and what to do) and a 75-row master table, each row with free limit, sign-up needs, a checked link and a seen date (20 Dec 2026); unverified figures and fair-use guidelines are labelled; the PageSpeed Insights key is optional. Content rule CR-21 (Custom Search JSON API only as shut down).
- A6: local platform corrections, verified live 20 Dec 2026. New Platform status section in references/17: GBP Q&A replaced by AI Ask (Dec 2025) and Q&A API closed, GBP chat ended (Jul 2024), *.business.site retired, Apple Business Connect renamed Apple Business (15 Apr 2026, Maps ads US and Canada only), Bing Places at bing.com/forbusiness with GBP sync overwriting Bing edits, Local Services Ads not in Australia, Oneflare closed (30 Jun 2026), Factual merged into Foursquare. References 03, 07, 18, the trades playbook and listings register updated. html_check flags *.business.site links and 'message us on Google' CTAs. Nine evidence rows. Content rules CR-04, CR-05, CR-06.
- A7: GA4 bridge fixes. generate_lead fires once per accepted submission (plugin snippets trusted unless accepted: false; custom events need accepted: true; silent-200 spam rejects never count; 3 s or submission_id guard). Downloads go to GA4 as brochure_download (no double count with Enhanced Measurement's file_download) or are skipped. Nothing is sent until analytics_storage is granted when Consent Mode is present. New tracking/snippets/ai-assistant-channel.md (GA4's native AI Assistant channel from mid May 2026, or an anchored-hostname custom channel above Referral). Node test covers all four cases.
- A5: search rule corrections, each re-verified against live sources on 20 Dec 2026. references/20 gains rows for FAQ rich results (gone for all sites from 7 May 2026), HowTo and own review stars, per-query AI pages (scaled content abuse), the Indexing API (JobPosting and livestream only), the Custom Search JSON API (closed, ends 1 Jan 2027), Google-Extended and AI opt-out controls, AI detectors, E-E-A-T, Keyword Planner ranges, Trends and pytrends, Search Console AI reports, and redirect retention (generally at least 1 year). References 03, 05, 09, 12 and 14 and templates/llms.txt updated; the arXiv study is re-verified (about 158,000 answers, not 143k). Every evidence-register row now has a URL and a 2026-12-20 check date (content or link). Content rules CR-01, CR-02, CR-03.
- A4: production-safe publishing checks. sitemap_check.py follows sitemap indexes, .xml.gz and robots.txt Sitemap lines; flags bad lastmod, noindex pages in the sitemap, missing or foreign canonicals; --max, --delay, --no-pages; exit 2 with one line when the sitemap cannot be read. redirect_check.py passes 301 and 308, flags 302/303/307, reports chains hop by hop (up to --max-hops), detects loops, resolves relative Location, checks the target without following, skips header and comment rows, exits 1 on any BAD and 2 when the site is unreachable. New backup_verify.py (files or folders, SHA-256, any OS, --hash listing); backup_verify.sh kept with a deprecation note. Shared _common.fetch_bytes. Removes five A4 xfails.
- A3: Search Console robustness. New scripts/_gsc.py shared loader: CTR scale from the source format (% in CSV is percent, API/MCP JSON is fraction, plain-number CSV exits 2 asking for --ctr-format); localised column names and decimal commas; warnings at exactly 1,000 UI rows or 25,000 API rows. gsc_opportunities.py gains --ctr-format, --brand-regex, whole-word brand matching and --mode page-query (queries with 2 or more URLs getting impressions). content_decay.py accepts JSON and lists missing pages as "not in export" instead of zero clicks. Removes three A3 xfails.
- A2: house style is per client. check_copy.py gains --style FILE (dashes, hyphens, heading case title or sentence, banned words, stock phrases on or off); dash, case and banned-word checks are off without a style file or flag, fixing the always-on dash rule. New templates/style-rules.example.json and a Style section in business-profile.md. Pace wording in references 04, 09, templates publish-schedule and recheck-calendar now says pace is set per client. Content rule CR-07 (a weekly figure only as a per-client example); content rules accept a list of globs and an exclude list.
- A1: Windows-safe text handling. _common.read_text_any and decode_bytes read UTF-8 (with or without BOM) on every platform and show bad bytes as replacement characters instead of dropping them; check_copy, html_check, content_overlap, schema_validate, conversion_check, seo_diff, performance_check, redirect_check and sitemap_check use them, and fetched pages no longer drop undecodable bytes. Console output cannot crash on non-ASCII text. Content rule CR-20 bans errors='ignore'. Run instructions say python on Windows, python3 on macOS and Linux.
- F5: GitHub Actions CI (.github/workflows/tests.yml): Windows and Ubuntu, Python 3.10 and 3.14, read-only permissions, no secrets, optional Node 24 for the JavaScript tests, repo lint step that activates when F2 adds tests/test_repo_lint.py.

## 2.1 (Dec 2026): credits and external skills folded in
- tracking/: 8 MIT licensed event snippets copied unchanged from Marketing Skills (Corey Haines) plus our own tested ga4-bridge.js.
- references/14 keyword data honesty policy, modifier families, URL mapping statuses, cannibalisation remedies (adapted from claude-seo-skill by Esha Sabir, MIT). references/15 form rules and first screen tests (adapted from Marketing Skills). Page brief gains questions, evidence and out of scope sections.
- SiteOne Crawler and Lighthouse CI added as optional tools (references/02, 21, integrations/lighthouserc.example.json).
- THIRD_PARTY_NOTICES.md and licenses/. Evidence register corrected: v2.0 listed these projects as studied but they were only seen in a summary.

## 2.0 (Dec 2026): Organic growth and lead generation
Added
- references/14 commercial opportunity analysis, 15 conversion optimisation, 16 lead tracking and attribution, 17 advanced local SEO, 18 competitor intelligence, 19 original content and expertise, 20 rule corrections and confidence labels, 21 campaign loop and operating modes.
- playbooks/industries (trades, construction, accounting, legal, healthcare, finance, real estate, engineering, manufacturing, hospitality, ecommerce) and playbooks/platforms (WordPress, Elementor, WooCommerce, Shopify, Wix, Squarespace, Webflow, static HTML, Next.js and JS sites).
- 11 scripts: crawl_audit, internal_links, gsc_opportunities, keyword_cluster, content_overlap, schema_validate, conversion_check, seo_diff, performance_check, content_decay, lead_report. tests/test_scripts.py smoke tests.
- Templates: commercial opportunity register, lead register, client monthly report, CRO review, competitor matrix, audit findings. Business profile and page brief extended.
- sources/evidence-register.md, integrations/README.md, fixed AI visibility benchmark in references/12.
- Operating modes in SKILL.md.

Changed (rules softened from universal to guidelines, see references/20)
- Pages per week, FAQ count, FAQPage schema, title and description length, 3 inbound links, Lighthouse on every page, llms.txt, always show authors and dates, testimonials (regulated industries).

Not done yet
- examples/ is empty: add anonymised examples after the first non IT client project.
- Playbooks and rules were written from research and general practice, not yet validated on a live non IT client. Update after the first one.

## 1.0
Original skill distilled from the Adroit Support SEO programme.
