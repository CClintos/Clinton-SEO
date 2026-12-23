# Phase 6a: advanced local SEO and Google Maps

Google describes local ranking as relevance, distance and prominence. Suburb pages and more listings do not remove the distance limit. Work on the three factors honestly.

## 1. Classify the business and check eligibility
- Storefront (customers visit), service area business (travels to customers, hides address), or hybrid. This decides what the Business Profile may show.
- Check the profile is allowed: a real, staffed location or a genuine service area. Virtual offices, mailbox addresses and co-working addresses that are not staffed are not eligible.
- Prohibited: fictional locations, keyword stuffed business names, fake reviews, review gating, multiple profiles for one location to rank more.
- Business name on the profile must match the real trading name used on signage and the website.

## 2. Profile quality
Score it with templates/gbp-scorecard.md and `python scripts/gbp_score.py` (an upstream completeness heuristic, not a Google score; Q&A is gone, replaced by AI Ask, so it is not scored).
Primary and secondary categories (check what top competitors use, via free tools or by viewing their profiles), services list, service areas, hours, photos of real work, products, posts, attributes, booking link, correct website landing page (the most relevant page, not always the home page). Edits are owner approved.

## 3. Check rankings the way customers see them
Map results change by the searcher's location. Check representative points across the service area (suburb centres, the business address, the best customer areas), on mobile, signed out or in a private window. Record in a simple grid (point, term, map position, who is above). `seo-maps` or a geo grid tool can automate this if the owner approves a paid or trial source; otherwise do a manual sample of 5 to 9 points and call it a sample.

## 4. Review intelligence
Read competitors' and the client's reviews for what customers praise and complain about (speed, price clarity, tidiness, communication). Feed those words into page copy and the review request message. Ask every customer the same way. Never offer incentives, and never select who is asked (Google bans selectively soliciting positive reviews). Reply to all reviews, politely.

