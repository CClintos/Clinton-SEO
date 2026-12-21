# GA4 audit checklist

Run once at onboarding and after site changes. Mark each yes, no or not applicable, with evidence. Limits seen 2026-12-22 (references/16).

## Property and data settings
- [ ] Correct property and data stream for the live domain; one tag only, no double firing
- [ ] Reporting time zone and currency (AUD) match the business
- [ ] Data retention set to 14 months (options are 2 or 14; set it on day one)
- [ ] Internal traffic filter defined and set to Active (not Testing)
- [ ] Developer traffic filtered
- [ ] Unwanted referrals set (payment and booking providers)
- [ ] Cross-domain measurement set if booking or payment is on another domain
- [ ] Google Signals and consent settings match the privacy notice and audience region (references/23)

## Events and leads
- [ ] The six lead events are used with the right names (references/16); no typos or duplicates
- [ ] generate_lead fires only after the server accepts a form, not on button click
- [ ] Spam and test submissions are not counted
- [ ] tel: taps recorded as call intent, not as completed calls
- [ ] value always sent with currency
- [ ] Key events chosen deliberately (30 per standard property); no page_view as a key event
- [ ] DebugView test for each form and tap, with date and tester
- [ ] "How did you hear about us?" collected on forms and by reception

## Data quality and privacy
- [ ] No names, emails, phone numbers or message text in event parameters or page URLs (regex check: @, long digit runs)
- [ ] No health or other sensitive page data sent to ad pixels (references/23)
- [ ] Custom dimensions registered for parameters you report on
- [ ] AI assistant referrals visible in channel reports (tracking/snippets/ai-assistant-channel.md)

## Links and reporting
- [ ] Search Console linked
- [ ] Google Ads linked only if the client runs ads
- [ ] Monthly report owner and date agreed; counts shown with small-number caveats
- [ ] Deploys annotated (GA4 and Search Console annotations, plus the client brief history)
