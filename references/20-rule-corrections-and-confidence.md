# Rule corrections and confidence labels

Some rules in this skill came from one static site project (Adroit). They are defaults, not universal SEO laws. This file overrides conflicting wording in earlier references.

## Label every recommendation
- Confirmed: stated in official documentation (Google Search Central, Bing Webmaster, Australian regulators) or directly measured on the client's site.
- Evidence informed: credible research or repeated observation, but not official.
- Experimental: plausible, not validated. Say so, keep it low priority, never present as fact.
Put the label in audit findings and plans (the audit template has a column).

## Corrected rules
| Earlier rule | Now |
|---|---|
| About 2 new pages a week | No universal rate. Publish when a page is useful, accurate, approved and linked. Scaled content abuse is about purpose and value, not frequency. Slow down when quality or indexing problems appear. |
| 5 to 8 FAQs per page | Only questions real buyers ask. Zero is fine. |
| FAQPage schema on service pages | Google stopped showing FAQ rich results for all sites from 7 May 2026 and removed the docs on 15 Jun 2026. Never sell FAQ markup as a search feature. Visible FAQs that answer real questions still help readers; the markup is optional. |
| HowTo markup, own review stars | HowTo rich results are deprecated (gone since Sep 2023). Review stars from a business's own reviews on LocalBusiness or Organization pages are not eligible. Do not add either for a SERP feature. |
| Title 50 to 60 characters | Display guideline. Google sets no fixed limit; titles get truncated by pixel width. Be accurate and specific; front load the key phrase. |
| Description 140 to 155 characters | Same. Write an accurate, appealing summary. Google may rewrite it. |
| 3 inbound links per new page | Make the page discoverable with meaningful internal links from relevant pages. No magic number. |
| Lighthouse on every page | Test one page per template first (home, service, guide, contact), then investigate pages that matter. A perfect score does not guarantee rankings. |
| Local and AI trail organic | Different channels with different drivers (proximity and reviews for maps; citations and brand mentions for AI). Track each separately. |
| Always name authors and reviewed dates | Where it adds trust (expert, health, finance, legal, technical content). Do not fake or bump dates. |
| Maintain llms.txt | Optional, low evidence. Google Search ignores llms.txt and Markdown copies, and needs no AI-specific files, markup or chunking. Some third party tools may read it. Never present it as a ranking or AI visibility lever. |
| Make pages for each AI query variant | No. Separate pages for every query variation or fan-out query break Google's scaled content abuse policy (in force since the 5 Mar 2024 spam update; site reputation abuse is a separate policy). Business Profile and Merchant Center data do help AI answers. |
| Use the Indexing API to get pages indexed faster | Only for JobPosting pages and livestream (BroadcastEvent in VideoObject) pages, default 200 publish requests a day. Fine for a client that is hiring (job pages); never for service or blog pages. |
| Custom Search JSON API for rank or SERP checks | Closed to new customers and discontinued on 1 Jan 2027. Do not build on it. |
| Parasite SEO: rent a section of, or publish on, an authority site to rank | Do not recommend. Google's site reputation policy targets third-party content published on a host site mainly to exploit the host's ranking signals, usually with little first-party oversight; enforcement is by manual action, revised in Aug 2026. It also means a client must never host sponsored or rented third-party pages on their own site to rank them. Not abuse (per Google): wire and press-release sites, syndicated news, user-generated areas, columns, properly handled sponsored content, affiliate links. Safe alternatives: a genuine expert guest article with a real byline, directory and Business Profile listings, partner content the host actually supervises. If an unexplained off-topic section appears on a client domain, treat it as a possible hack. |
| Buy an aged or expired domain to inherit its rankings | Only for the client's own real business. Using an old domain for an unrelated topic is expired domain abuse. Run templates/domain-purchase-check.md first. |
| Write 30 suburb pages, one per suburb | No. Near-identical suburb pages are doorway pages, and many of them risk scaled content abuse. Gate new pages with templates/location-page-gate.md (3 or more unique data points, a launch batch of 5 to 10). The page counts and unique-content percentages in the gate are an upstream heuristic, not Google numbers: Google publishes none. |
| Block Google-Extended to stay out of AI Overviews | Google-Extended does not affect Search, AI Overviews or AI Mode. It is not training only either: blocking it also limits use of the site for answers in products such as the Gemini app. noindex removes a page from Search entirely. nosnippet and max-snippet stop AI Overviews and AI Mode using the text but also cut the normal snippet. Search Console's "Search generative AI control" opts a site out of AI features in Search and Discover; it does not cover model training. Owner decision. |
| Publish a "best X in our city" list with the client at number one | No. These lists are reported to have nearly vanished from AI Overview links between June and December 2026 (Evidence informed: 64 US software searches). Build the service page and real proof instead (references/12). |
| Claim a ChatGPT business profile to rank in ChatGPT | Claim it for accurate details and free mention counts. OpenAI says claiming does not guarantee more visibility (references/12). |
| Run copy through an AI detector | No. Detectors are unreliable (OpenAI withdrew its own in Jul 2023: 26% caught, 9% false positives). Google rewards helpful content however it is made; judge copy by usefulness, accuracy and voice. |
| Improve the E-E-A-T score | There is no E-E-A-T score. Google says it is not a specific ranking factor; show real experience, named experts and trust signals because they persuade buyers. |
| Keyword Planner or Trends gives search volumes | Keyword Planner often shows ranges (for example 100 to 1K) when an account spends little or nothing on ads. Trends is relative 0 to 100, not counts. pytrends is archived (last push Aug 2024); do not build on it. Label volumes as ranges or estimates. |
| Search Console has no AI data | Out of date. Search Console has Search Generative AI performance reports (AI Overviews and AI Mode combined, all sites from 31 Aug 2026; clicks and CTR from 1 Dec 2026; AI query groups and impression share rolling out gradually). AI Overviews and AI Mode cannot be separated. |
| Update pages often to stay fresh | Updating often does not make a page High Quality, and never updating does not make it Low. Change it when the facts change. The January 2027 core update will look at freshness; its details are unknown. |
| A rank tracker shows nothing past position 30, so the ranking is lost | Not shown. Since about 16 December 2026 signed-out desktop results are reported to stop after three pages (Evidence informed, could change). Say "not checked beyond position 30" and check Search Console first. |
| Branded clicks fell in Search Console, so brand demand fell | Check the date. From 5 December 2026 the branded filter classifies more precisely and may show fewer clicks and impressions; Search did not change. |
| Old pages are low quality, or a new date makes them fresh | Google's rater guidelines (section 9.4) rate fake dates meant to make old content look new as Low or Lowest, and say an old page can still rate High when it is clear it is not updated. Raters do not set rankings: rater guidance, never "a penalty". |
| A long question with several parts needs a page per part | Rater guidelines section 12.7.6 covers how raters judge multi-part queries (rater guidance, not a ranking rule). Improve the one page so it answers the parts a buyer needs. |
| Keep redirects 180 days | For site moves Google says keep redirects as long as possible, generally at least 1 year. 180 days is only the Change of Address tool minimum. Keep them indefinitely where cheap. |
| Show testimonials | Check the industry. Regulated Australian health services restrict testimonials about clinical aspects (Ahpra advertising rules); finance and legal have their own rules. See playbooks/industries. |

Sources and check dates for each row: sources/evidence-register.md.

## Seasonality and period rules
Compare like with like. Seasonal businesses: compare year on year, not month on month. Use longer windows (at least 28 days, ideally 3 months) before judging. Note holidays, tax time, weather and price changes in the change log.

## Do not rely on
Invented search volumes, "keyword density" targets, guaranteed rankings, link schemes, mass generated pages, fake reviews, hidden text, or any claim you cannot trace to a source.
