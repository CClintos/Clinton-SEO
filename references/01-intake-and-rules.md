# Phase 0: intake and rules

## Collect (templates/business-profile.md)
- Legal name, trading name, ABN or company number, founding year (confirm), address, phone, public email. Keep name, address and phone identical everywhere.
- Services actually offered, services NOT offered, service area (suburbs, regions), customer types.
- Hours (opening vs after hours; do not write "24/7" unless confirmed).
- Proof you may use: reviews (count and rating as shown on Google), case studies the client approved, certifications, memberships. Partnerships or supplier badges only if the owner confirms in writing.
- Named expert or author for bylines (with consent).
- Site stack: static HTML, CMS, or builder. Hosting, how files are deployed, who has access, CSP or security headers, CDN or cache.
- Existing accounts: Search Console, Bing Webmaster, GA4, Business Profile, social, directories.
- Past incidents (hack, penalty, spam URLs). If hacked: vet every installer, check Search Console for spam and unknown owners.

Record the business type (storefront, service-area or hybrid), single or multiple locations, industry, and whether it is a regulated or YMYL business in templates/business-profile.md at intake: local audits and Business Profile checks depend on them (references/17).

## Owner rules to ask for up front
- Free or paid tools? Any ads allowed?
- Copy style rules (for example avoid dashes, avoid stock AI phrases, spelling variant, tone, heading case). Record them in a per-client style file (templates/style-rules.example.json) so check_copy.py --style enforces them.
- Price display rule (show, show ranges, never show).
- What may be claimed publicly and what must never be claimed.
- Approval rule: what the agent may do alone vs must ask (default in 06).
- Contact route for enquiries (form, phone, email) and which email shows publicly vs which is used to register accounts.

## Data and consent (references/36)
- Give the client templates/data-processing-disclosure.md with the statement of work and get it signed.
- Ask which third-party tools they agree to (log each in templates/third-party-consent-log.csv). No trial accounts with their data before that.
- Start templates/data-source-checklist.md in their working folder.

## Goal and baseline
Write a measurable goal with a date (for example "double organic enquiries in a month" is aggressive; say what is realistic). Baseline from Search Console (28 days), GA4 (leads, calls), Business Profile, review count. Record it in the change log so later results compare.

## Decision log
Keep templates/decisions-list.md. Park rejected ideas with the reason so they are not re-litigated.

## Data sources and spend cap
List connected tools (templates/data-source-checklist.md) and ask the owner for the monthly budget cap before any metered or paid call.
