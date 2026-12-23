# AI assistant traffic in GA4 (custom channel group)

Visits from ChatGPT, Perplexity, Gemini, Copilot, Claude and similar tools land in Referral (or Direct) by default, which hides them. Two options, use one:

## Option 1: GA4's own "AI Assistant" default channel
Since mid May 2026 GA4's default channel group includes **AI Assistant**: sessions whose medium is `ai-assistant`, which GA4 sets when the referrer is an AI assistant it recognises (examples given: ChatGPT, Gemini, Claude). Google AI Overviews and AI Mode are not included. Google publishes examples only, not the full source list, and visits with no referrer still land in Direct, so it is reported to undercount. Nothing to set up; check it exists in the property (Reports > Acquisition > Traffic acquisition, Session default channel group). Source: support.google.com/analytics/answer/9756891 (checked 2026-12-20).

## Option 2: your own channel group (recommended for reporting to clients)
Admin > Data display > Channel groups > Create new channel group (copy of the default group).

1. Add a channel named **AI assistants**.
2. Condition: **Session source** matches regex (anchored, whole hostname only):
   ```
   ^(chatgpt\.com|chat\.openai\.com|perplexity\.ai|www\.perplexity\.ai|gemini\.google\.com|copilot\.microsoft\.com|claude\.ai|chat\.deepseek\.com|grok\.com|meta\.ai|you\.com)$
   ```
3. Drag the channel **above Referral** (channel rules are evaluated top down; below Referral it never matches).
4. Save. Custom channel groups also apply to past data, so you can report earlier months straight away.

Rules:
- Never add google.com or bing.com: AI Overviews and AI Mode clicks arrive as normal Google organic and cannot be split out in GA4's channel reports or tied to leads. For impressions, clicks and CTR by page use the Generative AI report in Search Console, or the same data in GA4's Search Console collection (references/12).
- ChatGPT often appends `utm_source=chatgpt.com`, so the session source is already `chatgpt.com`; check Traffic acquisition for other spellings and add exact hostnames only.
- Traffic from the desktop and phone apps often sends no referrer and lands in Direct. Pair this with the "How did you hear about us?" field (references/12) before claiming AI is or is not sending leads.
- Review the list every quarter: new assistants appear and hostnames change.

Credit: hostname list idea from saurabhsharma2u/search-console-mcp (`ai_traffic`, MIT); regex and wording written for this skill.