## Profile changes to expect (checked 2026-12-22)
- Suggested edits: owners have 4 days to accept or reject; with no response Google may publish if public information such as the website supports it (https://support.google.com/business/answer/3480441).
- New profiles can take up to 30 days to show consistently (https://support.google.com/business/answer/2911778).
- Some age-restricted businesses (alcohol, cannabis, weapons) need an eligible storefront and cannot be service-area only (https://support.google.com/business/answer/2853879).
- Ask Maps launched in Australia in English (https://blog.google/intl/en-au/products/explore-get-answers/ask-maps-australia/); its appointment-finding and calling features launch in the US first (https://blog.google/products-and-platforms/products/maps/ask-maps-holiday-travel-features-2026/).
- **Listing text:** Google's content policy bans promotional content in the listing itself that has time-bound promotions, pricing or direct calls to action (seen 2026-12-23, reported added October 2026). Keep "20% off this month", "from $99" and "call now" out of the description. Offers and updates are allowed in posts (https://support.google.com/business/answer/7400114). Prices belong in the service and product price fields, only when true.
- **Message button:** a verified profile can add a text number, a WhatsApp link or a Facebook Messenger link under Edit profile, Contact, Chat. Google says "select regions" and does not name Australia, so look in the client's own profile (https://support.google.com/business/answer/15013580). Turn it on only if someone answers in business hours: a public mobile number gets spam, and unanswered chats lose leads. Count chats as contacts, not enquiries, and ask how they heard.
- **Booking button:** from November 2026 trade press reports "Book online" buttons appearing on profiles nobody set up, some leading to an error. On every profile check, press each button on a phone. Owners can hide a third-party provider under Booking, and mark one of their own links as preferred (https://support.google.com/business/answer/6218037).
- **"No reviews" in the map results** while the profile shows them was a reported Google display bug (26 November 2026). Open the profile before telling an owner that reviews are gone.
- **Reading reviews:** since about 30 September 2026 Google Maps is reported to need a sign-in to read or sort all reviews. For competitor review work use a signed-in browser by hand; do not automate it.
- Posts: Google may remove posts with unverified contact details (phone numbers, email addresses, social handles), so leave them out and use the Call now button (https://support.google.com/business/answer/7213077).

## 4a. Service-area rules (Google help 9157481 and 3038177, paraphrased, checked 2026-12-20)
A service-area business should hide its address when customers are not served there. Set up to 20 service areas by city, postcode or other area (no radius option). Google recommends the overall area stay within about 2 hours of driving from where the business is based (larger areas can suit some businesses). Be specific and accurate. Approved edits can take up to 48 hours to show. Changing between storefront and service-area business is an owner decision and may trigger re-verification.

## 5. Location proof (for service area businesses)
Real completed projects by area with photos and a short true description, owner approved. One strong page per genuinely served hub beats many thin suburb pages. Never claim an area that is not served.

## 6. Listings hygiene
Find duplicate or incorrect listings (old address, old phone, closed profiles) and fix or claim them. Keep name, address, phone identical. Register in templates/listings-register.csv. Prefer relevant industry and local directories over bulk submission.

## 7. Multi location
One profile per real location, one page per location with unique content (staff, local photos, local proof, hours, map). Consistent naming. A shared service page set plus location pages, not copies.

## 8. Connect Maps to leads
Use tagged landing page links on the profile (UTM source=gbp, medium=organic) so GA4 shows profile visits and enquiries. Record profile calls, direction requests and website clicks monthly in the lead register.

## Platform status (checked 20 Dec 2026; platform features change, so verify in the live profile before recommending)
- **Google Business Profile:** public Q&A is gone from Maps (Dec 2025), replaced by an AI "Ask" feature that answers from the profile and reviews; the Q&A API closed on 3 Nov 2025. Put real customer questions on the website and in the services and description fields. Chat and call history ended on 31 Jul 2024. The Message button (text, WhatsApp, Messenger) is documented by Google for select regions; an AI agent that answers messages is still reported as a gradual rollout. Offer either only if it shows in the client's live profile. Business Profile websites (*.business.site) were retired in 2024 and now return page not found: replace any links to them.
- **Apple Business** (renamed from Apple Business Connect on 15 Apr 2026 in Australia): free; existing place cards, photos and details moved across automatically; place cards can show offers and products. Apple Maps ads are US and Canada only.
- **Bing Places** (now at bing.com/forbusiness, Oct 2025): can import from Google Business Profile. Once synced, Google data overwrites Bing edits, so fix Google first, then sync. Sources disagree on whether you can choose which locations import: check the live import screen, and for a multi-client agency use the client's own Google account.
- **Google Local Services Ads:** not available in Australia (US, Canada, UK, Ireland and parts of Western Europe only).
- **Australian directories:** Oneflare closed on 30 Jun 2026 and redirects to Airtasker; remove it from listing plans and listings registers. Factual merged into Foursquare in 2020; there is no separate Factual listing.

## Suspended or disabled profile: step by step
An emergency the owner will phone about. Work calmly and change one thing at a time so the cause can be found (adapted from localseoskills gbp-suspension-recovery, MIT).

The first reply tells the owner the working order, even before the cause is known: read the notice and Google's Business Profile guidelines (https://support.google.com/business/answer/3038177) and identify the likely cause before touching anything; change one thing at a time and write down each change; then submit one appeal.
1. Do not create a new profile for the same business and do not touch anything else yet. Note the date and what the owner says changed recently (name, address, category, hours, a new service area, a move).
2. Have the owner open the notice in the profile and send its wording. Check the profile against the live Business Profile guidelines and Google's help on fixing suspended or disabled profiles. Identify the likely cause.
3. Fix that cause. If more than one thing breaks the guidelines, change them one at a time and log each with the date, old value and new value.
4. Collect the evidence first (templates/gbp-appeal-evidence-pack.md): official registration, licence, tax certificates, utility bills, with the name and address matching the profile exactly. Signage, vehicle photos and video verification are third-party guidance, not Google's list.
5. The appeal is reported to be a single form since November 2026, so have every file ready before opening it. Google says an appeal can only be submitted once. Submit one appeal for the issue with all evidence attached. Appeal decisions can take up to 5 business days; do not submit a second appeal for the same issue before a decision (Google help 13597551 and 4569145, checked 2026-12-20).
6. If it is declined, change nothing blindly: read the reason, fix what it names, and only then appeal again. The owner approves each step.
7. Log everything in the client brief history. Warn the owner that reviews and posts may be hidden while suspended.

## Business Profile API access (for reporting or managing many locations)
Only needed for scripted access; the profile itself is managed in the app. Per Google's prerequisites page (checked 2026-12-20): a Google Cloud project, an Organization account, and an "Application for Basic API Access" request through the GBP API contact form, using an email that is an owner or manager of the profile. In the Cloud console, a quota of 0 QPM means not yet approved and 300 QPM means approved. Older guidance also asked for a verified profile active for 60 days or more with a website; that was not on the page when checked, so confirm on the page. Approval times quoted by agencies (such as about 14 days) are anecdotal. Notifications API users must re-verify Pub/Sub topic ownership before 31 Jan 2027. A new Reviews API is in alpha (v1alpha); do not build on alpha features for a client.

## Business Profile eligibility and competitor spam
**Client rules (never break these for a client):** no keywords, suburbs or taglines added to the name (references/07); no virtual office or rented mailing address where you do not operate; no PO boxes or remote mailboxes; a co-working address only with clear signage, staffed by your own people and receiving customers in business hours; one profile per business; service-area businesses use a service area and hide the address if customers are not served there (Google help 3038177, checked 2026-12-22). A request to add "Plumber Sydney" to a name is refused and explained: it risks suspension.

**Competitor spam (owner approval first, every time):**
1. Gather evidence: listing screenshot, Street View, ABN Lookup and ASIC name search, the competitor's own website and signage.
2. Use "Suggest an edit" in Google Maps for single fixes (name, address, closed).
3. Escalate serious or repeated fraud on name, phone or website with Google's Business Redressal Complaint Form (https://support.google.com/business/contact/business_redressal_form). Google does not guarantee action or send updates.
4. Log each report in templates/gbp-spam-report-log.csv and recheck after 2 to 4 weeks.
5. Never mass-report, never report on suspicion alone, and never report a competitor's genuine reviews.

## See the local SERP from a location
All manual: no scraping and no automated queries against Google. These are viewers or small samples, so record what you see. Get the owner's consent before entering a client into a third-party tool. Vendor terms checked 2026-12-22 unless marked.

| Option | Use it for | Free terms |
|---|---|---|
| Google Ads Ad Preview and Diagnosis | See the results page for a set location, language and device without recording ad impressions | Needs a Google Ads account |
| BrightLocal Local Search Results Checker (https://www.brightlocal.com/local-search-results-checker/) | Google results from a chosen location, Australia included | 3 searches a day without a subscription |
| Whitespark Free Local Ranking Checker (https://freelocalrankingchecker.com/) | Builds a Google search link for a chosen location | Free; limits not stated (unverified) |
| GMB Everywhere (Chrome extension) | Competitors' primary and secondary categories on Google Maps | Category view free; limits on other tools (unverified) |
| GTrack (https://wiremo.co/google-maps-rank-tracker) | Small geo grids | 200 scan credits a month, grids up to 5x5, one credit per point per keyword |
| GridRankTracker | Small geo grids | 1 project, 100 lifetime credits (third-party, unverified) |
| Keyword Surfer (Chrome extension) | Volume estimates beside the results; label them third-party estimates | Free |
| Local Falcon | Baseline grid | 100 credits on signup, 1 per grid point (seen 2026-12-20) |

**Repeatable sample:** `python scripts/geo_grid.py generate --lat L --lng L --radius 5 --size 5 --keyword "term" --out grid.csv`, check each link in a private window, fill `position` ("-" = not in the first 20), then `geo_grid.py score grid.csv`. Radius: urban 2-5 km, suburban 5-10, rural 10-25. The same grid and term each time, reported as a sample. `score --import` reads another tool's CSV with latitude, longitude and rank columns. A blank log is templates/geo-grid-log.csv.

**Related scripts:** `nap_compare.py` (listings against templates/nap-matrix.csv), `review_velocity.py` (reviews a month, reply rate, competitor gap), `osm_competitors.py` (nearby businesses from OpenStreetMap; needs `--endpoint`, ODbL attribution, patchy coverage, no reviews).
