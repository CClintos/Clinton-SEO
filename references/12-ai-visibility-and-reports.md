# AI search visibility: reports, prompt tracking, cadence

Contents: Facts; Crawler access; Crawler policy; Google Search Console; Other free reports; Monthly loop; Prompt panel; Claim the business in ChatGPT; Measures; Off-site; Myths; Opt-out; Entity; Free snapshots; Cadence; Local sources; Benchmark.

## Facts to keep straight
- Google says its AI features use normal ranking systems and need no special markup, llms.txt, Markdown copies or content chunking. Better organic ranking is the main lever for AI Overviews. Business Profile and Merchant Center data also feed AI answers.
- Research on about 158,000 AI answers from ChatGPT, Gemini and Perplexity (Chen and Koudas, arXiv 2610.15033, Oct 2026 preprint) found the engine's retrieval step explains far more about which pages get cited (32%) than page features such as FAQ blocks or structured data (2.8%), and models favour brands they already know. Read: be mentioned on other sites, rank well, write clear pages. Treat as one study.
- Do not mass produce pages, make a page per AI query variant, or pay for mentions (Google scaled content abuse policy).

## Can the AI crawlers reach the site? (check first)
A firewall or security plugin can silently block an AI search crawler, so the business disappears from those answers while the site looks fine. Run `python scripts/ai_crawler_check.py https://client.example.com.au` before any visibility work. It reads robots.txt per bot (a bot's own named group replaces the `*` group) and then fetches key URLs with each search bot's user agent, flagging challenge pages, redirects, a different status, over 30% less text and a different noindex or title. Three purposes, kept apart:
| Purpose | Bots (examples) | If blocked |
|---|---|---|
| search (appear in answers) | OAI-SearchBot, Claude-SearchBot, PerplexityBot, Bingbot, Googlebot | FAIL: the site cannot be cited by that engine |
| user-fetch (a person asked about your page) | ChatGPT-User, Claude-User, Perplexity-User, Google-Agent | WARN: some vendors say robots.txt may not apply to these |
| training (model training) | GPTBot, ClaudeBot | a business choice, not a lead problem |
| training and answers outside Search | Google-Extended | WARN: Google-Extended does not affect Search or AI Overviews, but when blocked Google may no longer look the site up for answers in products such as the Gemini app |
OpenAI says OAI-SearchBot and GPTBot are independent, so a client can allow search and opt out of training. A Cloudflare managed robots.txt or Content-Signal block is a Cloudflare setting that can disallow crawlers you want; check it. The test changes only the user agent from your own IP, so a firewall that verifies bots by IP needs its event log checked too. Never fix a block by IP-blocking crawlers; use the vendors' published IP lists (listed in the script's output). Bot list: data/ai-bots.json (vendor facts checked 2026-12-20).

