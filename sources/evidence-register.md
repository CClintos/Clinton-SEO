# Evidence register

Authoritative sources behind the rule corrections in references/20. Re-check a page before quoting it to a client and update "Last checked". "content" means the page was re-read and the claim confirmed on that date; "link" means only that the page still resolved. Google documentation is CC BY 4.0: paraphrase it and name Google Search Central as the source.

| Topic | Source | What it supports | Confidence | Last checked |
|---|---|---|---|---|
| FAQ rich results no longer shown in Google Search (from 7 May 2026, all sites); FAQ docs removed 15 Jun 2026 | https://developers.google.com/search/docs/appearance/structured-data/faqpage (changelog); confirmed by https://www.seroundtable.com/google-drops-faq-rich-results-41298.html | FAQPage markup only for content value, never for a SERP feature | Confirmed | 2026-12-20 content |
| HowTo rich results deprecated (gone on desktop 13 Sep 2023); self-serving LocalBusiness or Organization review stars ineligible | https://developers.google.com/search/docs/appearance/structured-data/review-snippet | No HowTo markup for features; no own-review star markup | Confirmed | 2026-12-20 content |
| Indexing API only for JobPosting and BroadcastEvent in VideoObject; default 200 publish requests a day | https://developers.google.com/search/apis/indexing-api/v3/using-api and https://developers.google.com/search/apis/indexing-api/v3/quota-pricing | Never use it to force-index service pages | Confirmed | 2026-12-20 content |
| Custom Search JSON API closed to new customers, discontinued 1 Jan 2027 | https://developers.google.com/custom-search/v1/overview | Removed from the tool stack | Confirmed | 2026-12-20 content |
| Google-Extended does not affect Search, AI Overviews or AI Mode; nosnippet and max-snippet also cut normal snippets; Search Console "Search generative AI control" opts out of AI features but not training | https://developers.google.com/search/docs/fundamentals/gen-ai-controls | AI opt-out advice | Confirmed | 2026-12-20 content |
| No llms.txt, Markdown copies, AI markup or chunking needed; per fan-out pages are scaled content abuse; Business Profile and Merchant Center help AI visibility | https://developers.google.com/search/docs/fundamentals/ai-optimization-guide | llms.txt optional with no Search benefit; no AI page farms | Confirmed | 2026-12-20 content |
| Scaled content abuse policy announced with the 5 Mar 2024 spam update; site reputation abuse a separate policy (effective 5 May 2024) | https://developers.google.com/search/blog/2024/03/core-update-spam-policies | Purpose and value, not publishing frequency | Confirmed | 2026-12-20 content |
| Spam policies (current text) | https://developers.google.com/search/docs/essentials/spam-policies | Prohibited tactics | Confirmed | 2026-12-20 link |
| OpenAI withdrew its AI text classifier on 20 Jul 2023 (26% true positives, 9% false positives) | https://openai.com/index/new-ai-classifier-for-indicating-ai-written-text/ | Do not use AI detectors to judge copy | Confirmed | 2026-12-20 content |
| Google rewards helpful content however it is produced; AI used to manipulate rankings is spam | https://developers.google.com/search/blog/2023/02/google-search-and-ai-content | AI-assisted drafting is fine with human review | Confirmed | 2026-12-20 content |
| E-E-A-T is not a specific ranking factor | https://developers.google.com/search/docs/fundamentals/creating-helpful-content | Do not sell "E-E-A-T scores" | Confirmed | 2026-12-20 content |
| Helpful, original, expertise based content | https://developers.google.com/search/docs/fundamentals/creating-helpful-content | Original content module | Confirmed | 2026-12-20 content |
| Keyword Planner may show ranges for low or no ad spend (no published threshold) | https://www.searchenginejournal.com/googles-keyword-planner-tool-providing-limited-data-low-spending/169882/ (2016, secondary) | Label Keyword Planner volumes as ranges | Evidence informed | 2026-12-20 content |
| Google Trends is normalised 0 to 100, not search counts | https://support.google.com/trends/answer/4365533 | Use Trends for direction and seasonality only | Confirmed | 2026-12-20 content |
| pytrends archived (last push 10 Aug 2024) | https://github.com/GeneralMills/pytrends | Do not build on pytrends | Confirmed | 2026-12-20 content |
| Search Console Search Generative AI performance reports (AI Overviews and AI Mode combined; all sites from 31 Aug 2026; clicks and CTR from 1 Dec 2026; AI query groups rolling out gradually) | https://developers.google.com/search/blog/2026/06/gen-ai-performance-reports and https://developers.google.com/search/blog/2026/12/search-generative-ai-insights | "GSC has no AI data" is out of date | Confirmed | 2026-12-22 content |
| Keep redirects generally at least 1 year (site moves); Change of Address tool needs at least 180 days | https://developers.google.com/search/docs/crawling-indexing/site-move-with-url-changes and https://support.google.com/webmasters/answer/9370220 | Redirect retention | Confirmed | 2026-12-20 content |
| AI citations track retrieval far more than page features (retrieval 32% vs page properties 2.8%); models favour brands they already know | https://arxiv.org/abs/2610.15033 (Chen and Koudas, 10 Oct 2026, about 158,000 answers) | AI visibility strategy | Evidence informed (one study, preprint) | 2026-12-20 content |
| Titles have no fixed length limit | https://developers.google.com/search/docs/appearance/title-link | Length is a display guideline | Confirmed | 2026-12-20 link |
| Descriptions and snippets: no fixed length; Google may rewrite | https://developers.google.com/search/docs/appearance/snippet | Length is a display guideline | Confirmed | 2026-12-20 link |
| Page experience: no single score guarantees ranking | https://developers.google.com/search/docs/appearance/page-experience | Test templates, not every page | Confirmed | 2026-12-20 link |
| Local ranking: relevance, distance, prominence | https://support.google.com/business/answer/7091 | Limits of suburb pages and listings | Confirmed | 2026-12-20 link |
| Business Profile guidelines (no fictional locations, virtual offices, keyword stuffed names) | https://support.google.com/business/answer/3038177 | Local SEO prohibitions | Confirmed | 2026-12-20 link |
| GA4 lead events generate_lead, qualify_lead, close_convert_lead | https://support.google.com/analytics/answer/9267735 | Lead lifecycle tracking | Confirmed | 2026-12-20 link |
| Search Console API limits (25,000 rows a request; query level omissions) | https://developers.google.com/webmaster-tools/v1/how-tos/all-your-data | Connected mode caveats | Confirmed | 2026-12-20 link |
| JavaScript SEO: rendered vs raw HTML | https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics | Platform playbook for JS sites | Confirmed | 2026-12-20 link |
| Traffic diagnosis over longer periods and year on year | https://developers.google.com/search/docs/monitor-debug/debugging-search-traffic-drops | Seasonality rule | Confirmed | 2026-12-20 link |
| Testimonial restrictions for regulated health services (Australia) | https://www.ahpra.gov.au/Resources/Advertising-hub.aspx | Healthcare playbook | Confirmed | 2026-12-20 link |
| Apple Business replaced Apple Business Connect (AU launch 15 Apr 2026), data migrated; Maps ads US and Canada only | https://www.apple.com/au/newsroom/2026/03/introducing-apple-business/ | Listing names and features | Confirmed | 2026-12-20 content |
| Bing Places moved to bing.com/forbusiness (Oct 2025); GBP import overwrites Bing edits while synced | https://blogs.bing.com/search/October-2025/Introducing-the-New-Bing-Places-for-Business-Built-for-Business-Owners,-Powered-by-Research | Fix GBP first, then sync | Confirmed (location choice disputed) | 2026-12-20 content |
| GBP Q&A API ended 3 Nov 2025; public Q&A replaced by AI "Ask" (Dec 2025) | https://developers.google.com/my-business/content/qanda/change-log and https://www.seroundtable.com/google-maps-qa-feature-ask-40594.html | No GBP Q&A tactics | Confirmed | 2026-12-20 content |
| GBP chat and call history ended 31 Jul 2024 | https://support.google.com/business/answer/14919056 | No "message us on Google" CTA | Confirmed | 2026-12-20 content |
| Business Profile websites (*.business.site) retired Mar 2024, redirects ended 10 Jun 2024 | https://www.seroundtable.com/google-business-profiles-websites-now-shut-down-36999.html | html_check lint | Confirmed | 2026-12-20 content |
| Local Services Ads not available in Australia | https://support.google.com/localservices/answer/6224841 | Do not recommend LSA to AU clients | Confirmed | 2026-12-20 content |
| Oneflare closed 30 Jun 2026, redirects to Airtasker | https://en.wikipedia.org/wiki/Oneflare (cites Airtasker's 30 Jun 2026 notice) | Remove from AU directory lists | Evidence informed (secondary) | 2026-12-20 content |
| Factual merged into Foursquare (Apr 2020) | https://techcrunch.com/2020/04/06/foursquare-merges-with-factual | No separate Factual listing | Confirmed | 2026-12-20 content |
| GA4 AI Assistant default channel (mid May 2026; medium ai-assistant; examples only) | https://support.google.com/analytics/answer/9756891 | tracking/snippets/ai-assistant-channel.md | Confirmed | 2026-12-20 content |
| Anthropic Commercial Terms: no training on customer content (Team, Enterprise, API); feedback exception | https://www.anthropic.com/legal/commercial-terms | Disclosure wording (references/36) | Confirmed | 2026-12-20 content |
| Anthropic API retention: 30 days by default; ZDR by agreement, API only | https://platform.claude.com/docs/en/manage-claude/api-and-data-retention | Retention wording | Confirmed | 2026-12-20 content |
| Consumer plans (Free, Pro, Max): training is a per-user setting; up to 5 years if on | https://privacy.claude.com/en/articles/10023548-how-long-do-you-store-my-data | Use a commercial plan for client data | Confirmed | 2026-12-20 content |
| Privacy Act small business exemption (AUD 3 million) and exceptions | https://www.oaic.gov.au/privacy/privacy-guidance-for-organisations-and-government-agencies/organisations/small-business | MSP obligations | Confirmed | 2026-12-20 content |
| Notifiable Data Breaches: assess within 30 days, notify as soon as practicable | https://www.oaic.gov.au/privacy/notifiable-data-breaches/quick-reference-guide-for-responding-to-data-breaches | Breach handling | Confirmed | 2026-12-20 content |
| Statutory privacy tort from 10 June 2025; needs intentional or reckless invasion | https://www.oaic.gov.au/privacy/your-privacy-rights/more-privacy-rights/statutory-tort-for-serious-invasions-of-privacy | Corrects the roadmap's "careless handling" wording | Confirmed | 2026-12-20 content |
| Site reputation abuse policy: third-party content on a host site to exploit its ranking signals, little first-party oversight; manual action enforcement; revised Aug 2026; listed non-abuse cases | https://developers.google.com/search/docs/essentials/spam-policies and https://developers.google.com/search/blog/2026/08/update-site-reputation-policy | No parasite SEO advice (references/20, B25) | Confirmed | 2026-12-20 content |
| Google updates log: November 2026 core update (10 to 24 Nov), December 2026 spam update (8 to 9 Dec), December 2026 core update (preannounced 24 Nov, released 2 Dec as posted 16 Dec, complete 18 Dec), January 2027 core update preannounced 16 Dec | https://status.search.google.com/incidents/AXrqxXXdtSjj3672ux7X and the other incident links in data/google-updates.json | Traffic-drop triage (D5, J1) | Confirmed (Google gave a date only, no time, for the December core update start) | 2026-12-22 |

