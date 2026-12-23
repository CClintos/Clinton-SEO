# Ongoing campaign loop and operating modes

## Every session
1. Open the client working folder (outside the repo) and read client-brief.md (and location briefs) before doing anything: facts, approvals, current plan, history.
2. Do the task.
3. Append a dated history entry: `YYYY-MM-DD | what changed | metric before -> after (or baseline) | source file`. Save exports under exports/ or snapshots/ with the date in the file name, so "why did X happen" can be answered later.
New client: copy templates/client-brief.md and ask its 5 first-run questions first.

## Client working folders
One folder per client, outside this repository (for example Documents/SEO-clients/ABC). Never commit client data; .gitignore blocks clients/, exports/, *.client.* and *.env as a backstop.
```
client-brief.md            from templates/client-brief.md: facts, approvals, plan, history log
locations/ABC-01.md        from templates/location-brief.md (multi-location)
registers/                 leads, listings, opportunities, access, decisions, change log
exports/                   raw GSC, GA4, Clarity, Semrush exports (dated file names)
snapshots/gsc/  snapshots/gbp/   monthly saves so history outlives the Search Console window
reports/YYYY-MM/           what the client was sent
```

## Adaptive loop (run monthly, light version weekly)
1. Collect latest data: GSC export, GA4 or Clarity, lead register, GBP numbers, crawl (scripts/crawl_audit.py), AI visibility prompts (references/12).
2. Find the biggest constraint on leads, in this order:
| Symptom | Constraint | Action |
|---|---|---|
| Key pages not indexed | Technical | Fix crawl, indexing, canonical, sitemap (references/03, 11) |
| Few impressions for valuable searches | Visibility | Better or new content, internal links, listings, local signals |
| Impressions but few clicks | Result messaging | Rewrite titles and descriptions (scripts/gsc_opportunities.py) |
| Clicks but few enquiries | Conversion | CRO (references/15), fix forms and tracking |
| Enquiries but poor quality | Targeting | Qualify on page and form, adjust keywords and areas |
| Good leads but few customers | Enquiry handling | Speed to respond, quote follow up (business side, tell the owner) |
3. Prioritise by lead value (references/14), implement safely (06), verify, measure.
4. Log in the change log. Update the decisions list.

## Traffic drop: follow the triage order
Work through templates/traffic-drop-triage.md in its order. Core updates are the last step: rule out a tracking or data fault, technical faults, manual actions or security issues, seasonality and results page changes first. To check whether Google announced an update that overlaps the drop: `python scripts/updates_check.py START END` (log in data/google-updates.json; also read status.search.google.com). Annotate the date in GA4 and Search Console so the next review sees it. An overlap is a lead, not proof: Google publishes no per-industry drop figures, a rollout can take weeks, and tracking breaks, site changes and seasonality come first. For a core update, wait until the rollout finishes plus a week before judging.

### Where the drop sits (scripts/drop_triage.py)
Export the same length of time before and after (page, query, device or country) and run `python scripts/drop_triage.py BEFORE AFTER --by page --after-start DATE --after-end DATE`. It shows the total change, whether impressions or CTR fell, the biggest losers and how concentrated the loss is, then lists overlapping Google updates. A few pages or queries means fix those; a loss spread across everything means a sitewide cause (tracking, technical, an update). Then check the live pages and the Google-indexed version: `scripts/index_coverage.py` reads saved URL Inspection results (verdict, coverageState, Google's chosen canonical vs yours, last crawl, robots and indexing state), puts money pages first, and warns that "crawled, currently not indexed" on a lead page is a quality question. The URL Inspection API allows 2,000 inspections a day and 600 a minute per property (Google's limits page, checked 2026-12-21).

### December and January traps
A late December drop is often the holidays. Before naming Google:
- Run `python scripts/drop_triage.py BEFORE AFTER --before-start DATE --before-end DATE --after-start DATE --after-end DATE --year-ago FILE`, where FILE is the after weeks one year earlier. It warns when a window touches 20 December to 31 January, only one window holds Black Friday to Cyber Monday, or the windows differ in length or weekday mix. With --year-ago and the after dates it also says when a rollout was running in the same weeks last year. Clicks within 10% of last year print as "similar to last year" (a rule of thumb, not a test).
- Check public holidays, office closure, paused ad spend, stock or booking limits, and which surface fell (web, images, Discover, AI features, Maps).
- From 5 December 2026 Search Console classifies branded queries more precisely, so brand filter clicks and impressions may fall. Search itself did not change (https://support.google.com/webmasters/answer/6211453).
- If the after window overlaps a rollout, or ends within 7 days after one, the script says to wait.

## Search Console data: filters, AI data and history
- `scripts/gsc_opportunities.py --regex-preset questions|commercial|long-tail` (or `--regex`, `--exclude-regex` for brand terms, since RE2 has no lookaheads; filters are limited to 4,096 characters). Every run prints a coverage envelope: rows read, dimensions, filters, and any truncation signal. Never add partial exports together.
- **AI data (Search Analytics API, `scope: generativeAi`):** Google's 9 Dec 2026 Search Central post added an optional `scope` parameter (`overall` default, `generativeAi`) with data from 18 May 2026, for `type` web, webMultimodal or discover. It returns clicks, impressions and CTR for AI Overviews, AI Mode and generative AI in Discover, not position, and AI Overviews and AI Mode cannot be told apart. Google's help says AI data is included in the overall performance report; the API post does not say the default scope now includes it, so do not assume. Either way AI rows are a subset: `--mode ai-share --ai FILE` reports AI share as AI divided by default for matching dates and filters and never adds them. The local GSC MCP does not expose the scope: use the API or a UI CSV export.
- **History (scripts/gsc_snapshot.py):** Search Console keeps limited history (commonly cited as 16 months; not confirmed on a Google page when checked), so archive each month: `python scripts/gsc_snapshot.py EXPORT --site NAME --month YYYY-MM --kind page|query|page-query|country|device|gbp --out CLIENT-FOLDER`. Re-running a month replaces its file, never duplicates it, and the coverage envelope (rows, filters, truncation, source hash) is recorded beside it. Keep archives in the client working folder, never in the skill repo. It is the free alternative to the BigQuery bulk export, which needs Google Cloud billing. Use `--kind gbp` for the Business Profile Performance CSV.

## Seasonality
Check the previous year before declaring success or failure. December vs November can mislead for seasonal trades. Use scripts/content_decay.py on same period exports. Rule out tracking changes first.

## Regression guard
Before any template, plugin, theme or migration change run `scripts/seo_diff.py snap` on key pages, and `diff` after. Run `scripts/performance_check.py` on one page per template. For automated checks on a staging build use Lighthouse CI (integrations/lighthouserc.example.json, adapted from the Lighthouse CI docs) and keep reports local, not on public storage, for client sites. For a deeper full site crawl use SiteOne Crawler (references/02).

## Operating modes
The modes, what to load, and each mode's definition of done are in SKILL.md (router). Ask which mode the owner wants so the whole audit is not run every time.

## Cadence
Weekly 30 minutes (references/08). Monthly report to the client. Quarterly: re-read the industry playbook, re-check rules in references/20, re-run the commercial register.

## Scheduled monitoring
templates/monitoring-tasks.md lists recurring tasks in three tiers: Autonomous (read only, writes to the brief and client folder), Queue (drafts a person approves) and Notify (report for sign-off). Each task has inputs, outputs and a stop condition. A schedule never raises a task's tier. Quarterly maintenance rechecks rules against the evidence register, compares the tool list and reviews the usage ledger.
