# Agency operations: onboarding, access, domain check and offboarding

Fast, clean access means faster results. Client-owned accounts build trust, and a clean exit protects the MSP's reputation. Templates: onboarding-questionnaire.md, access-request-checklist.md, access-register.csv, offboarding-checklist.md. Data rules: references/36.

## Principles
- The client owns every account and the domain. We are added as users; we never create the client's core accounts under our own login.
- Named accounts only (one per person). Never shared passwords for CMS, hosting or DNS; use the platform's own user management.
- Ask for the least access that does the job, and record every grant and removal in the access register with dates.
- Request Business Profile access on day 1: new owners and managers must wait 7 days before they can remove users or transfer ownership, and some changes take time to show.
- Menus change: follow the live screen and note any difference in the checklist.

## Access levels to request
| Platform | Level | Notes |
|---|---|---|
| Search Console | Full user (or delegated owner on a Domain property verified by DNS TXT) | Check the owner list for unknown owners; removing a verified owner means removing their verification token |
| GA4 | Editor (Marketer if Google Ads is linked and we manage conversions) | Property access management |
| Google Tag Manager | Publish (container level) | Only if we install tags |
| Business Profile | Manager | Owner stays with the client; business groups for multi-location |
| Bing Webmaster Tools | Import from Search Console | Then add our user if needed |
| Microsoft Clarity | Team member | Client creates the project |
| Apple Business | User added by the client's Apple Business account | Renamed from Apple Business Connect (Apr 2026) |
| Bing Places (bing.com/forbusiness) | User on the client's listing | Fix Google first; sync overwrites Bing edits |
| Meta (Facebook, Instagram) | Partner access via Business settings | Never the owner's personal login |
| LinkedIn page | Content admin or super admin as needed | |
| CMS, hosting, DNS | Named user accounts, least privilege | DNS only when a change is planned |

## Registrar and auDA check (do in week 1)
- Confirm the registrar account is in the client's name, with expiry date and auto-renew on.
- For .com.au and .au names, look up the registrant at whois.auda.org.au: the registrant should be the client's own entity (ABN or ACN) and eligible under auDA's licensing rules. Creation dates may be missing from the limited .au WHOIS.
- A domain registered to a web designer, an old agency or a staff member is a common Australian trap: record it as a P1 finding and help the client change the registrant through their registrar.

## During the engagement
- Quarterly access review: remove anyone who left (theirs and ours), check unknown owners in Search Console and Business Profile, confirm 2-step verification on the client's Google account.

## Offboarding
- Only after the client confirms they are the owner of every account and the domain: hand over logins we created for them, exports and the final report; remove our users and revoke API tokens and OAuth grants; then start the retention step in references/36 (export, delete the working folder after the retention period, log it).
- Record every removal date in the access register and send the client written confirmation.

## Sales kit
| Stage | Template | Note |
|---|---|---|
| Pitch | prospect-snapshot.md | Public pages only (`crawl_audit.py --prospect`), free checks, no trial accounts; delete 90 days after the pitch if not signed |
| Offer | proposal.md, packages.md, deliverable-menu.csv | Hours are estimates; price is hours x the MSP's `{hourly_rate}` |
| Sign | sow.md, how-we-work.md, sla.md, data-processing-disclosure.md | Lawyer reviews the statement of work |
| Deliver | audit-report.md, 90-day-plan.md | Include what we will not do |
| Review | qbr.md | Leads, wins, misses, next quarter, tool costs |
| Owner education | owner-one-pagers/ (job photos, asking for reviews, Business Profile posts, holiday hours, yearly check, fake dates, SEO scams) | Hand over at onboarding |

- Never promise a position, traffic or lead number. If asked about page one, say no one can promise it, then offer a baseline and measures.
- Templates are Markdown with `{name}` placeholders. Fill every one, then make a PDF with the browser's print dialog or Word. No paid tool is needed.
- Do not put a market rate in any document; the MSP sets its own.