| OpenAI crawlers: OAI-SearchBot (search) and GPTBot (training) are independent robots.txt settings; ChatGPT-User is user-triggered and robots.txt may not apply; published IP lists | https://platform.openai.com/docs/bots | AI crawler check (C2), data/ai-bots.json | Confirmed | 2026-12-20 content |
| Anthropic crawlers: ClaudeBot (training), Claude-User (user requests), Claude-SearchBot (search quality); site owners control each with robots.txt | https://support.claude.com/en/articles/8896518-does-anthropic-crawl-data-from-the-web-and-how-can-site-owners-block-the-crawler | AI crawler check (C2) | Confirmed | 2026-12-20 content |
| Perplexity crawlers: PerplexityBot surfaces sites in results and is not used for foundation model training; Perplexity-User supports user actions; published IP list | https://docs.perplexity.ai/guides/bots | AI crawler check (C2) | Confirmed (Perplexity-User robots handling reported differently elsewhere: treated as unclear) | 2026-12-20 content |
| Google user-triggered fetchers, including Google-Agent, generally ignore robots.txt because a user asked for the fetch | https://developers.google.com/search/docs/crawling-indexing/google-user-triggered-fetchers | AI crawler check (C2) | Confirmed | 2026-12-20 content |

| Australian directory and register URLs in the references/22 table respond (403 means the site blocks scripts); Thryv's sale of print Yellow and White Pages and Australian White Pages online to Carolwood announced 14 Sep 2026, no closing announcement found | https://secure.businesswire.com/news/home/20260914573017/en/Thryv-Enters-Definitive-Agreement-to-Sell-Print-Business-for-%24142-Million and the URLs in the table | AU local market reference (B1) | Confirmed for URL responses; sale closing not confirmed | 2026-12-20 link |
| hipages plans about $139 to $649 a month plus GST in 2026, credits per lead vary | https://pricingsaas.com/companies/hipagesgroup (third-party tracker; check hipages' own page before quoting) | AU local market reference (B1) | Evidence informed | 2026-12-20 content |

| Service areas: up to 20, hide the address if you are a service-area business, about 2 hours driving recommendation, edits up to 48 hours | https://support.google.com/business/answer/9157481 and https://support.google.com/business/answer/3038177 | GBP service-area rules (B2) | Confirmed | 2026-12-20 content |
| Appeals: decisions up to 5 business days, do not submit multiple appeals for the same issue, evidence examples (registration, licence, tax certificates, utility bills), name and address must match | https://support.google.com/business/answer/13597551 and https://support.google.com/business/answer/4569145 | Suspension steps and evidence pack (B2) | Confirmed | 2026-12-20 content |
| Business Profile API: Organization account, Basic API Access form, 0 QPM not approved, 300 QPM approved; Notifications API re-verification before 31 Jan 2027; Reviews API alpha | https://developers.google.com/my-business/content/prereqs | API access path (B2) | Confirmed (the 60-day and website requirements were not on the page) | 2026-12-20 content |

