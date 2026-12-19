# Phase 1: free tool stack

## Core (set up first)
| Tool | Use | Notes |
|---|---|---|
| Google Search Console | queries, positions, indexing, sitemaps, URL inspection, AI/generative reports where shown | Verify domain property by DNS; check for unknown owners. Read only access is enough for analysis |
| Bing Webmaster Tools | Bing and Copilot data, AI citations/performance report, sitemap, keyword tool | Import from GSC. Bing volumes are directional only |
| GA4 | visits, channels, lead events, calls | Track form submits and call taps as events. Use tagged (UTM) links on Business Profile, social, directories and email signature so leads show a source |
| Microsoft Clarity | recordings, heatmaps, scroll, rage clicks | Free. Load after page load; allow its domains in any CSP. Good for mobile conversion problems |
| Google Business Profile | map pack, calls, directions, reviews | Owner level access matters; add a second owner |
| IndexNow | instant recrawl pings to Bing and partners | Key file on the site; script in scripts/ |
| Google Alerts | brand and mention monitoring | Free |

## Research (free tiers, use sparingly)
- Semrush free plan (about 10 requests a day, 10 tracked keywords, 100 page audit). A 7 day trial gives a one off burst: plan the exports before starting, capture baselines (keywords, average position, backlinks, audit), and set a reminder to cancel. Web UI may work when API units run out.
- SE Ranking free backlink checker (any domain, capped rows): where competitors get links.
- Ahrefs Webmaster Tools (own site, verify via GSC import): site audit, backlinks.
- Moz link explorer free, Seobility free, SEO PowerSuite Rank Tracker free: second opinions only.
- Lighthouse, PageSpeed Insights (needs free API key for API use).
- Optional heavy crawler: SiteOne Crawler (free, MIT, desktop and command line, Windows, macOS, Linux). Example: `siteone-crawler --url=https://example.com --device=mobile`; add `--browser` for JavaScript heavy sites. It reports SEO, security, accessibility and performance findings and can export an HTML report. Use it when scripts/crawl_audit.py (raw HTML only, standard library) is not enough. Check its README for the current options.
- Optional regression testing: Lighthouse CI (free, Apache 2.0, needs Node). Start from integrations/lighthouserc.example.json: tests one page per template and fails on SEO regressions. Mostly for developer run staging sites; for static client sites use staticDistDir.
- AI visibility: run a fixed list of about 10 buyer questions by hand monthly in ChatGPT, Copilot, Gemini, Perplexity and record who is named. Free capped AI prompt trackers exist but are weak.

- Ahrefs Webmaster Tools Site Audit (free for verified sites): triage with references/11-site-audit-triage.md.
- Google Cloud OAuth app for a read only GA4 connector: switch it from Testing to Production or its sign in expires about weekly. If a connector expires, the owner can read GA4 in the browser instead.
- GSC and Bing reports can sit in the web UI only; screenshots or a browser session are enough.

## Skip
- Map grid heatmaps and rank trackers that need paid keys, unless the owner will pay and it clearly returns leads.
- Keyword Planner and volume tools needing ads spend. Use GSC impressions and autocomplete instead.
- Crawlers needing desktop installs unless official and needed.
- Review widgets and third party scripts (security and CSP risk).
- Community connectors or skills with few stars, one commit, repackaged content, or curl pipe bash installers.

## Vetting any installer, skill, MCP server or extension
1. Prefer official or widely used, maintained projects.
2. Read the installer, hooks and scripts before running. Refuse curl or irm piped to a shell.
3. Check stars, age, commit history, author, permissions requested.
4. Install from the official store or repo only. Log what was installed, when, and how to remove.
5. Ask the owner first unless they have pre approved credible installs, and say what you installed.

## Stop hunting
Tools do not rank pages. After the stack above is working, spend time on pages, listings and reviews.