## Crawler policy by bot
| Bot | Purpose | Note |
|---|---|---|
| OAI-SearchBot | search and citation | the only robots signal behind "citable in ChatGPT search" |
| Claude-SearchBot | search and citation | Anthropic |
| PerplexityBot | search and citation | |
| Bingbot | search | also feeds Copilot |
| ChatGPT-User, Perplexity-User | user asked | may not follow robots.txt |
| Google-Agent | user asked | Google says user-triggered fetchers generally ignore robots.txt |
| Claude-User | user asked | honours robots.txt; blocking it may reduce visibility |
| GPTBot, ClaudeBot, CCBot | model training | business choice |
| Google-Extended | training and grounding opt-out token | not a Search control; blocking it also limits use of the site for answers in other Google AI products such as the Gemini app (https://developers.google.com/search/docs/fundamentals/gen-ai-controls, checked 2026-12-23) |
| Applebot-Extended | training opt-out label only | does not crawl |

Google plans to support a shared AI-training robots.txt token in 2027. If it opts out and Google-Extended is not named, Google plans to treat Google-Extended as disallowed. Not live (https://developers.google.com/search/blog/2026/10/ai-training-control).
Default for lead-generation clients: allow search, allow AI input (answers), decide training per client with the owner. Leave Google-Extended allowed unless the owner accepts losing Gemini app answers as well as opting out of training. From 30 Oct 2026 Anthropic says it recognises a machine-readable "no AI training" signal based on an IETF draft; a robots.txt rule naming ClaudeBot overrides the general signal (Anthropic support page). Cloudflare's managed robots.txt can add `Content-Signal: search=yes, ai-train=no, use=reference` and Disallow training bots including Google-Extended and Applebot-Extended when its bot preference setting is on; check what a client's site actually serves. Content Signals are a preference, not a block.

## Google Search Console generative AI report
Google's Search Console report covers AI Overviews and AI Mode together: they cannot be separated, it excludes the Gemini app and Search Labs, and Discover has its own separate generative AI report. Dimensions are page, country, date and device. AI query groups with impression share are rolling out gradually; the API has no query or position breakdown. It shows clicks, impressions and CTR (support page), and reached all properties on 31 Aug 2026. The API's `scope=generativeAi` returns this data without position; AI rows are a subset and are never added to default totals (references/21).

## Other free reports
- **Bing Webmaster Tools, AI Performance** (public preview since 10 Feb 2026): total citations, average cited pages, sampled grounding queries, page-level citations, trends; June 2026 added Intents, Topics, Citation Share and Compare (preview). Citations are not clicks; Citation Share is not a ranking. Export by hand.
- **Microsoft Clarity, AI Visibility Citations** (generally available 13 May 2026): page citations, share of authority, AI referral traffic, queries and cited pages. Needs the Clarity tag; domain verification may be needed via Bing Webmaster Tools or Search Console; one domain per project.
- **GA4, Generative AI report** (reported live for most properties mid December 2026): impressions, clicks and CTR by landing page, country and device for Google's AI features. Link Search Console to GA4 first. The Search Console collection is unpublished by default: publish it under Reports, Library (https://support.google.com/analytics/answer/10737381, checked 2026-12-23). It is Search Console data shown in GA4: it does not show leads, and it must not be added to the Search Console figures.
- **GA4, AI assistants:** traffic by source for chatgpt.com, perplexity, copilot, gemini, claude; filter landing pages. Add "AI assistant" (with names) to "How did you hear about us?". See tracking/snippets/ai-assistant-channel.md.
- Cloudflare AI Crawl Control only if DNS already moves there; do not move DNS for it. Server logs for AI crawlers if the host provides them.

## Monthly loop (free, in this order)
1. Bing AI Performance export. 2. Search Console generative AI report. 3. Clarity citations. 4. GA4 AI referrals and "how did you hear". 5. The prompt panel. 6. Optionally an API runner later, labelled a proxy for what people see.

If rank positions sit beside these figures: results past position 30 may be missing from about 16 December 2026 (trade press; references/08). Read that as "not checked", not as lost visibility.

## Prompt panel
Use templates/ai-prompt-panel.md: 20 buyer prompts (10 service plus suburb, 5 comparison or "best near me", 5 problem questions), seeded from Bing grounding queries and Search Console query groups, with no client data. Run the same list monthly in ChatGPT, Gemini, Copilot and Perplexity, logged out, same location. Record in templates/ai-visibility-tracker.csv. Targets are goals, not promises. Paid trackers wait until day 90 and only if the manual run shows a gap (references/31). Do not run screen-scraping trackers: they are likely to breach the platforms' terms.

## Claim the business in ChatGPT (Business Hub, checked 2026-12-23)
Free, and no ads account is needed. OpenAI's help page (https://help.openai.com/en/articles/20001635-setting-up-your-business-on-chatgpt) says some local listings outside the US can be claimed with the business phone number or website domain, and eligible online businesses can add a profile. Trade press reports it opened to more service businesses about 10 December 2026. An Australian local claim has not been tested here (unverified), so say "we will check whether yours can be claimed".
1. The owner signs in with an account the business keeps, not the agency's. Search Business Hub for the business and match the website, street address and city.
2. Listing found: claim it with a method it offers (phone, business email, website domain). Not found: use "create" only if Business Hub offers it. Do not claim another location or add a local business as an online one to get through.
3. Domain checks can use a DNS record, a meta tag or a file. DNS and website changes need the owner's approval and a backup (references/06).
4. Make name, address, phone, hours and services match the Business Profile and website. Log it in templates/listings-register.csv.
5. Record mentions and website clicks monthly beside the prompt panel. They are not enquiries.
- Never sell this as a ranking or recommendation boost: OpenAI says claiming does not guarantee more visibility or control what ChatGPT recommends, and that advertising does not influence its answers.
- The optional business agent answers customers from what the owner supplies. Leave it off until the owner has approved every answer source and someone checks the chats. Regulated clients: references/23 first.

## Measures (adapted from elmohq/elmo, MIT)
Count a mention only when the name, an alias or the domain clearly matches. Record share of voice (business mentions against all businesses named), position in the list, the quoted sentence and its sentiment, cited domains by class (own, competitor, social, directory, institutional) and any follow-up (fan-out) searches shown. Keep the raw answer so numbers can be recomputed.

## Off-site is where answers come from
Cited third-party domains become listings, press, associations, social profiles, honest Reddit participation or video answers. Check each client's own cited sources monthly; never hard-code a list of "most cited" sites. Studies suggest a lean toward earned media (arXiv 2509.08919) and a correlation between brand mentions and AI visibility (Ahrefs research): correlation only, treat as experimental.

## Myths we do not sell (Google's AI optimisation guide)
Google Search does not use llms.txt or other AI-only files; no special markup or AI schema is needed; no chunking and no ideal page length; no special phrasing or extra long-tail wording; seeking artificial mentions does not help; structured data is not required. To be eligible a page must be indexed, snippet-eligible and crawlable, and the site not excluded from generative AI features. llms.txt is optional, lowest priority (templates/llms.txt).

On about 20 December 2026 a Google Cloud post recommending llms.txt was reported and then removed (trade press). Google's Search documentation still says it is not needed, and that documentation is the one to follow for Search: never present llms.txt as a ranking or AI visibility lever.

**"Best X in Sydney" lists that put the client first: do not write them.** In a sample of 64 US software searches, company lists naming their own product fell from 37% of AI Overview links in June 2026 to 2% in December, while vendors' own product and home pages rose from 12% to 45%. A Google Search vice president replied that there had been "lots of changes" (Lily Ray data, trade press, checked 2026-12-23). Evidence informed: one small sample, not local services. A list that hides who wrote it can also mislead buyers (references/23). Do this instead: a clear service page with real proof, a "how to choose" guide with no ranking, and honest inclusion in lists other people publish.

## Opt-out for regulated clients
If an owner wants out of AI features, use Search Console's generative AI setting (confirm the current steps in Google's help, not verified here) rather than nosnippet, and warn that visibility in AI answers will be lost.

## Entity and pitch snapshots
Wikidata only with serious public sources and conflict-of-interest disclosure; never Wikipedia for a single-location small business. Keep sameAs links consistent (Business Profile, Bing Places, Apple Business, LinkedIn, Facebook, Instagram, ABR, associations). Google's Knowledge Graph Search API is a legacy, optional check (Google points new users to Cloud Enterprise Knowledge Graph). For a free pre-sales snapshot use a vendor's free checker with the MSP's own details, never client personal information.

## Recheck cadence (set dates, put them in the decisions list)
- Indexing of new pages: 3 to 7 days after publishing (URL Inspection; request indexing for at most 2 to 3 URLs a day).
- Day 7: impressions trend, GA4 sources, errors.
- Day 28: clicks, average position, AI reports (GSC, Bing), prompt run.
- Monthly thereafter. Judge by impressions and indexed pages first; clicks and leads lag.

## Local and country sources
Cite official sources from the business's own country (regulator, government statistics, standards bodies). Label overseas data as overseas. Check consumer, marketing and privacy rules before surveys or outreach (consent, unsubscribe, sender identity, de-identify results, suppress small groups, say "respondents", minimum sample).

## Fixed AI visibility benchmark (reproducible)
Keep results comparable month to month. Record in templates/ai-visibility-tracker.csv with these fixed fields: date, platform and mode, location setting, logged in or out, exact prompt text, result (named yes or no, position in list), cited URLs, inaccurate facts about the client, and who else was named.
- Run each prompt twice in the same session window; note if the answer changes on repeat. Differences by area and buyer scenario (home owner vs business) are worth testing for important prompts.
- Source analysis: list the external sites cited. If a particular association, directory or publisher keeps getting cited for the client's category, find out whether the client can legitimately be included there (membership, listing, expert quote, case study). Never buy or fake mentions.
- Accuracy: if an AI tool states wrong business information, fix the source it draws on (website, listings, profiles), then recheck. For Google AI answers: correct the page and request a recrawl; if the page is right and the answer is wrong, use the Feedback link under the answer. The Removals tool hides the page from all of Google Search for about 6 months, so it is a last resort (https://developers.google.com/search/docs/fundamentals/gen-ai-attribution-factuality, checked 2026-12-23).
- Referral value: check GA4 for AI referrals and the "how did you hear about us" answers. Report whether AI visits produce enquiries, not just visits.
- Google's guidance for AI search is the same foundations: useful content, accurate business information, normal ranking. Treat special AI only tricks as experimental (references/20).