| OAIC tracking pixels guidance (4 Nov 2024) and the June 2026 determinations (Medmate, Monash IVF) | https://www.oaic.gov.au/privacy/privacy-guidance-for-organisations-and-government-agencies/organisations/tracking-pixels-and-privacy-obligations | Pixel and tag rules (B6); the APPs named in the determinations are unverified | Confirmed (APP numbers unverified) | 2026-12-20 content |
| POLA Act 2024: assent 10 Dec 2024, automated decision rules (APP 1.7 to 1.9) start 10 Dec 2026; statutory tort from 10 Jun 2025 | https://www.legislation.gov.au/C2024A00128/asmade/2024-12-10/text/original/epub/OEBPS/document_1/document_1.html | Privacy policy clause and tort awareness (B6) | Confirmed | 2026-12-20 content |
| Privacy small business exemption ($3m turnover, health providers covered) | https://www.oaic.gov.au/privacy/privacy-guidance-for-organisations-and-government-agencies/organisations/small-business | Privacy scope (B6) | Confirmed | 2026-12-20 content |
| Privacy tranche 2 exposure draft 31 Aug 2026, consultation closed 18 Sep 2026 | https://consultations.ag.gov.au/rights-and-protections/privacy-reform/ | Watch item (B6); introduction to Parliament unverified | Partly confirmed | 2026-12-20 content |
| ACMA Spam Act rules: consent, sender identification, unsubscribe in 5 working days | https://www.acma.gov.au/avoid-sending-spam | Spam Act footer (B6); small-business exemption not on the page | Confirmed (exemption unverified) | 2026-12-20 content |
| Google consent policy covers EEA, UK and Switzerland, no Australian requirement found | https://www.google.com/about/company/user-consent-policy/ | Consent Mode note (B6) | Inferred from silence | 2026-12-20 content |
| Ahpra testimonial tool and cosmetic procedure advertising guidelines (effective 2 Sep 2025) | https://www.ahpra.gov.au/Resources/Advertising-hub/Resources-for-advertisers/testimonial-tool.aspx and https://www.ahpra.gov.au/Resources/Cosmetic-surgery-hub/Cosmetic-procedure-advertising-guidelines | Health advertising rules (B6) | Confirmed (effective date via news item) | 2026-12-20 content |
| TGA Advertising Code 2021, ss 5, 6 and 24 | https://www.legislation.gov.au/F2021L01661/asmade/2021-12-01/text/original/word | Therapeutic goods advertising (B6); the prescription-only and cosmetic injectables guidance was not loadable | Partly confirmed | 2026-12-20 content |
| Consumer Affairs Victoria single price guidance | https://www.consumer.vic.gov.au/consumers-and-businesses/products-and-services/business-practices/advertising-and-promotions/pricing | Total price rule (B6); section and start date unverified | Partly confirmed | 2026-12-20 content |
| Unfair contract terms penalties from 9 Nov 2023 | https://ministers.treasury.gov.au/ministers/julie-collins-2022/media-releases/unfair-contract-terms-banned-today | Contract terms awareness (B6) | Confirmed | 2026-12-20 content |
| ASIC RG 234 reissued June 2026; credit licence number rule | https://download.asic.gov.au/media/cvcjdpy5/rg234-published-09-june-2026.pdf and https://www.asic.gov.au/about-asic/news-centre/news-items/asic-updates-guidance-on-advertising-financial-products-and-services/ | Finance advertising (B6) | Confirmed | 2026-12-20 content |
| Corporations Act ss 923A and 923C restricted words (compilation of 10 Jul 2024) | https://www.legislation.gov.au/C2004A00818/2024-07-10/2024-07-10/text/1/pdf/4 | Restricted terms (B6) | Confirmed (older compilation) | 2026-12-20 content |
| TPB registration and symbol rules | https://www.tpb.gov.au/registration | Tax advertising (B6) | Partly confirmed | 2026-12-20 content |
| OMARA Code of Conduct s 25 and s 26 | https://www.legislation.gov.au/F2021L01856/2024-04-11/2024-04-11/text/original/epub/OEBPS/document_1/document_1.html | Migration advertising (B6); changes from 16 Dec 2026 not checked | Partly confirmed | 2026-12-20 content |
| NDIA logo guidelines and NDIS Commission Code guidance | https://www.ndis.gov.au/contact/ndis-logo-guidelines | NDIS claims (B6) | Confirmed | 2026-12-20 content |
| State licence number display rules: WA Building Services (Registration) Act 2011 s 8; ACT Construction Occupations (Licensing) Act 2004 s 83; QLD QBCC, NSW and SA pages | https://www.qbcc.qld.gov.au/running-your-business/advertising and https://www.nsw.gov.au/business-and-economy/running-a-business/advertising-laws-and-your-business/building-trade-advertisements | Trade licence display (B6); VIC, TAS, NT unverified | Partly confirmed | 2026-12-20 content |
| ASCR r 36, QLD PIPA ss 64 to 66, WA Civil Liability Act ss 17 and 18 | https://www.legislation.qld.gov.au/view/whole/html/inforce/current/act-2002-024 | Legal advertising (B6) | Confirmed | 2026-12-20 content |
| auDA .au licensing rules cl 2.4.1 and 2.4.4 | https://www.auda.org.au/au-domain-names/au-rules-and-policies/au-domain-administration-rules-licensing-2/ | Domain eligibility (B6) | Partly confirmed | 2026-12-20 content |
| AHRC digital accessibility guidelines under the DDA | https://humanrights.gov.au/our-work/disability-rights/publications/guidelines-equal-access-digital-goods-and-services | Accessibility (B6) | Confirmed | 2026-12-20 content |

| Search Analytics API: `type` (web, image, video, news, discover, googleNews, webMultimodal), `scope` (overall, generativeAi), no position for AI scope, RE2 regex filter operators, rowLimit 25,000, dataState | https://developers.google.com/webmaster-tools/v1/searchanalytics/query | AI scope and regex presets (C12) | Confirmed | 2026-12-21 content |
| Search Console API AI performance data announced 9 Dec 2026 (the post does not say the default scope includes AI rows) | https://developers.google.com/search/blog/2026/12/search-console-api-ai-platforms | AI share script (C12) | Confirmed | 2026-12-21 content |
| URL Inspection API quota (2,000 a day, 600 a minute per site) and indexStatusResult fields | https://developers.google.com/webmaster-tools/limits and https://developers.google.com/webmaster-tools/v1/urlInspection.index/UrlInspectionResult | index_coverage (C12) | Confirmed | 2026-12-21 content |
| BigQuery bulk export needs a Google Cloud project with billing; the 16 month history figure was not on a Google page loaded | https://support.google.com/webmasters/answer/12917675 | gsc_snapshot (C12) | Confirmed (16 months unverified) | 2026-12-21 content |

| GA4 six lead events and parameters | https://support.google.com/analytics/answer/9267735 and https://developers.google.com/analytics/devguides/collection/ga4/reference/events | Lead register mapping (B20) | Confirmed | 2026-12-22 content |
| GA4 limits: 30 key events, retention 2 or 14 months, Data API quotas | https://support.google.com/analytics/answer/12229528 , https://support.google.com/analytics/answer/7667196 , https://developers.google.com/analytics/devguides/reporting/data/v1/quotas | GA4 limits (B20) | Confirmed | 2026-12-22 content |
| Turnstile free plan and siteverify | https://developers.cloudflare.com/turnstile/plans/ and https://developers.cloudflare.com/turnstile/get-started/server-side-validation/ | Spam control (B20) | Confirmed | 2026-12-22 content |
| Clarity retention and masking | https://learn.microsoft.com/en-us/clarity/setup-and-installation/data-retention | Clarity routine (B20) | Confirmed | 2026-12-22 content |
| GBP Performance calls; call history removed 31 July 2024 | https://support.google.com/business/answer/9918094 and https://support.google.com/business/answer/14919056 | Call measurement (B20) | Confirmed via search extracts | 2026-12-22 link |
| GSC branded filter, query groups, custom annotations | https://developers.google.com/search/blog/2025/11/search-console-branded-filter , https://developers.google.com/search/blog/2025/10/search-console-query-groups , https://developers.google.com/search/blog/2025/11/custom-chart-annotations | Reporting rules (B20) | Confirmed via search extracts | 2026-12-22 link |
| HubSpot and Zoho free limits, Umami Hobby, Web3Forms, Formspree free limits | https://umami.is/pricing and https://formspree.io/plans | Free tool limits (B20) | Partly confirmed | 2026-12-22 content |

