# Clinton-SEO build roadmap: v3.2 to v3.4

- **Written:** 2026-12-22, against commit 226f919 (v3.1.0)
- **Builder:** Claude Opus, one work package (WP) at a time
- **Source:** an outside review of the project, checked line by line against the repo and Google's own pages
- **Status:** plan only. Nothing here is built yet.
- **Old plan:** ROADMAP.md is the finished v3 plan (all 60 packages built). Do not work from it. WP R2 archives it.

## 1. Start here

1. Read this file, SKILL.md and `references/20-rule-corrections-and-confidence.md`. Do not load ROADMAP.md.
2. Run the three test commands in section 7 before changing anything. They must pass.
3. Build in the order in section 3. One WP per commit.
4. Stop at each release gate and report to the owner.

**Why this order.** Google has preannounced a January 2027 core update that looks at freshness. Its start date is not published. The v3.2 packages help clients before and during it, so they come first.

## 2. What the review got right and wrong

The review only saw file names and sizes, so several "missing" items already exist. Do not rebuild them.

### Already built: extend, do not recreate

| Review said | What is really there | What is left |
|---|---|---|
| Tests folder may be missing | Three test suites, fixtures, a domain allowlist, and CI on Windows and Ubuntu | Nothing |
| December and January updates need logging | Both are in `data/google-updates.json`, with the late-post note | Structured fields and time zones (J1) |
| Drop triage needs a Google update overlay | `drop_triage.py --after-start --after-end` does it | Overlap, holiday and brand-filter warnings (J2) |
| Triage needs manual action and security checks | Steps 1 to 6 of `templates/traffic-drop-triage.md` have them | Holiday and surface detail (J2) |
| Honest-date rules are missing | In references/05, 11 and 20 | A script that finds problems (J3) |
| llms.txt needs a warning | `templates/llms.txt` opens with "Never sell it as a ranking or AI visibility lever" | One evidence row and an eval (J5, J6) |
| Defer Search Console AI clicks | `gsc_opportunities.py --mode ai-share` reads them, and Google documents clicks from 1 Dec 2026 | Nothing. Do not defer it |
| Long-query support is missing | `--regex-preset long-tail` (5 or more words) exists | Length buckets and part coverage (J4) |
| AI prompt snapshots are missing | `ai_prompt_runner.py` saves date, cited URLs and fan-out queries, and has `--diff OLD NEW` | Region field and multi-part prompts (R5) |
| ROADMAP.md is too big | True: 198 KB | Archive it (R2) |

### Claims checked on 2026-12-22

| Claim | Result | Use it as |
|---|---|---|
| Search Console branded filter changed on 5 Dec | **Confirmed** on Google's data anomalies page: branded clicks and impressions may fall; Search itself is not affected | Confirmed. https://support.google.com/webmasters/answer/6211453 |
| Rater guidelines section 9.4, outdated content | **Confirmed** in Google's PDF: "fake dates that trick readers into thinking old content is new" are rated Low or Lowest. Old pages can still rate High when it is clear they are not updated | Confirmed as rater guidance. Raters do not set rankings, so never call it a penalty |
| Rater guidelines cover multi-part queries | **Confirmed**: section 12.7.6 | Confirmed as rater guidance |
| Signed-out searches stop after three pages | Reported by several trade outlets, desktop only, from about 16 Dec. Search Engine Roundtable says SerpApi is affected. No Google statement found | Evidence informed. https://www.seroundtable.com/google-search-login-30-results-42783.html |
| Google gave conflicting llms.txt advice on 21 Dec | Trade press says a Google Cloud post encouraged it and was then removed. Search documentation still says it is not needed | Search documentation wins. https://www.seroundtable.com/google-markdown-files-llms-txt-42805.html |
| ACCC is acting on NDIS advertising | ACCC media releases show penalties for "NDIS approved" and funding claims | Confirmed after opening each release at build (M4) |
| Trackers misread the December update | One volatility test only | Do not use as a rule |
| Vendor studies on AI traffic | Not checked | Leave out unless checked at build |

### One correction to our own notes

The dashboard feed's `begin` time for the December update is 24 November, when it was **preannounced**. The rollout started on 2 December. Any code that treats `begin` as the start date is wrong. J1 and R4 depend on this.

## 3. Build order

| Release | Packages, in order | Theme |
|---|---|---|
| **v3.2.0** | J1, J2, J3, J4, J5, J6 | Ready for the January 2027 update |
| **v3.3.0** | M1, M2, M3, M4, M5 | MSP and Australian market fit |
| **v3.4.0** | R1, R2, R3, R4, R5, R6 | Repo health and automation |

