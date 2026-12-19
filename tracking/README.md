# Lead tracking snippets

Ready-made GA4 event tracking for client sites, mainly WordPress and static sites. Supports references/16.

| File | What it is |
|---|---|
| snippets/*.js | Detection snippets from the MIT licensed Marketing Skills project (see THIRD_PARTY_NOTICES.md). Copied unchanged. Each pushes one `dataLayer` event. |
| ga4-bridge.js | Written for this skill. Forwards those events to GA4 on sites with gtag.js and no Google Tag Manager. |

## Included snippets and the events they push
| Snippet | Moment | dataLayer event | How sure |
|---|---|---|---|
| gravity-forms.js | Gravity Forms success | gravity_form_submitted | Native success event |
| contact-form-7.js | Contact Form 7 success | contact_form_7_submitted | Native success event |
| wpforms.js | WPForms success | wpforms_form_submitted | Native (AJAX) or inferred (non AJAX) |
| elementor-forms.js | Elementor form success | elementor_form_submitted | Native success event |
| generic-ajax-form.js | Any other AJAX form | form_submitted | Inferred from a success message; weakest |
| thank-you-page.js | Confirmation page reached | thank_you_page_view | Inferred; edit the paths inside first |
| phone-click.js | Tap on a tel: link | phone_click | Call INTENT only, not an answered call |
| file-download.js | Brochure or spec download | file_download | Click based |
Other tools (Calendly, Typeform, HubSpot, Divi, Fluent, Webflow, Wix and more) have snippets in the upstream project: https://github.com/coreyhaines31/marketingskills (skills/conversion-tracking/assets/snippets). Copy the file unchanged and keep its header.

## Install on a site without Google Tag Manager
1. GA4 gtag.js is already on the page (check in the page source).
2. Add `ga4-bridge.js` first, then ONE snippet per form tool, in the site's head (WordPress: a header scripts plugin or the theme's custom code area). Owner approves the change; back up first (references/06).
3. For each form pick ONE method: the form's own snippet OR thank-you-page.js, never both.
4. Test with a real submission in GA4 DebugView. Mark generate_lead as a key event. Confirm the email also arrived (tracking does not prove delivery).
5. Phone taps: tap the number on a phone, confirm phone_click. Remember it is intent, not an answered call.

## Site uses Google Tag Manager?
Do not use ga4-bridge.js. Upstream provides importable GTM recipes with the same detection code (skills/conversion-tracking/assets/gtm-recipes). Use those.

## Privacy
phone_click sends no phone number to GA4 from the bridge. Do not add names, emails or phone numbers to any event. Check the client's privacy policy and consent banner setup.
