# Social profiles and entity consistency

Social profiles help buyers check a business, can be cited in AI answers, and in some industries (hospitality, beauty) are searched directly. They are not a promised Google ranking lever. Use templates/social-profile-checklist.md to audit and templates/social-post-plan.md to plan. Platform features checked 2026-12-22 (sources/evidence-register.md); menus change.

## Which platforms
Pick the few the owner will keep current. A neglected profile with old hours is worse than none.

| Platform | Priority for |
|---|---|
| Facebook | Local consumer services, trades, hospitality, community businesses |
| Instagram | Hospitality, beauty, landscaping and other visual work |
| LinkedIn | B2B: engineering, accounting, legal, finance, IT |
| TikTok | Hospitality, beauty, some trades, where the owner will film |
| YouTube | How-to and demonstration businesses |

## Set up
- Facebook: up to three categories, the closest ones; name, address and phone matching the Business Profile; one action button pointing at the money page or the phone; About text that agrees with the website; recommendations turned on if the owner will answer them (setting location unverified).
- Instagram: a business account; bio with service and area; link to a tracked landing page; location tag (it comes from the connected Facebook Page address); alt text written for each image, not left automatic.
- LinkedIn: a company page with services listed; at least two trusted super admins (the role can add and remove admins); staff profiles linked to the company.
- TikTok: a business account if the owner wants contact details and a link; captions, spoken words and on-screen text naming the service and suburb (search behaviour is our working assumption, unverified).
- YouTube: a channel in the business's name; titles and descriptions in plain words; a link to the matching page.

## Entity consistency (B7)
- Every real profile goes in the Organization or LocalBusiness `sameAs` list; see references/12 (the B7 AI visibility work) and references/05.
- Same business name, logo, short description, phone and website on each.
- Remove or claim duplicate and abandoned profiles; never invent a profile to fill `sameAs`.
- `python -I scripts/schema_validate.py URL --check-sameas` finds links that do not return 200. Some platforms block scripts, so confirm failures in a browser.

## Access and ownership
- The client owns every account and holds the top role. Agency access is by role invitation, never a shared password (references/30).
- Record accounts, owners and recovery contacts in the access register; remove access at offboarding.

## Rules
- The owner posts or approves every post. Nothing is posted by the agency without approval.
- No bought followers, likes, views or engagement; no fake reviews or comments.
- No AI or stock images presented as the client's work, staff or premises.
- Regulated clients: Ahpra, TGA and finance rules apply to social posts, comments and testimonials too (references/23).
- Customer faces, homes, number plates and names need consent.

## Measure
- Tag every link with UTM values and read the leads in GA4, not follower counts.
- Review quarterly: profile still accurate, link working, last post date, messages answered.