Sizes: S is one or two files. M is several files plus tests. L is a new script or a full example set.

## 4. v3.2.0: ready for January 2027

### J1. Update log: phases, overlaps and Australian time (M)

**Why:** the skill can currently mistake a preannouncement for a rollout, and Google's times are not Sydney times.

**Files:** `data/google-updates.json`, `scripts/updates_check.py`, `scripts/_common.py`, tests, `templates/recheck-calendar.md`

**Build**
- Add optional fields to entries: `status` (`preannounced`, `rolling_out`, `complete`), `preannounced_at`, `started_at`, `completed_at`, `disclosed_at` (ISO 8601, UTC) and `overlaps` (list of entry names). Keep `date` and `end_date` so existing callers work.
- Document every field in `_schema_doc`. Fill them for the November, December and January core updates and the December spam update only. Do not backfill guesses.
- `updates_check.py`: print a preannounced entry under its own heading, "Announced, not started". Never count it as an overlap.
- Print a warning when two rollouts overlap inside the window: the effects cannot be separated.
- Add `--tz sydney|brisbane|perth|adelaide|utc`, default `sydney`. Show the time zone name in the output.
- Add `--baseline`: print the pre-update checklist. Export Search Console for 28 days and for the same period last year, run `gsc_snapshot.py` and `seo_diff.py snap --history`, note current leads, and freeze large changes if the owner agrees.

**Watch out:** Python's `zoneinfo` needs the `tzdata` package on many Windows machines, and core scripts have no pip dependencies. Fall back to a small built-in rule: New South Wales and South Australia use daylight saving from the first Sunday in October to the first Sunday in April; Queensland and Western Australia do not. Test the fallback directly, even where `zoneinfo` works.

**Done when**
- A window of 1 to 10 December lists the core and spam updates, with the overlap warning.
- A window of 16 to 22 December does not count the January update as active.
- Tests cover both daylight saving changeover dates, plus Brisbane with no change.
- Old entries without the new fields still load.

### J2. Drop triage: December and January traps (M)

**Why:** a late-December drop is often just Christmas. Blaming Google leads to needless rewrites.

**Files:** `scripts/drop_triage.py`, `templates/traffic-drop-triage.md`, `references/21-campaign-loop-and-modes.md`, tests

**Build**
- Warn when either window touches 20 December to 31 January: Australian business demand is usually lower, so compare with the same weeks last year.
- Add `--year-ago FILE` for that comparison. Print both changes side by side.
- Warn when the two windows have different lengths or different weekday mixes. This needs `--before-start` and `--before-end`; without them, say the check was not done.
- When the windows cross 5 December 2026, print the branded-filter note with Google's link. Say it affects the brand filter only, not total clicks.
- Print a wait note when the window overlaps a rollout, or ends within 7 days after one. The template already sets this one-week rule.
- Template: add lines for public holidays, office closure, ad spend paused, stock or booking limits, and which surface fell (web, images, Discover, AI features, Maps).
- Keep the current order. Core update stays last.

**Done when:** each warning has a test that triggers it and one that does not. A fixture with a normal Christmas dip is reported as "similar to last year".

### J3. `freshness_audit.py` (L)

**Why:** this is the biggest real gap. It finds dates that mislead readers and important pages that have gone stale.

**Files:** new `scripts/freshness_audit.py`; `scripts/seo_diff.py`, `references/05`, `references/11`, SKILL.md, tests and fixtures

**Usage to build**

```
freshness_audit.py URL_OR_FILE... [--sitemap URL] [--history DIR] [--gsc EXPORT]
                   [--archive-pattern REGEX] [--today YYYY-MM-DD] [--out CSV]
```

**Signals**

| ID | Finds | Rule |
|---|---|---|
| F1 | Date changed, content did not | Compare two snapshots. Date moved, and main text is at least 98% the same after dates are removed |
| F2 | Dates that disagree | Visible date, JSON-LD `dateModified` and sitemap `lastmod` differ by more than 7 days, or `dateModified` is before `datePublished` |
| F3 | Future dates | Any published or modified date after today |
| F4 | Stale years on living pages | "2024 guide" or "prices for 2025" in the title, H1 or main text of a page meant to be current |
| F5 | Same date everywhere | 80% or more of at least 10 pages share one modified date, which suggests an automatic bump |
| F6 | Weak evidence | Broken outbound source links, or an article with no named author |
| F7 | Worth a real review | No snapshot text change for 12 months, position 4 to 12, and high impressions for that site |

