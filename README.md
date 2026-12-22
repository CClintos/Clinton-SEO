# clinton-seo: organic growth and lead generation

[![tests](https://github.com/CClintos/Clinton-SEO/actions/workflows/tests.yml/badge.svg)](https://github.com/CClintos/Clinton-SEO/actions/workflows/tests.yml)

A reusable Claude skill for running SEO, local (Google Maps) and AI search work for small and medium business websites, including non IT industries, with free tools first. The aim is qualified enquiries and customers, not just traffic.

## Install

Copy this folder into your skills directory as `clinton-seo` (or upload the zip). Then check the computer is ready:

```
python scripts/doctor.py
```

It reports the Python version, console encoding, time zone data, optional tools, write access and which API keys are set (never their values). It makes no network calls. You need Python 3.10 or newer. On Windows run `python` (where `python3` is often the Microsoft Store stub); on macOS and Linux run `python3`. No API key is needed to start.

## Quick start: MSP or agency

1. Install the skill and run `scripts/doctor.py`.
2. Make one folder per client, outside the skill folder (layout under "Client working folders").
3. In that folder, ask Claude: "seo onboard https://www.example.com.au". This starts the access list, the disclosure to sign, the client brief and the baselines.
4. Next ask for "seo strategy", then "seo quick-audit".
5. Each month ask for "seo report".

## Quick start: business owner

1. Install the skill, then open Claude in an empty folder for your business.
2. Ask: "run an seo quick-audit for https://www.example.com.au". You get the top 10 actions, ranked by likely value in enquiries.
3. Tell it what is true about your business (services, areas, licences). It should not guess these.
4. Approve any change before it goes live. Back up the site first (references/06).
5. For routine jobs, use the one-page guides in [templates/owner-one-pagers/](templates/owner-one-pagers/).

## Quick start: contributor

Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

1. Clone the repository and turn on the pre-commit lint: `git config core.hooksPath .githooks`.
2. Run the tests (offline, standard library only):
   ```
   python -I tests/test_scripts.py
   python -I tests/test_content_rules.py
   python -I tests/test_repo_lint.py
   ```
3. Script tests live in `tests/test_scripts.py` and `tests/cases_*.py`. To run some of them, add part of a test name: `python -I tests/test_scripts.py crawl`.
4. Never add client names, client data or credentials. See [CONTRIBUTING.md](CONTRIBUTING.md), and follow [RELEASE.md](RELEASE.md) before a release. Report security problems as [SECURITY.md](SECURITY.md) describes.

## Free and paid tools

The free tools come first and are enough to start. Paid tools are optional and bought only on a trigger. Limits and prices were seen on 2026-12-20, and prices are in USD unless another currency is shown. They change, so check the vendor's page before quoting or buying. Details: [free tool stack](references/02-free-tool-stack.md) and [paid tools](references/31-paid-tools-and-trials.md).

| Job | Free (default) | Paid, optional | Buy when |
|---|---|---|---|
| Search data | Search Console (UI export 1,000 rows), Bing Webmaster Tools | SE Ranking Core, USD 129 a month | About 6 or more clients |
| Leads and behaviour | GA4, Microsoft Clarity | Jet Interactive call tracking, AUD 25 to 45 a month ex GST for bundles (conditions in references/31) | Calls are over about 40% of leads or ad spend (bill as pass-through) |
| Crawling | `scripts/crawl_audit.py`, SiteOne Crawler, Screaming Frog free mode (500 URLs) | Screaming Frog licence, GBP 199 a year per licence | 3 to 5 or more clients, or any 500+ URL or JavaScript site |
| Rank and results checks | SerpApi free (250 searches a month across all clients), SerpBear (self-hosted) | Whitespark Local Rank Tracker, USD 14 a month on annual billing | 3 or more clients without SE Ranking |
| Local map grid | Local Falcon signup credits (100), or `scripts/geo_grid.py` with hand checks | Local Falcon pay as you go, USD 0.05 a credit | 1 to 4 clients |
| Backlinks and data | Ahrefs Free (own verified sites; 1K backlinks and keywords visible) | DataForSEO, USD 50 minimum top-up (its backlinks data may need USD 100, unverified) | Any client count, with a budget cap |
| Keyword volumes | Google Keyword Planner (ranges without ad spend) | Keywords Everywhere, USD 84 a year | Keyword Planner ranges are not enough |
| AI visibility | About 20 buyer prompts run by hand each month | Otterly Lite, EUR 29 a month | A client pays for an AI visibility line item |

## Client working folders

Keep these OUTSIDE this repository and never commit client data. Recommended layout, one folder per client:

```
clients/ABC/                 (anywhere outside the skill folder, for example Documents/SEO-clients/ABC)
  client-brief.md            from templates/client-brief.md: facts, approvals, plan, history log
  locations/ABC-01.md        from templates/location-brief.md (multi-location)
  registers/                 leads, listings, opportunities, access, decisions, change log
  exports/                   raw GSC, GA4, Clarity, Semrush exports (dated file names)
  snapshots/gsc/  snapshots/gbp/   monthly saves so history outlives the 16-month GSC window
  reports/YYYY-MM/           what the client was sent
```

The repository's .gitignore blocks clients/, exports/, *.client.*, *.env and .client-denylist in case a folder is created here by mistake, and a test fails if any are tracked.

## Contents

- [SKILL.md](SKILL.md): entry point, modes, phases, non negotiables.
- references/: one file per topic; [references/README.md](references/README.md) is the index with a "load when" note for each. SKILL.md routes each request to 1 to 3 of them.
- playbooks/industries/ and playbooks/platforms/: what to emphasise per industry, and per CMS.
- templates/: profile, change log, decisions, briefs, registers, report, CRO review, competitor matrix.
- scripts/: Python 3.10+ standard library only (crawl, links, Search Console opportunities, clusters, overlap, schema, conversion, diff, performance, decay, lead report, the publishing safety checks and `doctor.py`).
- tests/: offline tests in `tests/test_scripts.py` and `tests/cases_*.py`, plus content rules and a repository lint. CI ([.github/workflows/tests.yml](.github/workflows/tests.yml)) runs them on Windows and Ubuntu with Python 3.10 (oldest supported) and 3.14. Known defects show as xfail with the work package that fixes them.
- evals/: checks of how Claude behaves with the skill loaded ([evals/README.md](evals/README.md)).
- tracking/: tested GA4 lead event snippets (forms, phone taps, thank you page, downloads) and a GA4 bridge.
- [LICENSE](LICENSE): MIT. Third party parts keep their own licences, in licenses/.
- integrations/, sources/, examples/, [CHANGELOG.md](CHANGELOG.md), [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Credits

Parts adapted from Marketing Skills by Corey Haines and claude-seo-skill by Esha Sabir (both MIT), with optional use of SiteOne Crawler and Lighthouse CI. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Roadmap and evidence

[ROADMAP.md](ROADMAP.md) is the current plan. [docs/archive/roadmap-2026.md](docs/archive/roadmap-2026.md) is the finished v3 plan, and the v3.2 to v3.4 plan is next to it. Research evidence behind the v3 plan: [sources/research-2026-12-20.csv](sources/research-2026-12-20.csv) (349 items, each marked confirmed, corrected, unverified or unverifiable).

Contains no client names, credentials or personal lead data. Fill in the business profile per site.

## Renamed in v2.2

The skill was installed as `clintons-ai-seo`. After upgrading, remove or rename the old install folder (for example `~/.claude/skills/clintons-ai-seo`) to `clinton-seo` so two copies do not both trigger, and update any scheduled tasks, hooks or notes that name the old skill.
