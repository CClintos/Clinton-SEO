# Ongoing campaign loop and operating modes

## Every session
1. Open the client working folder (outside the repo) and read client-brief.md (and location briefs) before doing anything: facts, approvals, current plan, history.
2. Do the task.
3. Append a dated history entry: `YYYY-MM-DD | what changed | metric before -> after (or baseline) | source file`. Save exports under exports/ or snapshots/ with the date in the file name, so "why did X happen" can be answered later.
New client: copy templates/client-brief.md and ask its 5 first-run questions first.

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

## Seasonality
Check the previous year before declaring success or failure. December vs November can mislead for seasonal trades. Use scripts/content_decay.py on same period exports. Rule out tracking changes first.

## Regression guard
Before any template, plugin, theme or migration change run `scripts/seo_diff.py snap` on key pages, and `diff` after. Run `scripts/performance_check.py` on one page per template. For automated checks on a staging build use Lighthouse CI (integrations/lighthouserc.example.json, adapted from the Lighthouse CI docs) and keep reports local, not on public storage, for client sites. For a deeper full site crawl use SiteOne Crawler (references/02).

## Operating modes
Ask which the owner wants so the whole audit is not run every time.
| Mode | Do |
|---|---|
| quick-audit | Crawl, GSC opportunities, conversion check, top 10 actions |
| full-audit | references/03 plus 15, 17, 18 and scripts |
| strategy | references/14, 18, industry playbook, roadmap |
| local | references/17 |
| keywords | scripts/keyword_cluster.py, references/14 |
| content | references/19, templates/page-brief.md |
| cro | references/15 |
| tracking | references/16 |
| ai-visibility | references/12, benchmark in that file |
| publish | references/06 |
| review | This file, loop above |
| report | templates/client-monthly-report.md, scripts/lead_report.py |

## Cadence
Weekly 30 minutes (references/08). Monthly report to the client. Quarterly: re-read the industry playbook, re-check rules in references/20, re-run the commercial register.