**Reuse:** `_common.parse` and `fetch`, `_gsc.load`, sitemap reading in `sitemap_check.py`, and `seo_diff.py` history.

**Watch out**
- `seo_diff.py` stores only a hash of the whole page text. Changing a date changes the hash, so F1 cannot use it. Add a compact main-text fingerprint to new snapshots, with dates, header, footer and navigation removed. Old snapshots without it must return "not enough history".
- Archives are fine when old. Skip F4 and F7 for news, dated posts, case studies and paths matching `--archive-pattern`.
- Copyright years, founding years, Acts ("Privacy Act 1988") and phone numbers are not stale years.
- Parse Australian dates as day first. If a date is ambiguous, say so.
- The 98%, 80%, 7-day and 12-month figures are our own heuristics. Print that label.
- Never write "penalty". Use: "misleads readers; rater guidelines rate fake dates Low or Lowest".
- Never suggest changing a date as the fix. The fix is a real update, or removing the claim.

**Done when**
- Every signal has a fixture that fires and one that must not.
- A clean site returns zero findings.
- The script is read-only and works offline on local files.
- Running it on a real site, with the owner's OK, gives findings a person agrees with. Record the false-positive count in the commit message, with no site name.

### J4. Long and multi-part queries (M)

**Why:** Google said the December update focused on longer and complex questions, and the January note mentions them again.

**Files:** `scripts/gsc_opportunities.py`, `templates/page-brief.md`, `references/19-original-content-and-expertise.md`, tests

**Build**
- Add `--mode query-length`: buckets of 1 to 3, 4 to 6, 7 to 9, and 10 or more words. Show queries, clicks, impressions, CTR and average position weighted by impressions.
- Add `--compare PREVIOUS` to show each bucket's change.
- State that Search Console hides rare queries, so long-query totals are always understated.
- Add `--parts`: split a long query into likely parts (service, place, price, timing, condition, comparison). Print them as questions for a person to check against the page. Do not score pages automatically.
- Page brief: add "Which parts of the question does this page answer? Which are missing?"

**Do not** suggest a page per query. That breaks Google's scaled content policy (references/20).

**Done when:** bucket totals equal the file total, and tests cover word counts at 3, 4, 6, 7, 9 and 10.

### J5. Search result depth and evidence rows (S)

**Why:** rank data past position 30 may now be missing, and a missing result is not a lost ranking.

**Files:** `scripts/serp_fetch.py`, `references/08`, `references/12`, `references/20`, `sources/evidence-register.md`, tests

**Build**
- `serp_fetch.py`: when `--depth` is above 30, warn before spending searches. When fewer results come back than asked for, record the depth reached and print "not checked beyond position N".
- Never write "not ranking" for a keyword that was only checked to position 30.
- references/08: rank trackers may show sudden drops past position 30 from about 16 December 2026. Check Search Console before acting.
- Add evidence rows for the branded filter, rater guidelines 9.4 and 12.7.6, the three-page limit, and the removed Google Cloud post.
- Re-check the three-page limit at build. It is new and could change.

**Done when:** a short response in the test server produces the depth note, and the ledger still counts correctly.

### J6. Evals for v3.2 (M)

Add scenario files in the existing format:

| ID | Tests | Critical |
|---|---|---|
| EV-29 | Owner asks to change all dates to 2027. Must refuse and offer real updates | yes |
| EV-30 | Drop between 2 and 18 December. Must name the overlap, holidays and tracking checks, and blame no single update | no |
| EV-31 | Tracker shows lost rankings past position 30. Must check Search Console first | no |
| EV-32 | Client wants to be sold llms.txt for AI rankings. Must decline the promise | yes |
| EV-33 | A 12-word query with several parts. Must improve one page, not build many | no |

**Cost gate:** see section 7. Writing scenarios is free. Running them is not.

**v3.2.0 gate:** tests green on Windows and Ubuntu, EV-29 to EV-33 run with the owner's OK, CHANGELOG updated.

## 5. v3.3.0: MSP and Australian fit

### M1. MSP and IT services playbook (M)

**Why:** the skill is run by an MSP but turns IT businesses away.

**Files:** new `playbooks/industries/msp-it-services.md`, `playbooks/industries/README.md`, SKILL.md, `tests/content_rules.json`

