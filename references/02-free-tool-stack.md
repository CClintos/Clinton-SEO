# Phase 1: free tool stack and quotas

Contents: Quota cheat-sheet; Master table; Using the stack; Skip; Vetting any installer, skill, MCP server or extension; Stop hunting.

Free first. Every row below has a free limit, what sign-up needs, where to check it, and when it was last seen. Limits change: re-check the link before relying on a number, and never burn a shared quota on one client. "(unverified)" means the figure was not confirmed on the provider's own page. "guideline, not an allowance" means a fair-use figure the provider can withdraw. Paid tools are optional extras, judged on value for money (references/14).

## Quota cheat-sheet (the limits that bite)
| Tool | Hard limit to plan around | What to do |
|---|---|---|
| Search Console UI export | 1,000 rows | Use the API or the Search Console MCP for more (25,000 rows a request); scripts warn at exactly 1,000 |
| Search Console URL Inspection | 2,000 a day, 600 a minute per property | Inspect templates and key pages, not every URL |
| Search Console data | 16 months kept | Save a monthly export so history survives |
| GA4 Data API | 200k tokens a day, 40k an hour per property | Pull monthly summaries, not daily raw rows |
| PageSpeed Insights API | about 25,000 a day (unverified: check Cloud Console, APIs, PageSpeed Insights API, Quotas) | The API key is optional: scripts/performance_check.py runs without one at a lower rate; test one page per template |
| CrUX API | 150 queries a minute per project, shared | Origin first, then the pages that matter |
| SerpApi free | 250 searches a month in total across all clients, 50 an hour | Keep a shared usage log; one-off checks only |
| Serper.dev | 2,500 queries once, ever | Save for one-off clustering batches |
| Semrush free | 10 reports a day across all tools | Plan exports before a trial; capture baselines on day 1 |
| Ahrefs Free | own verified sites only; 1K backlinks and keywords visible | Verify each client site under the client's own account |
| Indexing API | JobPosting and livestream pages only, 200 publishes a day | Never for service or blog pages (references/20) |
| IndexNow | 10,000 URLs per POST; Bing and partners only, not Google | scripts/indexnow.py after publishing |
| Overpass / Nominatim (OpenStreetMap) | Overpass about 10k a day is a guideline, not an allowance; Nominatim at most 1 a second, interactive only | Cache results; no scheduled jobs on public instances |
| Custom Search JSON API | Closed to new customers; shut down 1 Jan 2027 | Do not use |

