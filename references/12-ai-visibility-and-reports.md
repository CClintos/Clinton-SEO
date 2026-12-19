# AI search visibility: reports, prompt tracking, cadence

## Facts to keep straight
- Google says its AI features use normal ranking systems and need no special markup or llms.txt. Better organic ranking is the main lever for AI Overviews.
- Research on large samples of AI answers (arXiv 2610.15033, 143k answers) found citations track retrieval rank and how well the title and best paragraph match the question; FAQ markup and author boxes showed no within site effect; third party pages that name a small brand strongly raised the chance ChatGPT names it. Read: be mentioned on other sites, rank well, write clear pages. Treat as one study.
- Do not mass produce pages or pay for mentions (Google scaled content abuse and inauthentic mention warnings).

## Free reports (check what the owner's account shows)
- Google Search Console: Performance, Generative AI report (beta, may be web UI only): AI impressions, clicks, CTR, query groups where rolled out.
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
