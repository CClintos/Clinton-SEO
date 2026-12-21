# Merchant Center and product listing checklist

Client:                 Date:                 Checked by:

For retailers selling products online or in a shop. Facts checked 22 Dec 2026 (support.google.com/merchants). Recheck before promising anything.

## Accounts
- [ ] Merchant Center account owned by the client, access given to the MSP by invitation.
- [ ] Website verified and claimed in Merchant Center.
- [ ] Google Business Profile (GBP) linked to Merchant Center, if the client has a shop (needed for in-store products; confirm the current linking step).
- [ ] Free listings status checked.

## Feed
- [ ] id, title, description, link, image link, availability, price present for every product.
- [ ] Brand for new products; GTIN where the maker assigned one (never invent one); MPN if there is no GTIN.
- [ ] Price and availability match the product page, checkout and structured data.
- [ ] Prices in AUD including GST, shown as one total price (references/23).
- [ ] Delivery cost set (required for free listings in Australia) and return policy added.
- [ ] Images at least 500 x 500 pixels (Google says enforcement starts 31 January 2027).
- [ ] AI-generated product images keep their IPTC DigitalSourceType tag.
- [ ] Run `python scripts/feed_check.py FEED --check-pages` and clear the errors.
- [ ] "Needs attention" tab cleared.

## Pages
- [ ] Product structured data with Offer price, currency and availability; shipping and return policy markup where true. Validate with scripts/schema_validate.py and Google's Rich Results Test.

## Free surfaces
- [ ] Free product listings: Shopping tab, Search, Images and Lens.
- [ ] GBP products section filled with real products.
- [ ] Free local listings: Google's help lists Australia, but opt-in and set-up are needed. Eligibility for this client is (unverified) until Merchant Center shows it as active.
- [ ] A Google policy consolidation for free listings reported for September 2026 is (unverified): check Merchant Center notices before quoting any rule.