| GSC generative AI performance report: coverage, dimensions, metrics, rollout 31 Aug 2026 | https://support.google.com/webmasters/answer/16984139 and https://developers.google.com/search/blog/2026/06/gen-ai-performance-reports | AI reports (B7) | Confirmed | 2026-12-22 content |
| Bing AI Performance preview 10 Feb 2026 and June 2026 additions | https://blogs.bing.com/webmaster/February-2026/Introducing-AI-Performance-in-Bing-Webmaster-Tools-Public-Preview and https://blogs.bing.com/search/June-2026/New-AI-Visibility-Insights-in-Bing-Webmaster-Tools-Intents-Topics-Citation-Share-Compare | AI reports (B7) | Confirmed | 2026-12-22 content |
| Clarity citations generally available 13 May 2026 | https://clarity.microsoft.com/blog/citations-now-generally-available/ | AI reports (B7) | Confirmed | 2026-12-22 content |
| Anthropic crawlers and the training-preference signal from 30 Oct 2026 | https://support.claude.com/en/articles/8896518 | Crawler policy (B7) | Confirmed | 2026-12-22 content |
| Cloudflare managed robots.txt directives | https://developers.cloudflare.com/bots/additional-configurations/managed-robots-txt/ | Crawler policy (B7) | Confirmed | 2026-12-22 content |
| Google AI optimisation guide: what is not needed | https://developers.google.com/search/docs/fundamentals/ai-optimization-guide | Myths list (B7) | Confirmed | 2026-12-22 content |
| Knowledge Graph Search API still live, migrating to Cloud Enterprise Knowledge Graph | https://developers.google.com/knowledge-graph | Entity check (B7) | Confirmed | 2026-12-22 content |

| Free keyword tool limits: Keyword Planner access, Ahrefs Free 1,000 rows, Semrush free 10 reports a day, SerpApi 250 a month, AlsoAsked and Keywords Everywhere prices | https://support.google.com/google-ads/answer/7337243 , https://ahrefs.com/webmaster-tools , https://www.semrush.com/prices/ , https://serpapi.com/pricing | Keyword ladder (B8) | Partly confirmed | 2026-12-22 content |
| Google treats automated queries as machine-generated traffic | https://developers.google.com/search/docs/essentials/spam-policies | No scraping rule (B8) | Confirmed | 2026-12-22 content |

| Google review contribution policy, review links, removals and one appeal (up to 10 reviews) | https://support.google.com/contributionpolicy/answer/7400114 , https://support.google.com/business/answer/16816815 , https://support.google.com/business/answer/4596773 | Reviews (B5) | Confirmed | 2026-12-22 content |
| Profile name, virtual office, PO box, one profile rules; redressal form | https://support.google.com/business/answer/3038177 and https://support.google.com/business/contact/business_redressal_form | Eligibility and spam (B21) | Confirmed | 2026-12-22 content |
| Business name registration with ASIC | https://asic.gov.au/for-business-and-companies/business-names/register-a-business-name | Name rule (B3) | Confirmed | 2026-12-22 content |
| Defamation: corporations, serious harm, concerns notice; NT adopted, WA bill | https://www.legislation.qld.gov.au/view/whole/html/inforce/current/act-2005-055 | Review legal notes (B5) | Partly confirmed (WA, NT secondary) | 2026-12-22 content |
| ProductReview plans and trial eligibility | https://www.productreview.com.au/for-businesses/brand-management/plans-and-features | Review platforms (B5) | Confirmed | 2026-12-22 content |

| INP thresholds | https://web.dev/articles/optimize-inp | Good 200 ms or less, poor over 500 ms, p75; field data first | Confirmed | 2026-12-22 content |
| web-vitals library | https://github.com/GoogleChrome/web-vitals | Apache-2.0; v5 attribution IIFE URL; onLCP, onINP, onCLS; gtag pattern | Confirmed | 2026-12-22 content |
| Chrome DevTools MCP | https://github.com/ChromeDevTools/chrome-devtools-mcp | BSD-3-Clause; plugin install; usage statistics on by default; CrUX calls; performance tools | Confirmed | 2026-12-22 content |
| JavaScript SEO | https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics | Rendering queue, soft 404 in SPAs, no fragment URLs, noindex, canonical | Confirmed | 2026-12-22 content |
| Mobile-first parity | https://developers.google.com/search/docs/crawling-indexing/mobile/mobile-sites-mobile-first-indexing | Content, metadata, structured data and robots parity | Confirmed | 2026-12-22 content |
| Pagination | https://developers.google.com/search/docs/specialty/ecommerce/pagination-and-incremental-page-loading | Self canonical per page; rel next/prev not used by Google | Confirmed | 2026-12-22 content |
| Faceted navigation | https://developers.google.com/crawling/docs/faceted-navigation | robots.txt blocking, filter order, 404 for empty combinations | Confirmed | 2026-12-22 content |
| axe-core detection share | https://github.com/dequelabs/axe-core | MPL-2.0; vendor says about 57% of WCAG issues found automatically | Study | 2026-12-22 content |
| pa11y | https://github.com/pa11y/pa11y | LGPL-3.0; pa11y 10 needs even Node 22.13+; --runner axe | Confirmed | 2026-12-22 content |
| JobPosting | https://developers.google.com/search/docs/appearance/structured-data/job-posting | Required properties, expiry handling; Australia not on region list | Confirmed | 2026-12-22 content |
| Indexing API scope | https://developers.google.com/search/apis/indexing-api/v3/quickstart | Job posting and livestream pages only | Confirmed | 2026-12-22 content |
| Event markup | https://developers.google.com/search/docs/appearance/structured-data/event | Required properties; Australia (English) listed; no promotions | Confirmed | 2026-12-22 content |
| Title links | https://developers.google.com/search/docs/appearance/title-link | Rewrite reasons and title practice | Confirmed | 2026-12-22 content |
| Snippets | https://developers.google.com/search/docs/appearance/snippet | Snippets mostly from page content; no length limit | Confirmed | 2026-12-22 content |
| Site names | https://developers.google.com/search/docs/appearance/site-names | WebSite name/url on domain or subdomain home page | Confirmed | 2026-12-22 content |
| Favicon | https://developers.google.com/search/docs/appearance/favicon-in-search | Square, 8px minimum, over 48px recommended, crawlable | Confirmed | 2026-12-22 content |
| Restaurant menu property | https://developers.google.com/search/docs/appearance/structured-data/local-business | menu URL for food establishments | Confirmed | 2026-12-22 content |
| GBP bookings | https://support.google.com/business/answer/7475773 | Booking providers or own link; fees may apply | Confirmed | 2026-12-22 content |
| GBP services | https://support.google.com/business/answer/9455399 | Price and description; no prices in custom names | Confirmed | 2026-12-22 content |
| GBP product editor | https://support.google.com/business/answer/9124203 | Local stores with physical goods; Shopping ads policy | Confirmed | 2026-12-22 content |
| Reserve with Google partners | https://www.google.com/maps/reserve/partners | OpenTable and TheFork listed; AU venue availability not stated | Confirmed | 2026-12-22 content |
| Healthengine Google booking | https://healthengine.com.au/press/2025/02/06/boost-patient-bookings-with-healthengines-new-google-collaboration/ | Book Online button for AU practices (vendor announcement) | Consensus | 2026-12-22 content |

