# Third party notices and credits

This skill learns from other open source projects. Where code or substantial structure was reused, the licence is kept in licenses/. Everything else is original wording.

## Copied unchanged
**Marketing Skills by Corey Haines**: https://github.com/coreyhaines31/marketingskills (MIT, copyright 2025 Corey Haines, text in licenses/marketingskills-MIT.txt)
- tracking/snippets/*.js: the conversion-tracking detection snippets (phone-click, thank-you-page, generic-ajax-form, gravity-forms, contact-form-7, wpforms, elementor-forms, file-download).

**claude-seo by AgriciDaniel**: https://github.com/AgriciDaniel/claude-seo (MIT, copyright 2026 AgriciDaniel, text in licenses/claude-seo-MIT.txt)
- data/google-updates.json: copied as the seed of our Google updates log (63 entries to 2026-10-21, each citing a Google-owned URL, plus its separate unverified list). Later entries and the lookup script scripts/updates_check.py are ours.

**ai.robots.txt** (ai-robots-txt): https://github.com/ai-robots-txt/ai.robots.txt (MIT, copyright 2024 ai.robots.txt, text in licenses/ai-robots-txt-MIT.txt)
- data/ai-bots.json: the bot names, operators and descriptions copied from robots.json (fetched 2026-12-20); the purpose, robots, source and IP-list fields are our own overlay from vendor documentation.

**Local SEO Skills by Garrett Smith** (also credited below for the client-brief idea): https://github.com/garrettjsmith/localseoskills (MIT, copyright 2026 Garrett Smith / GMB Gorilla, text in licenses/localseoskills-MIT.txt)
- references/22-au-local-market.md: adapted from skills/local-markets/references/au.md (upstream verified 2026-12-02), keeping its unverified flags, with its paid-tool routing and skill adjustments left out and our own directory and register table added.

## Adapted (rewritten in our own words, ideas and structure from)
**Marketing Skills by Corey Haines** (MIT): form field cost rule and mobile form guidance, phone width first screen check (references/15); event and reliability tiers for tracking (tracking/README.md).
**claude-seo-skill by Esha Sabir**: https://github.com/EshaRana17/claude-seo-skill (MIT, copyright 2026 Esha Sabir, text in licenses/claude-seo-skill-MIT.txt)
- Keyword data honesty policy and the estimate scale, modifier families for expanding a seed topic, intent classes, URL mapping statuses, cannibalisation remedies (references/14); brief sections for questions, evidence and out of scope (templates/page-brief.md).

**search-console-mcp by saurabhsharma2u** (MIT): https://github.com/saurabhsharma2u/search-console-mcp
- Idea only: the AI assistant hostname list behind tracking/snippets/ai-assistant-channel.md. Regex and wording are ours.

**Local SEO Skills by Garrett Smith**: https://github.com/garrettjsmith/localseoskills (MIT)
- Idea only: a per-client brief read at session start and a short first-run intake (templates/client-brief.md, templates/location-brief.md). Wording and questions are ours.

**open-seo-crawler by puneetindersingh** (MIT) and **claude-seo access policy** (MIT): ideas only for the AI crawler checks in scripts/ai_crawler_check.py (a bot list by purpose, and comparing a page as a browser and as each bot). Code and wording are ours.

**seo-audit-skill by JeffLi1993** (MIT), **claude-seo metadata_template** (MIT) and **seo-agent by dannwaneri** (MIT): ideas only for crawl_audit.py: staging host, soft 404 and RFC 9309 robots checks, templated-metadata detection, and keeping every number in a script with the model interpreting. Screaming Frog's custom extraction was an idea only for --extract (proprietary, no code or text used). Code and wording are ours.

**burnszilla/burns-gsc** (MIT) and **search-console-mcp by saurabhsharma2u** (MIT, credited above): the coverage-envelope idea (state rows, dates and filters; never sum partial rows) and tool designs behind scripts/index_coverage.py, drop_triage.py and gsc_snapshot.py, reimplemented in standard-library Python.

**elmohq/elmo** (MIT): the AI mention measures in references/12 (name match, share of voice, position, cited domain classes), paraphrased. **claude-seo seo-geo and seo-agentic access policy** (AgriciDaniel, MIT): the AI crawler purpose table, corrected against vendor pages.

**claude-seo maps-gbp-checklist** (AgriciDaniel, MIT, see above) and **seo-local SKILL** (SAB signals and the 0 to 100 local weights): templates/gbp-scorecard.md and scripts/gbp_score.py, adapted with the Q&A field marked not applicable, industry multipliers left out, and the weights labelled an upstream heuristic. **localseoskills gbp-suspension-recovery** (MIT): the one-change-at-a-time idea in the suspension steps in references/17.

**claude-seo quality gates** (AgriciDaniel, MIT, see above): the location page warning and stop levels and uniqueness targets in templates/location-page-gate.md, adapted and labelled as an upstream heuristic.

**claude-seo SERP overlap methodology** (AgriciDaniel, MIT, see above), **advertools** (Elias Dabbas, MIT, https://github.com/eliasdabbas/advertools) and **LibreCrawl** (MIT)
- Ideas only, rewritten: overlap bands scaled to the depth compared with a tie-break (scripts/keyword_cluster.py --serps), the service x modifier x location keyword matrix (scripts/topical_map.py), and phrase frequency across pages (content_overlap.py --ngrams). No code copied.

## Optional external tools (referenced, not bundled)
- SiteOne Crawler by Jan Reges (MIT): https://github.com/janreges/siteone-website-crawler
- Lighthouse CI by the Chrome team (Apache 2.0): https://github.com/GoogleChrome/lighthouse-ci
- Unlighthouse (MIT) via the seo-unlighthouse skill, where installed.

## Reviewed, nothing taken
- AgriciDaniel/claude-seo (MIT): apart from the updates data file credited above, nothing else was reused; its architecture was noted from a summary only.

Thank you to these authors.
