# Ecommerce and retail

**Main goal:** Product feeds, category pages, availability, transactions.
Check every fact with the owner. Lines marked (unverified) were not checked: confirm before using them with a client.

## GBP categories
- Primary (pick one): Store type that matches the goods (for example Furniture store)
- Secondary (only if true): Further store types actually operated; online-only sellers may not be eligible for a profile
- Names not checked against Google's picker (unverified): confirm there, and against top competitors.

## Schema subtype
- `OnlineStore` or `Store`, with `Product` and `Offer` matching visible price and stock. Match the visible page; check the type at schema.org.

## Page set
- Money: category pages (unique intro, controlled filters), product pages with price, stock, shipping, returns.
- Proof: real reviews, clear contact and ABN.
- Guides: buying guides, size and fit, care.
- Redirect or label discontinued items (table below); track revenue with GA4 ecommerce events.

## Free product listings and feed
- Merchant Center free listings can show on the Shopping tab, Google Search, Images and Lens. Australia needs delivery costs set, and products need a return policy. Checklist: templates/merchant-center-checklist.md.
- Link the Google Business Profile (GBP) to Merchant Center for shop stock, and fill the GBP products section.
- Free local listings: Australia is on Google's list and you must opt in; eligibility for a given client is (unverified) until Merchant Center shows it active. A reported September 2026 free listing policy consolidation is (unverified).
- Check the feed: `python scripts/feed_check.py FEED --check-pages` (missing GTIN, price and availability mismatch).

## Product markup
- `Product` with `name`, `image` and `Offer` (price and `priceCurrency`); add `availability`, `brand`, GTIN or MPN.
- `shippingDetails` (OfferShippingDetails) and `hasMerchantReturnPolicy` (MerchantReturnPolicy), only as the store really works.
- Markup, page, feed and checkout must show the same price and stock.

## Filters and pagination
- Block filter parameter URLs you do not want indexed (robots.txt), return 404 for empty filter combinations, keep filter order fixed.
- Paginated pages keep their own canonical; do not canonical page 2 to page 1.

## Out of stock (our working rule)
| Situation | Page | Feed and markup |
|---|---|---|
| Back soon | Keep, show price and expected date, offer a back-in-stock notice | out_of_stock, or backorder with a date |
| Gone, has a replacement | 301 to the replacement | Remove from feed |
| Gone, no replacement, page has links or traffic | Keep, say discontinued, show alternatives | Remove from feed; `Discontinued` in markup |
| Gone, no value | 404 or 410 | Remove from feed |

## Prices
- Show one total price with GST and compulsory fees, as prominent as any part price (references/23). No drip pricing.

## Deeper work
Use the installed seo-ecommerce skill for product page, marketplace and Shopping analysis.

## Buyer question patterns
1. How much is shipping?
2. When will it arrive?
3. Can I return it?
4. Is it in stock?
5. Which size or model do I need?
6. Is it genuine and under warranty?
7. Do you have a discount code?
8. Can I pick it up?
9. Is payment secure?
10. How does it compare with [product]?

## Lead qualifier fields
- Order or enquiry type, product, order number for support; keep checkout fields minimal.

## Seasonality
- Black Friday and Cyber Monday, Christmas, EOFY sales, back to school.
- Plan pages and feed weeks ahead.
- Confirm the pattern with the owner's job history and Google Trends.

## Directories, registers and associations
- Google Merchant Center; ProductReview listing.
- Verify membership or registration per client before listing or showing a logo (references/22).

## Review platforms
- Google (Merchant Center seller ratings), ProductReview, Trustpilot.
- Check each platform's status and terms (templates/review-platforms-au.md).

## Google free surfaces
- Business Profile services, products, posts and photos; site name and favicon (WebSite markup on the home page).
- Merchant Center free listings and product feed.
- Google for Jobs (JobPosting) for real vacancies only; remove or expire when filled.

## Social platforms
- Instagram, TikTok, Facebook; Pinterest where visual (unverified).
- Owner approves posts; no bought followers; no stock or AI images passed off as their work.

## Compliance
Risk awareness, not legal advice. Full rules: references/23 and templates/regulated-industry-checklist.md.

- Single total price including compulsory fees; consumer guarantees cannot be excluded by a returns policy (unverified).
- Card surcharges on eftpos, Mastercard and Visa are no longer permitted since 1 October 2026 (RBA FAQ).
- Spam Act consent for marketing email and SMS.
- All businesses: single total price, evidenced environmental claims, Spam Act consent (references/23).

## Do not say
- "No refunds".
- Fake "was" prices or countdown timers.
- "Only 2 left" unless stock data says so.

## Review requests
- Send after delivery, to all buyers.
- Ask everyone the same way; no incentives, no gating; consent for email or SMS (references/24).

Also use references/14 to 17 (opportunities, CRO, lead tracking, local) and label advice per references/20.