| Nominatim use policy | https://operations.osmfoundation.org/policies/nominatim/ | 1 request a second, identifying User-Agent, caching, periodic requests strongly discouraged | Confirmed | 2026-12-22 |
| Overpass fair use | https://dev.overpass-api.de/overpass-doc/en/preface/commons.html | About 10,000 requests and 1 GB a day guideline; run your own instance for app backends | Confirmed | 2026-12-22 |
| BrightLocal checker | https://www.brightlocal.com/local-search-results-checker/ | Free, 3 searches a day without subscription, includes Australia | Confirmed | 2026-12-22 |
| Whitespark checker | https://freelocalrankingchecker.com/ | Free tool building a location-set Google link; limits not stated | Confirmed (limits unverified) | 2026-12-22 |
| GTrack free plan | https://wiremo.co/google-maps-rank-tracker | 200 scan credits a month, grids to 5x5 | Confirmed | 2026-12-22 |
| Ad Preview and Diagnosis | https://support.google.com/google-ads/answer/148778 | Preview without recording impressions | Confirmed | 2026-12-22 |
| Google Maps URLs | https://developers.google.com/maps/documentation/urls/get-started | Search action has no map-centre parameter, so the /@lat,lng URL form is undocumented | Confirmed | 2026-12-22 |

| Card surcharging on eftpos, Mastercard and Visa not permitted from 1 Oct 2026; weekend, holiday and booking fees not affected | https://www.rba.gov.au/payments-and-infrastructure/review-of-retail-payments-regulation/2026-03/conclusions-paper/faqs/ | Hospitality and ecommerce playbooks | Confirmed | 2026-12-22 content |
| NSW underquoting: price or range in residential ads from 17 Nov 2026; Statement of Information from 8 Feb 2027 | https://www.nsw.gov.au/ministerial-releases/start-dates-set-for-minns-labor-governments-new-underquoting-laws | Real estate playbook | Confirmed | 2026-12-22 content |
| Victoria: Property Price Statement and reserve price publication from 1 Oct 2026 (conditions apply) | https://www.consumer.vic.gov.au/licensing-and-registration/estate-agents/new-changes-to-property-sales-and-underquoting-laws | Real estate playbook | Confirmed | 2026-12-22 content |
| Australian Made logo on non-food goods only under licence | https://www.accc.gov.au/system/files/Country%20of%20origin%20claims%20and%20the%20ACL_2022.pdf | Manufacturing playbook (read through search summary only) | Evidence informed | 2026-12-22 link |

| Spam policy headings: link spam, site reputation, expired domain abuse, hacked content; paid links need rel sponsored or nofollow | https://developers.google.com/search/docs/essentials/spam-policies | Link risk table, hacked-site procedure | Confirmed | 2026-12-22 content |
| rel sponsored, ugc, nofollow | https://developers.google.com/search/docs/crawling-indexing/qualify-outbound-links | Outbound link qualification | Confirmed | 2026-12-22 content |
| Disavow only for many artificial links with a manual action or likely one; UTF-8 or ASCII, 100,000 lines, 2 MB, 2,048 characters, replaces old list, no Domain properties | https://support.google.com/webmasters/answer/2648487 | Disavow decision tree | Confirmed | 2026-12-22 content |
| Links report: 1,000 rows per table, exports to 100,000 rows | https://support.google.com/webmasters/answer/9049606 | Free backlink sources | Confirmed | 2026-12-22 content |
| Qwoted free plan: 2 pitches a month, 2 hour delay | https://www.qwoted.com/pricing/ | Journalist platforms | Confirmed | 2026-12-22 content |
| SourceBottle free plan: 10 keywords, call-outs; $25 per pitch, $65 a month | https://www.sourcebottle.com/pricing.asp | Journalist platforms | Confirmed | 2026-12-22 content |
| Source of Sources is free | https://www.sourceofsources.com/ | Journalist platforms | Confirmed | 2026-12-22 content |
| HARO free daily queries | https://www.helpareporter.com/ | Journalist platforms | Confirmed | 2026-12-22 content |
| Featured acquired HARO (2025) and runs AI detection on pitches | https://www.newswire.ca/news-releases/featured-com-acquires-help-a-reporter-out-haro-from-cision-823809336.html | Journalist platforms (seen via search summary; page not fetched) | Evidence informed | 2026-12-22 link |
| F5Bot free tier: Reddit, Hacker News, Lobsters | https://f5bot.com/ | Mention monitoring | Confirmed | 2026-12-22 content |
| Talkwalker Alerts offered free | https://www.talkwalker.com/alerts | Mention monitoring | Confirmed | 2026-12-22 content |
| OpenLinkProfiler online; signup needed; limits not published | https://www.openlinkprofiler.org/ | Free backlink sources | Confirmed | 2026-12-22 content |
| Ahrefs free for verified sites; 1,000 backlinks and keywords visible | https://ahrefs.com/webmaster-tools | Free backlink sources | Confirmed | 2026-12-22 content |
| Common Crawl web graph ranks, several GiB per file | https://commoncrawl.org/web-graphs | Free backlink sources | Confirmed | 2026-12-22 content |
| ABS material generally CC BY 4.0 with exclusions | https://www.abs.gov.au/website-privacy-copyright-and-disclaimer | Data stories | Confirmed | 2026-12-22 content |
| Site moves: redirects at least 1 year; up to 10 hops, keep chains short; one change at a time | https://developers.google.com/search/docs/crawling-indexing/site-move-with-url-changes | Migration reference and runbook | Confirmed | 2026-12-22 content |
| Change of Address: domain and subdomain moves only; every variant; 180 days | https://support.google.com/webmasters/answer/9370220 | Migration reference and runbook | Confirmed | 2026-12-22 content |
| auDA licensing rules: eligibility and change of registrant (clauses 2.4, 2.13) | https://files.auda.org.au/documents/au-Licensing-Rules-July-2026.pdf | Registrant check | Confirmed | 2026-12-22 content |
| auDA WHOIS | https://whois.auda.org.au/ | Registrant lookup | Confirmed | 2026-12-22 link |
| Security Issues report: types and review process | https://support.google.com/webmasters/answer/9044101 | Hacked-site procedure | Confirmed | 2026-12-22 content |
| Manual action types and reconsideration | https://support.google.com/webmasters/answer/9044175 | Manual action lookup | Confirmed | 2026-12-22 content |
| Removing owners requires removing verification tokens | https://support.google.com/webmasters/answer/7687615 | Hacked-site step 2 | Confirmed | 2026-12-22 content |
| web.dev hacked sites | https://web.dev/articles/hacked | Hacked-site procedure | Confirmed | 2026-12-22 content |
| web.dev: how to tell if a site was hacked (cloaking checks) | https://web.dev/articles/how-do-i-know-if-my-site-was-hacked | Cloaking detection | Confirmed | 2026-12-22 content |
| Debugging traffic drops | https://developers.google.com/search/docs/monitor-debug/debugging-search-traffic-drops | Traffic-drop triage | Confirmed | 2026-12-22 content |
| Core updates: wait a week after rollout, compare with week before | https://developers.google.com/search/updates/core-updates | Traffic-drop triage | Confirmed | 2026-12-22 content |
| Search Status Dashboard | https://status.search.google.com/ | Traffic-drop triage | Confirmed | 2026-12-22 content |
| WordPress hardening (GPL-2.0, paraphrased) | https://developer.wordpress.org/advanced-administration/security/hardening/ | Hardening list | Confirmed | 2026-12-22 content |
| WPScan API free tier 25 calls a day, non-commercial; CLI free | https://wpscan.com/pricing/ | Tool caveat | Confirmed | 2026-12-22 content |
| Jetpack Protect free scanner plugin | https://jetpack.com/protect/ | Tool caveat | Confirmed | 2026-12-22 content |
| SSL Labs API: no commercial use without permission | https://www.ssllabs.com/downloads/Qualys_SSL_Labs_Terms_of_Use.pdf | Tool caveat | Confirmed | 2026-12-22 content |
| testssl.sh | https://testssl.sh/ | TLS test alternative | Confirmed | 2026-12-22 link |
| Internet.nl | https://internet.nl/ | TLS test alternative | Confirmed | 2026-12-22 link |
| NVD CVE lookup | https://nvd.nist.gov/ | Re-check CVEs before telling a client | Confirmed | 2026-12-22 link |
| Internet Archive availability API | https://archive.org/help/wayback_api.php | Broken-link checks | Confirmed | 2026-12-22 link |
| lychee link checker | https://github.com/lycheeverse/lychee | Broken-link checks | Confirmed | 2026-12-22 link |