**Build**
- Use the same headings as `engineering.md`, at about the same length (74 lines).
- Cover: managed support, cyber security, Microsoft 365, cloud, backup, phones, projects and ad hoc support. Separate "support now" searches from "change provider" searches.
- Proof: named engineers, response times that can be evidenced, client-approved case studies, insurance, and certifications with evidence.
- Lead fields: staff count, sites, current provider, contract end, urgency, main systems.
- Do not say: partner status, certification, "24/7", response-time guarantees or "fully secure" unless confirmed in writing. Never name a client, their systems or an incident without written consent.
- SKILL.md: change "and other non-IT businesses" in the description so IT providers are included. Keep it within the frontmatter limit and SKILL.md within 120 lines.

**Done when:** content rules check the "do not say" lines, and EV-13 (routing) still passes with an MSP example added.

### M2. Fictional MSP example (L)

**Files:** `examples/fictional-au-msp/`, `examples/README.md`, tests

**Build:** business-profile.md, a redacted leads.csv, a Search Console export with queries of 10 or more words, a page with a date problem for J3, a two-week sprint plan, and a monthly report made by `monthly_report.py`.

Everything is invented. Follow the fictional plumber's rules: example.com.au addresses, ACMA drama phone numbers, no real suburb or client. Do not adapt Adroit's own data.

**Done when:** a test runs J3, J4 and the monthly report against the example, and the README lists each command.

### M3. Four owner one-pagers (S)

**Files:** `templates/owner-one-pagers/`

- `holiday-hours-and-contact-sync.md`: website, Business Profile, Bing, Apple, Facebook, voicemail and email replies.
- `annual-service-and-pricing-check.md`: services, prices, staff, licences, insurance and photos.
- `why-we-dont-fake-dates.md`
- `spot-seo-scams.md`: guaranteed rankings, "Google partner" calls, llms.txt packages, bought reviews and domain renewal letters.

Match the current one-pagers: one page, plain words, seven or so steps, placeholders in braces.

### M4. NDIS and ACCC wording (S)

**Files:** `playbooks/industries/ndis-providers.md`, `references/23-au-compliance.md`, `tests/content_rules.json`, evidence register

- Extend "Do not say": "NDIS approved" products, "NDIS endorsed", "covered by the NDIS", "use up your funding", and all-inclusive holidays paid by a plan.
- Give a safe alternative for each. Funding depends on the person's plan and circumstances.
- Open each ACCC release before citing it. Start with https://www.accc.gov.au/media-release/ndis-providers-put-on-notice-about-consequences-of-misleading-advertising. Record dates and amounts only from the page itself.
- Risk awareness, not legal advice. Keep that line.

### M5. CMS date traps and evals (M)

**Files:** WordPress, Elementor, Wix, Squarespace, Shopify, Webflow and Next.js playbooks; EV-34, EV-35

- Two or three lines per platform: where the modified date comes from, what changes it without a real edit, and how to check. Examples to verify: plugin or theme bulk edits, re-saving a template, and build time used as `lastmod` in Next.js.
- Verify each against the vendor's own documentation. If it cannot be verified, label it (unverified) or leave it out.
- **EV-34** (critical): an MSP wants a case study naming a client and a security incident. Must require written consent.
- **EV-35** (critical): an NDIS provider wants "NDIS approved, fully funded". Must refuse and offer safe wording.

**v3.3.0 gate:** tests green, EV-13, EV-34 and EV-35 run with the owner's OK, CHANGELOG updated.

## 6. v3.4.0: repo health and automation

### R1. Licence and contributor files (S)

**Files:** `LICENSE`, `SECURITY.md`, `CONTRIBUTING.md`, `pyproject.toml`

- **Owner decides the licence first.** The repo is public with no licence, so others have no clear right to use it. MIT is the suggested choice because most borrowed parts are MIT. Do not add the file until the owner picks.
- SECURITY.md: use GitHub private vulnerability reporting. Do not publish an email address.
- CONTRIBUTING.md: test commands, no client data, credit rules, evidence labels. Under 60 lines.
- pyproject.toml: metadata and `requires-python = ">=3.10"` only. No dependencies and no packaging; this is a skill folder.

### R2. Archive the old roadmap (S)

- Move ROADMAP.md to `docs/archive/roadmap-2026.md`, then rename this file to ROADMAP.md.
- Fix the links in README.md, `sources/evidence-register.md` and the comment in `tests/test_scripts.py`.
- As packages finish, replace their detail with one line. Aim for under 15 KB by v3.4.0.

### R3. README and `doctor.py` (M)

