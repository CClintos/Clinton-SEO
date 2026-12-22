# Links, digital PR and mentions

Earned local links and mentions build authority and are what AI assistants read. Bought links can lead to a manual action. The default client agreement line is: "we never buy links". Sources and dates: sources/evidence-register.md (checked 2026-12-22). Google pages are CC BY 4.0, paraphrased.

Contents: Link risk table; Disavow; Free backlink sources; Outreach; Journalist requests; Mention monitoring; Broken links; AU local link catalogue; Data stories.

## Link risk table
Headings follow Google's spam policies page (developers.google.com/search/docs/essentials/spam-policies).

| Risk | Google policy heading | Examples | What we do |
|---|---|---|---|
| Red | Link spam | Buying or selling links that pass ranking credit, including goods, services or free products for a link; excessive link exchanges; automated link building; optimised-anchor links in guest posts, advertorials or press releases; low quality directories and bookmark sites; keyword links in widgets, footers or templates; forced links in contracts; private blog networks (a link scheme) | Never |
| Red | Expired domain abuse | Buying an old domain to reuse its ranking power for something else | Never; see templates/domain-purchase-check.md |
| Red | Site reputation policy | Third-party content placed on a strong site mainly to borrow its ranking signals | Never host or place it |
| Red | Hacked content / Hidden text and link abuse | Links injected into a site, hidden links | Clean up (references/27) |
| Amber | Link spam (only if not qualified) | Paid sponsorship, membership, paid directory listing, sponsored article, gifted product | Allowed when the link has `rel="sponsored"` (or `nofollow`) and the payment is disclosed |
| Amber | Link spam (excess) | Reciprocal links between real partners | Fine when natural; not a page built only to swap |
| Green | none | Unlinked mentions, supplier and dealer pages, association and chamber listings, local news, expert quotes, useful free resources | Do these |

Qualify outbound links: `rel="sponsored"` for paid, `rel="ugc"` for user content, `rel="nofollow"` otherwise (developers.google.com/search/docs/crawling-indexing/qualify-outbound-links).

If an owner insists on buying followed links: say once that Google may ignore them and that large or obvious patterns can bring a manual action. We do not do it. A written acceptance of the risk does not change this, so never offer it as an option, conditional or otherwise. Offer earned links, or paid placements marked `rel="sponsored"`, instead.

## Disavow
The default answer is **no**. Google says most sites do not need it.

1. Is there a manual action for unnatural links (templates/manual-action-lookup.md), or are there many artificial links that make one likely? If no, stop.
2. Were removals tried first (ask the site owner, stop the paid campaign, remove your own links)? If no, do that and keep a log.
3. Only then build a file for the links that could not be removed. Owner approves it.
4. Never disavow because of a third-party "toxicity" score. Random spammy links from strangers are normally ignored.

File rules (support.google.com/webmasters/answer/2648487):
- A `.txt` file in UTF-8 or 7-bit ASCII, one URL or `domain:example.com` per line, `#` for comments.
- Maximum 100,000 lines (comments and blank lines count) and 2 MB. URLs up to 2,048 characters.
- A new upload replaces the old list, so always start from the current file.
- Domain properties are not supported: upload to a URL-prefix property. http and https are separate.
- It takes a few weeks to take effect.

## Free backlink sources
| Source | What you get | Limits and notes |
|---|---|---|
| Google Search Console, Links | Links to your verified site | Single tables stop at 1,000 rows. Use the "Latest links" and "More sample links" exports, up to 100,000 rows. It does not show nofollow |
| Bing Webmaster Tools, Backlinks | lets you view backlinks to other sites and compare against up to 2 other sites | Compare limit and CSV export unverified (help page did not load); check the live screen, and the live screen wins |
| Ahrefs Free (Ahrefs Webmaster Tools) | Backlinks and keywords for verified sites | 1,000 backlinks and keywords visible at once |
| Moz Community | Basic domain and link checks | About 10 queries a month (unverified) |
| OpenLinkProfiler | Free backlink lookup | Online on 2026-12-22; needs signup and email check; limits not published |
| Common Crawl host and domain ranks | Advanced: is a domain in the web graph, and its rank | Several GiB per file (host ranks about 4.9 GB and domain ranks about 2.7 GB compressed for the Sep to Nov 2026 release). Check the current release on commoncrawl.org/web-graphs before downloading |