| Google crawler verification: reverse DNS to googlebot.com, google.com or googleusercontent.com, then forward-confirm | https://developers.google.com/crawling/docs/crawlers-fetchers/verify-google-requests | bot_log_check | Confirmed | 2026-12-22 content |
| Google-Agent user agent token (user-triggered fetcher) | https://developers.google.com/crawling/docs/crawlers-fetchers/google-user-triggered-fetchers | bot_log_check bot list | Confirmed | 2026-12-22 content |
| Bingbot verification: reverse DNS to search.msn.com, then forward-confirm | https://blogs.bing.com/webmaster/2012/08/31/how-to-verify-that-bingbot-is-bingbot | bot_log_check | Consensus (seen through search summary, page not fetched) | 2026-12-22 content |
| Wayback CDX: 150,000 row default cap per query, showResumeKey and resumeKey paging, collapse, fl, filter | https://github.com/internetarchive/wayback/tree/master/wayback-cdx-server | wayback_urls.py | Confirmed | 2026-12-22 content |
| Flesch-Kincaid constants 0.39, 11.8, 15.59 | https://github.com/textstat/textstat | check_copy --readability | Confirmed | 2026-12-22 content |

| IndexNow: 10,000 URLs per POST, response codes, key file | https://www.indexnow.org/documentation | indexnow.py (D4) | Confirmed | 2026-12-22 content |
| Bing Webmaster API key, JSON endpoint, response shape, SOAP and POX retirement | https://learn.microsoft.com/en-us/bingwebmaster/api-protocols ; https://learn.microsoft.com/en-us/bingwebmaster/getting-access ; https://learn.microsoft.com/en-us/dotnet/api/microsoft.bing.webmaster.api.interfaces.iwebmasterapi.geturllinks | bing_wmt.py (D4) | Confirmed in docs; not tested live | 2026-12-22 content |
| GA4 Measurement Protocol: web parameters, 72 hour backdating, debug endpoint, 204 on bad payloads | https://developers.google.com/analytics/devguides/collection/protocol/ga4/sending-events?client_type=gtag ; https://developers.google.com/analytics/devguides/collection/protocol/ga4/validating-events?client_type=gtag | lead_to_ga4.py (C13) | Confirmed | 2026-12-22 content |
| Clarity Data Export limits: 10 requests a project a day, 1 to 3 days, 3 dimensions, 1,000 rows | https://learn.microsoft.com/en-us/clarity/setup-and-installation/clarity-data-export-api | clarity_snapshot.py (C13) | Confirmed | 2026-12-22 content |
| Business Profile Performance API: 300 QPM, access application, metric names | https://developers.google.com/my-business/content/limits ; https://developers.google.com/my-business/reference/performance/rest/v1/DailyMetric | gbp_report.py (C13) | Confirmed | 2026-12-22 content |
| Disavow file limits | https://support.google.com/webmasters/answer/2648487 | disavow_build.py (C11) | Confirmed | 2026-12-22 content |

| CrUX API | https://developer.chrome.com/docs/crux/api | POST records:queryRecord, key required, 150 queries a minute, LCP image subparts and TTFB metric names; 404 means no data (crux guides) | High | 2026-12-22 content |
| CrUX History API | https://developer.chrome.com/docs/crux/history-api | up to 40 weekly 28 day periods, null for missing p75 | High | 2026-12-22 content |
| CrUX BigQuery | https://developer.chrome.com/docs/crux/bigquery and https://cloud.google.com/bigquery/pricing | materialized.device_summary; first 1 TiB of queries a month free | High (p75_inp, p75_cls, device value unverified) | 2026-12-22 content |
| Structured data required properties | https://developers.google.com/search/docs/appearance/structured-data/local-business (and job-posting, event, product-snippet, review-snippet) | required property map in schema_validate.py; self-serving reviews not eligible | High | 2026-12-22 content |
| Claude Code hooks | https://code.claude.com/docs/en/hooks | PostToolUse stdin JSON, exit 2, additionalContext, exec form args | High | 2026-12-22 content |

| lychee licence, winget id, flags | https://github.com/lycheeverse/lychee | integrations/README.md, lychee.toml | High | 2026-12-22 content |
| Lighthouse CI upload targets; public storage is readable by link | https://github.com/GoogleChrome/lighthouse-ci/blob/main/docs/configuration.md | LHCI config and gate | High | 2026-12-22 content |
| Lighthouse CI licence and Node engine | https://raw.githubusercontent.com/GoogleChrome/lighthouse-ci/main/packages/cli/package.json | Apache-2.0, Node 22.19+ on main | High | 2026-12-22 content |
| Unlighthouse licence and Node 24.13.1+ | https://github.com/harlan-zw/unlighthouse | integrations/unlighthouse.md | High | 2026-12-22 content |
| pa11y-ci licence, Node versions, config | https://github.com/pa11y/pa11y-ci | pa11y-ci.example.json | High | 2026-12-22 content |
| axe-core licence MPL-2.0 | https://github.com/dequelabs/axe-core | external use only | High | 2026-12-22 content |
| MDN HTTP Observatory package and licence | https://github.com/mdn/mdn-http-observatory | pre-publish gate | High | 2026-12-22 content |
| SiteOne flags --browser, Markdown export, --ci | https://github.com/janreges/siteone-crawler | integrations/site-crawlers.md | High | 2026-12-22 content |
| LibreCrawl licence and Windows install | https://github.com/PhialsBasement/LibreCrawl | integrations/site-crawlers.md | High | 2026-12-22 content |
| Community Screaming Frog MCP: MIT, needs paid licence | https://github.com/bzsasson/screaming-frog-mcp | integrations/screaming-frog-mcp.md | High | 2026-12-22 content |
| Official Screaming Frog MCP ships in v24 (page not fetched, search result only; licence need unverified) | https://www.screamingfrog.co.uk/blog/seo-spider-24/ | integrations/screaming-frog-mcp.md | Medium | 2026-12-22 content |
| Google advice on hiring an SEO | https://developers.google.com/search/docs/fundamentals/do-i-need-seo | templates/how-we-work.md | High | 2026-12-22 content |
| Unfair contract terms from 9 Nov 2023; small business under 100 employees or under $10m turnover | https://business.sa.gov.au/news/penalties-for-unfair-contract-terms | templates/sow.md (accc.gov.au blocked fetches) | Medium | 2026-12-22 content |
| Posts with unverified phone numbers may be removed | https://support.google.com/business/answer/7213077 | owner one-pager post-on-gbp.md | High | 2026-12-22 content |
| Ahrefs free AI visibility checker needs no signup | https://ahrefs.com/ai-visibility-checker | templates/prospect-snapshot.md | High | 2026-12-22 content |

