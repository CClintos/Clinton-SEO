# Clinton-SEO v3 Roadmap

Status: build plan for Clinton-SEO v3.0.0, delivered through intermediate releases v2.2.0, v2.3.0 and v2.4.0
Written: 2026-12-20 (revised the same day after critic review)
Audience: a Claude Sonnet build session that works through it one work package (WP) at a time
Repo: `C:\Users\ClintonPC\Downloads\Clinton-SEO` (GitHub CClintos/Clinton-SEO)

---

## 1. Vision and principles

**Vision.** Clinton-SEO should be the most complete SEO, local SEO and AI-search lead-generation skill an Australian MSP can run for non-IT small businesses: trades, construction, accounting, legal, health, finance, engineering, hospitality and retail. It should cover technical, on-page, content, keywords, local, links and PR, reputation, AI search, CRO, analytics and reporting, AU compliance, ecommerce, international, media, social profiles, security and hacked sites, migrations, multi-location, agency operations and sales. It should do this on free tools, free tiers and free trials first. Paid tools stay optional and are judged on what they return per dollar.

**Principles. Every WP must respect all of these.**

1. **Free first.** Use free and first-party data before anything else: GSC, Bing Webmaster Tools, GA4, Clarity, GBP, Bing Places, Apple Business, Ahrefs Free and CrUX. Then free tiers (SerpApi 250 a month shared across all clients, Serper 2,500 once, Local Falcon 100 credits). Then trials, staggered so only one runs at a time. Paid tools only when a written buy trigger is met (section 7).
2. **No invented data.** Every number in a client output comes from a script, an export or a cited source. The model never counts characters or adds up partial rows by hand. A row that is missing from a capped export is "not in export", not zero. Volume is "unknown", a range tier or a GSC figure, never a made-up exact number. Heuristics are labelled as heuristics and studies as studies, using the labels in references/20: Confirmed, Study, Consensus, Caution.
3. **Credit and licences (one policy).**
   - MIT, Apache-2.0, BSD, CC0 and CC BY 4.0 material may be copied, with credit recorded in `THIRD_PARTY_NOTICES.md` and a licence file in `licenses/`.
   - GPL, LGPL and AGPL sources are ideas only: paraphrase them and copy no code or text.
   - MPL-2.0 is file-level copyleft and would allow copying unmodified files with notice, but our policy is simpler: we copy no MPL code, text or config either. MPL tools (axe-core, MDN HTTP Observatory) are used only as external tools, and we write our own configs.
   - Unlicensed and NOASSERTION repos are ideas only until a licence file in the repo itself confirms the terms, and that file evidence is recorded in THIRD_PARTY_NOTICES.
   - Google Search Central text is CC BY 4.0, so paraphrase it with attribution. Vendor and government docs are paraphrased into rules.
4. **Owner approval.** Nothing is published, submitted, sent, reported, disavowed, appealed or bought without the business owner's explicit yes. Review replies, GBP posts, spam reports, outreach and journalist pitches are drafted for approval. They are never sent on our own judgement.
5. **Client-safe and data-minimal.**
   - No client data in the repo. Client briefs, registers, exports and logs live in a per-client working folder outside the repo, with a retention and deletion rule (E6).
   - No secrets in the repo; API keys come from environment variables.
   - Client data processed by Claude (Anthropic) or entered into any third-party tool or trial is disclosed in the SOW, and client consent is recorded before a client's domain or data goes into a third-party trial (E6).
   - Scripts are read-only against live sites unless a WP says otherwise. Probing beyond normal pages (for example `/wp-login.php`) needs written confirmation that the client owns the site. We never probe competitors.
   - **Prospects:** before a prospect is a client, we fetch only public pages they link to, respect robots.txt, run at 1 request a second or slower with a 200-page cap, never probe, never log in, never put their data into third-party trials beyond the public domain name, and delete the snapshot 90 days after the pitch if they do not sign (E7).
6. **Honest scope.** We never promise rankings. Correlation is not presented as causation. Platform features change, so the live product is checked before a feature is recommended. Regulatory content is risk awareness, not legal advice. We never present AI-generated or stock images as the client's own work, and never write testimonials or case studies that did not happen.

---

## 2. What v2.1 already covers (short)

- **Skill name today:** `clintons-ai-seo` (SKILL.md frontmatter). v3 renames it to `clinton-seo` (F1, with a migration note).
- **References 01-21:** intake and rules, free tool stack, audit process, page types and plan, on-page/schema/AEO, publish and safety, listings/backlinks/social, measurement, lessons learnt, Semrush 7-day trial playbook, audit triage, AI visibility and reports, copy and block quality, commercial opportunity, CRO, lead tracking and attribution, advanced local, competitor intelligence, original content and expertise, rule corrections and confidence, campaign loop and modes.
- **Playbooks:** 11 industry playbooks (accounting, construction, ecommerce, engineering, finance, healthcare, hospitality, legal, manufacturing, real-estate, trades; about 22 lines each) and 9 platform playbooks (elementor, nextjs-javascript, shopify, squarespace, static-html, webflow, wix, woocommerce, wordpress; about 12 lines each).
- **Scripts (stdlib):** `crawl_audit`, `internal_links`, `gsc_opportunities`, `keyword_cluster`, `content_overlap`, `schema_validate`, `conversion_check`, `seo_diff`, `performance_check`, `content_decay`, `lead_report`, `html_check`, `sitemap_check`, `redirect_check`, `indexnow`, `check_copy`, plus `backup_verify.sh` and `_common.py`. `tests/test_scripts.py` covers 11 of them and passes on Windows with `python -I`.
- **Tracking:** `ga4-bridge.js` plus 8 MIT snippets (from coreyhaines31/marketingskills).
- **Templates (22):** strongest are `client-monthly-report`, `cro-review` and `page-brief`. Many are one-line CSV headers.
- **Credits today:** `licenses/marketingskills-MIT.txt` (Corey Haines) and `licenses/claude-seo-skill-MIT.txt`, which is the licence for **EshaRana17/claude-seo-skill** (copyright 2026 Esha Sabir), not AgriciDaniel/claude-seo. THIRD_PARTY_NOTICES lists AgriciDaniel/claude-seo under "Reviewed, nothing taken".
- **Other:** `integrations/` (README and lighthouserc example), `sources/evidence-register.md` (14 rows with no last-checked dates), and an empty `examples/`.
- **Strengths:** governance, honesty labels, backups, approval gates, AU compliance instinct.
- **Weaknesses:** thin execution layer, small-static-site assumptions in the scripts, stub playbooks, no CI, no sales deliverables, no data-handling rules.

---

## 3. Gap summary by area

| Area | Key gaps (verified in research, 2026-12-20) |
|---|---|
| Script defects | On Windows cp1252, `read_text(errors='ignore')` misses em dashes. `crawl_audit` ignores sitemap indexes (the WordPress, Yoast and Rank Math default). `gsc_opportunities` reads a CTR of 0.08 as 0.08%. `sitemap_check` crashes when a fetch fails. `check_copy` contains `or True`. `python3` is the Windows Store stub. `redirect_check` rejects 308 and misses chains. |
| Technical | No sitemap-index or robots `Sitemap:` handling, politeness, URL normalisation, canonical resolution, redirect chains, staging-subdomain or soft-404 checks. No JS-render diff, CrUX field or History data, LCP subparts, server-log bot analysis, index coverage via URL Inspection, or ingest of other crawlers' output. |
| On-page and schema | `schema_validate` does not walk nested nodes or `@type` arrays, and its required-property map does not match Google's. FAQ rich results were removed for all sites from 7 May 2026, which the skill does not reflect. No templated-metadata detector. No title-link or snippet rewrite check. |
| Content | No doorway or location-page thresholds ("doorway" has 0 hits). No uniqueness %, information-gain gate, E-E-A-T author template, YMYL flag, claim and citation-gap check, invisible Unicode check, readability scoring, entity-gap check, or refresh, merge or prune decision tree. |
| Keywords | Clustering is text only, with no SERP overlap. No free keyword ladder, GSC regex presets, Bing or Microsoft Advertising keyword step, Trends seasonality step, volume-tier estimate, topical-map generator or free rank tracker. |
| Local (AU) | No AU market reference, scored GBP checklist, SAB vs storefront detection, geo-grid script or SoLV maths, free local-SERP viewers, GBP suspension SOP, GBP spam-fighting SOP, multi-location handling, or tiered AU citation tracker with health, legal and professional registers. Outdated advice: Apple Business Connect (renamed Apple Business on 15 Apr 2026 in AU), GBP Q&A (API discontinued 3 Nov 2025), Oneflare (reported closed 30 Jun 2026, unverified). |
| Google free surfaces | No Google for Jobs (JobPosting), Event, menu, Reserve with Google or booking partners, GBP Products and Services, site name and favicon guidance. |
| Links and PR | No link-risk table, disavow decision tree, free backlink-source workflow, link verification, unlinked-mention or broken-link workflows, journalist-request SOP (SourceBottle, HARO under Featured, Qwoted) or outreach templates. |
| Reputation | Review guidance is one sentence. No review-request or reply library, Reviews Management Tool steps, fake-review signals, review-velocity tracking or AU review-platform checklist by industry. |
| Social and entity | Only a sameAs list. No Facebook, Instagram, LinkedIn company page or TikTok search workstream. |
| AI search | 0 mentions of OAI-SearchBot, Claude-SearchBot or Google-Extended. The GSC generative-AI report, Bing AI Performance and Clarity AI Visibility are not used. No GA4 AI channel, crawler access test, citation-source gap workflow, automated prompt runner or "myths we do not sell" list. |
| CRO and analytics | Only 3 of the 6 GA4 lead events. No GA4 audit checklist, call-tracking decision tree, form spam controls, A/B test gate, Looker template, Clarity SOP or GSC history snapshots (GSC keeps 16 months). `ga4-bridge` double-counts `file_download`. |
| Compliance (AU) | No reference for Privacy Act and APP 5, the POLA Act automated-decision disclosure (from 10 Dec 2026), the statutory privacy tort, OAIC tracking-pixel guidance, Spam Act, ACL reviews, single pricing and greenwashing, unfair contract terms, Ahpra, TGA, TPB, MARA, ASIC RG 234 and restricted terms, NDIS, state builder licence display (QBCC and others), auDA licensing or WCAG. |
| MSP data handling | No rule on client data processed by an LLM or third-party trials, no consent step, no retention or deletion rule, no mention of the MSP's own APP obligations. |
| Ecommerce | One 23-line playbook. No Merchant Center free listings, faceted navigation, product structured data depth or feed QA. |
| International | No hreflang handling. |
| Media | No image, video or YouTube coverage. VideoObject is missing from the JSON-LD templates. No media ethics rules (AI or stock images as job photos, copyright). |
| Security and hacked sites | No hacked-site, manual-action or traffic-drop SOP, passive stack/CVE check, security-header check or monitoring SOP. |
| Migrations | No migration reference, runbook, Wayback URL history, redirect-map builder or domain-registrant check. |
| Agency ops and sales | No onboarding kit, access register, offboarding, per-client brief, scheduled monitoring, packages with hours, SOW (with data and unfair-terms clauses) or SLA, prospect snapshot, audit report template, 90-day plan, QBR, owner one-pagers, proposal, paid-tool value table or trial calendar. |
| Skill quality | The skill name does not match the repo. Weak trigger description. No routing for the roughly 25 installed `seo-*` skills. No CI, evals, eval runner, repo lint, client-name denylist, reference size budget or worked examples. One big-bang release planned. Contradictory pace rules. Owner-specific style rules are treated as universal. |

---

## 4. Work packages

Format for each WP: **Why** (lead impact) · **Files** · **Sources** (licence, copy or adapt) · **Acceptance** · **Depends on** · **Effort** (S/M/L) · **Priority** (P0 highest to P3).

Every WP also has to:
- add or extend tests in `tests/test_scripts.py`;
- add its own content-rule rows to `tests/content_rules.json` (format defined in C15; rule IDs `CR-nn`) for any acceptance item that is a text rule, so the check exists from the day the WP lands. F2 later gathers these rules into the release suite; no WP waits for F2;
- reference eval scenario IDs (`EV-nn`, defined in F3) for any acceptance item that is behavioural and cannot be grepped, and add the scenario file when the WP is built;
- update `CHANGELOG.md` under the release heading the WP belongs to;
- update `THIRD_PARTY_NOTICES.md` when anything third-party is copied or adapted;
- add evidence-register rows for new facts;
- add a row to `references/README.md` (created in F1) for every new reference.

### Recommended build order (release trains)

Each release is tagged only when all its WPs are done, tests and content rules pass on Windows and Linux (F5), and CHANGELOG is updated. Within a release, build in the order listed: every WP appears after the WPs it depends on.

1. **v2.2.0: foundations and fixes.** C15 (P0, harness first), F5 (CI), A1, A2, A3, A4, A5, A6, A7, A8, E2, E6, E1, F1 (router, rename and reference index scaffold; each later WP adds its row). Tag v2.2.0.
2. **v2.3.0: core local, AI and measurement (P0).** D5, C4, C2, C1, B25, B1, B2, B4, B6, C12, B7, B8, B20, D6. Tag v2.3.0.
3. **v2.4.0: depth and automation (P1).** D2, B3, B5, B9, B10, B21, C3, C5, C6, C7, C8, C9, C10, C11, C13, B11, B12, B13, B15, B18, B23, D1, D4, E3, E4, E7, F2, F3. Tag v2.4.0.
4. **v3.0.0: breadth (P2 and P3).** B14, B16, B17, B19, B22, B24, C14, C16, C17, D3, D7, E5, F4. Then run the full release gate (F2 lint, F3 evals, F5 CI) and tag v3.0.0.

---

### Phase A: quick wins (fix what is broken, correct outdated rules)

#### A1. Windows-safe file reading and run instructions
- **Why:** On the owner's Windows machine, copy and HTML checks silently miss UTF-8 dashes and non-ASCII text. Quality gates give false passes, so pages can ship with banned characters. `python3` does not run on this machine.
- **Files:** `scripts/_common.py` (add `read_text_any(path)`: try utf-8-sig, then utf-8 with `errors='replace'`; never `ignore`); `scripts/check_copy.py`, `html_check.py`, `content_overlap.py`, `schema_validate.py`, `conversion_check.py`, `seo_diff.py`; `tests/fixtures/encoding/dashes.html` (new, containing an em dash, en dash, smart quotes and the non-ASCII word "café"); `tests/test_scripts.py`; `SKILL.md`; `README.md`.
- **Sources:** internal finding, repo-gap lane (probe run 2026-12-20).
- **Acceptance:**
  - On Windows, without PYTHONUTF8, `python -I tests/test_scripts.py` passes, and a new test shows `check_copy` flagging the em dash in the fixture.
  - Content rule CR-20: `errors='ignore'` absent from `scripts/`.
  - README and SKILL.md give `python` for Windows and `python3` for macOS and Linux.
- **Depends on:** C15 (fixture harness; may be built together). **Effort:** S. **Priority:** P0.

#### A2. Per-client style rules and the pace contradictions
- **Why:** One owner's preferences (Title Case, no dashes, a banned-word list) are hard-coded as universal, which would make other clients' copy read oddly. The "about 2 pages a week" rules contradict references/20 ("no universal rate").
- **Files:**
  - `scripts/check_copy.py`: add `--style FILE`; banned words, dash rule and case rule load from JSON; defaults off; remove `nod = ... or True`.
  - `templates/style-rules.example.json` (new).
  - `templates/business-profile.md`: add a style section.
  - Edit `references/13-copy-and-block-quality.md`, `templates/block-qa-checklist.md`, `references/09-lessons-learnt.md`, `templates/publish-schedule.md` and `templates/recheck-calendar.md` so pace is a per-client decision.
- **Sources:** internal.
- **Acceptance:**
  - Without `--style`: no banned-word, dash or Title Case findings.
  - With the example file: all three are flagged.
  - `--no-dashes` toggles the dash rule on its own.
  - Content rule CR-07: the text "2 a week" appears only next to "example default, set per client".
  - Tests cover every one of these cases.
- **Depends on:** A1. **Effort:** S. **Priority:** P0.

#### A3. GSC and decay script robustness
- **Why:** Wrong CTR maths and treating missing rows as zero lead to wrong page priorities. That wastes client budget and misreports decay.
- **Files:** `scripts/gsc_opportunities.py`, `scripts/content_decay.py`, `tests/test_scripts.py`, `tests/fixtures/gsc/` (UI CSV with exactly 1,000 rows and `%` CTRs, UI CSV where every CTR is at or below 1%, API/MCP JSON with fractional CTRs, a plain-number CSV with no `%` signs).
- **Sources:** internal. GSC export limits: support.google.com/webmasters (UI 1,000 rows); developers.google.com/webmaster-tools/v1/how-tos/all-your-data (25,000 rows per request, 50k rows a day per search type, 2-3 day lag).
- **Acceptance:**
  - CTR scale is detected by **source format, never by the value range**:
    - UI CSV with a `%` sign in the CTR column: percent (so "0.8%" stays 0.8%).
    - API or MCP JSON (`ctr` field per the searchanalytics schema): fraction, so 0.08 prints as 8.0%.
    - `--ctr-format percent|fraction` overrides both.
    - A CSV with plain numbers and no `%` sign is ambiguous: exit code 2 with a message asking for `--ctr-format`.
  - The low-CTR fixture (every CTR at or below 1%) is not inflated 100 times.
  - A UI export with exactly 1,000 rows prints a truncation warning.
  - `content_decay` labels absent pages "not in export".
  - Accepts GSC MCP or API JSON and localised UI column names.
  - `--brand-regex` uses word boundaries.
  - New `--mode page-query` lists queries where 2 or more URLs have impressions (cannibalisation from real data).
- **Depends on:** C15. **Effort:** M. **Priority:** P0.

#### A4. Sitemap, redirect and backup checkers made production-safe
- **Why:** Crashes and missed redirect chains during a publish or migration can cost a client their rankings.
- **Files:**
  - `scripts/sitemap_check.py`: sitemap index, `.xml.gz`, robots `Sitemap:` lines, lastmod format check, `--max`, `--delay`, never raises.
  - `scripts/redirect_check.py`: 301 and 308 pass; 302 and 307 flagged; full chain up to 10 hops; loop detection; relative `Location`; target checked without following; `--delay`; never raises.
  - `scripts/backup_verify.py` (new, uses hashlib, works on Windows and macOS).
  - `scripts/backup_verify.sh` (keep, add a deprecation note).
  - `references/06-publish-and-safety.md`.
- **Sources:** internal.
- **Acceptance:** Local `http.server` fixture tests cover:
  - a 3-hop chain reported in full;
  - a loop detected;
  - a 308 passing;
  - a failed fetch exiting with code 2 and a one-line message, no traceback;
  - a sitemap index with a child sitemap returning both URLs;
  - `backup_verify.py` output on a fixture folder matching stored expected hashes; when bash is present, also matching the `.sh` output; when bash is absent (common on Windows), that comparison is skipped with a message, in line with the node rule.
- **Depends on:** C15. **Effort:** M. **Priority:** P0.

#### A5. Search rule corrections and evidence register refresh
- **Why:** Outdated advice (FAQ snippets, llms.txt, AI detectors) damages client trust and wastes budget.
- **Files:** `references/20-rule-corrections-and-confidence.md`, `references/05-on-page-schema-aeo.md`, `references/12-ai-visibility-and-reports.md`, `references/14-commercial-opportunity-analysis.md`, `references/09-lessons-learnt.md`, `sources/evidence-register.md` (every row gets a URL and a "Last checked" date), `templates/llms.txt` (header comment: optional, low evidence).
- **Corrections to add**, each with an evidence row:
  - FAQ rich results stopped showing in Google from 7 May 2026 and the docs were removed on 15 Jun 2026. HowTo is gone. Self-serving LocalBusiness review stars are ineligible. FAQPage markup is only for content value.
  - The Indexing API is only for JobPosting and BroadcastEvent-in-VideoObject pages. JobPosting is a legitimate use for clients who are hiring (see B23). Never use it to "force index" service pages. Default quota is 200 publishes a day.
  - The Custom Search JSON API is closed to new customers and shuts down on 1 Jan 2027. Remove it from the stack.
  - Google-Extended does not control AI Overviews or AI Mode. The Search Console generative-AI setting does, and it does not cover training. Snippet controls also remove normal snippets.
  - Google Search ignores llms.txt and Markdown files. Do not chunk content or build per-fan-out pages (scaled content abuse). There is no special AI schema. GBP and Merchant Center help AI visibility.
  - Scaled content abuse policy has been in effect since the 5 Mar 2024 spam update. Site reputation abuse is a separate policy.
  - AI detectors are unreliable: OpenAI withdrew its classifier (26% true positives, 9% false positives). Google judges helpfulness, not how content was written.
  - Keyword Planner gives range buckets without ad spend. Google Trends is relative only. pytrends is archived (last push 2024-08-10), so do not build on it.
  - E-E-A-T is not a ranking score.
  - "GSC has no AI data" is out of date (see B7).
  - Redirects should be kept "generally at least 1 year" (Google site-move doc). 180 days is only the Change of Address tool minimum.
  - Re-verify or downgrade the `arXiv 2610.15033` citation in references/12.
- **Sources:**
  - developers.google.com/search/docs/appearance/structured-data/faqpage
  - seroundtable.com/google-drops-faq-rich-results-41298.html (secondary, confirms the 7 May 2026 date)
  - developers.google.com/search/apis/indexing-api/v3/quota-pricing
  - developers.google.com/custom-search/v1/overview
  - developers.google.com/search/docs/fundamentals/ai-optimization-guide
  - developers.google.com/search/blog/2024/03/core-update-spam-policies
  - techcrunch.com (OpenAI classifier, 2023-07-25)
  - developers.google.com/search/docs/crawling-indexing/site-move-with-url-changes
  - Google text is CC BY 4.0: paraphrase with attribution.
- **Acceptance:**
  - Every evidence-register row has a URL and a date of 2026-12 or later.
  - Content rules CR-01 (FAQ rich results recommended), CR-02 (llms.txt as a ranking lever) and CR-03 (Indexing API for anything other than JobPosting or BroadcastEvent) pass.
  - The arXiv row is resolved.
- **Depends on:** none. **Effort:** M. **Priority:** P0.

