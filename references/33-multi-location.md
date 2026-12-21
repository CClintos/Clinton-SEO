# Multi-location and franchise handling

Use when a client has two or more branches, or is a franchisor or franchisee. Record the locations in templates/location-map.csv (one row per location) before changing anything. Google rules below were checked 2026-12-22 (sources/evidence-register.md); confirm the live screens.

## Ownership first (franchises)
- Confirm in writing who owns each Business Profile, domain, website, social page and ad account: franchisor or franchisee. The franchise agreement often decides this, so ask for the relevant clause.
- No change to a profile, page or domain until that is recorded in the `franchisee_or_corporate_owner` column.
- Agree who answers reviews, who posts, and what a franchisee may publish.

## Business Profile
- One profile per real location that meets Google's eligibility rules (references/17). No extra profiles to cover more suburbs.
- Put the profiles in a business group (location group), not a shared password. Only group owners can add or remove owners and managers; managers can edit all profiles in the group.
- The client holds primary ownership. The agency is added as manager (references/30).
- Store codes: a unique code per location, the same in your spreadsheet and location map. Google says adding or changing a code on an existing location by bulk upload creates a duplicate, so change existing codes in the dashboard.
- Bulk verification: for 10 or more locations of the same business (Google help). Duplicate, suspended or disabled profiles do not count towards the 10. Agencies cannot combine different businesses to reach it, and service-area businesses do not qualify. Google may still ask for video or other proof.
- Do not upload a partial list for bulk verification: Google asks for all the profiles you manage.

## Store-locator and location pages
- A crawlable HTML store-locator page with a normal link to every location page. A map or search box that needs JavaScript is an extra, never the only route.
- One unique landing page per location: its own address, phone, hours, staff, photos, services, parking and directions, and real local proof.
- Every new location page passes the B4 gate (templates/location-page-gate.md). Existing pages that work are left alone (references/04).
- Each profile's website field points to its own location page, not the home page, with a UTM tag, for example `?utm_source=google&utm_medium=organic&utm_campaign=gbp-LOCATIONID`. Use a lower case, stable location ID.
- Name, address and phone match across the page, the profile and citations (templates/nap-matrix.csv).

## Schema
- One LocalBusiness (the closest subtype) per location page, with its own `@id`, address, telephone, hours and URL.
- Tie them to the brand with `parentOrganization` pointing to one Organization `@id` defined on the home page. Keep that `@id` identical everywhere.
- Validate with `scripts/schema_validate.py`, which checks that each `@id` describes the same thing on every page.

## Reporting
- Report each location separately: Business Profile Performance export, leads and geo grid (`scripts/geo_grid.py`) per location.
- Label any total as a sum of location exports, and note locations missing from it. Sums of views or searches can count the same person twice.
- Compare locations with their own history before comparing them with each other: areas and competition differ.

## Checklist
- [ ] Ownership confirmed in writing for every location
- [ ] Location map filled in, no duplicate profiles
- [ ] Business group set up, client primary owner
- [ ] Store-locator page links every location page
- [ ] Each profile links to its own page with UTM
- [ ] New pages passed the location page gate