| Platform: duda | https://support.duda.co/hc/en-us/articles/26519925447703-URL-Redirects | Duda redirects and SEO settings | Confirmed | 2026-12-22 content |
| Platform: duda | https://support.duda.co/hc/en-us/articles/26519956078103-Site-SEO-AEO-Settings | Duda redirects and SEO settings (read as a search extract; page refuses scripted fetch or not fetched) | Probable | 2026-12-22 content |
| Platform: Elementor | https://elementor.com/help/ | Help hub only; builder notes not confirmed on a page | Unverified | 2026-12-22 link |
| Platform: framer | https://www.framer.com/help/articles/how-to-setup-redirects-to-maintain-seo-ranking/ | Framer redirects and custom code | Confirmed | 2026-12-22 content |
| Platform: framer | https://www.framer.com/help/articles/how-to-add-custom-code/ | Framer redirects and custom code | Confirmed | 2026-12-22 content |
| Platform: godaddy-builder | https://www.godaddy.com/help/back-up-my-website-32228 | GoDaddy site backup and restore (read as a search extract; page refuses scripted fetch or not fetched) | Probable | 2026-12-22 content |
| Platform: godaddy-builder | https://www.godaddy.com/help/restore-my-websites-marketing-site-from-a-previous-backup-32229 | GoDaddy site backup and restore (read as a search extract; page refuses scripted fetch or not fetched) | Probable | 2026-12-22 content |
| Platform: hubspot-cms | https://knowledge.hubspot.com/website-and-landing-pages/change-content-urls | HubSpot URL changes and version restore | Confirmed | 2026-12-22 content |
| Platform: hubspot-cms | https://knowledge.hubspot.com/website-pages/restore-a-previous-version-of-content | HubSpot URL changes and version restore | Confirmed | 2026-12-22 content |
| Platform: joomla | https://docs.joomla.org/Backup_Basics_for_a_Joomla!_Web_Site | Joomla backup and redirects (read as a search extract; page refuses scripted fetch or not fetched) | Probable | 2026-12-22 content |
| Platform: joomla | https://help.joomla.org/proxy/index.php?keyref=Help31%3AComponents_Redirect_Manager | Joomla backup and redirects (read as a search extract; page refuses scripted fetch or not fetched) | Probable | 2026-12-22 content |
| Platform: nextjs-javascript | https://nextjs.org/docs/app/getting-started/metadata-and-og-images | Next.js metadata, redirects, JSON-LD | Confirmed | 2026-12-22 content |
| Platform: nextjs-javascript | https://nextjs.org/docs/app/guides/redirecting | Next.js metadata, redirects, JSON-LD | Confirmed | 2026-12-22 content |
| Platform: nextjs-javascript | https://nextjs.org/docs/app/guides/json-ld | Next.js metadata, redirects, JSON-LD | Confirmed | 2026-12-22 content |
| Platform: shopify | https://help.shopify.com/en/manual/online-store/menus-and-links/url-redirect | Shopify redirects, themes, robots, noindex, collaborators | Confirmed | 2026-12-22 content |
| Platform: shopify | https://help.shopify.com/en/manual/online-store/themes/managing-themes/duplicating-themes | Shopify redirects, themes, robots, noindex, collaborators | Confirmed | 2026-12-22 content |
| Platform: shopify | https://help.shopify.com/en/manual/promoting-marketing/seo/editing-robots-txt | Shopify redirects, themes, robots, noindex, collaborators | Confirmed | 2026-12-22 content |
| Platform: shopify | https://help.shopify.com/en/manual/promoting-marketing/seo/hide-a-page-from-search-engines | Shopify redirects, themes, robots, noindex, collaborators | Confirmed | 2026-12-22 content |
| Platform: shopify | https://help.shopify.com/en/manual/your-account/users/security/collaborator-accounts | Shopify redirects, themes, robots, noindex, collaborators | Confirmed | 2026-12-22 content |
| Platform: squarespace | https://support.squarespace.com/hc/en-us/articles/205815308-URL-mappings | Squarespace URL mappings, export, code, roles | Confirmed | 2026-12-22 content |
| Platform: squarespace | https://support.squarespace.com/hc/en-us/articles/206566687-Exporting-your-site | Squarespace URL mappings, export, code, roles | Confirmed | 2026-12-22 content |
| Platform: squarespace | https://support.squarespace.com/hc/en-us/articles/216107348-Code-based-customizations | Squarespace URL mappings, export, code, roles (read as a search extract; page refuses scripted fetch or not fetched) | Probable | 2026-12-22 content |
| Platform: squarespace | https://support.squarespace.com/hc/en-us/articles/206537297-Contributor-roles-and-permissions | Squarespace URL mappings, export, code, roles (read as a search extract; page refuses scripted fetch or not fetched) | Probable | 2026-12-22 content |
| Platform: static-html | https://developers.google.com/search/docs/crawling-indexing/301-redirects | Google redirect guidance | Confirmed | 2026-12-22 link |
| Platform: webflow | https://help.webflow.com/hc/en-us/articles/33961244069395-Save-and-restore-backups | Webflow backups and redirects (read as a search extract; page refuses scripted fetch or not fetched) | Probable | 2026-12-22 content |
| Platform: webflow | https://help.webflow.com/hc/en-us/articles/33961294898835-How-do-I-set-up-redirects-in-Webflow | Webflow backups and redirects (read as a search extract; page refuses scripted fetch or not fetched) | Probable | 2026-12-22 content |
| Platform: wix | https://support.wix.com/en/article/setting-up-a-301-redirect-for-a-page-on-your-site | Wix redirects, robots.txt, site history | Confirmed | 2026-12-22 content |
| Platform: wix | https://support.wix.com/en/article/editing-your-sites-robotstxt-file | Wix redirects, robots.txt, site history | Confirmed | 2026-12-22 content |
| Platform: wix | https://support.wix.com/en/article/viewing-and-managing-your-site-history | Wix redirects, robots.txt, site history | Confirmed | 2026-12-22 content |
| Platform: woocommerce | https://woocommerce.com/document/woocommerce-pages/ | WooCommerce page setup and product CSV | Confirmed | 2026-12-22 content |
| Platform: woocommerce | https://woocommerce.com/document/product-csv-importer-exporter/ | WooCommerce page setup and product CSV | Confirmed | 2026-12-22 content |
| Platform: wordpress | https://developer.wordpress.org/advanced-administration/security/backup/ | WordPress settings, backup and attachment pages | Confirmed | 2026-12-22 content |
| Platform: wordpress | https://wordpress.org/documentation/article/settings-reading-screen/ | WordPress settings, backup and attachment pages | Confirmed | 2026-12-22 content |
| Platform: wordpress | https://make.wordpress.org/core/2023/10/16/changes-to-attachment-pages/ | WordPress settings, backup and attachment pages (read as a search extract; page refuses scripted fetch or not fetched) | Probable | 2026-12-22 content |
| Business Profile bulk verification: 10 or more locations of one business, no service-area businesses | https://support.google.com/business/answer/4490296 | references/33 | Confirmed | 2026-12-22 content |
| Business groups for shared access to profiles | https://support.google.com/business/answer/6085339 | references/33 | Confirmed | 2026-12-22 content |
| Business group owner and manager roles | https://support.google.com/business/answer/6085300 | references/33 | Probable | 2026-12-22 content |
| Store codes: unique per location; bulk change on existing location duplicates it | https://support.google.com/business/answer/4542487 | references/33 | Confirmed | 2026-12-22 content |
| Facebook Page action button | https://www.facebook.com/business/help/2150969905216708 | references/35 | Probable | 2026-12-22 content |
| Facebook Page categories, up to three | https://en-gb.facebook.com/business/help/376650512904346 | references/35 | Probable | 2026-12-22 content |
| Instagram alt text | https://help.instagram.com/503708446705527 | references/35 | Probable | 2026-12-22 content |
| Instagram location tags come from the connected Facebook Page | https://help.instagram.com/1618893218361276/ | references/35 | Probable | 2026-12-22 content |
| LinkedIn Page admin roles | https://www.linkedin.com/help/linkedin/answer/a541981 | references/35 | Probable | 2026-12-22 content |
| TikTok business account | https://support.tiktok.com/en/using-tiktok/growing-your-audience/switching-to-a-creator-or-business-account | references/35 | Probable | 2026-12-22 content |

