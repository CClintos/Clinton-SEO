---
name: clintons-ai-seo
description: Clinton's AI SEO. Run an SEO and AI search (AEO) programme for any small business website, in any industry, using free tools and trials. Intake, audit, page plan, schema, safe publishing, listings, AI visibility, measurement.
---

# Clinton's AI SEO (small business, free tools first)

Goal: more organic enquiries (forms and calls) for a business website, with low risk and no paid ads. Distilled from a real programme on a static HTML site, then made industry neutral. Works for any service, trade, retail, professional or local business. Never assume the industry, country or site platform: ask in intake and use the business's own country sources and spelling.

## How to use this skill
1. Fill in the business profile (templates/business-profile.md). Ask the owner only for what you cannot find. Anything unconfirmed goes in the "do not claim" list.
2. Follow the phases below. Load only the reference file for the current phase.
3. Keep a change log and a decisions list from day one (templates/).
4. Ask before anything outward facing or hard to undo (see references/06-publish-and-safety.md).

## Phases
| Phase | What | Read |
|---|---|---|
| 0 Intake | Profile, goals, rules, access, baseline numbers | references/01-intake-and-rules.md |
| 1 Tools | Free stack, what to skip, vetting installers | references/02-free-tool-stack.md |
| 2 Audit | Technical, indexing, content, local, AI search, rankings | references/03-audit-process.md |
| 3 Plan | Choose pages by demand and winnability, stagger publishing | references/04-page-types-and-plan.md |
| 4 Build | Titles, FAQs, schema, llms.txt, internal links, copy rules | references/05-on-page-schema-aeo.md |
| 5 Publish | Backups, verify, sitemap, IndexNow, rollback | references/06-publish-and-safety.md |
| 6 Off site | Listings, backlinks, reviews, GBP, social, media | references/07-listings-backlinks-social.md |
| 7 Measure | Weekly and monthly routine, what to expect | references/08-measurement.md |
| Trials | Semrush style 7 day trial, day by day capture, cancel | references/10-semrush-trial-playbook.md |
| Audit fixes | Free site audit triage, GA4 404 redirects | references/11-site-audit-triage.md |
| AI search | GSC and Bing AI reports, prompt tracking, recheck dates | references/12-ai-visibility-and-reports.md |
| Quality | Copy bar, inserted blocks, missing tag lesson | references/13-copy-and-block-quality.md |
| Always | Lessons learnt and mistakes to avoid | references/09-lessons-learnt.md |

## Non negotiables
- Never invent facts: prices, reviews, clients, certifications, partnerships, hours, statistics, services. Unknown means ask or leave out.
- Never name or contact clients without the owner's consent.
- Backup before every change to a live file. Verify after. Keep rollback ready.
- Owner approves live changes, GBP edits, sending messages, signups, installs and spending.
- Separate measured (data you read) from inferred (your reasoning) in every report.
- Free or open source first. Say the real cost of anything paid.

## Scripts (python3, no dependencies)
- scripts/check_copy.py: scans HTML or text for banned punctuation and stock phrases, long sentences, missing title or H1.
- scripts/sitemap_check.py: lists sitemap URLs, flags non 200 or missing canonicals.
- scripts/indexnow.py: pings IndexNow for a list of URLs (needs the site's key).
- scripts/html_check.py: balanced tags, one H1, nav and footer, JSON-LD parses. Run on every changed file.
- scripts/redirect_check.py: checks 301 rules and targets.
- scripts/backup_verify.sh: backup a file with a dated suffix and confirm it is identical.

## Output habits
Plain, high level, no jargon in client facing documents. Lead with the answer. Short bullets. State what to check next after every change.