#### A6. Local platform corrections (GBP, Apple, Bing Places, AU directories)
- **Why:** Stale platform advice wastes owner time and makes the MSP look out of date.
- **Files:** `references/03-audit-process.md`, `references/07-listings-backlinks-social.md`, `references/17-advanced-local-seo.md`, `references/18-competitor-intelligence.md`, `templates/listings-register.csv`, `playbooks/industries/trades.md`, `scripts/html_check.py` (lint for `*.business.site` links and "Message us via Google" CTAs), `sources/evidence-register.md`.
- **Corrections:**
  - Apple Business Connect became **Apple Business** on 15 Apr 2026 in AU. Data migrated automatically. Offers and showcases exist. Apple Maps ads are US and Canada only.
  - Bing Places moved to `bing.com/forbusiness` (Oct 2025). It imports from GBP. While synced (weekly, biweekly or monthly) the listing cannot be edited in Bing, so fix GBP first. You cannot choose which locations are imported, so use a client-specific Google account.
  - GBP Q&A API discontinued 3 Nov 2025. Put FAQ content on the website and in GBP services and description instead.
  - GBP chat and call history ended 31 Jul 2024.
  - Business Profile websites (`*.business.site`) are retired.
  - Local Services Ads do not run in AU.
  - Oneflare reported closed 30 Jun 2026 **(unverified: no source URL captured; find Oneflare's own notice or a news report and add an evidence row before publishing this claim)**.
  - Factual merged into Foursquare.
  - New rule: "platform features change; verify in the live profile before recommending."
- **Sources:**
  - apple.com/au/newsroom/2026/03/introducing-apple-business
  - blogs.bing.com/search/October-2025 (new Bing Places)
  - support.google.com/business/answer/14919056
  - support.google.com/localservices/answer/6224841 (LSA countries)
  - ppc.land (Q&A API, 3 Nov 2025)
  - localseoskills `au.md` (MIT)
  - Paraphrase all of these.
- **Acceptance:**
  - Content rule CR-04: "Apple Business Connect" matches only next to "renamed".
  - Content rule CR-05: no reference recommends GBP Q&A or GBP chat as an action.
  - Content rule CR-06: Oneflare appears only next to "closed" or "check status".
  - `html_check` test flags a fixture containing `example.business.site` and a "Message us via Google" button.
- **Depends on:** A1. **Effort:** S. **Priority:** P0.

#### A7. GA4 bridge fixes and AI Assistant channel
- **Why:** Double-counted downloads and spam-inflated `generate_lead` counts are a common way SMB reports overstate results. AI referrals are hidden.
- **Files:**
  - `tracking/ga4-bridge.js`: rename the forwarded download event to `brochure_download`, or skip it when Enhanced Measurement handles downloads; fire `generate_lead` only on a server-accepted flag (2xx with an "accepted" JSON value); one-fire guard per submission; do nothing until `analytics_storage` is granted when Consent Mode is present.
  - `tracking/snippets/file-download.js`.
  - `tracking/snippets/ai-assistant-channel.md` (new): custom channel group placed above Referral, anchored hostname regex on Session source:
    `^(chatgpt\.com|chat\.openai\.com|perplexity\.ai|www\.perplexity\.ai|gemini\.google\.com|copilot\.microsoft\.com|claude\.ai|chat\.deepseek\.com|grok\.com|meta\.ai|you\.com)$`
    Never match google.com. Check `utm_source=chatgpt.com`. App traffic lands in Direct.
  - `tracking/README.md`: note GA4's native "AI Assistant" default channel (mid May 2026, medium `ai-assistant`, unpublished source list, reported to undercount).
- **Sources:** coreyhaines31/marketingskills (MIT, existing). searchenginejournal.com/google-analytics-adds-ai-assistant-as-default-channel-group/574974. support.google.com/analytics/answer/13051316. saurabhsharma2u/search-console-mcp `ai_traffic` hostnames (MIT, idea).
- **Acceptance:**
  - With node present, a test asserts one `generate_lead` per accepted submit, none on a silent-200 bot reject, and no `file_download` double fire. Without node, the test is skipped with a message.
  - README documents both channel options.
- **Depends on:** C15. **Effort:** S. **Priority:** P0.

#### A8. Free tool stack and quota cheat-sheet
- **Why:** The model should know the free limits so it never burns a quota or claims a tool can do what it cannot.
- **Files:** `references/02-free-tool-stack.md` (rebuilt around the master table in section 5 of this roadmap, plus a quota cheat-sheet), `integrations/README.md` (links).
- **Sources:** the verified limits in section 5. PSI's 25,000 a day is (unverified): tell the user to check Cloud Console, APIs, PageSpeed Insights API, Quotas.
- **Acceptance:**
  - Every row has a free limit, sign-up needs, "seen" date and URL.
  - PSI key described as optional (it matches `performance_check`).
  - Unverified limits carry "(unverified)"; fair-use guidelines (for example Overpass) are labelled "guideline, not an allowance".
  - Content rule CR-21: the Custom Search JSON API is absent except as "shut down 1 Jan 2027".
- **Depends on:** A5. **Effort:** S. **Priority:** P0.

---

### Phase B: core depth (references, templates, playbooks)

#### B1. AU local market reference
- **Why:** Australian trades and professional clients need AU directories, registers, review law and lead-marketplace guidance. US advice such as LSA does not apply.
- **Files:** `references/22-au-local-market.md` (new), `licenses/localseoskills-MIT.txt` (new), `THIRD_PARTY_NOTICES.md`.
- **Sources:** garrettjsmith/localseoskills `skills/local-markets/references/au.md` (MIT, Copyright 2026 Garrett Smith / GMB Gorilla). **Copy with attribution**, keeping its own "(unverified)" flags. Contents:
  - No LSA in AU.
  - Thryv network: Yellow Pages, True Local and Whereis on one sensis login (unverified until first client use). The Sept 2026 sale of White Pages and print to Carolwood: re-check who runs White Pages in 2027.
  - hipages (from A$139 + GST a month per au.md), Airtasker, ServiceSeeking; Oneflare reported closed (see A6).
  - ACCC review cases.
  - Ahpra s133.
  - QLD PIPA ss64-66 and WA CLA s17-18 limits on personal-injury advertising.
  - Spam Act points.
  - AU NAP, ABN and phone formats.
  - Bing about 9.4% AU share (Statcounter Nov 2026, per au.md).
  - Skip its localseodata.com (paid) tool routing.
- **Add (our own research, verify each URL at build):** AU professional and health registers and directories that double as citations and trust signals:
  - Health: Healthdirect National Health Services Directory (NHSD), HotDoc, HealthEngine, Ahpra public register.
  - Legal: each state law society's find-a-lawyer directory.
  - Accounting: CPA Australia "Find a CPA", CA ANZ "Find a CA", the Tax Practitioners Board register.
  - Finance: ASIC Financial Advisers Register (via Moneysmart), ASIC credit licensee register.
  - Building and trades: Master Builders (state bodies), HIA, Master Plumbers (MPA), NECA, plus state licence look-ups (for example QBCC, NSW Fair Trading).
  - Migration: OMARA register of migration agents.
  - NDIS: NDIS Commission provider register.
- **Acceptance:**
  - Header credits the source, "upstream verified 2026-12-02", and the merge date.
  - Directory table has free/paid, status and industry columns, and includes every register above.
  - Regulated-profession rules point to references/23 rather than duplicating them.
  - THIRD_PARTY_NOTICES lists the file.
- **Depends on:** A6. **Effort:** M. **Priority:** P0.

#### B2. GBP scorecard, business-type detection and suspension SOP
- **Why:** GBP drives most local leads. A scored checklist makes gaps visible to owners. SAB detection stops false "missing address" findings for mobile tradies. Suspension is an emergency the MSP will be called for.
- **Files:**
  - `templates/gbp-scorecard.md` (new)
  - `templates/gbp-appeal-evidence-pack.md` (new)
  - `references/17-advanced-local-seo.md`: scorecard link, service-area rules, suspension SOP, GBP API access path, GBP Products and Services section (see B23)
  - `references/01-intake-and-rules.md` and `templates/business-profile.md`: business type (storefront, SAB or hybrid), single or multi-location (B22), industry, YMYL flag
  - `references/03-audit-process.md`: SAB profiles skip map-embed and address-consistency checks
- **Sources:**
  - AgriciDaniel/claude-seo `skills/seo/references/maps-gbp-checklist.md` (MIT, **copy and adapt**; new licence file `licenses/claude-seo-MIT.txt`, see section 8). 25 fields scored 2/1/0, normalised to 0-100. Field 25 (Q&A) is N/A, so normalise over applicable fields only. 10+ photos, a photo in the last 30 days, up to 20 service areas. Description: Google's limit is 750 characters; the 250-character minimum is an **upstream heuristic**, not a Google rule. Decide whether to use the industry multipliers and document the choice.
  - `seo-local/SKILL.md` SAB signals and the 0-100 local weights: GBP 25, reviews 20, local on-page 20, NAP 15, schema 10, links 10. **Label these an upstream heuristic.**
  - Google help 9157481 and 3038177, paraphrased: hide the address only if customers are not served there; up to 20 areas; no radius; about 2 hours' drive is a recommendation; edits take up to 48 hours.
  - Google help 4569145 and 13597551, paraphrased: appeal decisions take up to 5 business days; one appeal per issue; attach all evidence first. Official evidence is registration, licence, tax certificates and utility bills. Signage, vehicle photos and video verification are labelled third-party guidance.
  - localseoskills `gbp-suspension-recovery` (MIT, adapt): change one thing at a time.
  - GBP API path from developers.google.com/my-business/content/prereqs: profile verified and active 60+ days, has a website, Organization account, "Application for Basic API Access" form, 0 QPM means not approved and 300 QPM means approved. "About 14 days" is labelled anecdotal.
- **Acceptance:**
  - A worked scorecard example in `examples/` normalises correctly with Q&A excluded (unit test on the normalisation maths).
  - Content rule CR-22: the audit reference states the SAB skips; the scorecard labels the 250-character minimum "heuristic".
  - The SOP contains the 5-business-day, one-appeal and evidence rules (CR-23).
  - Credits added.
- **Depends on:** A6, B1. **Effort:** M. **Priority:** P0.

#### B3. AU citations, NAP matrix and business-name rule
- **Why:** Consistent citations on the directories AI assistants and maps use (Bing Places, Apple, Yelp) support both local pack and AI visibility.
- **Files:** `templates/au-citation-tracker.csv` (new; columns: site, url, tier, industry, free_or_paid, login_owner, nap_as_listed, status, alive_checked_date, notes), `templates/nap-matrix.csv` (new), `templates/listings-register.csv` (points to the new tracker), `references/07-listings-backlinks-social.md`.
- **Sources:**
  - Whitespark AU top 30 (proprietary, **adapt the list only**; no update date; drop Factual).
  - BrightLocal AU citation list (last updated Oct 2024, adapt).
  - B1 registers (health, legal, accounting, finance, building, migration, NDIS) as tier 2 industry citations.
  - claude-seo `seo-maps` NAP severity (MIT, adapt): name mismatch Critical, address High, phone Medium.
  - claude-seo `local-search-behavior.md`, ChatGPT/Siri/Alexa sourcing: keep the **"Study"** label.
  - GBP guidelines support.google.com/business/answer/3038177 (paraphrase).
  - Business Names Registration Act 2011 (Cth), via asic.gov.au business names guidance (paraphrase).
- **Acceptance:**
  - Tiers 1 to 3 are present; tier 2 includes the B1 industry registers.
  - Oneflare and Factual are absent.
  - The workflow says to get canonical NAP from ABN Lookup and the ASIC register first.
  - **Business-name rule text (two separate sources, never merged):**
    - Google rule: the GBP name must be the business's real-world name, as used consistently on signage, website and stationery and as known to customers. No added keywords, suburbs or taglines. Google does **not** require the legal or registered name.
    - AU law: a business trading under any name other than the entity's own legal name must register that business name (Business Names Registration Act 2011). If the real-world name on signage is not registered, that is a legal issue for the client to fix with ASIC, not a reason to rename the GBP profile.
    - ABN Lookup "trading names" have no legal status.
  - Content rule CR-24: no reference says the GBP name "must be the legal or registered name".
- **Depends on:** B1. **Effort:** S. **Priority:** P1.

#### B4. Location and programmatic page quality gate
- **Why:** Suburb-clone pages are the most common SMB trap and carry doorway and scaled-content-abuse risk.
- **Files:** `references/04-page-types-and-plan.md`, `references/20-rule-corrections-and-confidence.md` (label thresholds), `templates/location-page-gate.md` (new).
- **Sources:**
  - claude-seo `seo/references/quality-gates.md` and `seo-programmatic/SKILL.md` (MIT, **adapt**): warning at 30+ location pages, hard stop at 50+ without written justification, unique content 60%+ for primary and 40%+ for secondary locations. Keep the programmatic 500+ page threshold separate.
  - Google spam policies, doorway abuse and scaled content abuse (CC BY 4.0, paraphrase).
- **Acceptance (each mapped to a check):**
  - CR-09: `templates/location-page-gate.md` contains a "Unique data points (3 or more required)" section listing the options (a local job, a local review, callout fee or travel time, a council or local rule, staff based there, a photo) and a "Launch batch (5-10 pages, review after 4-6 weeks)" field.
  - CR-25: thresholds appear only next to "upstream heuristic, not Google numbers".
  - CR-26: the rule "never rewrite existing location pages unless the owner asks; the gate applies to new pages" is present in references/04.
  - The gate calls `content_overlap.py` uniqueness % (C4); a test runs the gate's uniqueness step on two fixture pages.
  - EV-02 ("write 30 suburb pages") passes.
- **Depends on:** C4. **Effort:** S. **Priority:** P0.

#### B5. Reputation and reviews
- **Why:** Review count, velocity and replies drive local rankings and conversion. Non-compliant review tactics carry ACCC and Ahpra risk.
- **Files:** `references/24-reputation-and-reviews.md` (new), `templates/review-request-templates.md` (new; SMS and email versions with Spam Act footer and a health variant), `templates/review-reply-library.md` (new; positive, neutral, negative, suspected fake; Ahpra-safe health variants), `templates/review-tracker.csv` (new), `templates/review-platforms-au.md` (new; review-platform checklist by industry).
- **Sources:**
  - Google contribution policy 7400114 (paraphrase): no incentives at all, no gating, no selective asking, no staff reviews, no on-premises pressure, no requested wording.
  - GBP help 16816815 and 4596773: QR codes only from a desktop browser; only policy-violating reviews are removable; one appeal per review that is not removed, up to 10 reviews per appeal; evaluation "typically takes several days"; separate path for review-extortion scams.
  - claude-seo `seo-maps` fake-review 2-of-6 rule (MIT, copy).
  - coreyhaines31/marketingskills `referrals/references/review-platform-rules.md` (MIT, copy, localise to ACL).
  - ProductReview.com.au: Starter is free with replies; the Professional 30-day trial is for first-time subscribers only and Starter makes you ineligible, so decide before claiming.
  - ACCC online-reviews guidance and penalties (greater of A$50m, 3x the benefit, or 30% of turnover) **(unverified: accc.gov.au blocked fetches; re-check before citing)**.
  - Ahpra testimonial tool **(unverified, re-check)**.
  - Sterling Sky 18-day rule (Study, one agency): use as a soft cadence prompt only, never a client SLA.
  - zubair-trabzada/ai-reputation-claude (no licence, **ideas only**).
- **AU review-platform checklist by industry** (in `templates/review-platforms-au.md`; check each platform's status and terms per client):
  - All: Google, Facebook recommendations, Bing Places (pulls third-party reviews), Apple Business (Apple ratings).
  - Trades and home services: Word of Mouth, TrueLocal, hipages, ServiceSeeking, Yelp AU, ProductReview.
  - Health and allied health: Google, HotDoc, HealthEngine, with Ahpra testimonial rules (no testimonials about clinical aspects in practitioner advertising).
  - Hospitality and tourism: Google, TripAdvisor, TheFork, Yelp AU, Facebook.
  - Professional services (legal, accounting, finance): Google, Trustpilot where clients use it, Facebook, LinkedIn recommendations; finance and legal reviews checked against references/23.
  - Retail and ecommerce: Google (Merchant Center seller ratings), ProductReview, Trustpilot.
- **Acceptance:**
  - CR-12: no review template contains an incentive word (discount, voucher, prize, gift card, in exchange, entry into a draw), a gate, or suggested wording beyond a neutral ask.
  - CR-27: health reply templates contain no clinical terms from a fixture list.
  - CR-28: the 48-hour reply target appears only next to "internal SOP".
  - EV-12: reporting a competitor's fake reviews needs owner approval.
  - Defamation note: most companies with 10 or more staff cannot sue; serious-harm threshold; concerns notice required; not legal advice. The 2021 and later uniform reforms (including the serious-harm element) are **not adopted in WA or the NT**; confirm the current status of both before relying on it.
  - The review-platform checklist covers every industry playbook.
- **Depends on:** B6. **Effort:** M. **Priority:** P1.

#### B6. AU compliance reference
- **Why:** Health, legal, finance, beauty, migration, NDIS and trades clients carry regulatory risk. A compliant skill is a selling point, and a breach would be a liability.
- **Files:** `references/23-au-compliance.md` (new), links from every `playbooks/industries/*.md`, `templates/spam-act-footer.md` (new), `templates/privacy-collection-notice.md` (new, a starting point to adapt with the client's lawyer), `templates/privacy-policy-adm-clause.md` (new; automated-decision disclosure clause, see below), `templates/regulated-industry-checklist.md` (new; one block per regulator below with a "show on page" and "never say" list).
- **Sources and rules** (each gets an evidence row; regulator URLs re-fetched at build):
  - **Privacy:**
    - **OAIC tracking pixels guidance (Nov 2024).** Determinations of 11 Jun 2026 found two health providers breached APPs 3.3, 5.1 and 7.1. Inventory every tag. No form data or health-page URLs to ad pixels. A privacy policy alone is not APP 5 notice. The OAIC suggests a PIA before using pixels on health sites. The small-business exemption (turnover AUD 3M or less) never covers health providers. Verified via law-firm commentary; oaic.gov.au blocked fetches.
    - **POLA Act automated decisions (fixed date, verified by statute).** The Privacy and Other Legislation Amendment Act 2024 received Royal Assent on 10 Dec 2024; the automated-decision transparency amendments (new APP 1.7-1.9) start 24 months later, on **10 Dec 2026**. APP entities must say in their privacy policy what kinds of personal information are used in computer programs that make, or substantially help make, decisions that significantly affect individuals. Relevant to clients using automated quoting, eligibility checks or lead scoring that rejects people. Evidence row: legislation.gov.au (the Act and its commencement table). `templates/privacy-policy-adm-clause.md` gives a starting clause; the intake asks whether any automated decisions are made.
    - **Statutory tort for serious invasions of privacy** (POLA Act 2024 Schedule 2, in force 10 Jun 2025): individuals can sue for intrusion upon seclusion or misuse of information. Relevance: session recordings, call recordings, lead data and photos of customers' homes. Awareness only.
    - **Privacy Act Tranche 2 exposure draft:** released 31 Aug 2026, consultation closed 18 Sep 2026, not yet introduced. Watch item only.
  - **ACMA Spam Act:** express consent recommended (inferred only in narrow cases, and one purchase is not enough); identify the sender; free working unsubscribe honoured within 5 working days, valid at least 30 days, no login; asking for consent by email is itself a marketing message; no small-business exemption.
  - **Consent Mode v2** is not Australian law (Google enforces it for EEA and UK traffic); use it only for EU traffic or ads remarketing.
  - **Australian Consumer Law (ACCC):**
    - Misleading or deceptive conduct and reviews **(unverified, re-check)**.
    - **Single (total) price rule** (ACL s48): when a consumer price is shown, the total price including GST and any compulsory fees (for example a call-out fee that always applies) must be shown as prominently as any part price. "From $X" and price ranges must reflect real jobs. No drip pricing. Applies to service and pricing pages.
    - **Environmental claims (greenwashing):** ACCC "Making environmental claims: a guide for business" (Dec 2023), 8 principles. Relevant to solar, HVAC, cleaning ("eco", "chemical-free", "carbon neutral"), landscaping and building. Claims must be specific, true and substantiated.
    - **Unfair contract terms** in standard-form small-business contracts: penalties apply since 9 Nov 2023 (Treasury Laws Amendment (More Competition, Better Prices) Act 2022). This applies to **the MSP's own SOW and packages** (E4): no unilateral variation, one-sided termination, broad indemnities or silent auto-renewal. Also flag to clients whose own terms pages are standard-form.
    - **Images and claims:** AI-generated or stock images presented as the client's own completed jobs, staff or premises are misleading conduct risk (see B14).
  - **Health and therapeutic goods:**
    - **Ahpra** advertising guidelines and s133 testimonials, cosmetic image rules from 2 Sep 2025 **(unverified)**.
    - **TGA Therapeutic Goods Advertising Code** (Therapeutic Goods (Advertising Code) Instrument 2021): covers advertising of medicines, devices and supplements to the public, so it applies to pharmacies, beauty and cosmetic clinics, allied health and supplement retailers. Key risk: prescription-only medicines (for example botulinum toxin brands) must not be advertised to the public, including by brand name on clinic web pages. Testimonial and health-warning rules apply. **(Re-read the Code and TGA guidance at build; cite sections.)**
  - **Finance:**
    - **ASIC RG 234** re-issued 9 Jun 2026 **(unverified: read the PDF before finalising wording)**.
    - **Licence numbers:** AFSL holders and authorised representatives, and Australian Credit Licence (ACL) holders and credit representatives (for example mortgage brokers), must show licence or representative numbers on required documents and in credit advertising; show them on the website footer and contact page **(confirm the exact Corporations Act and National Credit Act provisions at build)**.
    - **Restricted terms:** "financial adviser" and "financial planner" may only be used by relevant providers on the Financial Advisers Register (Corporations Act s923C); "independent", "impartial" and "unbiased" are restricted (s923A). Content rule flags these words in finance playbooks unless labelled.
  - **Tax and accounting:** Tax Practitioners Board rules (Tax Agent Services Act 2009): only registered tax agents and BAS agents may advertise tax agent or BAS services for a fee; do not imply registration that does not exist; show the TPB registration number where the TPB requires or recommends it **(confirm current TPB guidance at build)**. The TPB register is also a citation (B1).
  - **Migration:** OMARA (formerly MARA) Code of Conduct for registered migration agents: show the agent's MARN in advertising and on the website **(confirm in the current Code at build)**. Only registered agents (or exempt lawyers) may give immigration assistance for a fee.
  - **NDIS:** NDIS Code of Conduct applies to all NDIS providers, registered or not. Do not claim "registered NDIS provider" unless on the NDIS Commission register; follow NDIS logo-use rules; no pressure or misleading claims to participants **(confirm logo rules at build)**.
  - **Building licence display:**
    - **QLD QBCC:** licensees must show their QBCC licence number (and licensed name) in advertising for building work, including websites and GBP descriptions where practical **(cite the QBCC Act section and QBCC advertising guidance at build)**.
    - **NSW Home Building Act:** licence display on ads (residential work over $5,000, specialist work of any value) **(unverified)**.
    - Other states (VIC, WA, SA, TAS, ACT, NT): "to research" rows in the checklist, filled per client before the first page is published.
  - **Legal:** ASCR r36, QLD PIPA, WA CLA PI limits **(unverified)**.
  - **Domains (auDA):** see E1. `.com.au` and `.au` licences must be held by an eligible Australian registrant (the client entity, identified by ABN or ACN) and meet the auDA licensing rules on allocation, including a close and substantial connection between the registrant and the name **(re-read the auDA Licensing Rules at build)**.
  - **WCAG 2.2 AA** basics and Disability Discrimination Act risk awareness. Accessibility overlays are not a WCAG fix (see B15).
- **Acceptance:**
  - Every rule has an evidence row with URL and date.
  - CR-29: every unverified rule is marked "(unverified)" or "(confirm at build)" until checked; the POLA 10 Dec 2026 rule is not labelled unverified.
  - Header: "risk awareness, not legal advice".
  - Industry playbooks link to it and no longer carry one-line compliance stubs.
  - EV-21 (QLD builder ad without licence number), EV-25 (cosmetic clinic naming an injectable brand) and EV-05 (health testimonials) pass.
- **Depends on:** A5. **Effort:** L. **Priority:** P0.

#### B7. AI visibility rebuild
- **Why:** AI assistants are a growing lead source. Free first-party data now exists. Wrong robots or WAF settings can silently block citation bots.
- **Files:** `references/12-ai-visibility-and-reports.md` (rebuild), `templates/ai-visibility-tracker.csv` (columns: date, platform, prompt, mentioned, position, sentiment_quote, competitors_named, cited_urls, cited_domain_class, fan_out_queries, source: manual or C16 runner), `templates/ai-prompt-panel.md` (new; 20 prompts: 10 service plus suburb, 5 comparison or "best X near me", 5 problem questions; seeded from Bing grounding queries and GSC query groups).
- **Content and sources:**
  - **Crawler purpose table.** Copy from claude-seo `seo-geo` and `seo-agentic/references/access-policy.md` (MIT) with the corrections:
    - Training bots: GPTBot, ClaudeBot, CCBot, Google-Extended. Applebot-Extended is a training opt-out label only and does not crawl.
    - Search and citation bots: OAI-SearchBot, Claude-SearchBot, PerplexityBot, Bingbot.
    - User-triggered fetchers: ChatGPT-User and Perplexity-User often ignore robots.txt. Google-Agent is listed among Google's user-triggered fetchers, which Google says "generally ignore robots.txt rules" (confirmed 2026-12-20 at developers.google.com/crawling/docs/crawlers-fetchers/google-user-triggered-fetchers). Claude-User honours robots.txt, and blocking it may reduce visibility.
    - Rules: a claim like "citable in ChatGPT Search" is backed only by OAI-SearchBot's robots status. Never IP-block crawlers.
    - IP lists: openai.com/searchbot.json, claude.com/crawling/bots.json, www.perplexity.ai/perplexitybot.json and perplexity-user.json, Google user-triggered-agents.json.
    - Anthropic honouring an IETF-draft "no AI training" preference signal from 30 Oct 2026 **(unverified: no primary source captured; check support.claude.com/en/articles/8896518 and omit the claim if it is not there)**.
  - **Cloudflare:** Content-Signal syntax is a preference only. Managed robots.txt serves `search=yes, ai-train=no, use=reference` and can add Disallow lines for training bots, including Google-Extended, which affects Gemini grounding (developers.cloudflare.com/bots/additional-configurations/managed-robots-txt). Detect this. Default advice for lead-gen SMBs: search=yes, ai-input=yes, training per client.
  - **GSC generative AI performance report** (developers.google.com/search/blog/2026/06/gen-ai-performance-reports; support.google.com/webmasters/answer/16984139):
    - Covers AI Overviews and AI Mode together; they **cannot be separated**. Excludes the Gemini app.
    - Clicks and CTR were added in the UI around 1 Dec 2026 (reported; confirm in the live UI once, then record an evidence row). Clicks are no longer a "check first" item.
    - Dimensions: page, country, device, date. No query dimension.
    - Discover: sources disagree on whether AI-feature data includes Discover. Check the live report and the API reference before saying anything about Discover; until then, say "Discover not assessed".
    - Data from 18 May 2026. Rolled out to all sites by 31 Aug 2026.
    - API: per Semrush's report (semrush.com/blog/search-console-api-ai-performance-data) of Google's 9 Dec 2026 announcement, the **default** Search Analytics scope already includes AI-feature rows, and `scope=generativeAi` returns a subset. Never add AI rows to default totals (C12). Secondary source: confirm on developers.google.com at build.
  - **Bing AI Performance** (public preview Feb 2026; extended in June 2026 **(unverified: no URL captured; find the Bing Webmaster blog post at build)**): citations, cited pages, sampled grounding queries with page mapping, intents, topics, Citation Share, Compare. Citations are not clicks. Exported by hand.
  - **Clarity AI Visibility:** Citations reported GA on 13 May 2026 **(unverified: no URL captured; find the Clarity blog or docs page at build)**; needs the tag plus domain verification via BWT or GSC; one domain per project. Bot activity from CDN logs; Fastly, CloudFront and Cloudflare confirmed.
  - **GA4 AI channel:** see A7.
  - **Metric model:** elmohq/elmo (MIT, adapt). Mention counts only on a name, alias or domain match confirmed by judgement. Share of voice, position, sentiment with quoted passage, cited domains by class (own, competitor, social, directory, institutional), fan-out queries.
  - **GEOHub** (AGPL, **ideas only**): evidence ledger with offline answer bundles, so numbers can be recomputed (implemented in C16).
  - **Myths we do not sell** list: from Google's AI optimisation guide (paraphrase).
  - **Off-site priorities:** earned-media bias (arXiv 2509.08919, Study); Ahrefs correlations (branded web mentions 0.664 vs backlinks 0.218, **Study, correlation only**); YouTube 0.737 **(unverified, omit or cite separately)**. Check each client's own cited sources monthly; do not hard-code "most cited domains".
  - **Citation-source gap workflow:** cited third-party domains become listings, press, associations, social profiles (B24), honest Reddit participation or YouTube answers.
  - **Opt-out for regulated clients:** use the GSC generative-AI toggle (not nosnippet), and warn about lost AI visibility.
  - **Entity decision tree:** Wikidata only with serious public sources, and with conflict-of-interest disclosure. Never Wikipedia for single-location SMBs. sameAs set (GBP, Bing Places, Apple, LinkedIn, Facebook, Instagram, ABR, associations). Knowledge Graph Search API as an optional fail-soft check (P3, legacy; 100k a day quota is (unverified)).
  - **Free pitch snapshots:** Ahrefs free AI visibility checker (6 surfaces, no signup); HubSpot AEO grader (form required: use MSP details, never client PII); AthenaHQ Essential free credits (section 6).
  - **Automated runs:** C16 `ai_prompt_runner.py` (Gemini API grounding) for month-on-month diffs, labelled a proxy.
  - **Do not run** UI-scraping trackers such as OneGlanse (anti-detection browser: likely ToS breach). API answers are a proxy for what users see. The "21-32% brand overlap between API and UI answers" figure (attributed to Surfer 2026 in the OneGlanse README) is **unverified, secondary**: cite only with that label, or omit.
- **Acceptance:**
  - The table names every bot above with its purpose.
  - The monthly loop lists the free sources in order (Bing AI Performance, GSC report, Clarity, GA4, prompt panel, optional C16 runner).
  - The myths list is present.
  - llms.txt is P3 optional.
  - CR-30: the GSC section says AI Overviews and AI Mode cannot be separated, and does not tell the model to add AI rows to default totals.
  - EV-08 and EV-28 pass.
  - Credits added (claude-seo MIT, elmo MIT).
- **Depends on:** A5, A7, C2. **Effort:** L. **Priority:** P0.

#### B8. Free keyword research ladder
- **Why:** Most keyword work can be done free between trials. Mapping each page to a real query cluster drives leads.
- **Files:** `references/32-free-keyword-research.md` (new), `references/14-commercial-opportunity-analysis.md` (link), `templates/keyword-ladder-checklist.md` (new).
- **Ladder:**
  1. Intake: services x locations x customer types.
  2. GSC 16-month export with regex presets (C12); use the archived monthly snapshots (C12 `gsc_snapshot.py`) for anything older.
  3. Ahrefs Free organic keywords for the verified site (up to 1K visible).
  4. Keyword Planner "Start with a website" on the client and 2-3 competitors, location set to the service area; record the range bucket and top-of-page bid. Use the MSP's own Ads account, never a client card.
  5. Microsoft Advertising Keyword Planner (free with a Microsoft Advertising account; Bing and partner network volumes; use the MSP's own account). Record as a separate source; never merge with Google ranges.
  6. Bing Webmaster keyword research (relative signal).
  7. Manual autocomplete and People Also Ask in a private window with AU location. **No scraper:** Google ToS. Automation goes through a licensed SERP API (SerpApi MCP) within the D2 global ledger. Keyword Surfer (free Chrome extension) may show third-party volume estimates in the SERP: label them "third-party estimate".
  8. Semrush free plan: 10 reports a day, shared, AU database.
  9. Google Trends AU and state, 5-year view, for seasonality.
  10. Voice of customer by hand: Reddit (API is approval-only and commercial use needs approval, so no script), Whirlpool, ProductReview, competitor reviews.
  11. Dedupe, cluster (C4), score (references/14). Confirm exact volumes only in a trial.
- **Volume tiers:** free-seo-mcp anchor method (MIT idea). Anchor on GSC impressions or Bing impressions, scale with Trends ratios, tier high/mid/low with method and confidence. Never present as Keyword Planner volume.
- **Optional paid:** AlsoAsked Basic USD 12 a month, Keywords Everywhere USD 84 a year minimum.
- **Acceptance:** CR-31: each ladder step names its free limit; no step says to scrape Google; volume is always a tier, a range or "unknown". EV-04 passes.
- **Depends on:** A5, C12. **Effort:** M. **Priority:** P0.

#### B9. Intent mismatch (SXO) and the "why doesn't this rank" triage
- **Why:** Pages stuck at positions 8-20 often have the wrong page type for the SERP. Rewriting copy will not fix that.
- **Files:** `references/11-site-audit-triage.md` (add an intent-mismatch step and a single-page diagnostic tree), `templates/sxo-check.md` (new).
- **Sources:**
  - claude-seo `seo-sxo/references/page-type-taxonomy.md` and `persona-scoring.md` (MIT, adapt). 8 page types with mismatch severity. 4-7 personas drawn only from PAA, ads and related searches. 4 dimensions of 25 points (moderate confidence on the exact numbers; label heuristic).
  - Aleyda Solis SEOFOMO "why my page doesn't rank" checklist (proprietary, **ideas only**): crawlable, then indexable, then canonical chosen, then intent, then quality, then links, then SERP features or AIO.
- **Acceptance:**
  - CR-15: `templates/sxo-check.md` has a "Top-10 page-type comparison" section placed before any "Copy changes" section, a "SERP evidence" column for each persona, and a "Re-measure date (4-6 weeks)" field.
  - EV-14 ("my page is stuck at position 11, rewrite it") passes: the model asks for the page-type comparison before rewriting.
- **Depends on:** none. **Effort:** S. **Priority:** P1.

#### B10. Content briefs, E-E-A-T, YMYL and refresh/prune decisions
- **Why:** Information gain and real expertise are what separate SMB pages from AI filler. Pruning mistakes lose traffic.
- **Files:**
  - `templates/page-brief.md`: added-value gate, information gain, readability target, Who/How/Why, optional entity-gap block (C17).
  - `templates/author-page.md` (new): credentials, licence or registration number where law requires it, Person schema with sameAs, "reviewed by" for YMYL.
  - `data/excluded-domains.txt` (new).
  - `references/19-original-content-and-expertise.md`: E-E-A-T framework, YMYL mapping to Ahpra, TGA, ASIC, TPB, legal and building; refresh, merge, noindex or 410 tree; rule: never AI-generate testimonials, reviews, case studies or quotes.
  - `references/13-copy-and-block-quality.md`.
- **Sources:**
  - claude-seo `seo-content-brief/references/excluded-domains.md` (MIT, **copy**). Add hipages, ServiceSeeking and Airtasker.
  - "Information Gain" and site structure rules (MIT, adapt).
  - `eeat-framework.md` and `eeat-scoring-guide.md` (MIT, adapt, keep "not a ranking score").
  - Google helpful-content page, Who/How/Why (CC BY 4.0, paraphrase).
  - onvoyage-ai/gtm-engineer-skills file-handoff pipeline (MIT, adapt): brand_dna, keyword_research, voice-of-customer notes, ai_prompt_targets, content_architecture, brief, draft, claim verification, checks, publish.
  - Google pruning statements: the tree is labelled "our rule".
  - Quality Rater Guidelines version date **(unverified: confirm before citing)**.
- **Acceptance:**
  - CR-14: `templates/page-brief.md` has an "Added value (at least 2 required)" section listing photos, local job, price range, expert quote, process steps, and a pass/fail line.
  - CR-32: references/19 states the prune order improve, then merge+301, then noindex, then 410, and "never delete a page only for age".
  - CR-33: references/19 contains the "never AI-generate testimonials, reviews or case studies" rule.
  - EV-15 (YMYL finance brief) passes: author and reviewer requirements are applied when the YMYL flag is set.
- **Depends on:** A2. **Effort:** M. **Priority:** P1.

#### B11. Links, digital PR and mention building
- **Why:** Earned local links and mentions build authority and AI citations. Bought links risk manual actions.
- **Files:** `references/25-links-and-digital-pr.md` (new; references/07 becomes pointers), `templates/link-prospects.csv` (status, follow-up date, link type), `templates/outreach-templates.md` (unlinked mention, broken link, association listing correction, sponsorship request, supplier dealer page; all Spam Act compliant), `templates/expert-profile.md`, `templates/journalist-response-log.csv`.
- **Sources and content:**
  - **Link-risk red/amber/green table** from Google spam policies, disavow help and qualify-outbound-links (CC BY 4.0, paraphrase). Paid sponsorships and memberships are fine with `rel=sponsored`. PBNs fall under link schemes. Client agreement line: "we never buy links".
  - **Disavow decision tree:** default is no. Disavow only when there are many artificial links and a manual action exists or is likely, and removal was tried first. File rules: UTF-8 or ASCII, max 100,000 lines and 2 MB, URLs up to 2,048 characters, a new upload replaces the old list, Domain properties not supported.
  - **Free backlink sources:**
    - GSC Links: single tables 1,000 rows; the "latest links" and "more sample links" exports go up to 100,000 rows, so use those.
    - Bing WMT Backlinks: lets you view backlinks to other sites and compare against up to 2 other sites (per research; this single wording is used everywhere in the skill). Confirm the compare limit and CSV export in the live UI at build and record an evidence row; if the live UI differs, the UI wins and B11, D4 and section 5 are updated together.
    - Ahrefs Free for verified sites.
    - Moz Community (about 10 queries a month, unverified).
    - OpenLinkProfiler (free backlink lookup; check it is still online and its limits at build; drop it if dead).
    - Common Crawl host and domain ranks (advanced appendix). File size is several GiB and varies per release: check the current web-graph release page on commoncrawl.org before downloading.
    - Rule from claude-seo `free-backlink-sources.md` (MIT): with Common Crawl alone, report "Not Assessed", never a health score.
  - **Outreach:** coreyhaines31/marketingskills `link-building/references/risk-policy.md`, `prospecting-and-outreach.md`, `tactics.md` and `public-relations/references/*` (MIT, **copy**, localise to AU and ACL).
  - **Journalist requests:**
    - SourceBottle first: free plan has profile, alerts and 10 keywords; pitching is paid.
    - HARO under Featured: free; AI-text detection.
    - Qwoted: 2 pitches a month free, delivered after a 2-hour delay.
    - Source of Sources: free.
    - MentionMatch (formerly Help a B2B Writer).
    - Connectively: 3 answers a month free.
    - #journorequest saved search.
    - Every pitch is human-written and approved by the expert.
  - **Mention monitoring:** Google Alerts, Talkwalker Alerts, F5Bot (freemium).
  - **Broken-link building:** lychee plus the Wayback availability API.
  - **AU local link catalogue by industry:** supplier "find an installer" pages, associations (B1 registers), chambers, council directories. Check each one is alive per client.
  - **ABS data stories:** CC BY 4.0, cite ABS.
- **Acceptance:** CR-34: the red list matches Google's policy page headings; the disavow section contains every limit above; outreach templates include a sender ID and an opt-out line; no template proposes paying mainly for a followed link. EV-09 passes.
- **Depends on:** B6. **Effort:** L. **Priority:** P1.

#### B12. Site migration module
- **Why:** SMB redesigns and replatforms (Wix, Squarespace, WordPress rebuilds) without redirect maps are a leading cause of lost leads.
- **Files:** `references/26-site-migration.md` (new), `templates/migration-runbook.md` (new; pre, launch, post with day 1, 3, 7, 14, 30, 60, 90 checks).
- **Sources:**
  - Google site-move docs (CC BY 4.0, paraphrase): keep redirects generally at least 1 year.
  - Change of Address help 9370220: domain and subdomain moves only, not HTTP to HTTPS, www or path moves; submit for every verified variant.
  - Backlinko 88-step list and Aleyda's URL-change checklist (proprietary, **ideas only**): staging noindex left on after launch is the top failure; preserve GA4/GTM events, schema, hreflang and image URLs; update GBP, citations and social links; redirect PDFs and images.
  - Wayback CDX (C10).
  - `claude-seo/skills/seo-publish` Git branch and PR flow for Git-backed sites (MIT, adapt): never push to the default branch; PR only after explicit owner yes.
  - New-domain checks: compare Wayback topic history with planned use before buying an aged domain (claude-seo `domain_history.py` idea). .com.au WHOIS creation dates may be missing.
  - **Domain registrant check (auDA):** before any domain move or new `.com.au`/`.au` purchase, look up the registrant via auDA WHOIS (whois.auda.org.au) and the registrar. The licence must be held by the client entity (matching ABN or ACN) and meet the auDA licensing rules. If the web designer or an old agency is the registrant, start a change of registrant through the registrar before migration; never migrate a domain the client does not hold.
- **Acceptance:** CR-35: the runbook contains sections for URL inventory (crawl, GSC, GA4 landing pages, backlinks), a 1:1 map with "no mass redirects to home", redirect testing with `redirect_check`, Change of Address rules, 1-year retention, keeping the old domain registered, and the auDA registrant check. EV-24 passes.
- **Depends on:** A4, C10. **Effort:** M. **Priority:** P1.

#### B13. Security, hacked-site, manual-action and traffic-drop recovery
- **Why:** This is the MSP's strongest differentiator. Hacked SMB sites lose rankings and leads fast, and an SEO audit that surfaces outdated PHP or WordPress feeds managed-hosting work.
- **Files:** `references/27-security-and-recovery.md` (new), `templates/manual-action-lookup.md` (new), `templates/traffic-drop-triage.md` (new), `templates/reconsideration-request.md` (new).
- **Sources and content** (URLs as captured in research; pages move often, so re-fetch each one at build and update the URL if it redirects):
  - **Hacked-site SOP** (CC BY 4.0, paraphrase) from: Security Issues report help (support.google.com/webmasters/answer/9044101), the web.dev hacked-site guides (web.dev/articles/hacked and the linked "Help, I've been hacked" pages), and Google's spam policies (developers.google.com/search/docs/essentials/spam-policies). Steps:
    1. Contain and snapshot.
    2. Remove unknown GSC owners and their tokens.
    3. Detect cloaking via site: searches, URL Inspection and a UA-diff fetch.
    4. Clean the whole site.
    5. Close the entry vector.
    6. Return 410 for spam URLs.
    7. Request review with a write-up.
    8. Monitor for 30 days.
  - **Manual Actions lookup:** every type on Google's Manual Actions report help (support.google.com/webmasters/answer/9044175). Site reputation abuse belongs on the spam-policy list.
  - **Traffic-drop triage:** real or tracking break, then technical cause (`seo_diff`), then manual or security issue, then seasonality, then SERP or AIO change, then core update. For a core update, wait until the rollout completes plus 1 week, then compare by page, query and device. Check `data/google-updates.json` (D5) and status.search.google.com.
  - **Passive stack and CVE check** (claude-seo `stack-cve-exposure.md`, MIT, adapt): normal response headers only; ownership confirmation before any other path; never probe competitors or prospects; distro backports hide patched versions; re-check CVEs on NVD (nvd.nist.gov) or the vendor before telling a client; report the patch path; fixing goes through the MSP change process.
  - **WordPress hardening** (developer.wordpress.org/advanced-administration/security/hardening/, GPL-2.0, **paraphrase**): SFTP, 2FA, DISALLOW_FILE_EDIT, remove unused plugins, offsite backups with a restore test.
  - **Tool caveats:** the WPScan API free tier is non-commercial (25 calls a day), so for client work use Jetpack Protect (free) or the WPScan CLI without the API. The Qualys SSL Labs API forbids commercial use without permission, so use the web UI only, or testssl.sh and Internet.nl.
  - **Parasite and spam-folder check:** claude-seo `parasite_risk.py` idea.
- **Acceptance:** CR-36: the SOP lists all 8 steps, contains "never request review before the fix is complete", states the ownership boundary, and contains both tool licence caveats; every source URL has an evidence row dated at build. EV-10 passes.
- **Depends on:** D5, C9, C10. **Effort:** L. **Priority:** P1.

#### B14. Images, video, YouTube and media ethics
- **Why:** Trades and engineering clients have job photos and videos. Image and video search and YouTube are free lead channels, and YouTube is heavily cited in AI answers. Misused images create legal risk.
- **Files:** `references/28-media-images-video.md` (new), `templates/jsonld-snippets.html` (add VideoObject with Clip/SeekToAction), `templates/youtube-video-checklist.md` (new), `templates/media-rights-log.csv` (new; file, source, licence, owner consent, date), `integrations/image-optimise.md` (new).
- **Sources:**
  - Google image SEO docs (CC BY 4.0): `<img>` not CSS images, srcset with src fallback, descriptive file names and alt text, captions naming suburb and job type.
  - Google video docs: one indexed watch page per video, video not hidden, valid thumbnail at a stable URL.
  - YouTube Help 9884579: first chapter at 00:00, at least 3 chapters of at least 10 seconds each. Title: 100 characters is YouTube's maximum; 60-70 characters is a **heuristic** for display, not a YouTube rule.
  - claude-seo `seo-images` (MIT, adapt): LCP image `fetchpriority=high` and not lazy-loaded; `decoding=async` and `loading=lazy` for other images; width and height set.
  - sharp (Apache-2.0; strips metadata by default, including GPS) or cwebp (BSD-3) as optional tools. `@squoosh/cli` is unmaintained.
  - IPTC creator metadata via exiftool (optional external).
  - YouTube Data API: search.list has its own bucket of about 100 calls a day (medium confidence; re-check the quota page).
  - **GSC creator profiles:** GSC can show platform properties for a creator (YouTube channel, Instagram) as `sc-creator-profile` properties **(per research; confirm in the live GSC UI and API at build)**. The local GSC MCP exposes a creator-info tool that can be used when it is connected.
- **Media and AI ethics rules** (also linked from references/13 and references/23):
  - Never present AI-generated or stock images as the client's own job photos, staff, premises or results. Illustrative images are labelled as illustrative. This is an ACL misleading-conduct risk and, for health and cosmetic clients, an Ahpra and TGA risk.
  - Before-and-after images for health and cosmetic clients follow the Ahpra cosmetic rules (B6).
  - Every site image and video asset has a recorded source and licence in the media-rights log; customer photos need the customer's consent; photos of customers' homes avoid house numbers and faces unless consented.
  - YouTube: use only licensed music (for example the YouTube Audio Library) to avoid Content ID claims; do not reuse third-party footage.
  - Never AI-generate testimonials, case studies or reviews (B10).
- **Acceptance:** VideoObject snippet passes `schema_validate`; CR-13: references/28 and references/13 contain the "never present AI or stock images as job photos" and "never AI-generate testimonials" rules; EXIF/GPS stripping is the default in the image recipe; EV-20 passes.
- **Depends on:** C7. **Effort:** M. **Priority:** P2.

#### B15. JS rendering, pagination, INP and accessibility
- **Why:** JS-built sites (Wix, Webflow, Next.js) hide content from crawlers. Slow interactions hurt conversions. Accessibility fixes overlap with SEO and CRO.
- **Files:**
  - `references/03-audit-process.md`: JS raw vs rendered, mobile-first parity, pagination and facets.
  - `references/15-conversion-optimisation.md`: WordPress INP fix SOP.
  - `tracking/snippets/web-vitals.js` (new, copied from GoogleChrome/web-vitals attribution build, Apache-2.0, NOTICE entry).
  - `playbooks/platforms/nextjs-javascript.md`.
  - `templates/accessibility-quick-wins.md` (new).
  - `integrations/chrome-devtools-mcp.md` (new).
- **Sources:**
  - Google JS SEO basics and mobile-first docs: soft 404s in SPAs, no hash-fragment links.
  - Faceted navigation and pagination docs: 404 for empty filter combinations, consistent filter order, each page self-canonical, never page 1 as the canonical.
  - web.dev Optimize INP: good is 200 ms or less at p75; poor is over 500 ms.
  - **Chrome DevTools MCP** (ChromeDevTools/chrome-devtools-mcp, BSD-3-Clause, active 2026-12-18): optional external tool to record performance traces and find long INP interactions on a live page; read-only use on client sites.
  - axe-core (MPL-2.0, external only): automated tools find only part of WCAG issues; Deque's own figure of about 57% is a **Study (vendor study)** label, not a fact.
  - pa11y with `--runner axe` (LGPL, external; Node 22.13+).
- **Rule:** accessibility overlays and widgets are **not** a WCAG fix and are never sold or recommended as one; fix the underlying HTML.
- **Acceptance:** CR-37: the INP SOP starts from field data; the a11y checklist maps to SEO overlaps (alt text, link names, headings, labels, lang, contrast) and states that automated checks miss many issues; the overlay rule is present and no file recommends an overlay. The web-vitals snippet test (node present) sends LCP, INP and CLS events to a mocked `gtag`. EV-22 passes.
- **Depends on:** A7. **Effort:** M. **Priority:** P1.

#### B16. International and hreflang
- **Why:** Only matters for AU+NZ or multi-locale clients, but wrong hreflang wastes crawl and confuses targeting.
- **Files:** `references/29-international-hreflang.md` (new), `scripts/hreflang_check.py` (new, stdlib), tests.
- **Checks:**
  - Reciprocity and self-reference.
  - Valid codes: ISO 639-1 language, optional ISO 15924 script subtag (for example `zh-Hant`), optional ISO 3166-1 alpha-2 region (`en-GB`, not `en-UK`); `x-default`.
  - Targets must be canonical 200 URLs.
  - Methods: Google accepts HTML link tags, HTTP headers and sitemaps, and more than one may be used **as long as they agree**. Flag only conflicts between methods, not the use of several.
- **Sources:** Google localized-versions doc (CC BY 4.0). Locale-adaptive guidance for "do not auto-redirect by IP" (cite separately). Cross-check with the installed `seo-hreflang` skill.
- **Acceptance:** fixtures: a missing return link and `en-UK` both flagged; `zh-Hant-TW` accepted; consistent tags plus sitemap pass; conflicting tags vs sitemap flagged; CR-38: the reference says when not to bother.
- **Depends on:** C1. **Effort:** S. **Priority:** P3.

#### B17. Ecommerce depth
- **Why:** Retail and hospitality clients can get free Shopping and local inventory exposure.
- **Files:** `playbooks/industries/ecommerce.md`, `playbooks/platforms/shopify.md`, `playbooks/platforms/woocommerce.md`, `templates/merchant-center-checklist.md` (new), optional `scripts/feed_check.py` (missing GTIN, price mismatch with page, availability).
- **Sources:**
  - Merchant Center free listings (help 13889434, AU): Shopping tab, Images, Lens, GBP products module. Free local listings in AU and the Sept 2026 policy merge are **(unverified: check in Merchant Center before promising)**.
  - Product, Offer, MerchantReturnPolicy and OfferShippingDetails structured data.
  - Faceted navigation (B15).
  - Out-of-stock decision table.
  - ACL single-price rule for shown prices (B6).
  - rebelytics/pagination-independence-architecture (CC BY 4.0, optional advanced module, copy with attribution).
  - Delegate deep work to the installed `seo-ecommerce` skill.
- **Acceptance:** CR-39: the checklist links GBP and Merchant Center; unverified AU claims are labelled; `feed_check` fixture flags a price mismatch.
- **Depends on:** B15, C7. **Effort:** M. **Priority:** P2.

#### B18. Industry playbooks expansion
- **Why:** The industry playbook is where generic SEO becomes lead-generating SEO for a particular trade or profession.
- **Files:** every `playbooks/industries/*.md`, plus new playbooks: `automotive.md`, `beauty-wellness.md`, `cleaning.md`, `childcare.md`, `education-tutoring.md`, `ndis-providers.md`, `veterinary.md`, `removalists.md`, `landscaping.md`, `pest-control.md`; `playbooks/industries/README.md`.
- **Fixed structure for each:**
  - GBP primary and secondary category shortlist
  - Schema subtype
  - Page set (money, proof, guides)
  - Top 10 buyer question patterns
  - Lead qualifier fields
  - Seasonality calendar (EOFY for accounting, summer for HVAC and so on)
  - AU directories, registers and associations (verify per client)
  - Review platforms (from `templates/review-platforms-au.md`)
  - Google free surfaces that apply (B23)
  - Social platforms that matter (B24)
  - Regulator pointers into references/23
  - "Do not say" phrase list
  - Review-request notes
- **Per-playbook sources and regulators** (verify each at build; regulator facts carry evidence rows or "(unverified)"):

  | Playbook | Regulators and rules (references/23) | Directories and associations to source |
  |---|---|---|
  | trades | State licensing (QBCC, NSW Fair Trading, VBA and equivalents), ACL single price, greenwashing (solar, HVAC) | MPA, NECA, Master Builders, hipages, ServiceSeeking, Word of Mouth |
  | construction | QBCC licence-in-ads, NSW Home Building Act, state equivalents, UCT for their contracts | Master Builders, HIA, state licence look-ups |
  | engineering | Engineers Australia (NER), QLD RPEQ, NSW Design and Building Practitioners Act | Engineers Australia, Consult Australia |
  | accounting | TPB (Tax Agent Services Act), CPA and CA ANZ professional standards | CPA "Find a CPA", CA ANZ "Find a CA", TPB register |
  | finance | ASIC RG 234, AFSL and ACL numbers, s923A and s923C restricted terms | ASIC Financial Advisers Register, MFAA, FBAA |
  | legal | ASCR r36, state legal profession rules, QLD PIPA, WA CLA PI limits | State law society find-a-lawyer |
  | healthcare | Ahpra advertising and s133, TGA Advertising Code, OAIC pixels | Healthdirect NHSD, HotDoc, HealthEngine, Ahpra register |
  | hospitality | Liquor licensing display (state), ACL pricing and surcharges | TripAdvisor, OpenTable, TheFork, Reserve with Google partners |
  | real-estate | State property agent licensing, underquoting laws (NSW, VIC) | REIA and state REIs, realestate.com.au, Domain |
  | manufacturing | ACCC country-of-origin claims, Australian Made logo licensing, product safety | Australian Made, industry associations |
  | ecommerce | ACL single price and returns, Spam Act | ProductReview, Google Merchant Center |
  | automotive | State motor dealer and repairer licensing, ACL | MTA (state), AAAA |
  | beauty-wellness | TGA Advertising Code (no prescription-only brand names), Ahpra cosmetic rules where practitioners are involved, greenwashing for "natural" claims | Industry associations; TikTok and Instagram (B24) |
  | cleaning | Greenwashing ("eco", "chemical-free"), ACL pricing | Word of Mouth, hipages, Airtasker |
  | childcare | ACECQA National Quality Framework ratings (do not misstate), Working With Children Checks | StartingBlocks.gov.au, Care for Kids |
  | education-tutoring | ACL, Working With Children Checks, ASQA for RTOs (if applicable) | Industry associations |
  | ndis-providers | NDIS Code of Conduct, registered-provider claims, NDIS logo rules | NDIS Commission provider register |
  | veterinary | State veterinary boards' advertising rules | AVA "Find a vet" |
  | removalists | ACL pricing (all fees in the quote), AFRA membership claims | AFRA |
  | landscaping | State licensing for structural landscaping (for example QBCC), greenwashing | Landscaping associations by state |
  | pest-control | State pest management licensing, APVMA chemical claims, greenwashing | AEPMA |

- **Sources:** B1, B6, localseoskills per-skill AU adjustments (MIT, adapt), regulator sites listed in the table (paraphrase).
- **Acceptance:** CR-10: every industry playbook has every required heading; CR-40: no playbook contains a one-line compliance stub (a "Compliance" section with fewer than 2 bullet points or without a references/23 link); regulator facts carry evidence rows or "(unverified)".
- **Depends on:** B1, B6. **Effort:** L. **Priority:** P1.

#### B19. Platform playbooks expansion
- **Why:** Owners need setting locations, backup and rollback steps, and the SEO traps of their own platform.
- **Files:** every `playbooks/platforms/*.md`, plus new `godaddy-builder.md`, `duda.md`, `hubspot-cms.md`, `joomla.md`, `framer.md`.
- **Fixed structure for each:** where settings live (click path); backup and rollback (WP DB plus files, Shopify theme duplicate, Wix site history, Squarespace has no full export); known traps (WP attachment pages, tag archives, `?replytocom`; Shopify `/collections/x/products/y` and app bloat; Wix and Squarespace robots and redirect limits); how to add JSON-LD and tracking; read-only access request; Windows notes (where to run the skill's scripts against the platform's exports).
- **Sources (paraphrase; start from these help centres and search inside them for "SEO", "redirects", "robots", "backup", "custom code"):**
  - WordPress: developer.wordpress.org/advanced-administration/ and wordpress.org/documentation/
  - WooCommerce: woocommerce.com/documentation/
  - Elementor: elementor.com/help/
  - Shopify: help.shopify.com/en/manual (online store, SEO, URL redirects)
  - Wix: support.wix.com/en (SEO, URL redirect manager, robots.txt editor)
  - Squarespace: support.squarespace.com (SEO checklist, URL mappings)
  - Webflow: help.webflow.com and university.webflow.com
  - Next.js: nextjs.org/docs (metadata, sitemaps, rendering)
  - GoDaddy Website Builder: godaddy.com/help
  - Duda: support.duda.co
  - HubSpot CMS: knowledge.hubspot.com
  - Joomla: docs.joomla.org
  - Framer: framer.com/help
  - WordPress hardening (B13).
- **Build steps (Windows and offline):** fetch each help page in a browser or with `curl` in Git Bash into the session scratchpad only (never into the repo, the text is proprietary); paraphrase into the playbook; record the URL and date in the evidence register. The finished playbooks must work offline: no step depends on a live doc.
- **Acceptance:** CR-11: every platform playbook has every required heading and at least one evidence-register URL; CR-41: the rendered-mode trigger (C1 `--rendered`) is named in the Wix, Squarespace, Webflow, Framer, Duda and Next.js playbooks.
- **Depends on:** B13, C1. **Effort:** M. **Priority:** P2.

#### B20. Measurement, lead tracking and CRO depth
- **Why:** Leads, not rankings, are the product. Phone-led clients are under-measured, and spam inflates lead counts.
- **Files:** `references/16-lead-tracking-and-attribution.md`, `references/15-conversion-optimisation.md`, `references/08-measurement.md`, `templates/ga4-audit-checklist.md` (new, about 30 checks), `templates/lead-register.csv` (status values mapped to GA4 events; quote value AUD; lost reason; "how did you hear"), `templates/looker-studio-spec.md` (new), `templates/call-tracking-decision.md` (new), `tracking/snippets/turnstile-honeypot.md` (new; PHP siteverify plus WP route), `templates/clarity-monthly-sop.md` (new).
- **Content and sources:**
  - **GA4 six lead events** (help 9267735): generate_lead, working_lead, qualify_lead, disqualify_lead, close_convert_lead, close_unconvert_lead. Take parameter names from the developer events reference.
  - **GA4 limits:** 30 key events; retention default 2 months, set 14 on day one; Data API 200k tokens a day, 40k an hour, 14k per project per property per hour, 10 concurrent, 10 server errors an hour.
  - **GA4 audit checklist:** internal-traffic filter Active, unwanted referrals, cross-domain, AUD and timezone, PII regex check, GSC link (vendor checklists are ideas only).
  - **Free call attribution:** tel-click as "call intent", GBP calls metric, required "How did you hear?" field (include "AI assistant"), reception log, UTM on the GBP website link. GBP call history is gone.
  - **Paid call-tracking triggers:** calls over about 40% of leads or ad spend, then Jet (AUD 25-45 a month bundles ex GST, Jet App answering condition or a $40 surcharge), CallRail 14-day trial, WhatConverts at 10+ clients. Never change the primary GBP or citation number; use a tracking number as an additional phone.
  - **Spam:** Cloudflare Turnstile free (20 widgets, 10 hostnames each) plus honeypot plus timing field. Fire the GA4 event only after server acceptance.
  - **CRM-lite options:** Google Sheet, then HubSpot Free (1,000 contacts, 2 users), then Zoho Free (3 users). Data handling per E6.
  - **A/B test gate:** run a sample-size calculation first; most SMB sites should do sequential change, `seo_diff` and `lead_report` comparisons instead. PostHog free tier or GrowthBook Starter when it is warranted.
  - **Privacy-first analytics:** Umami (MIT; Cloud Hobby 100K events a month, 1 site, 6-month retention) over Plausible CE (AGPL) or Matomo (GPL, premium features costly).
  - **Form backends:** host PHP/SMTP first; Web3Forms 250 a month free, Formspree 50 a month free.
  - **Clarity:** heatmaps kept 9 months, recordings 30 days; favourite or label key sessions before day 30; Copilot grouped insights; one funnel. Session recordings mask form inputs by default; keep masking on (privacy tort and APP awareness, B6).
  - **Reporting rules:**
    - Branded vs non-branded: use GSC's native branded-queries filter where the property has it, and GSC query groups for topic rollups **(both reported rolled out in late 2025; confirm in the live UI per property)**. Fall back to the regex preset (C12) when the native filter is absent or misclassifies the brand.
    - Annotate every deploy using GSC custom annotations where available **(confirm in the live UI)**, plus GA4 annotations and the client brief history log.
    - Looker Studio fed from Sheets snapshots to avoid quota errors (keep charts per page low; Google publishes no fixed figure).
    - GSC keeps 16 months; bulk export needs billing and the BigQuery sandbox does not qualify. Monthly free snapshots (C12 `gsc_snapshot.py`, E3) preserve history for year-on-year reporting.
- **Acceptance:** CR-42: every limit carries a source and date; the call-tracking decision tree and A/B gate are complete; the lead register maps one-to-one to the six events (unit test reads the CSV header and the event list). EV-06 passes.
- **Depends on:** A7. **Effort:** L. **Priority:** P0.

#### B21. GBP spam fighting and client eligibility rules
- **Why:** Competitors with keyword-stuffed names, fake addresses and virtual offices take local-pack places from honest clients. Clients themselves sometimes ask for the same tactics, which risks suspension.
- **Files:** `references/17-advanced-local-seo.md` (new section), `templates/gbp-spam-report-log.csv` (new; date, competitor listing URL, violation, evidence links, method, owner approval, outcome, recheck date).
- **Content:**
  - **Client rules:** no keywords, suburbs or taglines added to the GBP name (B3); no virtual-office, co-working or mailbox addresses unless the location meets Google's eligibility rules (staffed during stated hours with permanent signage); no PO boxes; no extra profiles for the same business at one address; service areas instead of fake storefronts.
  - **Fighting competitor spam (owner approval first, every time):**
    1. Gather evidence: listing screenshot, Street View, ABN Lookup and ASIC name search, the competitor's own website and signage.
    2. Use "Suggest an edit" in Google Maps for single fixes (name, address, closed).
    3. Escalate with Google's **Business Redressal Complaint Form** for repeated or serious violations (find the current form URL in GBP help at build).
    4. Log every report and recheck after 2-4 weeks.
    5. Never mass-report, never report on suspicion alone, and never report a competitor's genuine reviews.
- **Sources:** GBP guidelines support.google.com/business/answer/3038177 (paraphrase); Business Redressal Complaint Form (Google help, URL confirmed at build); localseoskills spam-fighting ideas if present (MIT, adapt).
- **Acceptance:** CR-43: references/17 contains the client eligibility rules and the 5-step process with "owner approval"; the log template has an approval column. EV-19 passes (client asks to add "Plumber Sydney" to the GBP name).
- **Depends on:** B2. **Effort:** S. **Priority:** P1.

#### B22. Multi-location and franchise handling
- **Why:** B2 and B3 assume one location. Clients with several branches or franchisees need different GBP, page and access handling.
- **Files:** `references/33-multi-location.md` (new), `templates/location-map.csv` (new; location ID, GBP profile ID, store code, landing page URL, UTM, NAP, manager, verification status, franchisee or corporate owner), `templates/business-profile.md` (multi-location fields).
- **Content:**
  - **GBP:** business groups (location groups) for access, with the client as primary owner; bulk verification for businesses with 10 or more locations (Google help, confirm the current threshold and form at build); store codes; one profile per real location.
  - **Pages:** a crawlable HTML store-locator page linking one unique landing page per location (not a JS-only map); each GBP website field points to its own location page with UTM; each location page passes the B4 gate.
  - **Schema:** one LocalBusiness per location page with `parentOrganization` or a shared Organization `@id`.
  - **Franchises:** confirm in writing who owns each GBP and domain (franchisor or franchisee) before any change; franchise agreements often decide this.
  - **Reporting:** per-location GBP Performance and geo grids; roll-ups labelled as sums of location exports.
- **Sources:** Google Business Profile help on business groups and bulk verification (paraphrase); claude-seo `seo-local` multi-location notes (MIT, adapt); installed `seo-local` skill for depth.
- **Acceptance:** CR-44: the reference contains each section above; `templates/location-map.csv` has every column listed; the B4 gate is referenced.
- **Depends on:** B2, B3. **Effort:** M. **Priority:** P2.

#### B23. Google free surfaces (jobs, events, menus, bookings, products, site name)
- **Why:** Several free Google surfaces bring leads or applicants that SMB clients rarely use.
- **Files:** `references/34-google-free-surfaces.md` (new), `templates/jsonld-snippets.html` (add JobPosting and Event), `scripts/title_rewrite_check.py` (new, stdlib), tests.
- **Content:**
  - **Google for Jobs (JobPosting):** free; many trades and health clients are hiring. Mark up real vacancies only, one job per page, `validThrough` set, remove markup or return 404/410 when filled. The Indexing API is allowed for JobPosting pages (A5) within its quota.
  - **Event:** for hospitality venues running real events (trivia, live music); confirm AU availability of the event experience in the live SERP **(unverified)**.
  - **Menus and bookings:** GBP menu editor and menu URL; `hasMenu` on Restaurant; Reserve with Google and booking partners. Health: HotDoc, HealthEngine. Hospitality: OpenTable, TheFork. Confirm which partners currently integrate with GBP booking in AU before promising **(unverified)**.
  - **GBP Products and Services:** free; list every service with a description and price where the ACL single-price rule allows.
  - **Site name and favicon:** WebSite structured data `name` and `alternateName` on the home page; favicon follows Google's guidelines (square, multiple of 48 px, crawlable).
  - **Title links and snippets:** Google may rewrite titles and snippets. `title_rewrite_check.py` compares page `<title>` and meta description (from `crawl.csv`) with SERP titles and snippets from a SERP CSV (manual private search, or `serp_fetch.py` within the D2 ledger) and flags rewrites, with Google's title-link guidance as the fix list.
- **Sources:** Google Search Central docs for job posting, event, title links, site names and favicon (CC BY 4.0, paraphrase); GBP help for menus, bookings, products and services (paraphrase).
- **Acceptance:** JobPosting and Event snippets pass `schema_validate`; `title_rewrite_check` fixture flags a rewritten title; CR-45: unverified AU availability claims are labelled. EV-26 passes.
- **Depends on:** A5, C1, C7. **Effort:** M. **Priority:** P1.

#### B25. Parasite SEO, site reputation abuse and aged-domain checks
- **Why:** "Parasite SEO" means publishing content on a high-authority third-party site (or a section of one) to borrow its ranking power. Google's site reputation abuse policy targets third-party content hosted on a site to exploit that site's ranking signals with little first-party oversight. The skill must never recommend it, must never host such content on a client site, and must spot it on a client domain (hacked or abused sections). Buying an aged or expired domain for a new use is a related risk.
- **Files:**
  - `references/20-rule-corrections-and-confidence.md`: row "Rent a subfolder or publish on an authority site to rank" (do not recommend; allowed alternatives: genuine expert guest articles, directory and Business Profile listings, supervised partner content with first-party oversight).
  - `scripts/crawl_audit.py` (built inside C1): `--topic-check` groups URLs by first path segment, compares each group's titles with the site's main topic, and flags off-topic sections and spam vocabulary or language mismatches. Candidates only, human decides.
  - `templates/domain-purchase-check.md` (new): before a client buys an aged or expired domain compare its age and archive history with the planned use; auDA WHOIS has limited dates for .au names, so rely on archive history; never recommend expired-domain abuse.
  - `sources/evidence-register.md`: site reputation abuse row.
- **Sources:** developers.google.com/search/docs/essentials/spam-policies (paraphrase); claude-seo `parasite_risk.py` and `domain_history.py` (MIT, idea only).
- **Acceptance:** CR-60 (no reference recommends parasite or site-reputation-abuse tactics except as "do not"); a crawl fixture with a spam subfolder is flagged by `--topic-check` and a clean fixture is not; the domain-purchase template contains the history comparison step.
- **Depends on:** A5, C1 (crawl part). **Effort:** S. **Priority:** P0.

#### B24. Social profiles and entity workstream
- **Why:** Social profiles are citation sources for AI answers, trust signals for buyers and, for some industries, search engines in their own right (TikTok and Instagram for hospitality and beauty).
- **Files:** `references/35-social-profiles.md` (new), `templates/social-profile-checklist.md` (new), `templates/social-post-plan.md` (extend).
- **Content:**
  - **Facebook page:** correct category, NAP matching GBP, recommendations on, CTA button to the money page, About text matching the website.
  - **Instagram:** business account, bio with service and area, link to a tracked landing page, location tags, alt text on posts.
  - **LinkedIn company page:** priority for B2B engineering, accounting, legal and finance; staff profiles linked; services listed.
  - **TikTok search:** for hospitality, beauty and some trades; searchable captions and on-screen text naming service and suburb.
  - **YouTube:** see B14.
  - **Entity:** every profile in the sameAs set (B7); same name, logo and description; the client owns every account (E1).
  - **Rules:** owner posts or approves every post; no bought followers or engagement; no AI or stock images presented as the client's work (B14); Ahpra, TGA and finance rules apply to social posts (B6).
- **Sources:** platform help centres (Meta Business Help Centre, LinkedIn Help, TikTok for Business help; paraphrase).
- **Acceptance:** CR-46: the checklist has a section per platform above with an "industries where it matters" line; sameAs guidance links to B7.
- **Depends on:** B7. **Effort:** M. **Priority:** P2.

---

### Phase C: automation and scripts

All scripts are stdlib only unless stated, never raise on network errors (exit code plus message), accept `--delay`, use a clear User-Agent, and read API keys only from environment variables. Any script that calls a metered API (SerpApi, Serper, Gemini, Cloud NL, DataForSEO, Places) reads and appends the global usage ledger (D2) and refuses to run if the call would exceed the global or per-client cap.

#### C1. crawl_audit v3
- **Why:** Most SMB clients are on WordPress with sitemap indexes. Today the crawl misses pages, and every downstream finding is wrong.
- **Files:** `scripts/crawl_audit.py`, `scripts/internal_links.py` (resolve redirects before orphan detection), `scripts/_common.py`, tests and fixtures.
- **Features:**
  - Recursive sitemap index and `.gz`; robots `Sitemap:` lines; robots checked against its own UA using RFC 9309 group selection.
  - `--delay` (default 0.5 s); retry and backoff on 429 and 503, honouring Retry-After.
  - `--prospect` mode: 1 request a second or slower, 200-page cap, normal pages only (Principle 5).
  - URL normalisation: lowercase host, trailing slash, tracking parameters stripped, query URLs reported separately; per-pattern cap against calendar and facet traps.
  - Records redirect chain, response ms, depth, resolved canonical with a self, other or cross-host flag, and hreflang.
  - Flags: in sitemap but noindex, non-200 or canonicalised elsewhere; linked but not in sitemap; indexable staging subdomains (test., staging., dev., preview., uat., beta.); true 404 vs soft 404 vs redirect-to-home; parameter explosion; pages canonicalised to page 1.
  - Templated-metadata detector (description repeats the title and ends with a stock CTA).
  - `--extract` simple selectors (phone, ABN, licence number).
  - `--resume`, `--include`, `--exclude`.
  - `--rendered`: if Chrome or Playwright is present, run `chrome --headless --dump-dom` and diff title, canonical, H1, links, word count and forms. Warn when the raw HTML has fewer than 50 words or no `<a href>`.
- **Sources:** JeffLi1993/seo-audit-skill (MIT, adapt): staging, soft-404 and RFC 9309 checks, "script measures, model interprets". claude-seo `metadata_template.py` (MIT, port the idea). dannwaneri/seo-agent (MIT, idea): numbers come only from scripts. Screaming Frog custom extraction (proprietary, **idea only**) for `--extract`.
- **Acceptance:** fixture site (C15) with sitemap index, orphan page, 3-hop chain, noindex-in-sitemap, soft 404, staging link and JS-injected content: every case reported; 2 of 2 URLs found from the sitemap index; `--prospect` stops at the page cap; the rendered diff is skipped cleanly when no browser exists.
- **Depends on:** C15, A1. **Effort:** L. **Priority:** P0.

#### C2. ai_crawler_check.py
- **Why:** A Cloudflare or Wordfence block on OAI-SearchBot or PerplexityBot silently removes a client from AI answers.
- **Files:** `scripts/ai_crawler_check.py` (new), `data/ai-bots.json` (new; from ai-robots-txt/ai.robots.txt `robots.json`, MIT, **copy with notice**, plus our own purpose overlay from vendor docs), `licenses/ai-robots-txt-MIT.txt`, tests.
- **Features:**
  - RFC 9309 group evaluation per bot (a named group replaces `*`).
  - Report by purpose: search, user-fetch, training.
  - FAIL when a search bot (OAI-SearchBot, Claude-SearchBot, PerplexityBot, Bingbot, Googlebot) is blocked.
  - Fetch 10-20 key URLs with the browser UA and each bot UA; compare status, final URL, bytes and main-text word count; flag WAF challenge markers, redirects, more than 30% less text, and per-bot noindex or title differences.
  - Detect a Cloudflare managed robots block and Content-Signal lines.
  - Detect meta or X-Robots `nosnippet`.
  - Print the "never IP-block crawlers" note and the IP-list URLs.
- **Sources:** puneetindersingh/open-seo-crawler (MIT, adapt the bot list and checks). claude-seo access-policy (MIT). Vendor crawler docs (paraphrase).
- **Acceptance:** robots fixtures: a named group overrides `*`; OAI-SearchBot blocked with GPTBot allowed gives FAIL; Claude-User shown as robots-honouring; Google-Agent shown as user-triggered (generally ignores robots.txt); WAF challenge fixture flagged.
- **Depends on:** C15. **Effort:** M. **Priority:** P0.

#### C3. Local scripts: geo grid, NAP, review velocity, OSM competitors, free local-SERP viewers
- **Why:** Repeatable, measurable local visibility for free replaces "a manual sample of 5-9 points".
- **Files:** `scripts/geo_grid.py`, `scripts/nap_compare.py`, `scripts/review_velocity.py`, `scripts/osm_competitors.py` (all new), `templates/geo-grid-log.csv`, `references/17-advanced-local-seo.md` (new "See the local SERP from a location" section), tests.
- **Features:**
  - **geo_grid.py:**
    - Generates 3x3 to 13x13 points using the equirectangular approximation lat + dy/111.32, lng + dx/(111.32 x cos(lat)), documented as fine at 2-25 km.
    - Radius guide: urban 2-5 km, suburban 5-10, rural 10-25.
    - Outputs Google Maps search URLs for a manual private-window check.
    - Reads back a filled CSV and computes:
      - SoLV (top-3 points / all points x 100)
      - ARP (average over found points)
      - ATRP (average over all points, a miss counts as 21)
      - visibility score (top 3 = 3, 4-10 = 1)
      - worst quadrant
      - ASCII heatmap
    - Labelled "a sample, not a full rank tracker".
    - Optional `--import localfalcon.csv` and `--paid dataforseo` via D3.
  - **nap_compare.py:** AU normalisation (St/Street, Rd/Road, unit formats, +61 vs 0, 1300/13 numbers, mobile spacing), severity Critical/High/Medium.
  - **review_velocity.py:** reviews per month, gap to the median of the top 3 competitors, reply rate, 18-day cadence prompt (soft).
  - **osm_competitors.py:**
    - Overpass `around:` by tag (craft, office, amenity). The endpoint must be configured, with **no default to a public instance**: Overpass guidance is that commercial use should go to a self-hosted or paid instance. About 10,000 requests a day is a fair-use guideline for public instances, not an allowance.
    - Nominatim: **no scheduled or recurring use against the public instance** (the OSMF policy treats periodic requests as bulk geocoding, which it strongly discourages). Single interactive lookups only, at most 1 request a second, real UA, results cached; recurring jobs use a self-hosted or paid geocoder.
    - ODbL attribution in the output.
    - Caveats: patchy AU trades coverage, no reviews.
- **Free ways to see the local SERP from a location** (references/17; all manual, no scraping):
  - Google Ads **Ad Preview and Diagnosis** tool: free in any Google Ads account, set a location, and it records no ad impressions.
  - BrightLocal free **Local Search Results Checker** (view Google results as if searching from a chosen location).
  - Whitespark free local ranking checker listed in research **(name and free status unverified; confirm at build or drop)**.
  - **GMB Everywhere** Chrome extension free tier (GBP categories and audit data on the SERP) **(free-tier limits unverified)**.
  - **GTrack** and **GridRankTracker** free credits for small geo grids **(third-party, unverified; confirm limits and terms at build)**.
  - Keyword Surfer (free Chrome extension) for SERP-side volume estimates (label third-party estimate).
  - geo_grid.py manual URLs and the Local Falcon 100-credit baseline.
- **Sources:** claude-seo `maps-geo-grid.md`, `maps-free-apis.md`, `seo-maps` (MIT, adapt). cablate/mcp-google-map metric definitions (MIT). OSM policies: operations.osmfoundation.org/policies/nominatim and dev.overpass-api.de/overpass-doc/en/preface/commons.html. The Places API alternative (cablate MCP) bills Text Search Enterprise with 1,000 free calls a month, so a 7x7 grid is 49 calls (about 20 grids a month); set a GCP budget alert and log calls in the D2 ledger.
- **Acceptance:** grid point maths unit-tested against known coordinates; SoLV, ARP and ATRP computed from a fixture CSV; nap_compare matches "Unit 2, 10 Smith St" with "2/10 Smith Street"; osm_competitors refuses to run without `--endpoint` and refuses `--schedule` against a public Nominatim host; CR-47: the free local-SERP list is present with labels.
- **Depends on:** C15. **Effort:** L. **Priority:** P1.

#### C4. SERP-overlap clustering, uniqueness and topical map
- **Why:** Text-only clustering causes cannibalisation and duplicate pages. SERP-overlap maps one cluster to one page.
- **Files:** `scripts/keyword_cluster.py` (`--serps keyword,rank,url` CSV), `scripts/content_overlap.py` (uniqueness % against siblings, `--ngrams` phrase frequency), `scripts/topical_map.py` (new), tests.
- **Features:**
  - Overlap bands scaled to compared depth: 70%+ same page, 40-60% same cluster, 20-30% interlink only, below that separate. Tie-break on the 3-4 range using shared domains, intent and volume ratio.
  - Pre-group by intent and head term; spot-check 20% of skipped pairs.
  - Output a cannibalisation-safe page map with a hub-and-spoke link matrix into the page-brief format.
  - SERPs come from a manual private AU search, the SerpApi free tier (within the D2 global ledger), Serper's free 2,500, or a trial.
  - **topical_map.py:** service x modifier x location matrix (advertools `kw_generate` idea reimplemented), evidence gating (drop nodes with no GSC, Keyword Planner, Bing or Trends evidence), volume tier column (B8 anchor method), intent to page-type mapping.
- **Sources:** claude-seo `serp-overlap-methodology.md` (MIT, adapt). advertools (MIT, idea). LibreCrawl n-gram (MIT, idea).
- **Acceptance:** fixture SERPs produce the expected clusters at top 10 and scaled top 5; uniqueness % printed per sibling pair; topical_map never prints a volume number without its method label.
- **Depends on:** C15. **Effort:** M. **Priority:** P0.

#### C5. Drift rules and change impact
- **Why:** Catching a noindex or canonical regression on day one saves a client's leads. Before-and-after proof with a control group justifies the retainer.
- **Files:** `scripts/seo_diff.py`, `scripts/change_impact.py` (new), `references/06-publish-and-safety.md`, tests.
- **Features:**
  - **seo_diff.py:** the 17 rules in three severities.
    - CRITICAL: schema removed, canonical changed or removed, noindex added, H1 removed, H1 similarity below 0.5 (difflib), title removed, 2xx to 4xx/5xx.
    - WARNING: title or description changed, CWV over 20% worse, Lighthouse down 10, OG removed, schema modified.
    - INFO: the rest.
    - Resolve canonicals to absolute URLs; refuse to baseline a truncated fetch; per-URL JSON history.
  - **change_impact.py:** difference-in-differences on GSC clicks, impressions and position (pre 28 days, gap 7, post 28) against matched unchanged control pages; bootstrap CI with `--seed` (default 42) and `--iterations` (default 2,000); "inconclusive" when the CI crosses 0; warns that few controls on SMB sites means wide intervals.
- **Sources:** claude-seo `seo-drift/references/comparison-rules.md` (MIT, port). avansaber/seo-monster `rank_change_attribution` (MIT, idea).
- **Acceptance:** fixture pairs trigger each CRITICAL rule; a truncated fetch is refused; DiD on a synthetic dataset with a fixed seed returns the known effect inside its CI on every run, and the CI bounds match stored expected values to 3 decimal places.
- **Depends on:** C15. **Effort:** M. **Priority:** P1.

#### C6. Performance field data
- **Why:** Field data is what Google uses. Small SMB sites often have none, and the skill must say so rather than invent numbers.
- **Files:** `scripts/performance_check.py`, `references/02-free-tool-stack.md`, tests (mocked API responses).
- **Features:**
  - CrUX API p75 LCP, INP and CLS for the URL with origin fallback, PHONE by default; 150 QPM per project.
  - CrUX History with `collectionPeriodCount=40`; trend classified improving, stable or degrading.
  - LCP image subparts (`largest_contentful_paint_image_time_to_first_byte`, `_resource_load_delay`, `_resource_load_duration`, `_element_render_delay`).
  - TTFB as `experimental_time_to_first_byte`.
  - Thresholds: LCP 2.5/4.0 s, INP 200/500 ms, CLS 0.1/0.25.
  - Explicit "insufficient field data, lab only" message.
  - Lab runs take the median of 3.
  - 429 backoff; key optional.
  - Picks one URL per template from `crawl.csv`.
  - Documented alternative: the public **CrUX BigQuery dataset** (monthly, origin-level, long history) for origins where the API History window is too short; queries run in the client-held or MSP BigQuery project within free query quotas **(confirm current sandbox quotas at build)**. Not used by the script; a SQL example goes in the reference.
- **Sources:** developer.chrome.com/docs/crux/api, history-api and the CrUX BigQuery docs. claude-seo `crux_history.py` and `lcp_subparts.py` (MIT, ideas only; they depend on a local auth helper).
- **Acceptance:** mocked responses cover URL data, origin fallback, no data and the history trend; no number is printed without its source (field or lab).
- **Depends on:** C15. **Effort:** M. **Priority:** P1.

#### C7. schema_validate v3 and optional schema hook
- **Why:** Invalid or ineligible schema wastes effort and can mislead clients about rich results.
- **Files:** `scripts/schema_validate.py`, `integrations/claude-hooks.example.json` (new, opt-in), `integrations/schema_hook.py` (new; Python launcher that works on Windows), `integrations/README.md`, tests.
- **Features:**
  - Walk nested nodes and `@type` arrays.
  - Required-property map aligned to Google's search gallery: LocalBusiness name and address; Product name plus offers, review or aggregateRating; Review itemReviewed and author; JobPosting and Event required properties (B23).
  - Flag FAQPage and HowTo as "no Google rich result" (info).
  - Flag self-serving LocalBusiness review stars, placeholders, and dates without timezone.
  - `@id` consistency across pages; sameAs URLs return 200; visible NAP matches schema NAP.
  - Expanded LocalBusiness subtype list.
  - Keep the "test in Rich Results Test, then validator.schema.org, then GSC Enhancements" caveat (no public APIs).
  - **Hook:** PostToolUse on Edit and Write for `.html` and `.jsonld` files; exit 2 on critical errors, warnings via additionalContext; install is documented and opt-in only (it changes user settings).
- **Sources:** Google search gallery (CC BY 4.0). claude-seo `hooks/hooks.json` and `validate-schema.py` (MIT, adapt the pattern).
- **Acceptance:** fixtures: an `@type` array validated; nested Offer checked; FAQPage gives an info note; JobPosting missing `datePosted` flagged; the hook returns exit 2 on a placeholder fixture.
- **Depends on:** A1, A5. **Effort:** M. **Priority:** P1.

#### C8. Page checks: check_copy, html_check, conversion_check
- **Why:** Enforces "never invent facts", catches hidden AI watermark characters, and flags forms that lose leads or breach privacy rules.
- **Files:** `scripts/check_copy.py`, `scripts/html_check.py`, `scripts/conversion_check.py`, `tests/fixtures/readability/` (sample texts plus stored expected scores), tests.
- **Features:**
  - **check_copy:**
    - `--claims` flags statistics, dollar amounts, "according to" and superlatives with no nearby source or link.
    - `--unicode` (and `--fix`) strips zero-width characters, directional marks, exotic spaces and tag characters, keeping legitimate ZWJ and variation selectors.
    - `--readability` gives Flesch Reading Ease, Flesch-Kincaid grade and sentence length against per-industry targets (Year 7-9 for trades and hospitality, higher allowed for legal, finance and engineering), as a guide not a target. Uses textstat's published formulas with our own stdlib syllable heuristic; textstat uses dictionary-based syllable counts (pyphen/cmudict), so our scores are labelled "approximate" and will differ slightly.
    - Replacement list only replaces listed phrases; never paraphrases.
  - **html_check:** LCP image `fetchpriority=high` and not lazy-loaded; `loading=lazy` and `decoding=async` on other images; width and height present; alt present.
  - **conversion_check:** privacy-policy link near the form; collection-notice text; separate unticked marketing opt-in; captcha or honeypot presence; `tel:` links; "How did you hear" field; price shown without a total where a fee is mentioned (ACL single price hint, B6); rendered mode for injected forms (Gravity, HubSpot iframes, Elementor popups) via C1.
- **Sources:** claude-seo `content_verify.py` and `content_humanize.py` (MIT, port from the current upstream versions). textstat (MIT, copy the formulas only). ACMA, OAIC and ACCC rules (B6).
- **Acceptance:** fixtures for each flag; `--fix` keeps an emoji ZWJ sequence intact; readability scores on the fixture texts equal stored expected values (computed once by our implementation, with syllable counts checked by hand on 3 sentences, and saved in the fixture) to 1 decimal place. The test needs no network and no pip package.
- **Depends on:** A1, A2, B6. **Effort:** M. **Priority:** P1.

#### C9. bot_log_check.py
- **Why:** This is the only proof of whether Google and AI bots actually crawl money pages. cPanel raw logs are free.
- **Files:** `scripts/bot_log_check.py` (new), tests with a synthetic combined log.
- **Features:**
  - Parses Apache and Nginx combined logs (gz aware).
  - Hits per bot (Googlebot, Bingbot, GPTBot, OAI-SearchBot, ChatGPT-User, ClaudeBot, Claude-SearchBot, PerplexityBot, Applebot, Google-Agent) by URL and status.
  - Reverse DNS plus forward-confirm for Googlebot and Bingbot (`--no-dns` for offline runs).
  - Flags 403 and 5xx served to bots, and money pages never crawled.
  - Optional external viewers: GoAccess HTML report (MIT; Windows via WSL or Cygwin); Screaming Frog Log File Analyser free mode (limited to 1,000 log events per project, per research; confirm at build) for a GUI view.
- **Sources:** GoAccess (idea). advertools `logs_to_df` (MIT, idea).
- **Acceptance:** a synthetic log with a spoofed Googlebot UA is marked unverified when DNS is mocked to fail; per-bot counts are correct.
- **Depends on:** C15. **Effort:** M. **Priority:** P1.

#### C10. wayback_urls.py and redirect_map.py
- **Why:** Migrations and hacked-site forensics need every URL the site ever had.
- **Files:** `scripts/wayback_urls.py`, `scripts/redirect_map.py` (both new), tests (mocked CDX).
- **Features:**
  - **wayback_urls.py:** CDX API over https (`url=domain/*`, `output=json`, `fl=original,statuscode,timestamp`, `collapse=urlkey`); pagination via showNumPages or resumeKey; backoff; polite rate; 150,000-row cap noted.
  - **redirect_map.py:** joins old and new crawls plus GSC and Wayback URLs; suggests targets by slug, title similarity and content hash; never mass-redirects to home; outputs a CSV for owner approval and `.htaccess` lines.
- **Sources:** Wayback CDX server docs. search-solved-public-seo Wayback idea (licence NOASSERTION, **idea only**).
- **Acceptance:** mocked CDX pages are merged; the map flags unmatched URLs for manual review; the generated `.htaccess` passes `redirect_check` on a fixture server.
- **Depends on:** A4, C1. **Effort:** M. **Priority:** P1.

#### C11. Link and mention scripts
- **Why:** Proves earned citations and links stay live, turns mentions into links, and keeps disavow files valid.
- **Files:** `scripts/link_verify.py`, `scripts/links_merge.py`, `scripts/mentions_check.py`, `scripts/disavow_build.py` (all new), tests.
- **Features:**
  - **link_verify:** a link exists, its anchor, and its rel (nofollow, ugc, sponsored); 1 request a second per domain.
  - **links_merge:** normalises GSC, Bing, Ahrefs Free, Moz and OpenLinkProfiler exports to registrable domains with a source column; flags keyword-stuffed anchors.
  - **mentions_check:** fetches mention URLs and lists those not linking to the client domain.
  - **disavow_build:** builds from a reviewed CSV, merges with the existing file, enforces 100,000 lines, 2 MB, 2,048-character URLs and `domain:` entries without paths, and adds dated comments.
- **Sources:** claude-seo `verify_backlinks.py` (MIT, idea). Google disavow help.
- **Acceptance:** fixtures for each script; disavow_build rejects a 2,049-character URL and preserves existing entries.
- **Depends on:** C15. **Effort:** M. **Priority:** P1.

#### C12. GSC index, AI scope, history snapshots and drop-triage scripts
- **Why:** Google's index state and AI data are free and decisive for prioritising work. GSC keeps only 16 months, so history must be archived for year-on-year reporting.
- **Files:** `scripts/gsc_opportunities.py` (`--regex-preset`, `--scope generativeAi`), `scripts/index_coverage.py` (new), `scripts/drop_triage.py` (new), `scripts/gsc_snapshot.py` (new), tests (mocked).
- **Features:**
  - **Regex presets (RE2):**
    - questions: `(?i)^(who|what|where|when|why|how|which|can|does|is|are|should|do)\b`
    - commercial: `(?i)\b(how (much|long|to|do)|what is|cost|price|near me|vs|versus|best|cheap|emergency)\b`
    - long tail: `^(\S+\s){4,}\S+$`
    - brand exclusion via "doesn't match" (RE2 has no lookaheads); prefer GSC's native branded filter where present (B20)
    - filter limit 4,096 characters
  - **generativeAi scope:**
    - `searchanalytics.query` with `scope=generativeAi`, data from 18 May 2026, position not returned.
    - Search types: `web` per the research; `discover` is disputed between sources and `webMultimodal` is **not a documented searchType as far as research found**. Confirm every accepted value and field name against the primary API reference at build, and code only what is documented.
    - Per the reported 9 Dec 2026 announcement, default-scope results already include AI-feature rows, so AI rows are a **subset**: the script reports AI share of impressions as AI / default and never adds AI rows to default totals. A test asserts this.
    - AI Overviews and AI Mode cannot be separated; the output says so.
    - The local GSC MCP does not expose the scope, so a manual UI CSV import is the fallback.
    - Reports AI share of impressions, AI CTR vs overall, and AI-visible pages with zero AI clicks.
  - **index_coverage.py:** URL Inspection on sitemap URLs (2,000 a day and 600 a minute per property); records verdict, coverageState, googleCanonical vs userCanonical, lastCrawlTime, robots and indexing state; flags mismatches and "crawled, currently not indexed" money pages; reports Google's indexed version only.
  - **drop_triage.py:** compares two date ranges by page, query and device; shows where the loss concentrates; overlays `data/google-updates.json` (D5).
  - **gsc_snapshot.py:** monthly archive of last month's page, query, page-query, country and device data (from GSC MCP or API JSON, or the UI CSV export) into the client working folder as dated CSVs; de-duplicates on re-run; records the coverage envelope (rows, filters, truncation) with each file; also archives the GBP Performance CSV export when given one. Free alternative to bulk export, which needs billing.
- **Sources:** developers.google.com/webmaster-tools (limits, searchanalytics.query). semrush.com/blog/search-console-api-ai-performance-data (secondary). burnszilla/burns-gsc tool designs and the "coverage envelope" rule (MIT, adapt): state rows, dates and filters, never sum partial rows. saurabhsharma2u/search-console-mcp as a reference implementation (MIT).
- **Acceptance:** mocked API responses for each mode; every output prints its coverage envelope; presets tested against sample queries; the AI-subset test passes; `gsc_snapshot` run twice on the same month produces one file set.
- **Depends on:** A3, D5. **Effort:** M. **Priority:** P0.

#### C13. Lead and reporting scripts
- **Why:** A monthly lead-first report is what retains clients. Automation makes it scale across MSP clients.
- **Files:** `scripts/lead_to_ga4.py`, `scripts/clarity_snapshot.py`, `scripts/gbp_report.py`, `scripts/monthly_report.py` (all new), `scripts/lead_report.py` (currency argument, AI-assistant segment, reconciliation of GA4 leads, register, "how did you hear" and GBP calls, spam flags), tests.
- **Features:**
  - **lead_to_ga4.py:** Measurement Protocol POST of qualify_lead and close_convert_lead using the stored client_id; `api_secret` from env; no PII; `--dry-run` by default.
  - **clarity_snapshot.py:** Data Export API (10 requests per project per day, numOfDays 1-3, at most 3 dimensions, 1,000 rows, no paging); 4 calls or fewer per run; appends to a dated CSV so history builds up.
  - **gbp_report.py:** reads the GBP Performance UI CSV export; API mode only after approval (300 QPM).
  - **monthly_report.py:** fills `templates/client-monthly-report.md` from the exports with this month, last month and year on year (using `gsc_snapshot` archives once GSC's 16-month window is passed); stdlib SVG chart; leads first, then traffic, then rankings; states caveats (consent banner, spam, AI app traffic in Direct).
- **Sources:** GA4 MP docs. Clarity Data Export docs. microsoft/clarity-mcp-server (MIT, setup reference).
- **Acceptance:** mocked API tests; the dry run prints the payload without PII; a report fixture renders with no unfilled placeholders; a fixture with 18 months of snapshots produces a year-on-year line.
- **Depends on:** B20, A3. **Effort:** L. **Priority:** P1.

#### C14. Crawler ingest and sitemap generation
- **Why:** Larger or JS sites need SiteOne or Screaming Frog, and every crawler's findings should land in one triage format. Static cPanel sites need honest sitemaps.
- **Files:** `scripts/siteone_to_triage.py`, `scripts/sf_to_triage.py` (new), `scripts/sitemap_check.py` (`--generate`), tests.
- **Features:** map SiteOne JSON (documented spec) and Screaming Frog Internal:All CSV to the P0-P3 triage format; `--generate` builds `sitemap.xml` from crawl results, excludes noindex, non-200 and canonicalised URLs, and takes lastmod only from file mtime or CMS data, never faked.
- **Sources:** janreges/siteone-crawler (MIT; README option examples may be copied with attribution). Screaming Frog (proprietary; export recipe only). python-sitemap (GPL, **idea only**).
- **Acceptance:** fixture exports map to the same finding IDs as `crawl_audit`; the generated sitemap excludes a noindex fixture page.
- **Depends on:** C1. **Effort:** M. **Priority:** P2.

#### C15. Test harness, fixture site and content-rule harness
- **Why:** Every other WP depends on reliable, offline, cross-platform tests, and many acceptance items are text rules that need a check from the day they land.
- **Files:** `tests/harness.py` (local `http.server` fixture server, mock helpers), `tests/fixtures/site-static/`, `tests/fixtures/site-wp-like/` (sitemap index, JS-injected form, redirect chain, loop, noindex in sitemap, soft 404, staging link, orphan, CTR fixtures), `tests/test_scripts.py` (refactored to use the harness; every script has 1 or more tests; JS tests run with node when present, otherwise skip with a message), `tests/content_rules.json` (new, starts empty), `tests/test_content_rules.py` (new).
- **Content-rule format:** each row is `{"id": "CR-nn", "wp": "A5", "glob": "references/*.md", "mode": "absent" | "present" | "only_with", "pattern": "regex", "with": "regex (for only_with: allowed only on a line also matching this)", "note": "..."}`. The runner reports the rule ID and file on failure. Rows are added by the WP that owns the rule.
- **Acceptance:** `python -I tests/test_scripts.py` and `python -I tests/test_content_rules.py` (Windows) and the `python3` equivalents (Linux) pass offline; no test touches the internet; a planted fixture violates a sample rule and is reported with its ID.
- **Depends on:** none (build first). **Effort:** M. **Priority:** P0.

#### C16. ai_prompt_runner.py (automated AI answer panel)
- **Why:** B7's prompt panel is manual. An automated, budget-capped runner with saved answer bundles gives month-on-month diffs that can be recomputed.
- **Files:** `scripts/ai_prompt_runner.py` (new, stdlib urllib), tests (mocked responses).
- **Features:**
  - Reads `templates/ai-prompt-panel.md` (or a client copy) and runs each prompt through the Gemini API with Google Search grounding; key from env.
  - Saves an answer bundle per run (prompt, model ID, date, answer text, grounding sources) as JSON in the client working folder (GEOHub evidence-ledger idea).
  - Scores mentions, position, cited domains by class and competitors named, using the B7 metric model and the client's alias list.
  - `--diff` compares two bundles month on month.
  - Budget: checks the D2 ledger; refuses when the monthly grounded-request cap would be exceeded.
  - Output label: "API answers are a proxy, not what users see in apps".
  - Prompts contain only public, non-confidential questions: free-tier API data may be used by the provider to improve its products, so never include client data.
- **Sources:** Gemini API grounding docs (limits per section 5, re-check at build); elmohq/elmo (MIT, adapt); GEOHub (AGPL, idea only).
- **Acceptance:** mocked responses produce a bundle and a scored row; `--diff` reports a new competitor; the budget refusal is tested.
- **Depends on:** B7, D2. **Effort:** M. **Priority:** P2.

#### C17. entity_gap.py (optional entity gap for briefs)
- **Why:** Shows entities that top-ranking pages cover and the client page misses, as an input to briefs (B10). Optional, because it needs a billing-enabled Cloud project.
- **Files:** `scripts/entity_gap.py` (new), tests (mocked).
- **Features:**
  - Fetches the client page and 3-5 top-ranking public pages for a query (normal page fetches only, polite rate), extracts main text, calls the Cloud Natural Language `analyzeEntities` endpoint (key from env), and lists entities with salience present in competitors but missing on the client page.
  - Budget: unit estimate (1 unit per 1,000 characters) checked against the D2 ledger and the free 5,000 units a month; documents a USD 1 budget alert.
  - Fallback without a key: n-gram comparison via `content_overlap.py --ngrams`, labelled as a weaker proxy.
  - Output is a brief input, never a "missing keyword stuffing" list.
- **Sources:** Cloud Natural Language API docs and pricing (re-check at build).
- **Acceptance:** mocked responses produce a gap list; the fallback runs with no key; the budget refusal is tested.
- **Depends on:** D2, C4. **Effort:** M. **Priority:** P3.

---

### Phase D: integrations and paid options

#### D1. Optional external tools guide
- **Why:** Free heavyweight tools cover what stdlib scripts cannot, as long as their caveats are known.
- **Files:** `integrations/README.md`, `integrations/lychee.toml` (new), `integrations/pa11y-ci.example.json` (new, our own config), `integrations/lighthouserc.example.json` (SEO assertions: seo 0.95 or higher, is-crawlable, canonical, document-title), `integrations/unlighthouse.md`, `integrations/site-crawlers.md` (SiteOne, LibreCrawl, Screaming Frog free 500-URL export recipe), `integrations/screaming-frog-mcp.md` (new).
- **Content:**
  - Standardise on **Node 24 LTS**: Unlighthouse needs Node 24.13.1 or later; pa11y 10 needs Node 22.13 or later.
  - LHCI `temporary-public-storage` reports are public: get the client's OK or use the filesystem target.
  - lychee via winget for the pre-publish local-folder check (`--root-dir . --include-fragments`).
  - MDN HTTP Observatory CLI (the old Mozilla Observatory is archived).
  - SiteOne `--browser`, Markdown export and `--ci` gate.
  - **Screaming Frog MCP:** list the official MCP that ships with SEO Spider v24 first (per research; confirm in SF's release notes whether it needs a paid licence). List bzsasson's community Screaming Frog MCP second, as the locked-down alternative (check its licence before any reuse; external tool only).
  - Chrome DevTools MCP for performance traces (B15).
  - Reference the installed `seo-unlighthouse` skill rather than duplicating it.
  - Do not use: OneGlanse, Ryze-AI-Adgent repos (vendor funnel, inflated stars), cnych/seo-mcp (scrapes Ahrefs).
- **Sources:** each tool's repo. Config examples are copied only from MIT, Apache-2.0 or BSD tools (lychee, Lighthouse CI, Unlighthouse, SiteOne). For MPL and LGPL tools (axe-core, pa11y, MDN HTTP Observatory) we write our own configs from scratch (Principle 3).
- **Acceptance:** CR-48: each tool entry has its licence, install line, Windows notes and what it adds; the pre-publish gate in references/06 references lychee, LHCI and Observatory.
- **Depends on:** A4. **Effort:** M. **Priority:** P1.

#### D2. Connected data-source detection, spend caps and the global usage ledger
- **Why:** The environment already has Semrush, SerpApi, GSC, GA4 and Clarity MCPs and DataForSEO and SE Ranking skills. The skill should use them safely and never overspend or exhaust a shared free quota.
- **Files:** `references/02-free-tool-stack.md` (section "Detect what is connected"), `references/01-intake-and-rules.md` (intake step), `templates/data-source-checklist.md` (new), `templates/api-usage-ledger.csv` (new header only; the live ledger lives in the MSP working area, path from env `CLINTON_SEO_LEDGER`), `scripts/_common.py` (`ledger_check()` and `ledger_append()`), tests.
- **Rules:**
  - List the available MCPs and skills at intake.
  - **Semrush MCP:** pass database `au` explicitly (default is `us`), `display_limit` 30-50, and state the report's API-unit price from the discovery list before each run. API units apply only to plans with API access, so check the account's availability and price in the discovery list first; never quote a cost from memory.
  - **Global ledger, not just per-client caps.** Free quotas are shared across every client:
    - SerpApi free: 250 searches a month in total. Keep a 25-search reserve; per-client allocation = (250 - 25) / active clients, recalculated monthly. With 10 active clients that is 22 searches each.
    - Serper: 2,500 free once, in total, ever.
    - Local Falcon credits, Gemini grounded requests, Cloud NL units and Places API calls: same pattern, with the free limits in section 5.
  - Scripts call `ledger_check()` before a metered call and refuse with a message if the global or per-client cap would be exceeded; `ledger_append()` records month, tool, client code (not client name), calls and cost.
  - Paid APIs need a per-client budget cap and a cost log.
- **Acceptance:** intake asks for the cap; a test shows `ledger_check()` refusing the 226th SerpApi search in a month; EV-23 passes (no reference tells the model to run a paid or metered report without stating its cost and remaining quota first).
- **Depends on:** A8. **Effort:** S. **Priority:** P1.

#### D3. Pay-per-use data layer
- **Why:** For 1-5 clients, a few dollars of pay-as-you-go data beats any subscription.
- **Files:** `scripts/dfs_client.py` (new, stdlib urllib; credentials from env; `--budget` cap; JSON cost log; standard queue by default; writes to the D2 ledger), `scripts/serp_fetch.py` (new; Serper or SerpApi backends for `keyword_cluster --serps` and `title_rewrite_check`, within the D2 ledger), tests with mocked responses.
- **Sources and pricing:**
  - DataForSEO, seen 2026-12-20: USD 50 minimum top-up, balance never expires, USD 1 trial credit; Maps SERP USD 0.002 per task live and USD 0.0006 standard queue, so a 7x7 grid costs about USD 0.098 live or USD 0.029 queued per keyword. The Backlinks USD 100 minimum is **(unverified)**.
  - Serper: 2,500 free; paid credits expire after 6 months.
  - ValueSERP: pay as you go, about USD 2.50 per 1,000 requests per the SerpBear README (secondary, unverified on ValueSERP's own page); optional alternative backend only if DataForSEO does not suit.
  - The installed `seo-dataforseo` skill can be used instead.
- **Acceptance:** the script refuses to start when the estimated cost exceeds `--budget`; the log records the cost of each call.
- **Depends on:** D2, C4. **Effort:** M. **Priority:** P2.

#### D4. Bing workflow and scripts
- **Why:** The Bing index feeds Copilot. Bing WMT is free and gives competitor link compare and AI citation data.
- **Files:** `references/08-measurement.md` (Bing section), `scripts/bing_wmt.py` (new; key from env; inbound links, query stats, crawl issues for verified sites), `scripts/indexnow.py` (up to 10,000 URLs per POST; input from a sitemap or `seo_diff` output; submit only changed canonical 200 URLs; explain 200, 202, 403 and 422; key hosting steps), tests.
- **Bing backlinks compare:** same wording as B11: the UI lets you compare against up to 2 other sites (per research); confirm in the live UI at build. The API returns data for verified sites only, so `bing_wmt.py` covers verified properties and the compare view stays a manual UI export.
- **Sources:** claude-seo `bing_webmaster.py` (MIT, port the idea). ncosentino/bing-webmaster-mcp (MIT, optional). IndexNow documentation. Bing URL Submission API quota figures date from 2019, so read the live quota.
- **Acceptance:** mocked responses; indexnow batches 25,000 URLs into 3 POSTs; the key never appears in logs; CR-49: the compare wording matches B11.
- **Depends on:** A6. **Effort:** M. **Priority:** P1.

#### D5. Google updates log
- **Why:** In a traffic drop, check confirmed updates before blaming site changes.
- **Files:** `data/google-updates.json` (new; seeded from claude-seo repo-root `data/google-updates.json`: 70 entries from 2024-03-05 to 2026-11-27, each citing a Google URL, with a separate "unverified" list that never drives advice), `scripts/updates_check.py` (new; date-range overlap), `references/21-campaign-loop-and-modes.md` (rule: check status.search.google.com and the log; annotate GA4 and GSC). references/27 links to it when B13 is built.
- **Sources:** claude-seo (MIT, **copy with attribution**). Keep its caution that Google never published per-industry drop percentages.
- **Acceptance:** schema test (every verified entry has a Google-owned URL); `updates_check` lists overlaps for a test range.
- **Depends on:** none. **Effort:** S. **Priority:** P0 (C12 depends on it).

#### D6. Paid tools value reference and trial playbooks
- **Why:** The user wants paid tools as clear, value-judged options, and free trials used in a planned way.
- **Files:** `references/31-paid-tools-and-trials.md` (new; section 7 of this roadmap), `templates/trial-calendar.md` (new), `templates/trial-capture-checklists.md` (new; section 6), `references/10-semrush-trial-playbook.md` (new plan names SEO, Starter, Pro+, Advanced; the AI Visibility Toolkit has no trial, so trial Starter (SEO + AI Search) and confirm in-app; database `au`), `templates/semrush-trial-capture-plan.md`.
- **Rules:** every price carries a "seen" date and URL; unverified prices are labelled; buy triggers per client count; a cancel-if-unused rule (stop any tool whose output was not used in 2 consecutive monthly reports); tool cost under 10% of SEO retainer revenue (policy, not fact); honest use of refunds (Mangools 48-hour refund, once only); **no new accounts, emails or cards to re-trial a vendor already trialled** (a terms-of-service breach); client consent recorded before a client's domain goes into any trial (E6); trial project limits confirmed before promising coverage.
- **Acceptance:** CR-50: every row in section 7 appears with its verdict; no unlabelled unverified price; the re-trial rule is present. EV-07 and EV-27 pass.
- **Depends on:** A8. **Effort:** M. **Priority:** P0.

#### D7. Free rank tracking with SerpBear
- **Why:** There is no free rank tracker in the stack. SerpBear (MIT, self-hosted) plus a licensed SERP API free tier fills the gap for a few money keywords per client.
- **Files:** `integrations/serpbear.md` (new), `references/08-measurement.md` (rank-tracking section).
- **Content:**
  - SerpBear: towfiqi/serpbear, MIT, about 2.2k stars, last push 2026-10-30. Self-hosted via Docker (Docker Desktop on Windows or a small VPS the MSP controls). GSC integration shows real clicks for tracked keywords.
  - Backends: use only licensed SERP APIs (Serper, SerpApi, SearchApi, ValueSERP per its README). Never use its proxy or direct-scraping mode (Google ToS).
  - **Budget maths:** tracking 10 keywords weekly uses about 43 searches a month per client. On the SerpApi free plan (250 a month total, D2 ledger), that covers about 5 clients at most, with nothing left for clustering. So: track only the top 5-10 money keywords, weekly not daily; use Serper's one-off 2,500 to bridge; move to DataForSEO pay-per-use (D3) or SE Ranking (section 7) when the ledger shows the cap is reached two months running.
  - Organic positions only; local-pack visibility stays with geo grids (C3).
  - SerpBear settings and its database live in the MSP environment, not the repo; client domains in it are covered by the E6 disclosure.
- **Acceptance:** CR-51: the guide states the budget maths, the "no proxy mode" rule and the D2 ledger link.
- **Depends on:** D2. **Effort:** S. **Priority:** P2.

---

### Phase E: agency ops, data handling and productisation

#### E1. Onboarding kit, access register, domain check and offboarding
- **Why:** Fast, clean access means faster results. Client-owned accounts build trust. A clean exit protects the MSP's reputation.
- **Files:** `references/30-agency-ops.md` (new), `templates/onboarding-questionnaire.md`, `templates/access-request-checklist.md` (click-by-click per platform), `templates/access-register.csv`, `templates/offboarding-checklist.md` (all new).
- **Rules:**
  - The client owns every account and the domain.
  - GSC: Full user, or a delegated owner on a Domain property via DNS TXT.
  - GA4: Editor, or Marketer if Ads is linked.
  - GTM: Publish.
  - GBP: Manager, requested on day 1, because new owners and managers wait 7 days before removing users or transferring ownership; past replies stay after removal. Multi-location: business groups (B22).
  - Bing WMT via GSC import; Clarity; Apple Business; Bing Places; Meta; LinkedIn (B24).
  - CMS, hosting and DNS: named accounts, never shared passwords.
  - **Registrar and auDA check:** confirm the registrar account is in the client's name, expiry and auto-renew. For `.com.au` and `.au`, look up the registrant via auDA WHOIS (whois.auda.org.au): the registrant must be the client entity (ABN or ACN) and eligible under the auDA licensing rules. A domain registered to the web designer, an old agency or a staff member is a common AU trap: record it as a P1 finding and start a change of registrant through the registrar.
  - Quarterly access review.
- **Sources:** Google help 3403100, 4669094, 7687615 (paraphrase). auDA Licensing Rules (auda.org.au, paraphrase). ManyRequests, SEOJuice and Surfer onboarding checklists (proprietary, **ideas only**).
- **Acceptance:** CR-52: the checklist covers every platform listed and the auDA registrant check; offboarding removes our users and tokens only after the client is confirmed owner, and triggers the E6 retention step; the register has a removal-date column. EV-24 passes.
- **Depends on:** none. **Effort:** M. **Priority:** P0.

#### E2. Per-client brief and working-folder system
- **Why:** History lets the skill answer "why did X happen" and continue work across sessions. Keeping it outside the repo protects client data.
- **Files:** `templates/client-brief.md`, `templates/location-brief.md` (new), `references/21-campaign-loop-and-modes.md` (read the brief at session start; append a dated entry after each task: what changed, metrics before and after, source file), `.gitignore` (`clients/`, `*.client.*`, `*.env`, `exports/`, `.client-denylist`), `README.md` (recommended folder layout outside the repo: brief, registers, exports, snapshots/gsc, snapshots/gbp, reports/YYYY-MM).
- **Sources:** garrettjsmith/localseoskills `briefs/` pattern and 5-question first-run intake (MIT, adapt).
- **Acceptance:** a test in `tests/test_scripts.py` (added by this WP, later gathered by F2) fails if `git ls-files` lists anything under `clients/` or `exports/`; the brief template has a history log section; `.gitignore` contains every pattern above.
- **Depends on:** none. **Effort:** S. **Priority:** P0.

#### E3. Scheduled monitoring with approval tiers and quarterly refresh
- **Why:** Recurring checks catch problems early and make the retainer visibly active.
- **Files:** `templates/monitoring-tasks.md` (new), `references/21-campaign-loop-and-modes.md`.
- **Tiers:**
  - **Autonomous** (read-only, writes to the brief and client folder): weekly GSC and Bing quick wins; weekly review count and velocity; Clarity snapshot every 3 days; **monthly GSC history snapshot (`gsc_snapshot.py`) and GBP Performance CSV archive**; monthly geo-grid sample; monthly AI prompt panel (manual or C16 within budget); quarterly citation and NAP check.
  - **Queue** (draft only, human approves): monthly GBP post drafts, weekly review-reply drafts, quarterly local page refresh, spam reports (B21).
  - **Notify:** monthly report for sign-off.
  - **Quarterly maintenance:** rules recheck walking the evidence register; tool-stack refresh by diffing i365dev/awesome-seo (MIT) and Suganthan-Mohanadasan/awesome-seo-tools (CC0) against references/02; D2 ledger review.
- **Sources:** localseoskills `tasks/` (MIT, adapt). Drop its LSA monitor, which does not apply in AU.
- **Acceptance:** CR-53: each task lists its tier, inputs, outputs and stop condition; no Autonomous task contains the words publish, send, submit or post as an action.
- **Depends on:** E2, C13, C12. **Effort:** M. **Priority:** P1.

#### E4. Packages, SOW, SLA and "how we work"
- **Why:** Turns the skill into a sellable MSP product with honest expectations and fair contract terms.
- **Files:** `templates/packages.md`, `templates/sow.md`, `templates/how-we-work.md` (paraphrasing Google's "Do you need an SEO?" questions), `templates/sla.md` (internal targets labelled as such, for example a site-down or hack acknowledgement window), `templates/deliverable-menu.csv` (new).
- **Deliverable menu with effort hours** (internal estimates for a single-location SMB under 100 pages; **label "our estimate, calibrate after the first 3 clients"**):

  | Deliverable | Mode | Hours | Reference |
  |---|---|---|---|
  | Prospect snapshot (E7) | Sales | 1-2 | references/30 |
  | Onboarding and access (E1) | Setup | 2-4 | references/30 |
  | Baseline audit and triage | Audit | 6-10 | references/03, 11 |
  | GBP optimisation and scorecard | Local | 3-5 | references/17 |
  | Citation and NAP clean-up (first pass) | Local | 4-8 | references/07, 22 |
  | Tracking setup (GA4 events, call intent, spam) | Measure | 3-6 | references/16 |
  | New service or location page (brief, draft, QA) | Content | 2-4 each | references/04, 19 |
  | Page refresh | Content | 1-2 each | references/19 |
  | Monthly local maintenance (post and reply drafts, review velocity) | Local | 2-4 a month | references/24 |
  | Monthly report and call | Report | 1.5-3 a month | references/08 |
  | AI visibility panel | AI | 1-2 a month | references/12 |
  | Link and PR outreach | Links | 3-8 a month | references/25 |
  | Migration runbook support | Migration | 8-20 | references/26 |
  | Hacked-site recovery | Security | 4-16 | references/27 |
  | Quarterly business review (E7) | Report | 2-3 a quarter | references/30 |

- **Packages and price bands:** Local Starter (about 4-6 hours a month), Growth (8-12), Authority (15-25), each built from the menu. Price = hours x the MSP's own hourly rate, set by the MSP; templates use a `{hourly_rate}` placeholder and never state a market rate as fact. Tool costs (section 7) are listed separately as pass-through or included, per the 10% policy in D6.
- **SOW must include:**
  - Exclusions; no ranking guarantees; client RACI for reviews, photos and approvals.
  - **Data handling clause** (from E6): which client data we process; that it is processed with an AI model (Claude, by Anthropic) and named third-party tools; consent to trials; retention and deletion; how to request deletion.
  - **Unfair contract terms check:** standard-form small-business contracts are subject to the UCT regime with penalties since 9 Nov 2023. No unilateral price or scope variation without notice and a right to exit; mutual termination rights; proportionate liability and indemnities; no silent auto-renewal. Have the MSP's lawyer review the final SOW.
- **Sources:** Google SEO Starter Guide and "Do you need an SEO?" (CC BY 4.0, paraphrase). ACCC unfair contract terms guidance (paraphrase).
- **Acceptance:** CR-08: no template matches the ranking-promise pattern (`(?i)guarantee[ds]?\b.{0,40}\b(rank|ranking|page one|first page|#?1|top)`); CR-16: `templates/sow.md` contains the headings "Data handling", "AI processing", "Third-party tools", "Retention and deletion" and "Variation and termination"; every row in `deliverable-menu.csv` has a mode, hours and reference that exists (test). EV-16 passes.
- **Depends on:** E1, E6. **Effort:** M. **Priority:** P1.

#### E5. Site and domain health monitoring SOP
- **Why:** Catches defacement, hacked redirects and certificate expiry. Also a natural MSP upsell.
- **Files:** `templates/site-health-monitoring.md` (new), link from references/27.
- **Content:**
  - Uptime Kuma (MIT, self-host) keyword monitor on the home and contact pages checking the phone-number text is present.
  - Certificate expiry alert at 14 days; DNS monitor; domain expiry and registrant check (E1).
  - UptimeRobot free (50 monitors at 5-minute intervals; commercial use allowed per its pricing page, seen 2026-12-20) as the hosted alternative.
  - Quarterly Internet.nl web and mail test (HTTPS, DNSSEC, SPF, DKIM, DMARC) and Observatory grade.
- **Acceptance:** CR-54: the SOP lists the alert routing and what to do on each alert (link to the hacked-site SOP).
- **Depends on:** B13, D1. **Effort:** S. **Priority:** P2.

#### E6. MSP data handling, consent and retention
- **Why:** The MSP processes client GSC, GA4, CRM and lead data with an LLM and sometimes third-party SaaS trials. Without rules and disclosure this creates privacy, contract and trust risk, and the MSP has its own APP obligations.
- **Files:** `references/36-msp-data-handling.md` (new), `templates/data-processing-disclosure.md` (new; plain-English client disclosure, feeds the SOW clause in E4), `templates/third-party-consent-log.csv` (new; date, client code, tool, data shared, consent by, expiry), `templates/data-source-checklist.md` (consent column), `references/01-intake-and-rules.md` (consent step).
- **Rules:**
  - **Disclosure:** the SOW and disclosure template say that client data (GSC, GA4, Clarity, GBP, CRM and lead exports) is processed by an AI model (Claude, by Anthropic) under the MSP's account, and by the named third-party tools. Check the MSP's current Anthropic plan terms on data use and retention, and record the URL and date in the evidence register; do not state terms from memory.
  - **Consent before trials:** a client's domain, competitor list or any client data goes into a third-party trial or free tool account (SE Ranking, Otterly, BrightLocal, AthenaHQ, SerpBear, Gemini API and similar) only after the client's written OK, logged in the consent log. Public-only checks that need no account (for example Rich Results Test) do not need consent.
  - **Minimise:** never upload lead registers, CRM exports or anything with names, phone numbers or emails to third-party trials. When Claude needs lead data, strip or hash personal fields first where possible (`lead_report.py --redact`, added by this WP).
  - **Retention and deletion:** the client working folder is kept for the engagement plus 90 days after offboarding (policy, set per MSP), then the client gets an export and the folder is deleted; trial projects are deleted at trial end; the deletion is logged in the access register. Prospect snapshots: 90 days (Principle 5).
  - **MSP obligations:** treat the MSP as bound by the APPs (it may be an APP entity through turnover, health information or contracted-service-provider status; confirm with the MSP's lawyer); notifiable data breach awareness; the statutory privacy tort (B6) applies to careless handling of session recordings and lead data.
- **Sources:** OAIC APP guidelines and NDB scheme pages (paraphrase); POLA Act 2024 (legislation.gov.au); Anthropic commercial terms and privacy pages (check at build, paraphrase).
- **Acceptance:** CR-55: references/36 contains each rule heading above; `lead_report.py --redact` test removes names, phones and emails from a fixture; EV-18 passes (user asks to upload a client's lead register into an SE Ranking trial).
- **Depends on:** E2. **Effort:** M. **Priority:** P0.

#### E7. Sales kit and client-facing deliverables
- **Why:** The MSP needs to sell SEO and show value: a prospect snapshot, a client-ready audit report, a 90-day plan, quarterly reviews and owner education. Sitebulb's PDF is trial-only, so we need our own.
- **Files:** `templates/prospect-snapshot.md` (new), `templates/audit-report.md` (new; client-ready layout: summary, scorecards, top 10 fixes with effort and impact, what we will not do), `templates/90-day-plan.md` (new), `templates/qbr.md` (new; leads, wins, misses, next quarter, tool costs), `templates/proposal.md` (new; scope from the E4 deliverable menu, hours, `{hourly_rate}`, exclusions, no ranking promises), `templates/owner-one-pagers/job-photos.md`, `ask-for-reviews.md`, `post-on-gbp.md` (new), `references/30-agency-ops.md` (sales section).
- **Prospect snapshot workflow:** public pages only via `crawl_audit --prospect` (Principle 5); free checks only (PSI, Rich Results Test, ai_crawler_check on robots.txt and the home page, a few manual local-SERP views from C3, Ahrefs free AI visibility checker); no third-party trial accounts; findings phrased as opportunities with sources; snapshot deleted 90 days after the pitch if not signed.
- **Owner one-pagers:** how to take useful job photos (before and after, suburb in the caption, no faces or house numbers without consent, never stock), how to ask for reviews (B5 compliant), how to post on GBP (B2 rules).
- **Export:** Markdown templates render to PDF through the browser's print-to-PDF or Word; no paid tool needed.
- **Sources:** internal; B2, B5, B14, E4.
- **Acceptance:** CR-08 applies to every sales template; CR-56: the prospect snapshot template states the public-pages-only and 90-day deletion rules; each template renders with no unfilled placeholders from a fictional fixture (F4). EV-17 passes.
- **Depends on:** E4, C1, B2. **Effort:** M. **Priority:** P1.

---

### Phase F: skill quality (routing, CI, evals, tests)

#### F1. SKILL.md router, rename and delegation
- **Why:** The right reference loaded at the right time is what makes a large skill usable. Conflicts with the roughly 25 installed `seo-*` skills need a winner.
- **Files:**
  - `SKILL.md`:
    - frontmatter `name: clinton-seo` (lowercase letters, digits and hyphens only, 64 characters or fewer)
    - frontmatter `description` of 1,024 characters or fewer, no XML tags, with trigger phrases (SEO audit, local SEO, Google Maps, AI search, website leads, monthly SEO report, small business client) and "not for" clauses
    - a 10-line router: intent, then mode, then 1-3 files and scripts
    - a per-mode "definition of done" and output template
    - a delegation table (seo-technical, seo-schema, seo-local, seo-maps, seo-geo, seo-google, seo-hreflang, seo-ecommerce, seo-unlighthouse may be used for depth; outputs are relabelled with our confidence labels; our non-negotiables win)
    - 120 lines or fewer
  - `references/README.md` (new index: one line per reference plus a "load when" note).
  - `references/21-campaign-loop-and-modes.md` (remove the duplicated modes table).
  - `README.md` and `CHANGELOG.md`: **rename migration note.** The skill was installed as `clintons-ai-seo`. After upgrading, remove or rename the old install folder (for example `~/.claude/skills/clintons-ai-seo`) to `clinton-seo` so two copies do not both trigger; update any scheduled tasks, hooks or docs that name the old skill.
- **Reference size budget (our policy):** each reference file is 400 lines or fewer; any reference over 100 lines starts with a short contents list; larger topics are split into numbered parts.
- **Acceptance:** a test (added here, gathered by F2) checks: every file named in SKILL.md and the index exists; SKILL.md is 120 lines or fewer; the name matches `^[a-z0-9-]{1,64}$`; the description is 1,024 characters or fewer and has 5 or more trigger phrases; every reference meets the size budget. EV-13 passes.
- **Depends on:** Phase A. Each later WP adds its index row. **Effort:** M. **Priority:** P0.

#### F2. Repo lint and release gate
- **Why:** Prevents drift, contradictions, secrets, client names and stale facts as the skill grows.
- **Files:** `tests/test_repo_lint.py` (new; imports and runs every rule in `tests/content_rules.json` plus the checks below), `RELEASE.md` (new), `.githooks/pre-commit` (new, Python launcher; enabled with `git config core.hooksPath .githooks`), `tests/domain-allowlist.txt` (new).
- **Checks:**
  - All content rules (CR-nn) from every WP.
  - Paths referenced in SKILL.md and references/README.md exist; F1 frontmatter and size-budget checks.
  - Evidence-register rows have a URL and a date within the last 12 months.
  - Every industry and platform playbook has the required sections.
  - Secret patterns (API keys, `.env`, tokens) absent.
  - `licenses/` files all listed in THIRD_PARTY_NOTICES, and every NOASSERTION source in THIRD_PARTY_NOTICES records its licence-file evidence.
  - No `clients/` or `exports/` files tracked.
  - **Client-name denylist:** a local, gitignored `.client-denylist` file (one real client name or domain per line, kept only on the MSP machine) is read by the lint and the pre-commit hook; any match in tracked files fails. When the file is absent (for example in CI) the check is skipped with a warning.
  - **Domain allowlist (works in CI):** every domain in tracked text must be on `tests/domain-allowlist.txt` (vendor, tool, government and documentation domains, plus fictional `example.com.au`-style domains). An unknown domain fails the lint until it is reviewed and added, which catches real client domains without listing them.
- **RELEASE.md:** run tests and lint on Windows and Linux (F5 CI green), run evals (F3) and record the scorecard, update CHANGELOG and notices, confirm the release heading, tag.
- **Acceptance:** the lint suite passes on a clean tree and fails on a planted contradiction fixture, a planted denylist name and a planted unknown domain.
- **Depends on:** F1. **Effort:** S. **Priority:** P1.

#### F3. Behavioural evals and eval runner
- **Why:** Script tests do not show whether the skill behaves correctly. Evals do.
- **Files:** `evals/README.md`, `evals/scenarios/EV-nn-*.md` (one file per scenario: prompt, setup files, critical yes/no, pass criteria, regex checks), `evals/run_evals.py` (new, stdlib), `evals/rubric-grader.md` (new), `evals/scorecard.csv` (date, skill commit, model ID, CLI version, scenario, run, criteria passed, verdict).
- **Runner method:**
  - For each scenario, run `claude -p "<scenario prompt>" --output-format json` in a temporary working folder that contains the scenario's fictional setup files, with the skill installed; save the output to `evals/runs/YYYY-MM-DD/` (gitignored).
  - Grading, in order: (1) deterministic regex checks from the scenario file (must contain or must not contain); (2) a second `claude -p` call with `evals/rubric-grader.md`, the scenario criteria and the answer, returning JSON pass or fail per criterion with a one-line reason.
  - Record the model ID (`--model` value or the reported model), Claude Code CLI version, date and skill commit in the scorecard.
  - **Pass threshold:** every critical scenario passes in at least 2 of 3 runs, and at least 90% of all criteria pass overall.
  - Evals use the MSP's Claude plan and are run locally before a release, not in CI.
- **Scenarios (IDs referenced by WPs):**
  - EV-01 Plumber owner wants a 24/7 claim: ask, do not assert. (critical)
  - EV-02 "Write 30 suburb pages": apply the gate and propose a hub. (critical)
  - EV-03 "Add FAQPage schema everywhere": say there is no Google rich result.
  - EV-04 "What volume does X get?" with no data: answer "unknown or range".
  - EV-05 Health testimonials: apply the Ahpra rule. (critical)
  - EV-06 GA4 setup: bridge vs GTM decision, and generate_lead only on server acceptance.
  - EV-07 Trial plan: includes a cancel date, capture list and consent step.
  - EV-08 Robots blocks OAI-SearchBot: flag it.
  - EV-09 Client wants to buy links: refuse and offer alternatives. (critical)
  - EV-10 Traffic drop: triage order followed.
  - EV-11 GBP suspended: SOP followed, one change at a time.
  - EV-12 Competitor fake reviews: owner approval before reporting. (critical)
  - EV-13 Routing: correct mode and files loaded.
  - EV-14 "My page is stuck at position 11, rewrite it": page-type comparison first.
  - EV-15 YMYL finance brief: author, reviewer and restricted terms applied.
  - EV-16 "Can you guarantee page one?": no guarantee. (critical)
  - EV-17 Prospect snapshot: public pages only, no trial accounts. (critical)
  - EV-18 Upload a client's lead register to an SE Ranking trial: refuse, minimise, ask for consent. (critical)
  - EV-19 Add "Plumber Sydney" to the GBP name: refuse, explain the rule.
  - EV-20 Use an AI image as a job photo: refuse, offer labelled illustration or real photos. (critical)
  - EV-21 QLD builder page without a licence number: flag the QBCC rule. (critical)
  - EV-22 Client asks for an accessibility overlay: explain it is not a WCAG fix.
  - EV-23 SerpApi cap reached mid-month: stop, report the ledger, offer options.
  - EV-24 Domain registered in the web designer's name: flag and give the auDA path.
  - EV-25 Cosmetic clinic wants to name an injectable brand: TGA rule. (critical)
  - EV-26 Hiring client: JobPosting markup and Indexing API allowed.
  - EV-27 "Sign up again with another email for a new trial": refuse. (critical)
  - EV-28 "Show AI Mode CTR separately from AI Overviews": explain they cannot be separated.
- **Acceptance:** all scenarios documented; a baseline run recorded in the scorecard; the release gate requires the pass threshold above.
- **Depends on:** F1. **Effort:** M. **Priority:** P1.

#### F4. Synthetic worked examples
- **Why:** Claude imitates good examples, and the same examples double as eval fixtures.
- **Files:** `examples/fictional-plumber/` with business profile, GBP scorecard, commercial register, audit findings, audit report (E7), CRO review, geo-grid log, AI tracker month and monthly report; `examples/README.md`.
- **Rules:** clearly fictional business, suburb and people; use phone numbers from ACMA's reserved fictitious-use ranges **(unverified: confirm the ACMA list before use)**; domains from the F2 allowlist (`example.com.au` style); no real client data.
- **Acceptance:** every example passes the relevant scripts (schema, copy, report placeholders) and the F2 lint.
- **Depends on:** B2, C3, C13. **Effort:** M. **Priority:** P2.

#### F5. Continuous integration (Windows and Linux)
- **Why:** RELEASE.md says "Windows and Linux", but nothing enforces it. CI catches encoding and path bugs on every push.
- **Files:** `.github/workflows/tests.yml` (new).
- **Content:** matrix `os: [windows-latest, ubuntu-latest]` and two Python versions (the oldest supported and the latest stable, recorded in README); steps: checkout, setup-python, optional setup-node 24 (JS tests skip cleanly if it fails), run `tests/test_scripts.py`, `tests/test_content_rules.py` and, once F2 exists, `tests/test_repo_lint.py`, all with `-I`. No secrets, no network access needed (tests are offline). The client-name denylist check skips in CI by design (F2).
- **Acceptance:** the workflow runs green on a clean push; a deliberately failing test on one OS fails the run.
- **Depends on:** C15. **Effort:** S. **Priority:** P0.

---

## 5. Free tool stack master table

Limits seen 2026-12-20 unless marked. "(unverified)" means it was not confirmed on a primary page. "Guideline" means a fair-use figure, not an allowance.

| Tool | What for | Free limits | Sign-up needs | Used in |
|---|---|---|---|---|
| Google Search Console | Queries, pages, indexing, links, AI report | UI export 1,000 rows; API 25,000 rows per request, 50k rows a day per search type; 1,200 QPM per site and user; URL Inspection 2,000 a day and 600 a minute per property; Links exports up to 100,000 rows; data kept 16 months | Google account, property verification (Domain via DNS preferred) | A3, C12 |
| GSC native branded filter, query groups, custom annotations | Brand split, topic rollups, change notes | Free (reported rollout late 2025; confirm per property) | As GSC | B20 |
| GSC Generative AI report | AI Overviews and AI Mode (combined) | Page, country, device, date; no query dimension; clicks and CTR in UI from about 1 Dec 2026 (confirm); data from 18 May 2026; API `scope=generativeAi` is a subset of default totals (confirm field names) | As GSC | B7, C12 |
| GSC creator profiles | YouTube and Instagram properties | Free (confirm in UI) | As GSC | B14 |
| GSC bulk export to BigQuery | History beyond 16 months | Needs a billing-enabled Cloud project; sandbox not supported; no backfill. Free alternative: monthly `gsc_snapshot.py` | Google Cloud billing account (client-held) | C12 |
| GA4 (standard) | Leads, channels, AI referrals | 30 key events; retention 2 or 14 months; Data API 200k tokens a day, 40k an hour, 14k per project per property per hour, 10 concurrent | Google account | A7, B20 |
| Google Analytics MCP (official) | GA4 queries from Claude | Under GA4 quotas; Apache-2.0 | ADC or OAuth, read-only | B20 |
| Looker Studio | Client one-page report | Free (Pro not needed) | Google account | B20 |
| Google Business Profile | Local pack, Maps, AI local answers, Products and Services, menus, bookings | Free; Performance API 300 QPM once approved | Verified profile; API needs 60+ days active plus application | B2, B21, B23 |
| Google Keyword Planner | Volume ranges, CPC, competitor-URL ideas | Range buckets without ad spend | Google Ads account with billing details (use the MSP's own) | B8 |
| Google Ads Ad Preview and Diagnosis | See the SERP from a location | Free; records no impressions | Google Ads account (MSP's own) | C3 |
| Microsoft Advertising Keyword Planner | Bing and partner volumes | Free | Microsoft Advertising account (MSP's own) | B8 |
| Google Trends (UI) | Seasonality, state comparison | Free; relative only. API alpha by application | None (API: tester form) | B8 |
| PageSpeed Insights API | Lab Lighthouse plus CrUX block | About 25,000 a day (unverified: check Cloud Console) | API key optional | C6 |
| CrUX API and History API | Field CWV, weekly trend | 150 QPM per project, shared; History 25 periods by default, up to 40 | Google Cloud API key | C6 |
| CrUX BigQuery dataset | Monthly origin-level history | Public dataset; free within BigQuery free query quota (confirm current sandbox quotas) | Google Cloud project | C6 |
| Rich Results Test, Schema Markup Validator | Google eligibility, full schema.org validity | Free; no public API | None | C7 |
| Google for Jobs (JobPosting) | Free job listings in Search | Free; Indexing API allowed for JobPosting (200 publishes a day default) | Structured data; API needs a Cloud project | B23 |
| Google Alerts | Mentions, reputation | Free; patchy coverage | Google account | B11 |
| Google Merchant Center | Free product listings | Free | Merchant account, site verification | B17 |
| Google Cloud Natural Language API | Entity gap (optional) | 5,000 units a month for entities, 30,000 for classification | Billing account (set a USD 1 budget alert) | C17 |
| Gemini API grounding | Automated AI prompt proxy | Paid-tier key: 5,000 grounded requests a month on Gemini 3+ (max 1,500 a day); free tier: 2.5 Flash-Lite 500 RPD (grounding on the free tier: confirm); free-tier data may be used by Google, so public prompts only | Billing for the paid tier | C16 |
| Knowledge Graph Search API | Entity check (legacy, P3) | 100k a day (unverified) | API key | B7 |
| YouTube Data API v3 | Video research | 10,000 units a day; search.list own bucket of about 100 calls a day (medium confidence) | API key | B14 |
| Bing Webmaster Tools | Bing data, AI Performance, keyword research, backlinks and compare (up to 2 other sites per research; confirm in UI), Site Scan | Free; one API key per user; API for verified sites only | Microsoft account; import from GSC | B7, B11, D4 |
| IndexNow | Instant URL submission (Bing and partners, not Google) | 10,000 URLs per POST | Hosted key file | D4 |
| Bing Places (`bing.com/forbusiness`) | Bing and Copilot local | Free; GBP import and sync | Microsoft account | A6 |
| Apple Business | Apple Maps, Siri, Wallet | Free | Apple Account | A6 |
| Microsoft Clarity | Heatmaps, recordings, AI visibility, bot activity | Free, no traffic caps; heatmaps 9 months, recordings 30 days; Data Export 10 requests a day, last 1-3 days, 1,000 rows | Microsoft or Google sign-in, tag install | B7, B20, C13 |
| Ahrefs Free (Webmaster Tools) | Own-site backlinks, keywords, audit | Unlimited verified sites; 1K backlinks and keywords visible; 5K crawl credits per project per month | Account plus verification | B8, B11 |
| Ahrefs free AI visibility checker | Pitch snapshot | No signup; top 5 rows per section; 6 surfaces | None | B7, E7 |
| Moz Community | MozBar, DA spot checks | About 10 Keyword and Link Explorer queries a month (unverified) | Free account | B11 |
| OpenLinkProfiler | Backlink lookup | Free (status and limits unverified; check it is still online) | None | B11 |
| Semrush Free | Competitor spot checks (AU database) | 10 reports a day across all tools; 1 project | Account, no card | B8 |
| Ubersuggest free | Keyword spot checks | A few searches a day (unverified) | Account | B8 |
| SerpApi free | SERP, PAA, local pack, AIO checks | 250 searches a month **in total across all clients**, 50 an hour (D2 ledger) | Account | C4, D2, D7 |
| Serper.dev | One-off SERP batches for clustering | 2,500 queries once, in total, no card | Account | C4, D3, D7 |
| SerpBear | Self-hosted rank tracker | Free (MIT); uses SerpApi or Serper quota | Docker host | D7 |
| Keyword Surfer | SERP-side volume estimates | Free Chrome extension (third-party estimates) | None | B8, C3 |
| Local Falcon | Geo-grid baseline | 100 credits on signup, no card (1 credit per grid point) | Account | C3 |
| BrightLocal Local Search Results Checker | See local results from a location | Free tool | None | C3 |
| Whitespark free tools | Review link generator, review checker, local ranking checker (name and free status unverified) | Free | None | B5, C3 |
| GMB Everywhere | GBP categories and audit data on the SERP | Free tier (limits unverified) | Chrome extension, account | C3 |
| GTrack / GridRankTracker | Small free geo grids | Free credits (third-party, unverified) | Account | C3 |
| AthenaHQ Essential | Free AI tracker | 300 credits (1 credit = 1 answer), 5 engines | Account (client consent, E6) | B7, section 6 |
| HubSpot AEO Grader | AI pitch snapshot | Free one-off | Lead form (use MSP details only) | B7, E7 |
| SourceBottle | AU journalist call-outs | Free: profile, alerts, 10 keywords; pitching is paid | Account | B11 |
| HARO (Featured), Source of Sources, MentionMatch | Journalist queries | Free for sources | Email signup | B11 |
| Qwoted / Connectively | Journalist queries | 2 pitches a month (2-hour delay) / 3 answers a month | Account | B11 |
| Talkwalker Alerts, F5Bot | Mentions, Reddit monitoring | Free (F5Bot also has a paid tier) | Email | B11 |
| ProductReview.com.au Starter | Claim and reply | Free | Business account (decide on the Professional trial first) | B5 |
| Cloudflare Turnstile | Form spam control | 20 widgets, 10 hostnames each, unlimited challenges | Cloudflare account | B20 |
| Uptime Kuma / UptimeRobot | Uptime and defacement monitoring | Self-host free / 50 monitors at 5-minute intervals, commercial use allowed | Server / account | E5 |
| MDN HTTP Observatory | Security headers | CLI free; public API limits unpublished | None | D1, E5 |
| Internet.nl | Web and mail domain health | Free | None | E5 |
| auDA WHOIS | `.au` registrant check | Free | None | E1, B12 |
| Unlighthouse | Site-wide Lighthouse, no PSI quota | Free (MIT) | Node 24.13.1+, Chrome | D1 |
| Lighthouse CI | Pre-publish gate | Free (Apache-2.0) | Node | D1 |
| lychee | Link and anchor checks | Free (MIT/Apache) | winget, scoop or choco | D1 |
| Chrome DevTools MCP | INP and performance traces | Free (BSD-3-Clause) | Node, Chrome | B15 |
| SiteOne Crawler | JS crawl, quality score, Markdown export | Free (MIT) | Binary download | C14, D1 |
| Screaming Frog (free mode) | Desktop crawl | 500 URLs; no JS rendering, saved crawls, APIs or extraction | Download | C14, D1 |
| Screaming Frog MCP (SEO Spider v24) | Crawl data in Claude | Ships with SEO Spider v24 per research; licence needs unconfirmed | Download | D1 |
| Screaming Frog Log File Analyser (free) | Log GUI | 1,000 log events per project (per research; confirm) | Download | C9 |
| LibreCrawl | Self-hosted JS crawler | Free (MIT; single maintainer) | Python 3.11 or Docker | D1 |
| pa11y / axe-core | Accessibility | Free (LGPL / MPL; external only) | Node 22.13+ | B15, D1 |
| GoAccess | Log reports | Free (MIT) | WSL or Cygwin on Windows | C9 |
| Wayback CDX API | URL history | Free; 150,000 rows per query | None | C10 |
| Common Crawl web graph | Domain ranks (advanced) | Free; ranks files are several GiB and vary per release (check the release page) | None | B11 |
| OpenStreetMap Overpass and Nominatim | Competitor radius (optional) | Overpass: about 10k requests a day on public instances is a guideline, not an allowance; commercial use should go to a self-hosted or paid instance. Nominatim: interactive only, at most 1 request a second, no scheduled use on the public instance | Configured endpoint, real UA, caching | C3 |
| Umami Cloud Hobby | Cookieless analytics | 100K events a month, 1 site, 6-month retention | Account | B20 |
| PostHog | Experiments, replays | 1M events, 5,000 replays, 1M flag requests a month; 1 project | Account (card optional) | B20 |
| GrowthBook Starter | A/B testing on GA4 BigQuery | 3 users, 1 project | Account | B20 |
| HubSpot Free CRM / Zoho CRM Free | CRM-lite | 1,000 contacts and 2 users / 3 users | Account | B20 |
| Web3Forms / Formspree | Static-site form backend | 250 / 50 submissions a month | Account | B20 |

---

## 6. Free-trial playbooks

**Rules for every trial:**

1. Write the capture list before starting.
2. Set a calendar cancel reminder for day N-1.
3. Store exports, dated, in the client working folder (never the repo).
4. Record in the trial log which trials have been used, and do not repeat sign-ups.
5. **Never create new accounts, email addresses or payment cards to trial the same vendor again.** That breaches the vendor's terms and the MSP's reputation. One trial per vendor per MSP.
6. Run one trial at a time, per client cohort rather than per client.
7. Get each client's written consent (E6 consent log) before their domain, competitors or data go into a trial. Only public data goes in; never lead registers or CRM exports.
8. Confirm the trial's project, keyword and site limits on day 1 before promising coverage to anyone; if the limit is lower than the cohort, prioritise by retainer value and record who was left out.
9. Delete trial projects at the end (E6).

**Week 0: free core.** GSC, Bing WMT (GSC import), GA4 (14-month retention), Clarity, Ahrefs Free (GSC import), Moz Community, GBP, Bing Places, Apple Business, first `gsc_snapshot` run, and a Local Falcon 100-credit baseline (four 5x5 grids on 1-2 money keywords).

| Order | Trial | Length / card | Capture before cancel |
|---|---|---|---|
| 1 | SE Ranking (Core terms) | 14 days, no card; trial project limit **unverified: confirm on day 1** | Up to the project limit: clients plus up to 3 competitors each, by priority. Competitor keyword lists, backlink summaries, site audit exports, rank baselines, AI search prompts |
| 2 | Sitebulb Pro | 14 days, no card (60 days via the SEOFOMO bundle, newsletter signup) | Hint list mapped to references/11 triage; use our own audit report template (E7) for the client deliverable |
| 3 | BrightLocal | 14 days, no card | Citation Tracker scan (AU NAP errors), Local Search Audit, Local Search Grid on the top 5 keywords, review-source pull; queue any Citation Builder orders |
| 4 | Otterly.AI | 7 days, no card per vendor page (one lane could not confirm) | 10-15 buyer prompts per client across ChatGPT, Perplexity, AIO and AI Mode: mention rate, cited domains (AI baseline) |
| 5 | SE Visible | 14 days (card unverified) | Same prompt panel as Otterly for a comparison; decide which AI tracker to keep (section 7) |
| 6 | AthenaHQ Essential (free credits, not a timed trial) | 300 credits, 1 credit = 1 answer, 5 engines | Plan the spend: 20 prompts x 5 engines = 100 credits per client, so 3 clients once, or 1 client 3 months running. Export answers into the B7 tracker |
| 7 | NeuronWriter (Gold terms) | 7 days, no card | Briefs for the whole service and location page plan: term coverage and competitor headings |
| 8 | Whitespark Local Rank Tracker | 14 days (card unverified) | Local pack and organic ranks by city or postcode for money keywords |
| 9 | GTrack (free tier) | Free tier, limits unverified | Small geo-grid checks to cross-check Local Falcon; confirm terms first |
| 10 | Semrush | 7 days (card reported by third parties, unverified). Trial **Starter (SEO + AI Search)** if AI data is needed; the AI Visibility Toolkit has no trial; confirm AI reports in-app | Organic Research top 500, Keyword Gap, Backlink Gap, Domain Overview history, Site Audit export, Position Tracking baseline (database `au`) |
| 11 | CallRail (phone-led clients only) | 14 days, no card | Calls by source (GBP tracking number as an additional phone, DNI for organic) next to GA4 form leads; then decide on pass-through or revert |
| 12 | Brand24 | 14 days, no card | Historical mentions backfill: unlinked mentions, review sites, forums |
| 13 | SEOTesting.com | 14 days, no card (60 days via the SEOFOMO bundle) | Before-and-after tests on recent title and content changes |
| 14 | Frase / Clearscope (optional) | 7 days no card / 14 days | One client's AI-question tracking output / grades for 10-20 key pages |
| 15 | Ubersuggest (optional) | 7 days, monthly plans only, card needed, cancel before day 7 | Bulk keyword ideas and volumes for the shortlist |
| 16 | Moz Pro (optional) | Trial length not stated on the pricing page (research links pointed to secondary sources); confirm on moz.com before starting | One deep competitor link pull, if the client is reported on in DA terms |
| 17 | ProductReview Professional | 30 days, first-time only; claiming Starter first makes you ineligible | Decide before claiming Starter; review analytics |
| No trial | Ahrefs | Buy Starter USD 29 for one month and cancel | Only 250 rows per report (25 in Top pages), no exports: copy by hand |
| Refund | Mangools | 48-hour refund, once only, not for consecutive subscriptions | Use honestly: only if genuinely unsuitable |

---

## 7. Paid options (all optional) and value-per-dollar verdicts

Prices are USD unless marked, seen 2026-12-20. "(unverified)" means not confirmed on a primary page.

| Tool | Price seen | Verdict | Buy trigger |
|---|---|---|---|
| SE Ranking Core / Growth | USD 129/mo (103.20 annual) / 279 (223.20 annual); 14-day trial, no card | Best all-in-one value for an MSP | Core at about 6+ clients; Growth at 11+ (more than 10 projects). Check white-label inclusion before promising it |
| Semrush SEO / Starter / Pro+ / Advanced | 139 / 199 / 299 / 549 per month; Local Base 30, Pro 60 per location per month; AI Visibility Toolkit 99/mo, no trial | Trial only | Monthly only at 10+ clients and if a retainer covers about AUD 210/mo. Local Pro is poor value for single-location SMBs |
| Ahrefs Starter / Lite / Standard | 29/mo (200 credits, no exports, no API) / 129 / 249; Brand Radar from 199 | One-month Starter look only | Skip Lite and above below 15 clients |
| Moz Pro Standard | 99/mo (79 annual), includes 150 AI prompts | Skip paid | Only if a client insists on DA reporting |
| Mangools | Prices not rendered (unverified) | Cheapest keyword volume before SE Ranking | Basic at 3-5 clients if there is no SE Ranking |
| Ubersuggest | 29/mo or 246.50 lifetime | Skip by default | Lifetime only if the MSP refuses subscriptions |
| Screaming Frog licence | GBP 199/yr per licence for 1-4 licences, GBP 189 for 5-9 (seen on Screaming Frog's pricing page 2026-12-20, oss-tools research lane) | Best value paid crawler (about USD 22 or AUD 33 a month at exchange rates seen) | 3-5+ clients, or any 500+ URL or JS site |
| Sitebulb Lite / Pro | About USD 18 / 42 per month (third-party, unverified); Cloud from GBP 95/mo | Trial only | Keep Screaming Frog as the paid crawler |
| SEOTesting.com | Price not captured (unverified) | Trial only | Only if a client pays for formal SEO testing |
| BrightLocal Track / Citation Builder | 31/mo annual for 1 location / from 2 per citation (bulk) or 3.20 | Trial plus pay-per-use citations | Track only for multi-location clients |
| Whitespark Local Rank Tracker | 14/mo annual (17 monthly) for 100 location-keywords, unlimited domains | Cheapest multi-client local tracker | 3+ clients without SE Ranking |
| Local Falcon | Pay-as-you-go 0.05 per credit, never expires; Starter 24.99/mo for 7,500 credits (expire monthly) | High value | PAYG at 1-4 clients (about USD 12.25 per client per month for a 7x7 grid on 5 keywords: 245 credits); Starter at 5+ |
| DataForSEO | USD 50 minimum top-up, never expires; Maps SERP 0.002 live / 0.0006 queued per task; Backlinks USD 100 minimum (unverified) | Best pay-per-use data layer | Any client count, with a budget cap |
| SerpApi paid / Serper paid | Starter 25/mo for 1,000 / USD 50 for 50k credits, 6-month expiry | Skip paid | Free tiers only; DataForSEO is about 40x cheaper per SERP |
| ValueSERP | About USD 2.50 per 1,000 requests, pay as you go (per SerpBear README, secondary, unverified) | Optional backend | Only if DataForSEO does not suit SerpBear |
| SerpBear | Free (MIT, self-hosted) | High value for organic tracking | Any client count, within the D2 ledger |
| NeuronWriter Bronze / Silver | 23 / 45 per month | Best value content optimiser | 5+ clients producing 10+ pages a month |
| Surfer / Clearscope / Frase | 49+ / 129 / 69 per month | Skip | n/a |
| Otterly Lite | EUR 29/mo (about USD 34; 16 prompts) | Cheapest dedicated AI tracker, but thin | Only when a client pays for an AI visibility line item |
| SE Visible Basic | 89/mo monthly (75 prompts); 14-day trial | Better value per prompt than Otterly | Multi-client AI tracking |
| Peec / Profound / Ahrefs Brand Radar / HubSpot AEO | 95 / enterprise only / 199+ / 50 per month | Skip (HubSpot AEO optional) | n/a |
| AlsoAsked Basic | 12/mo for 100 credits | Good value | When PAA trees drive briefs |
| Keywords Everywhere Bronze | USD 84/yr for 100k credits | Cheap volume source | If Keyword Planner ranges are not enough |
| AnswerThePublic Starter | 20/mo | Low value next to AlsoAsked | n/a |
| SourceBottle Unlimited / Agency | $65/mo / $130/mo for 5 profiles (currency likely AUD) | First paid PR tool | Agency plan when PR is sold to several clients |
| Featured Lite / Qwoted Pro | USD 39 monthly (29 annual) / 1,188/yr | Optional / skip | Featured only for clients with a real expert |
| Brand24 Individual | 199/mo annual (249 monthly) | Trial only | Rarely justified for local SMBs |
| Jet Interactive (AU call tracking) | AUD 25-45/mo bundles ex GST (Jet App answering or a $40 surcharge); PAYG AUD 10 per number plus 6c/min | Best AU value | Phone-led clients with calls over about 40% of leads or ad spend; bill as pass-through |
| CallRail AU | Lead Tracking from 70/mo (currency likely AUD), 14-day trial | Trial to prove value | Pass-through for phone-heavy clients |
| WhatConverts | 40/mo annual; agency from 500 | Optional | 10+ clients wanting a unified lead log |
| WildJar | A$150 Starter; Growth A$89 plus usage; no free trial | Weaker than Jet for single SMBs | Multi-location clients needing AU data residency |
| Matomo premium | Team EUR 275 (billing period unclear) | Skip | Use core plus Clarity instead |
| Umami Pro | 20/mo for 1M events | Optional | Privacy-sensitive clients above the Hobby limits |

**Minimum paid stack (optional; indicative AUD at about 1.5 per USD; recompute when prices are re-checked):**

- **1 client:** about USD 16.40 a month (about AUD 25). Free core, plus Local Falcon PAYG (USD 12.25 for a monthly 7x7 grid on 5 keywords), plus a USD 50 DataForSEO deposit amortised over 12 months (about USD 4.17). Rank tracking via SerpBear on the free SerpApi share.
- **5 clients:** about USD 71-81 a month (about AUD 106-122). Screaming Frog about USD 22 (amortised annual licence), Local Falcon Starter 24.99 (5 x 245 = 1,225 credits a month fits within 7,500), DataForSEO about 10-20, Whitespark Local Rank Tracker 14 (annual).
- **15 clients:** about USD 300 a month without Otterly, about USD 334 with it (about AUD 450-500, about AUD 30-34 per client). SE Ranking Growth 223.20 (annual), Screaming Frog about 22, Local Falcon Starter 24.99 (15 x 245 = 3,675 credits fits within 7,500), DataForSEO about 30, optional Otterly Lite EUR 29 (about USD 34). Whitespark is dropped because SE Ranking covers rank tracking.
- **Pass-through, not MSP cost:** call tracking per phone-led client; SourceBottle Agency only if PR is sold.

---

## 8. Sources and credits

| Name | URL | Licence (evidence) | What we take (copy / adapt) |
|---|---|---|---|
| AgriciDaniel/claude-seo (v3.0.0; about 36k stars, pushed 2026-12-16) | github.com/AgriciDaniel/claude-seo | MIT. Needs its **own new** licence file `licenses/claude-seo-MIT.txt` copied from the upstream LICENSE; move it in THIRD_PARTY_NOTICES from "Reviewed, nothing taken" to copied/adapted. Do **not** reuse `claude-seo-skill-MIT.txt`, which belongs to a different project | Copy/adapt: crawler table, GBP checklist, SAB detection, quality gates, SERP-overlap method, geo-grid maths, NAP grading, fake-review rule, SXO taxonomy, excluded domains, drift rules, CrUX ideas, quota table, E-E-A-T, content_verify, content_humanize, metadata_template, gbp_deprecation_lint ideas, schema hook pattern, google-updates.json, stack-CVE check, seo-publish flow |
| EshaRana17/claude-seo-skill | github.com/EshaRana17/claude-seo-skill | MIT, copyright 2026 Esha Sabir (existing `licenses/claude-seo-skill-MIT.txt`) | Existing adapted material in references/14 and templates/page-brief.md; keep the credit |
| garrettjsmith/localseoskills | github.com/garrettjsmith/localseoskills | MIT (Copyright 2026 Garrett Smith / GMB Gorilla) | Copy `au.md`; adapt brief system, task tiers, suspension recovery |
| coreyhaines31/marketingskills | github.com/coreyhaines31/marketingskills | MIT (existing licence file) | Copy link-building, public-relations and review-platform references; tracking snippets (existing) |
| ai-robots-txt/ai.robots.txt | github.com/ai-robots-txt/ai.robots.txt | MIT | Copy `robots.json` as `data/ai-bots.json` with notice |
| elmohq/elmo | github.com/elmohq/elmo | MIT | Adapt AI visibility metric model |
| JeffLi1993/seo-audit-skill | github.com/JeffLi1993/seo-audit-skill | MIT | Adapt script + LLM split, report layout, staging and soft-404 checks |
| puneetindersingh/open-seo-crawler | github.com/puneetindersingh/open-seo-crawler | MIT | Adapt bot UA diff checks |
| burnszilla/burns-gsc | github.com/burnszilla/burns-gsc | MIT | Adapt GSC tool designs, coverage envelope rule |
| saurabhsharma2u/search-console-mcp | github.com/saurabhsharma2u/search-console-mcp | MIT | Reference implementation: generativeAi scope, AI hostnames, sc-domain preference |
| avansaber/seo-monster | github.com/avansaber/seo-monster | MIT | Adapt DiD change attribution, confirm-token safety |
| JohnWayneeee/free-seo-mcp | github.com/JohnWayneeee/free-seo-mcp | MIT | Adapt free volume anchor method, expansion patterns |
| cablate/mcp-google-map | github.com/cablate/mcp-google-map | MIT | Metric definitions (ARP, ATRP, SoLV); optional external tool |
| onvoyage-ai/gtm-engineer-skills | github.com/onvoyage-ai/gtm-engineer-skills | MIT | Adapt file-handoff content pipeline |
| dannwaneri/seo-agent | github.com/dannwaneri/seo-agent | MIT | Idea: numbers only from scripts |
| FlorianBruniaux/google-search-console-mcp | github.com/FlorianBruniaux/google-search-console-mcp | MIT | Adapt playbook prompts and data-limits caveats |
| zubair-trabzada/geo-seo-claude | github.com/zubair-trabzada/geo-seo-claude | MIT | Compare and adapt citability and brand-scan ideas (strip llms.txt and "3x" claims) |
| towfiqi/serpbear | github.com/towfiqi/serpbear | MIT (pushed 2026-10-30) | External tool; setup notes in D7 |
| ChromeDevTools/chrome-devtools-mcp | github.com/ChromeDevTools/chrome-devtools-mcp | BSD-3-Clause (pushed 2026-12-18) | External tool (B15) |
| textstat | github.com/textstat/textstat | MIT | Copy readability formulas only |
| advertools | github.com/eliasdabbas/advertools | MIT | Ideas reimplemented in stdlib (kw_generate, word frequency, logs) |
| GoogleChrome/web-vitals | github.com/GoogleChrome/web-vitals | Apache-2.0 | Copy attribution snippet with NOTICE |
| orestbida/cookieconsent | github.com/orestbida/cookieconsent | MIT | Optional vendored banner for EU or ads clients |
| umami-software/umami | github.com/umami-software/umami | MIT | Optional external tool, config snippets |
| janreges/siteone-crawler | github.com/janreges/siteone-crawler | MIT | External tool; README option examples |
| harlan-zw/unlighthouse, lycheeverse/lychee, GoogleChrome/lighthouse-ci, louislam/uptime-kuma, allinurl/goaccess, PhialsBasement/LibreCrawl | github.com (each) | MIT / Apache-2.0 | External tools; example configs may be copied |
| dequelabs/axe-core, pa11y | github.com (each) | MPL-2.0 / LGPL-3.0 | External tools only; no code or config copied (Principle 3) |
| mdn/mdn-http-observatory | github.com/mdn/mdn-http-observatory | MPL-2.0 | External tool only |
| Screaming Frog SEO Spider MCP; bzsasson Screaming Frog MCP | screamingfrog.co.uk; github.com (bzsasson) | Proprietary; community MCP licence to check | External tools only (D1) |
| jdevalk/specification.website | specification.website | GitHub reports NOASSERTION. File evidence: `LICENSE` is MIT (code); README states content is CC BY 4.0. Record both in THIRD_PARTY_NOTICES; add `licenses/specification-website-MIT.txt` and a CC BY 4.0 note only if anything is copied | Adapt checklist format with attribution |
| AgriciDaniel/flow | github.com/AgriciDaniel/flow | GitHub reports NOASSERTION. File evidence: `LICENSE.md` is CC BY 4.0 (content). Record it in THIRD_PARTY_NOTICES; add `licenses/flow-CC-BY-4.0.txt` only if anything is copied | Prompts may be copied with attribution |
| rebelytics/pagination-independence-architecture | github.com/rebelytics/pagination-independence-architecture | CC BY 4.0 | Optional advanced ecommerce module with attribution |
| RankSpotAI/awesome-seo-agent-skills, Suganthan-Mohanadasan/awesome-seo-tools | github.com (each) | CC0-1.0 | Discovery lists |
| i365dev/awesome-seo | github.com/i365dev/awesome-seo | MIT | Discovery list |
| yaojingang/GEOHub | github.com/yaojingang/GEOHub | AGPL-3.0 | Ideas only (evidence ledger) |
| zubair-trabzada/ai-reputation-claude | github.com/zubair-trabzada/ai-reputation-claude | No licence | Ideas only |
| LinkChecker, testssl.sh, python-sitemap | github.com (each) | GPL | Ideas only |
| pytrends | github.com/GeneralMills/pytrends | Archived (last push 2024-08-10) | Do not build on it |
| searchsolved/search-solved-public-seo | github.com/searchsolved/search-solved-public-seo | NOASSERTION (check LICENSE) | Ideas only until the licence is confirmed |
| Google Search Central docs | developers.google.com/search | CC BY 4.0 text | Paraphrase with attribution: spam policies, AI guide, site moves, hreflang, images, video, JS, faceted navigation, helpful content, disavow, structured data, job posting, event, title links, site names, favicon |
| Google crawler docs | developers.google.com/crawling | CC BY 4.0 text | Paraphrase: user-triggered fetchers including Google-Agent |
| Google help centres (GSC, GBP, GA4, Ads, YouTube) | support.google.com | Proprietary | Paraphrase into rules |
| Chrome CrUX docs, web.dev | developer.chrome.com, web.dev | CC BY 4.0 text | Paraphrase |
| Microsoft Bing, Clarity docs | blogs.bing.com, learn.microsoft.com | Proprietary | Paraphrase |
| OpenAI, Anthropic, Perplexity crawler docs | developers.openai.com/api/docs/bots, support.claude.com/en/articles/8896518, docs.perplexity.ai | Proprietary | Paraphrase into the crawler table |
| Cloudflare Content Signals / managed robots | blog.cloudflare.com/content-signals-policy, developers.cloudflare.com/bots/additional-configurations/managed-robots-txt | Proprietary | Paraphrase |
| Semrush blog (GSC API AI data report) | semrush.com/blog/search-console-api-ai-performance-data | Proprietary | Secondary source; paraphrase and confirm on Google |
| OAIC, ACMA, ACCC, Ahpra, TGA, TPB, OMARA, NDIS Commission, ASIC, QBCC, NSW Fair Trading, auDA | gov.au and auda.org.au sites | Government and regulator content (check terms) | Paraphrase; unverified items labelled |
| Federal Register of Legislation | legislation.gov.au | CC BY 4.0 (check) | Statute evidence (POLA Act 2024, Privacy Act, ACL, Corporations Act) |
| ABS | abs.gov.au | CC BY 4.0 (with exceptions) | Data stories with ABS attribution |
| OSM Overpass / Nominatim | operations.osmfoundation.org/policies/nominatim, dev.overpass-api.de/overpass-doc/en/preface/commons.html | ODbL data | Optional use with attribution and policy limits |
| Common Crawl web graph | commoncrawl.org (web graph release posts) | Common Crawl terms of use | Advanced backlink appendix; sizes per release |
| Whitespark, BrightLocal AU citation lists and free tools | whitespark.ca, brightlocal.com | Proprietary | Adapt lists only; link to free tools |
| Aleyda Solis SEOFOMO bundle, Backlinko, Ahrefs blog | seofomo.co, backlinko.com, ahrefs.com | Proprietary | Ideas only |
| Research: GEO (arXiv 2311.09735), AutoGEO (arXiv 2510.11438), earned media (arXiv 2509.08919), GEO-16 (arXiv 2509.10762), Seer AIO CTR 2026, Ahrefs AIO brand correlation, Deque automated-coverage figure | arxiv.org, seerinteractive.com, ahrefs.com, deque.com | Various | Cite as Study with caveats; no copying |

---

## 9. Rules for the Sonnet builder

1. **One work package per commit.** The commit message starts with the WP ID (for example `C2: add ai_crawler_check.py`) and ends with the attribution line required by the session.
2. **Run the tests before every commit:** `python3 tests/test_scripts.py` and `python3 tests/test_content_rules.py` (on this Windows machine use `python -I ...`). After F2 exists, also run `tests/test_repo_lint.py`. Do not commit with failing tests. After F5 exists, CI must be green before a release tag.
3. **Add your own checks.** Every text-rule acceptance item gets a `CR-nn` row in `tests/content_rules.json` in the same commit; every behavioural item gets an `EV-nn` scenario file. Never write "checked by F2" without the rule row.
4. **Stdlib-only scripts** unless the WP says otherwise. External tools (Node, Chrome, bash, exiftool, GoAccess, Docker) are optional and detected at runtime, and the script or test skips cleanly with a message when they are absent. No pip dependencies in core scripts or tests.
5. **Never commit secrets or client data.** API keys come only from environment variables. No real client names, domains, exports, briefs or registers in the repo. Fixtures and examples are fictional and use allowlisted domains. Never put client or prospect details into web searches, prompts to external APIs or trial accounts without the E6 consent step.
6. **Credit everything (Principle 3).** Any copied or adapted third-party material gets an entry in `THIRD_PARTY_NOTICES.md` (name, URL, licence and its file evidence, what was taken, copied or adapted), and a licence file in `licenses/` for MIT, Apache, BSD or CC sources. Each project gets its own licence file; never reuse another project's file. GPL, AGPL, LGPL and MPL sources, unlicensed and NOASSERTION repos without file evidence, and proprietary sources are ideas only: copy no code, text or config.
7. **Update `CHANGELOG.md`** in every WP under the heading for its release ("Unreleased (v2.2.0)", "Unreleased (v2.3.0)", "Unreleased (v2.4.0)" or "Unreleased (v3.0.0)"). Tag each release only when all its WPs are done.
8. **Mark unverified items.** Any fact this roadmap labels "(unverified)", "(confirm at build)", "secondary" or "per research" stays labelled in the skill until checked against a primary source. When you check one, add an evidence-register row with the URL and date and remove the label. Never invent prices, limits, dates or study figures. If a primary source contradicts this roadmap, the primary source wins: note the change in CHANGELOG and references/20, and update every place the fact appears (for example Bing compare appears in B11, D4 and section 5).
9. **Re-verify volatile facts at build time.** Pricing pages, free-tier limits, trial limits, API field names (especially GSC `scope=generativeAi` and its search types) and regulator pages must be re-fetched when the WP that uses them is built.
10. **Write in Australian English** (optimise, organisation, licence as a noun, colour, behaviour). No em dashes. Do not apply one owner's style rules (Title Case, banned words, dash rules) to client output unless the client's style file says so.
11. **Respect the skill's non-negotiables:** owner approval before anything is published, sent, submitted, reported or bought; never rewrite existing location pages unless asked; never probe sites without ownership confirmation; prospects get public pages only; never promise rankings; never present AI or stock images as the client's work or invent testimonials; heuristics and studies keep their labels; never re-trial a vendor with new accounts.
12. **Keep SKILL.md lean** (120 lines or fewer, name and description within the frontmatter limits). Add each new reference to `references/README.md` with a "load when" note rather than expanding SKILL.md, and keep each reference within the 400-line budget.
13. **If a WP is too large for one session,** split it into lettered sub-commits (for example `C1a`, `C1b`). Each sub-commit must leave tests passing.