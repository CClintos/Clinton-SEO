# AI search visibility: reports, prompt tracking, cadence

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
| training (model training) | GPTBot, ClaudeBot, Google-Extended | a business choice, not a lead problem; Google-Extended does not affect Search or AI Overviews |
OpenAI says OAI-SearchBot and GPTBot are independent, so a client can allow search and opt out of training. A Cloudflare managed robots.txt or Content-Signal block is a Cloudflare setting that can disallow crawlers you want; check it. The test changes only the user agent from your own IP, so a firewall that verifies bots by IP needs its event log checked too. Never fix a block by IP-blocking crawlers; use the vendors' published IP lists (listed in the script's output). Bot list: data/ai-bots.json (vendor facts checked 2026-12-20).

## Free reports (check what the owner's account shows)
- Google Search Console: Search Generative AI performance reports (all sites since 31 Aug 2026): AI Overviews and AI Mode combined, plus Discover AI features. Impressions at launch; clicks, CTR, AI query groups and impression share rolling out from Dec 2026. The main Performance report still counts this traffic under Web.
- Bing Webmaster Tools: AI Performance (Copilot citations, cited pages, grounding queries). Citations can stop when pages change: note dates.
- GA4: Traffic acquisition by source for chatgpt.com, perplexity, copilot, gemini, claude (referral or direct); filter landing pages. Add a "How did you hear about us?" option set that includes ChatGPT, Claude, Gemini, Copilot, Perplexity, Google, Bing, LinkedIn, directory, referral, chamber. Send the answer to GA4 as an event parameter.
- Cloudflare AI Crawl Control only if DNS already moves there; do not move DNS for it.
- Server logs or host stats for AI crawlers if available; some hosts block training bots. Blocking is the owner's decision.

## Prompt tracking (free, manual first)
1. Build a fixed list of about 20 buyer prompts: category plus location, category plus sector, comparison and "how to choose", problem questions, and 3 to 5 branded checks. Use the country's real wording and spelling. Keep prompts generic, with no client data.
2. Run the same list monthly in ChatGPT, Gemini, Copilot and Perplexity (logged out or a clean profile, same location setting). Record: prompt, tool, date, who is named, whether the business is cited, what URL.
3. Track: number of prompts naming the business, competitor frequency, which pages and third party sources get cited.
4. Targets as ranges, for example named in 3 of 20 prompts at 30 days, 6 of 20 at 90 days. These are goals, not promises.
5. Paid AI trackers wait until day 90, and only if the manual run shows a gap worth measuring. Script or API runs only with the owner's approval.
6. Use findings to find who to get mentioned by: lists, directories, associations, media, expert quotes.
Template: templates/ai-visibility-tracker.csv.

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
- Accuracy: if an AI tool states wrong business information, fix the source it draws on (website, listings, profiles), then recheck.
- Referral value: check GA4 for AI referrals and the "how did you hear about us" answers. Report whether AI visits produce enquiries, not just visits.
- Google's guidance for AI search is the same foundations: useful content, accurate business information, normal ranking. Treat special AI only tricks as experimental (references/20).
