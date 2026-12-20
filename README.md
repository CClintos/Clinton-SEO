# clinton-seo: organic growth and lead generation

**Renamed in v2.2.** The skill was installed as `clintons-ai-seo`. After upgrading, remove or rename the old install folder (for example `~/.claude/skills/clintons-ai-seo`) to `clinton-seo` so two copies do not both trigger, and update any scheduled tasks, hooks or notes that name the old skill.

A reusable Claude skill for running SEO, local (Google Maps) and AI search work for small and medium business websites, including non IT industries, with free tools first. The aim is qualified enquiries and customers, not just traffic.

Install: copy this folder into your skills directory (or upload the zip), then ask Claude to "run the SEO playbook for <site>" or name a mode, for example "seo quick-audit for <site>".

Client working folders (keep OUTSIDE this repo; never commit client data). Recommended layout, one folder per client:
```
clients/ABC/                 (anywhere outside the skill folder, for example Documents/SEO-clients/ABC)
  client-brief.md            from templates/client-brief.md: facts, approvals, plan, history log
  locations/ABC-01.md        from templates/location-brief.md (multi-location)
  registers/                 leads, listings, opportunities, access, decisions, change log
  exports/                   raw GSC, GA4, Clarity, Semrush exports (dated file names)
  snapshots/gsc/  snapshots/gbp/   monthly saves so history outlives the 16-month GSC window
  reports/YYYY-MM/           what the client was sent
```
The repo's .gitignore blocks clients/, exports/, *.client.*, *.env and .client-denylist in case a folder is created here by mistake, and a test fails if any are tracked.

Contents
- SKILL.md: entry point, modes, phases, non negotiables.
- references/: one file per topic; references/README.md is the index with a "load when" note for each. SKILL.md routes each request to 1 to 3 of them.
- playbooks/industries/ and playbooks/platforms/: what to emphasise per industry, and per CMS.
- templates/: profile, change log, decisions, briefs, registers, report, CRO review, competitor matrix.
- scripts/: Python 3.10+ standard library only; run with `python` on Windows (where `python3` is often the Microsoft Store stub) and `python3` on macOS and Linux (crawl, links, Search Console opportunities, clusters, overlap, schema, conversion, diff, performance, decay, lead report, plus the publishing safety checks). Self test (offline): `python -I tests/test_scripts.py` and `python -I tests/test_content_rules.py` on Windows, `python3 -I ...` on macOS and Linux. Known defects show as xfail with the ROADMAP work package that fixes them. CI (.github/workflows/tests.yml) runs both on Windows and Ubuntu with Python 3.10 (oldest supported) and 3.14 (latest stable).
- tracking/: tested GA4 lead event snippets (forms, phone taps, thank you page, downloads) and a GA4 bridge.
- integrations/, sources/, examples/, licenses/, CHANGELOG.md, THIRD_PARTY_NOTICES.md.

Credits: parts adapted from Marketing Skills by Corey Haines and claude-seo-skill by Esha Sabir (both MIT), and optional use of SiteOne Crawler and Lighthouse CI. See THIRD_PARTY_NOTICES.md.

Roadmap: ROADMAP.md is the v3 build plan (60 work packages in four releases, free tool stack, trial playbooks, paid value table). Research evidence behind it: sources/research-2026-12-20.csv (349 items, each marked confirmed, corrected, unverified or unverifiable).

Contains no client names, credentials or personal lead data. Fill in the business profile per site.