With Common Crawl alone, report **Not Assessed**, never a health score: it has no anchor text or page detail (rule adapted from claude-seo, MIT). Say which source each number came from. Every free source is a sample.

## Outreach
Adapted from coreyhaines31/marketingskills link-building and public-relations (MIT), localised to Australia. Messages: templates/outreach-templates.md. Tracking: templates/link-prospects.csv.

1. Start from the page that needs authority, not from a domain score. Find prospects: unlinked mentions (`"business name" -site:yourdomain.com.au`), suppliers, associations, competitors' linking pages, pages AI assistants cite for the client's questions.
2. Keep only relevant and real sites (named people, real traffic, no "links for sale" page). Third-party authority scores only sort the list.
3. Name their page, ask one thing, give the exact URL, stay near 100 words, offer something real, never money for a followed link.
4. One follow-up about a week later, then stop.
5. Owner approves every message. Spam Act (references/23): identify the sender and give a free opt-out; honour it within 5 working days. Only write to a work address the person or business published for that kind of contact (inferred consent rule for published addresses: confirm on acma.gov.au, unverified).
6. Do not mislead (ACL, references/23): no invented relationship, result or award.
7. Fix lost links first: redirect 404 pages that have links (references/26).

## Journalist requests
Name a real expert (templates/expert-profile.md). Every pitch is written by a person and approved by the expert; platforms may check for AI text. Log in templates/journalist-response-log.csv.

| Platform | Free tier | Status |
|---|---|---|
| SourceBottle (start here, Australian) | Expert profile, 10 keywords, free call-outs by email; sending your own pitches is paid ($25 a pitch or $65 a month, currency not stated on the table) | Pricing page read |
| HARO | Free daily queries by email. Run by Featured, which says it runs AI detection on pitches | Free: page read. Owner and detection: announcements, secondary |
| Qwoted | 2 pitches a month, delivered after a 2 hour delay | Pricing page read |
| Source of Sources | Free; off-topic replies can get you removed; no sales pitches | Page read |
| MentionMatch (was Help a B2B Writer) | Free for sources | Unverified |
| Connectively | 3 answers a month free | Unverified (third-party listing) |
| #journorequest saved search | Free, fast | Check the source is real |

## Mention monitoring
Google Alerts and Talkwalker Alerts (free) for the business, owner and expert names. F5Bot (free tier: Reddit, Hacker News, Lobsters). Turn unlinked mentions into an outreach row. A negative mention is a response decision (references/24), not a link ask.

## Broken links
Crawl a prospect's resource page with lychee (link checker), check the dead URL in the Internet Archive (availability API, archive.org/help/wayback_api.php) to see what it held, and offer a page that really covers it.

## AU local link catalogue
Check each is live and relevant for this client before listing it. Nothing here is a promise of a link.

| Source | Good for |
|---|---|
| Supplier and manufacturer "find an installer" or dealer pages | Trades, MSPs, resellers |
| Industry associations and licence or member registers (references/22) | Every industry |
| Local chamber of commerce, business network | Local services |
| Council business directory | Local services |
| Sponsored clubs, events and charities (`rel="sponsored"`) | Local brand |
| Local news and suburb newsletters | Real stories |

## Data stories
ABS material is generally CC BY 4.0 (not logos, microdata or third-party content): cite the ABS, the dataset and date, and link it. Add the client's own consented, anonymised figures. Do not invent numbers. A story others cite beats a list of requests.