| Image SEO: img not CSS, src fallback, file names, alt text | https://developers.google.com/search/docs/appearance/google-images | Image rules in references/28 | High | 2026-12-22 content |
| Image licence metadata (ImageObject or IPTC) | https://developers.google.com/search/docs/appearance/structured-data/image-license-metadata | Optional licence metadata | High | 2026-12-22 content |
| Video indexing: watch page, visibility, thumbnail | https://developers.google.com/search/docs/appearance/video | Video rules | High | 2026-12-22 content |
| VideoObject, Clip and SeekToAction properties; 30 second minimum for key moments | https://developers.google.com/search/docs/appearance/structured-data/video | Snippet and references/28 | High | 2026-12-22 content |
| YouTube chapters | https://support.google.com/youtube/answer/9884579 | First at 00:00, at least 3, each 10 seconds | High | 2026-12-22 content |
| YouTube title limit 100 characters | https://support.google.com/youtube/answer/57404 | Title limit | High | 2026-12-22 content |
| YouTube Audio Library not claimed by Content ID | https://support.google.com/youtube/answer/3376882 | Music rule | High | 2026-12-22 content |
| YouTube Data API: search.list own bucket of 100 calls a day | https://developers.google.com/youtube/v3/determine_quota_cost | Quota note | High | 2026-12-22 content |
| Search Console platform properties (YouTube, Instagram, TikTok, X), gradual rollout | https://support.google.com/webmasters/answer/17148418 | references/28; API access unverified | High | 2026-12-22 content |
| sharp strips metadata by default | https://sharp.pixelplumbing.com/api-output | Image recipe | High | 2026-12-22 content |
| cwebp -metadata defaults to none | https://developers.google.com/speed/webp/docs/cwebp | Image recipe | High | 2026-12-22 content |
| hreflang codes, return links, methods | https://developers.google.com/search/docs/specialty/international/localized-versions | references/29 and hreflang_check.py | High | 2026-12-22 content |
| No automatic redirect by guessed language or IP | https://developers.google.com/search/docs/specialty/international/managing-multi-regional-sites | references/29 | High | 2026-12-22 content |
| Googlebot sends no Accept-Language | https://developers.google.com/search/docs/specialty/international/locale-adaptive-pages | references/29 | High | 2026-12-22 content |
| Free listing surfaces; delivery cost and returns for Australia | https://support.google.com/merchants/answer/13889434?hl=en-AU | Merchant checklist | High | 2026-12-22 content |
| Product data attributes, availability values, 500x500 images from 31 Jan 2027 | https://support.google.com/merchants/answer/7052112?hl=en-AU | feed_check.py and checklist | High | 2026-12-22 content |
| GTIN lengths, check digit, restricted prefixes | https://support.google.com/merchants/answer/6324461?hl=en-AU | feed_check.py | High | 2026-12-22 content |
| identifier_exists values | https://support.google.com/merchants/answer/6324478 | feed_check.py | High | 2026-12-22 content |
| AI-generated product images keep IPTC DigitalSourceType | https://support.google.com/merchants/answer/14743464 | Image recipe and checklist | High | 2026-12-22 content |
| Free local listings include Australia, opt-in | https://support.google.com/merchants/answer/14615117 | Ecommerce playbook; client eligibility unverified | High | 2026-12-22 content |
| Merchant listing markup, shipping and returns | https://developers.google.com/search/docs/appearance/structured-data/merchant-listing | Ecommerce playbook | High | 2026-12-22 content |
| Faceted navigation: block, 404 empty, fixed order | https://developers.google.com/crawling/docs/faceted-navigation | Ecommerce playbook | High | 2026-12-22 content |

| Gemini API Google Search grounding: generateContent with google_search tool; Gemini 3+ billed per search query, 5,000 free a month on paid tier then USD 14 per 1,000, 1,500 a day default; no grounding on free tier for Gemini 3.x; free tier content used to improve products | https://aistudio.google.com/docs/google-search and https://aistudio.google.com/docs/pricing | ai_prompt_runner.py defaults and warnings | Confirmed | 2026-12-22 content |
| Cloud Natural Language: 5,000 entity units free a month then USD 1.00 per 1,000; 1 unit is 1,000 characters | https://cloud.google.com/natural-language/pricing | entity_gap.py budget | Confirmed | 2026-12-22 content |
| Natural Language v1 Entity returns salience; v2 Entity does not | https://docs.cloud.google.com/natural-language/docs/reference/rest/v1/Entity and .../v2/Entity | entity_gap.py uses v1 | Confirmed | 2026-12-22 content |
| DataForSEO Google organic per 10 results: standard USD 0.0012 then 0.0006; live 0.004 then 0.002 | https://dataforseo.com/pricing/serp/google-organic-serp-api | dfs_client.py estimates (ROADMAP quoted Maps prices only) | Confirmed | 2026-12-22 content |
| DataForSEO Maps per 100 results: standard USD 0.0006, live 0.002 | https://dataforseo.com/pricing/serp/google-maps-serp-api | dfs_client.py estimates | Confirmed | 2026-12-22 content |
| SerpApi free plan: 250 searches a month, 50 an hour | https://serpapi.com/pricing | ledger cap and SerpBear budget maths | Confirmed | 2026-12-22 content |
| SerpBear: MIT, 2,223 stars, pushed 2026-10-30; scrape frequency includes Weekly; supports serper.dev, serpapi.com, SearchApi, ValueSERP; has a proxy mode; Search Console integration | https://github.com/towfiqi/serpbear | integrations/serpbear.md | Confirmed | 2026-12-22 content |
| SiteOne Crawler JSON output: results, summary, tables (seo, redirects); MIT | https://github.com/janreges/siteone-crawler/blob/main/docs/JSON-OUTPUT.md | siteone_to_triage.py field names (read from source, not tested on a live run) | Evidence informed | 2026-12-22 content |

| ACMA numbers reserved for creative works | https://www.acma.gov.au/phone-numbers-use-tv-shows-films-and-creative-works | Fictional phone numbers in examples/ (F4) | Confirmed | 2026-12-22 content |
| UptimeRobot free plan | https://uptimerobot.com/pricing/ | 50 monitors, 5 minutes, commercial use; SSL monitoring on free plan is inconsistent on the page (E5) | Confirmed (SSL unverified) | 2026-12-22 content |
| Uptime Kuma monitors and expiry alerts | https://github.com/louislam/uptime-kuma | MIT; keyword and DNS monitors with conditions; certificate and domain expiry day lists (E5) | Confirmed (source read) | 2026-12-22 content |
| Internet.nl test coverage | https://internet.nl/faqs/report/ | HTTPS, security headers, DNSSEC, SPF, DKIM, DMARC (E5) | Confirmed | 2026-12-22 content |
| Anonymised (rare) queries are left out of Search Console tables; chart totals include them unless a query filter is applied | https://developers.google.com/search/blog/2022/10/performance-data-deep-dive | references/19; long-query totals from gsc_opportunities.py are understated | Confirmed | 2026-12-22 content |

## Related projects and what was actually used
See THIRD_PARTY_NOTICES.md for licences and credit. Read in full for v2.1: coreyhaines31/marketingskills (CRO, form, conversion tracking snippets), EshaRana17/claude-seo-skill (keywords, brief), SiteOne Crawler and Lighthouse CI (README and configuration docs). AgriciDaniel/claude-seo was only seen in a summary; nothing taken. Keep one set of instructions in this skill to avoid contradictory guidance from overlapping skills.
