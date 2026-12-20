# Changelog

## Unreleased (v2.2.0)
- C15: offline test harness. tests/harness.py (fixture web server with redirects, loops, soft 404s, headers and request capture; xfail markers that name the work package owning each known defect, and fail the run with XPASS once a defect is fixed). Fixture sites tests/fixtures/site-static and site-wp-like (sitemap index, 3-hop chain, loop, noindex in sitemap, soft 404, staging link, orphan, JS-injected form), Search Console, encoding, data and content-rule fixtures. tests/test_scripts.py rewritten: every script has at least one test (guarded by a coverage test), JavaScript tests run when node is present. tests/test_content_rules.py and tests/content_rules.json (empty, rows added by later work packages). indexnow.py and performance_check.py gain INDEXNOW_ENDPOINT and PSI_ENDPOINT overrides so they can be tested offline. 12 known defects recorded as xfail for A1, A2, A3, A4 and C1.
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
