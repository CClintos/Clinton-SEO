# Lessons learnt (from a live programme)

Strategy
- Rankings limit results, not technical health. Once the site is fast and clean, content, links and reviews matter most.
- Target larger demand hubs, not tiny suburbs. Use a hub page for small areas.
- Angle pages (small business, outsourcing, onsite, sector) beat generic location pages.
- Merge near duplicate pages and 301 the loser (owner approves). Healthcare page absorbed a medical page this way. One menu entry per topic.
- Keep nav and footer consistent site wide every time a page is added.
- Pace new pages by readiness and quality; pace is set per client (example default, set per client: 2 a week); do improvements to existing pages first. Wait for Search Console readings between waves.
- Rewrite titles of pages with impressions and no clicks first: cheapest gain.
- Only claim what is confirmed: services, hours, partnerships, software supported. Do not say publicly what you do not offer; just never claim it. Leave long standing live claims alone unless the owner asks.
- No prices on the site if the owner says so. No client names or stories without consent.
- Copy style: owner's rules win (one owner wanted no dashes or hyphens and a human Aussie voice; another may not). Record them in the client's style file and scan every file with check_copy.py --style before publishing.
- Free offers need a specific, deliverable promise approved by the owner.

Process
- Verify form fields and page states visually before saying done (inaccurate claims of "filled" were flagged).
- Every deploy: backup, hash check, read back, fetch live. Keep a change log with backups listed.
- Reuse of page templates can copy wrong ids or form labels. Check per page.
- Dependencies: publish linked pages first; draft cross links only to live URLs.
- Vet installers: a site hacked once means read everything before running. Log installs.
- Trials end: record the date, export what you need first, remind the owner to cancel.
- Keep one decisions file with numbered questions; batch questions for the owner rather than asking one at a time. Work autonomously on everything not blocked.
- Save durable facts (approvals, rules, what is live) to notes at once so a new session does not re-ask.
- Date driven pages need day of checks and a plan to rewrite after the date.
- Competitor pricing, response times and certifications are theirs. Do not copy claims.
- Google warns against mass produced pages and paid or fake mentions. Stay organic.

Tool lessons
- Tool hunting has diminishing returns: lock the stack early.
- Free tiers cap daily requests; plan pulls.
- Tracking fixes (tagged links, GA4 events) must come before judging results.
- AI training crawler blocking is the owner's decision; check robots and host rules.

Added after the first real runs
- Trials: capture everything to files by day 3, because units run out and the account is cancelled. See 10.
- Free audit rows are mostly noise; fix titles, metas, schema dates, broken links, orphan pages, real 404s. See 11.
- GA4 "Page Not Found" showed real people hitting old URLs: 301 them (23 rules in one batch), test, recheck.
- A missing closing tag blanked pages for days. Run html_check.py and look at the live page every time.
- Inserted blocks that look generated (label:value walls, odd capitalisation, broken layout) are rejected. Reuse site components; the client's heading case; view desktop and mobile.
- Agency quality bar: no buzzwords, no brochure phrases, varied wording across pages, consistent facts (hours, size claims removed when the owner objects).
- Pace: owner comfort beats speed; pace is set per client (example default, set per client: 2 a week).
- Do research before proposing: search existing files and the live site first; a proposal that repeats work already done or already installed is "low quality".
- AI visibility: be named on third party sites, rank, and write answer first pages; markup alone did not show an effect. Track by a fixed prompt list monthly. See 12.
- Use the owner's country for sources and examples; label overseas evidence.
- Do not assume tools exist on the owner's machine; check what is installed and connected before proposing a new one.
- Search features change: FAQ rich results disappeared for all sites in May 2026. Recheck references/20 and the evidence register before promising any SERP feature, and never sell llms.txt, AI detectors or "E-E-A-T scores".

Added after the first live site audit
- Click through the whole enquiry path yourself, from the home page button to the thank you message. Every link can work and the path still be too long. Aim for the form on the first page the button opens.
- A test enquiry can arrive by email and still be missing from GA4, for example when the tester's browser blocks trackers. Check with DebugView or a clean browser before calling tracking broken.
- Compare the file list on the server with the backup, by count and by name. A filter meant to skip "backup" folders can also skip a real page with that word in its name.
- Reload any browser tab where a test blocked or faked form sending. Otherwise the owner's next real test fails and looks like a site fault.
- Verify uploads by file hash and by fetching the live page. A quiet upload window does not mean it failed.