## Master table
| Tool | What for | Free limit | Sign-up needs | Check at | Seen |
|---|---|---|---|---|---|
| Google Search Console | Queries, pages, indexing, links, AI report | UI export 1,000 rows; API 25,000 rows per request, 50k rows a day per search type; 1,200 QPM per site and user; URL Inspection 2,000 a day and 600 a minute per property; Links exports up to 100,000 rows; data kept 16 months | Google account, property verification (Domain via DNS preferred) | https://search.google.com/search-console/about | 2026-12-20 |
| GSC native branded filter, query groups, custom annotations | Brand split, topic rollups, change notes | Free (reported rollout late 2025; confirm per property) | As GSC | https://support.google.com/webmasters/answer/7576553 | 2026-12-20 |
| GSC Generative AI report | AI Overviews and AI Mode (combined) | Page, country, device, date; clicks and CTR from 1 Dec 2026; AI query groups with impression share rolling out gradually (global subset first); API `scope=generativeAi` has history from 18 May 2026 with no position or query breakdown; never add it to default totals | As GSC | https://developers.google.com/search/blog/2026/12/search-generative-ai-insights and https://developers.google.com/search/blog/2026/12/search-console-api-ai-platforms | 2026-12-22 |
| GSC creator profiles | YouTube and Instagram properties | Free (confirm in UI) | As GSC | https://search.google.com/search-console/about | 2026-12-20 |
| GSC bulk export to BigQuery | History beyond 16 months | Needs a billing-enabled Cloud project; sandbox not supported; no backfill. Free alternative: monthly a monthly export | Google Cloud billing account (client-held) | https://support.google.com/webmasters/answer/12918484 | 2026-12-20 |
| GA4 (standard) | Leads, channels, AI referrals | 30 key events; retention 2 or 14 months; Data API 200k tokens a day, 40k an hour, 14k per project per property per hour, 10 concurrent | Google account | https://developers.google.com/analytics/devguides/reporting/data/v1/quotas | 2026-12-20 |
| Google Analytics MCP (official) | GA4 queries from Claude | Under GA4 quotas; Apache-2.0 | ADC or OAuth, read-only | https://github.com/googleanalytics/google-analytics-mcp | 2026-12-20 |
| Looker Studio | Client one-page report | Free (Pro not needed) | Google account | https://lookerstudio.google.com/ | 2026-12-20 |
| Google Business Profile | Local pack, Maps, AI local answers, Products and Services, menus, bookings | Free; Performance API 300 QPM once approved | Verified profile; API needs 60+ days active plus application | https://www.google.com/business/ | 2026-12-20 |
| Google Keyword Planner | Volume ranges, CPC, competitor-URL ideas | Range buckets without ad spend | Google Ads account with billing details (use the MSP's own) | https://ads.google.com/home/tools/keyword-planner/ | 2026-12-20 |
| Google Ads Ad Preview and Diagnosis | See the SERP from a location | Free; records no impressions | Google Ads account (MSP's own) | https://support.google.com/google-ads/answer/1722045 | 2026-12-20 |
| Microsoft Advertising Keyword Planner | Bing and partner volumes | Free | Microsoft Advertising account (MSP's own) | https://about.ads.microsoft.com/en/tools/planning/keyword-planner | 2026-12-20 |
| Google Trends (UI) | Seasonality, state comparison | Free; relative only. API alpha by application | None (API: tester form) | https://trends.google.com/ | 2026-12-20 |
| PageSpeed Insights API | Lab Lighthouse plus CrUX block | About 25,000 a day (unverified: check Cloud Console) | API key optional | https://developers.google.com/speed/docs/insights/v5/get-started | 2026-12-20 |
| CrUX API and History API | Field CWV, weekly trend | 150 QPM per project, shared; History 25 periods by default, up to 40 | Google Cloud API key | https://developer.chrome.com/docs/crux/api | 2026-12-20 |
| CrUX BigQuery dataset | Monthly origin-level history | Public dataset; free within BigQuery free query quota (confirm current sandbox quotas) | Google Cloud project | https://developer.chrome.com/docs/crux/bigquery | 2026-12-20 |
| Rich Results Test, Schema Markup Validator | Google eligibility, full schema.org validity | Free; no public API | None | https://search.google.com/test/rich-results | 2026-12-20 |
| Google for Jobs (JobPosting) | Free job listings in Search; Australia was not on Google's job search region list (checked 2026-12-22, references/34) | Free; Indexing API allowed for JobPosting (200 publishes a day default) | Structured data; API needs a Cloud project | https://developers.google.com/search/docs/appearance/structured-data/job-posting | 2026-12-20 |
| Google Alerts | Mentions, reputation | Free; patchy coverage | Google account | https://www.google.com/alerts | 2026-12-20 |
| Google Merchant Center | Free product listings | Free | Merchant account, site verification | https://www.google.com/retail/solutions/merchant-center/ | 2026-12-20 |
| Google Cloud Natural Language API | Entity gap (optional) | 5,000 units a month for entities, 30,000 for classification | Billing account (set a USD 1 budget alert) | https://cloud.google.com/natural-language/pricing | 2026-12-20 |
| Gemini API grounding | Automated AI prompt proxy | Paid-tier key: 5,000 grounded requests a month on Gemini 3+ (max 1,500 a day); free tier: 2.5 Flash-Lite 500 RPD (grounding on the free tier: confirm); free-tier data may be used by Google, so public prompts only | Billing for the paid tier | https://ai.google.dev/gemini-api/docs/pricing | 2026-12-20 |
| Knowledge Graph Search API | Entity check (legacy, P3) | 100k a day (unverified) | API key | https://developers.google.com/knowledge-graph | 2026-12-20 |
| YouTube Data API v3 | Video research | 10,000 units a day; search.list own bucket of about 100 calls a day (medium confidence) | API key | https://developers.google.com/youtube/v3/getting-started | 2026-12-20 |
| Bing Webmaster Tools | Bing data, AI Performance, keyword research, backlinks and compare (up to 2 other sites per research; confirm in UI), Site Scan | Free; one API key per user; API for verified sites only | Microsoft account; import from GSC | https://www.bing.com/webmasters/about | 2026-12-20 |
| IndexNow | Instant URL submission (Bing and partners, not Google) | 10,000 URLs per POST | Hosted key file | https://www.indexnow.org/documentation | 2026-12-20 |
| Bing Places (`bing.com/forbusiness`) | Bing and Copilot local | Free; GBP import and sync | Microsoft account | https://www.bing.com/forbusiness | 2026-12-20 |
| Apple Business | Apple Maps, Siri, Wallet | Free | Apple Account | https://www.apple.com/au/newsroom/2026/03/introducing-apple-business/ | 2026-12-20 |
| Microsoft Clarity | Heatmaps, recordings, AI visibility, bot activity | Free, no traffic caps; heatmaps 9 months, recordings 30 days; Data Export 10 requests a day, last 1-3 days, 1,000 rows | Microsoft or Google sign-in, tag install | https://clarity.microsoft.com/ | 2026-12-20 |
| Ahrefs Free (Webmaster Tools) | Own-site backlinks, keywords, audit | Unlimited verified sites; 1K backlinks and keywords visible; 5K crawl credits per project per month | Account plus verification | https://ahrefs.com/webmaster-tools | 2026-12-20 |
| Ahrefs free AI visibility checker | Pitch snapshot | No signup; top 5 rows per section; 6 surfaces | None | https://ahrefs.com/ai-visibility-checker | 2026-12-20 |
| Moz Community | MozBar, DA spot checks | About 10 Keyword and Link Explorer queries a month (unverified) | Free account | https://moz.com/free-seo-tools | 2026-12-20 |
| OpenLinkProfiler | Backlink lookup | Free (status and limits unverified; check it is still online) | None | https://www.openlinkprofiler.org/ | 2026-12-20 |
| Semrush Free | Competitor spot checks (AU database) | 10 reports a day across all tools; 1 project | Account, no card | https://www.semrush.com/prices/ | 2026-12-20 |
| Ubersuggest free | Keyword spot checks | A few searches a day (unverified) | Account | https://neilpatel.com/ubersuggest/ | 2026-12-20 |
| SerpApi free | SERP, PAA, local pack, AIO checks | 250 searches a month **in total across all clients**, 50 an hour (track usage in a shared ledger) | Account | https://serpapi.com/pricing | 2026-12-20 |
| Serper.dev | One-off SERP batches for clustering | 2,500 queries once, in total, no card | Account | https://serper.dev/ | 2026-12-20 |
| SerpBear | Self-hosted rank tracker | Free (MIT); uses SerpApi or Serper quota | Docker host | https://github.com/towfiqi/serpbear | 2026-12-20 |
| Keyword Surfer | SERP-side volume estimates | Free Chrome extension (third-party estimates) | None | https://surferseo.com/keyword-surfer-extension/ | 2026-12-20 |
| Local Falcon | Geo-grid baseline | 100 credits on signup, no card (1 credit per grid point) | Account | https://www.localfalcon.com/ | 2026-12-20 |
| BrightLocal Local Search Results Checker | See local results from a location | Free tool | None | https://www.brightlocal.com/local-search-results-checker/ | 2026-12-20 |
| Whitespark free tools | Review link generator, review checker, local ranking checker (name and free status unverified) | Free | None | https://whitespark.ca/ | 2026-12-20 |
| GMB Everywhere | GBP categories and audit data on the SERP | Free tier (limits unverified) | Chrome extension, account | https://www.gmbeverywhere.com/ | 2026-12-20 |
| GTrack / GridRankTracker | Small free geo grids | Free credits (third-party, unverified) | Account | https://www.gtrack.io/ | 2026-12-20 |
| AthenaHQ Essential | Free AI tracker | 300 credits (1 credit = 1 answer), 5 engines | Account (client consent, E6) | https://www.athenahq.ai/pricing | 2026-12-20 |
| HubSpot AEO Grader | AI pitch snapshot | Free one-off | Lead form (use MSP details only) | https://www.hubspot.com/aeo-grader | 2026-12-20 |
| SourceBottle | AU journalist call-outs | Free: profile, alerts, 10 keywords; pitching is paid | Account | https://www.sourcebottle.com/ | 2026-12-20 |
| HARO (Featured), Source of Sources, MentionMatch | Journalist queries | Free for sources | Email signup | https://www.helpareporter.com/ | 2026-12-20 |
| Qwoted / Connectively | Journalist queries | 2 pitches a month (2-hour delay) / 3 answers a month | Account | https://www.qwoted.com/ | 2026-12-20 |
| Talkwalker Alerts, F5Bot | Mentions, Reddit monitoring | Free (F5Bot also has a paid tier) | Email | https://www.talkwalker.com/alerts | 2026-12-20 |
| ProductReview.com.au Starter | Claim and reply | Free | Business account (decide on the Professional trial first) | https://www.productreview.com.au/ | 2026-12-20 |
| Cloudflare Turnstile | Form spam control | 20 widgets, 10 hostnames each, unlimited challenges | Cloudflare account | https://developers.cloudflare.com/turnstile/ | 2026-12-20 |
| Uptime Kuma / UptimeRobot | Uptime and defacement monitoring | Self-host free / 50 monitors at 5-minute intervals, commercial use allowed | Server / account | https://uptimerobot.com/pricing/ | 2026-12-20 |
| MDN HTTP Observatory | Security headers | CLI free; public API limits unpublished | None | https://developer.mozilla.org/en-US/observatory | 2026-12-20 |
| Internet.nl | Web and mail domain health | Free | None | https://internet.nl/ | 2026-12-20 |
| auDA WHOIS | `.au` registrant check | Free | None | https://whois.auda.org.au/ | 2026-12-20 |
| Unlighthouse | Site-wide Lighthouse, no PSI quota | Free (MIT) | Node 24.13.1+, Chrome | https://unlighthouse.dev/ | 2026-12-20 |
| Lighthouse CI | Pre-publish gate | Free (Apache-2.0) | Node | https://github.com/GoogleChrome/lighthouse-ci | 2026-12-20 |
| lychee | Link and anchor checks | Free (MIT/Apache) | winget, scoop or choco | https://github.com/lycheeverse/lychee | 2026-12-20 |
| Chrome DevTools MCP | INP and performance traces | Free (BSD-3-Clause) | Node, Chrome | https://github.com/ChromeDevTools/chrome-devtools-mcp | 2026-12-20 |
| SiteOne Crawler | JS crawl, quality score, Markdown export | Free (MIT) | Binary download | https://github.com/janreges/siteone-crawler | 2026-12-20 |
| Screaming Frog (free mode) | Desktop crawl | 500 URLs; no JS rendering, saved crawls, APIs or extraction | Download | https://www.screamingfrog.co.uk/seo-spider/ | 2026-12-20 |
| Screaming Frog MCP (SEO Spider v24) | Crawl data in Claude | Ships with SEO Spider v24 per research; licence needs unconfirmed | Download | https://www.screamingfrog.co.uk/seo-spider/ | 2026-12-20 |
| Screaming Frog Log File Analyser (free) | Log GUI | 1,000 log events per project (per research; confirm) | Download | https://www.screamingfrog.co.uk/log-file-analyser/ | 2026-12-20 |
| LibreCrawl | Self-hosted JS crawler | Free (MIT; single maintainer) | Python 3.11 or Docker | https://github.com/PhialsBasement/LibreCrawl | 2026-12-20 |
| pa11y / axe-core | Accessibility | Free (LGPL / MPL; external only) | Node 22.13+ | https://github.com/pa11y/pa11y | 2026-12-20 |
| GoAccess | Log reports | Free (MIT) | WSL or Cygwin on Windows | https://goaccess.io/ | 2026-12-20 |
| Wayback CDX API | URL history | Free; 150,000 rows per query | None | https://github.com/internetarchive/wayback/tree/master/wayback-cdx-server | 2026-12-20 |
| Common Crawl web graph | Domain ranks (advanced) | Free; ranks files are several GiB and vary per release (check the release page) | None | https://commoncrawl.org/web-graphs | 2026-12-20 |
| OpenStreetMap Overpass and Nominatim | Competitor radius (optional) | Overpass: about 10k requests a day on public instances (guideline, not an allowance); commercial use should go to a self-hosted or paid instance. Nominatim: interactive only, at most 1 request a second, no scheduled use on the public instance | Configured endpoint, real UA, caching | https://wiki.openstreetmap.org/wiki/Overpass_API | 2026-12-20 |
| Umami Cloud Hobby | Cookieless analytics | 100K events a month, 1 site, 6-month retention | Account | https://umami.is/pricing | 2026-12-20 |
| PostHog | Experiments, replays | 1M events, 5,000 replays, 1M flag requests a month; 1 project | Account (card optional) | https://posthog.com/pricing | 2026-12-20 |
| GrowthBook Starter | A/B testing on GA4 BigQuery | 3 users, 1 project | Account | https://www.growthbook.io/pricing | 2026-12-20 |
| HubSpot Free CRM / Zoho CRM Free | CRM-lite | 1,000 contacts and 2 users / 3 users | Account | https://www.hubspot.com/products/crm | 2026-12-20 |
| Web3Forms / Formspree | Static-site form backend | 250 / 50 submissions a month | Account | https://web3forms.com/ | 2026-12-20 |

## Using the stack
- Core first: Search Console (Domain property via DNS), Bing Webmaster Tools (import from Search Console), GA4 with lead events (tracking/README.md), Clarity, Business Profile (add a second owner), IndexNow.
- Research tools are for spot checks and baselines, not daily pulls. Before any trial, list the exports you need and set a cancel reminder.
- Optional heavier tools: SiteOne Crawler when scripts/crawl_audit.py (raw HTML only) is not enough; Lighthouse CI with integrations/lighthouserc.example.json for staging gates.
- AI visibility: a fixed list of about 20 buyer prompts run by hand monthly (references/12) before any paid tracker.
- A Google Cloud OAuth app for a read-only connector must be switched from Testing to Production or its sign-in expires about weekly.

## Skip
- Map grid heatmaps and rank trackers that need paid keys, unless the owner will pay and it clearly returns leads.
- Treating Keyword Planner as exact: without ad spend it shows ranges. Use GSC impressions and autocomplete first.
- Crawlers needing desktop installs unless official and needed.
- Review widgets and third party scripts (security and CSP risk).
- Community connectors or skills with few stars, one commit, repackaged content, or curl pipe bash installers.

## Vetting any installer, skill, MCP server or extension
1. Prefer official or widely used, maintained projects.
2. Read the installer, hooks and scripts before running. Refuse curl or irm piped to a shell.
3. Check stars, age, commit history, author, permissions requested.
4. Install from the official store or repo only. Log what was installed, when, and how to remove.
5. Ask the owner first unless they have pre approved credible installs, and say what you installed.

## Stop hunting
Tools do not rank pages. After the stack above is working, spend time on pages, listings and reviews.

## Detect what is connected
At intake list the MCP servers and skills available and fill templates/data-source-checklist.md. For the Semrush MCP pass database `au` explicitly (its default is `us`), limit rows to 30 to 50, and state the report's API-unit price from the discovery list first; never quote a cost from memory. Free quotas are shared by all clients: SerpApi 250 searches a month in total (keep 25 in reserve; each client's share is (250 - 25) divided by active clients, recalculated monthly); Serper 2,500 once; the same pattern for other metered tools. Paid APIs need a per-client cap and a cost log. Scripts record use with `ledger_check()` and `ledger_append()` in scripts/_common.py; the ledger lives outside the repo (CLINTON_SEO_LEDGER) and stores a client code, never a name.