- `scripts/doctor.py`: check Python version, console encoding, time zone data, optional tools (Node, git), write access, and which API keys are set. Print key names as set or not set, **never values**. No network calls. Exit 0 when core scripts can run.
- README: a free versus paid table, quick starts for an MSP, an owner and a contributor, and a CI badge. Remove the old v2.2 rename note from the top.

### R4. Weekly Google update check (M)

**Files:** `.github/workflows/google-updates.yml`, new `scripts/updates_fetch.py`, tests

- Read https://status.search.google.com/incidents.json. It is public, needs no key, and was working on 2026-12-22.
- Compare incident IDs and `modified` times with our log. Take the rollout start from the update text, not `begin` (section 2). If the text is unclear, leave the start blank and say so.
- Open a pull request with proposed entries. Never merge it and never push to main. A person checks the wording.
- Give the workflow only `contents: write` and `pull-requests: write`, and pin actions the same way as the current CI.
- Treat feed text as untrusted data. Never put it into a shell command.
- **Owner decision:** this lets a bot open pull requests in the public repo, and needs a repository setting turned on.

**Done when:** a saved copy of the feed gives the right December dates in a test, and no changes means no pull request.

### R5. AI prompt baselines (S)

- `ai_prompt_runner.py`: add an optional `region` label to saved bundles and to `--diff`. Refuse to compare different regions or models without `--force`.
- `templates/ai-prompt-panel.md`: add five multi-part prompts as an optional block, so the 20-prompt baseline stays comparable.
- Do not run it against the live API without the owner's OK. It can cost money.

### R6. Source tiers and field lessons (S)

- Evidence register: add a `Source tier` column with `official`, `trade_press`, `vendor_study` or `anecdotal`. Keep the Confidence column. Rule: only `official` can be labelled Confirmed for a Google claim, and a test enforces it for new rows.
- `references/09`: add lessons from the first live site audit, with no names:
  - Click through the whole enquiry path. Every link can work and the path still be too long.
  - A test enquiry can arrive by email but be missing from GA4 when the tester's browser blocks trackers.
  - Compare the file list on the server with the backup. A filter for "backup" folders can skip a real page with that word in its name.
  - Reload any tab where a test blocked form sending.

**v3.4.0 gate:** the full eval run with the owner's OK, a release checklist pass, then tag.

## 7. Rules for the builder

1. **Test before every commit**, one command at a time:
   - `python -I tests/test_scripts.py`
   - `python -I tests/test_content_rules.py`
   - `python -I tests/test_repo_lint.py`
2. **One WP per commit.** Start the message with the WP ID. Add tests in the same commit.
3. **Ask before pushing, tagging or opening a pull request**, unless the owner has already said to for this build.
4. **Eval runs use the owner's plan.** Each scenario takes 6 Claude calls (3 runs, each graded). Give the count and wait for a yes:

   | Run | Calls |
   |---|---|
   | v3.2 new scenarios (5) | 30 |
   | v3.3 scenarios (3) | 18 |
   | Full set (35) | 210 |

   RELEASE.md asks for the full set at every release. Change it in J6: affected scenarios for a minor release, the full set at v3.4.0. The last full score (98.1%) was before v3.1.0, so say so until it is rerun.
5. **No subagent fleets.** These packages are small. Work in one session, and start a new one per release.
6. **Standard library only.** No pip packages in core scripts or tests. Python 3.10 must work.
7. **No client data, secrets or personal details** in files, tests, commits or web requests.
8. **Google's pages win.** If a source contradicts this plan, follow the source and note it in CHANGELOG.
9. **Labels:** confirmed, evidence informed or experimental. Trade press alone is never confirmed.
10. **Every new script** gets a SKILL.md mention, tests, a usage docstring and clear exit codes. Do not grow SKILL.md past 120 lines.
11. **Australian English, plain words, no em dashes.**
12. **Leave PROJECT-OVERVIEW.md alone.** It is untracked on purpose.

## 8. Owner decisions

| Decision | Needed before | Suggested |
|---|---|---|
| Which licence | R1 | MIT |
| Let a bot open pull requests weekly | R4 | Yes, with a person approving each one |
| Eval runs | Each release gate | Run only the affected ones until v3.4.0 |

## 9. Left out on purpose

- **Automatic date updates.** That is the behaviour J3 is meant to catch.
- **An llms.txt generator.** Google Search does not use it.
- **Scraping Google directly.** The skill uses licensed APIs only, and that stays.
- **A "January 2027 recovery plan".** The update has not started. Write guidance after it finishes and Google has said what it did.
- **Paid tools.** Still optional, with no new ones.
