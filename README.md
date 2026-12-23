# clinton-seo

[![tests](https://github.com/CClintos/Clinton-SEO/actions/workflows/tests.yml/badge.svg)](https://github.com/CClintos/Clinton-SEO/actions/workflows/tests.yml)

A Claude skill that runs SEO, Google Maps and AI search work for small business websites. It is judged on enquiries and customers, not traffic. Free tools come first. It was built in Australia and includes Australian directories and compliance notes; for other countries it uses that country's own sources.

## What it does

| Ask for | You get |
|---|---|
| quick audit | The top 10 fixes, ranked by likely value in enquiries |
| full audit | Technical, content, local, conversion and AI search findings, each with a priority and how sure we are |
| strategy or keywords | A 90-day plan, and searches matched to pages |
| page copy | A brief, then a draft checked for unsupported claims and duplicate suburb pages |
| local SEO | Google Business Profile, listings, reviews and map ranking checks |
| AI visibility | Whether AI crawlers and agents can use the site, who gets named in AI answers, and where the business can be listed |
| website leads | Form, phone and page fixes, plus GA4 lead tracking |
| traffic drop | The likely cause, checked against tracking faults, seasons and Google updates before anything is changed |
| safe publishing | Backup, checks before and after, and a way back |
| monthly report | Leads by source and next steps, in plain English |

It also covers links, site moves, hacked sites, multiple locations and client onboarding. There are notes for each [industry](playbooks/industries/README.md) and [website platform](playbooks/platforms/README.md).

## What it won't do

- Promise rankings, or make up prices, reviews, statistics or claims.
- Buy links, fake reviews or churn out near-identical suburb pages.
- Change a live site or Business Profile without the owner's approval.
- Manage paid ads or social campaigns, or build a new website from scratch.

## Install

You need Claude Code and Python 3.10 or newer. No API key is needed to start.

```
git clone https://github.com/CClintos/Clinton-SEO.git ~/.claude/skills/clinton-seo
```

Then, from that folder, check the computer is ready with `python scripts/doctor.py` (`python3` on macOS and Linux). It changes nothing and makes no network calls.

## Use

**Your own business:** open Claude in an empty folder and ask "run an seo quick-audit for https://www.example.com.au". Tell it what is true about the business (services, areas, licences) so it does not have to ask later. There are one-page guides for routine jobs in [templates/owner-one-pagers/](templates/owner-one-pagers/).

**Agency or MSP:** make one folder per client, outside this repository, and ask for "seo onboard https://www.example.com.au". Then "seo strategy", "seo quick-audit", and "seo report" each month. Never commit client data. The folder layout is in [references/21](references/21-campaign-loop-and-modes.md). See the [worked examples](examples/README.md) for what the output looks like.

## Tools and cost

The scripts are free and use only the Python standard library. The free setup is Search Console, GA4, Bing Webmaster Tools and Microsoft Clarity. Paid tools are optional and need the owner's approval: see [free tools and limits](references/02-free-tool-stack.md) and [paid tools and when they are worth it](references/31-paid-tools-and-trials.md).

## What's in the folder

- [SKILL.md](SKILL.md): where Claude starts. It loads only the files a job needs.
- [references/](references/README.md): how each job is done, and the current search rules.
- `scripts/`, `templates/`, `tracking/`: checks, documents and GA4 lead tracking code.
- [integrations/](integrations/README.md): optional connections, such as Search Console.
- [sources/evidence-register.md](sources/evidence-register.md): where each rule came from and when it was checked.
- [evals/](evals/README.md): tests of how Claude behaves with the skill loaded.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) for the rules and tests. Report security problems as [SECURITY.md](SECURITY.md) describes. See also the [changelog](CHANGELOG.md) and [roadmap](ROADMAP.md).

## Licence and credits

[MIT](LICENSE). Parts are adapted from Marketing Skills by Corey Haines, claude-seo-skill by Esha Sabir and other open source projects, which keep their own licences: see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
