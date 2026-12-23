# Optional integrations

The skill works with no connections (free standalone mode): CSV exports, the crawler, public data and browser checks. Connect these only when the owner authorises access, read only where possible.

| Source | Standalone way | Connected way |
|---|---|---|
| Search Console | Performance export CSV (UI stops at 1,000 rows) or API/MCP JSON into scripts/gsc_opportunities.py and content_decay.py | Search Console MCP or API (note query level data can be omitted) |
| GA4 | Export of acquisition and key events | GA4 MCP or Data API (generate_lead, qualify_lead, close_convert_lead) |
| Clarity | Recordings watched manually | Clarity MCP |
| PageSpeed | scripts/performance_check.py (free API key optional) | CrUX API for field data |
| Rankings, backlinks | Semrush or similar trial (references/10), free checkers | Provider API or MCP with owner approved budget |
| Full crawl | scripts/crawl_audit.py | SiteOne Crawler (references/02) |
| Regression tests | scripts/seo_diff.py, performance_check.py | Lighthouse CI (integrations/lighthouserc.example.json) |
| Lead events in GA4 | tracking/ga4-bridge.js and snippets | GTM recipes from Marketing Skills |
| Maps grid | Manual sample of 5 to 9 points | seo-maps style tool if approved |
| CRM or leads | templates/lead-register.csv | CRM export into scripts/lead_report.py |

## Google's own Search Console MCP (optional, unannounced)
Google runs an MCP server at `https://searchconsole.googleapis.com/mcp`. On 2026-12-23 it listed two read-only tools: `sites_list` and `query` (Search Analytics, up to 25,000 rows, with branded and `GENERATIVE_AI` scope options). Google has not announced or documented it (trade press, 22 Dec 2026), so it can change or vanish: keep the CSV or API route working and do not build a client promise on it. It has no URL inspection or sitemap tools. We listed its tools; a signed-in query has not been tested here.

Setup, with the owner's authorisation: in your own Google Cloud project enable the Search Console API, set up the OAuth consent screen, and create a "Desktop app" OAuth client. Then, replacing the id (it asks for the secret; never put it in this repository):

`claude mcp add --transport http --client-id YOUR_CLIENT_ID --client-secret gsc-google https://searchconsole.googleapis.com/mcp`

Sign in with an account that has only the access it needs. It sees every property that account can open, so check `siteUrl` before each query. To remove it: `claude mcp remove gsc-google`.

Never store API keys, tokens or client data in this repository. Use environment variables (for example PSI_API_KEY) or the local MCP configuration.

Free limits, sign-up needs and links for every tool, plus a quota cheat-sheet: references/02-free-tool-stack.md.

Optional performance tracing: integrations/chrome-devtools-mcp.md.

## Schema check hook (optional, off by default)

`schema_hook.py` runs `scripts/schema_validate.py` after Claude Code edits or writes an `.html`, `.htm` or `.jsonld` file. Critical errors (unparseable JSON, placeholders, a missing property Google requires) exit 2 so Claude reads them. Warnings are passed as context. Nothing is blocked or undone, and files with no JSON-LD are ignored.

It changes your Claude Code settings, so install it only if you want it:

1. Copy the `hooks` block from `claude-hooks.example.json` into the project's `.claude/settings.json` (or `~/.claude/settings.json` for every project). Merge it with any hooks already there.
2. Replace `/ABSOLUTE/PATH/TO/clinton-seo` with the folder where the skill is installed. On Windows use forward slashes, for example `C:/Users/you/.claude/skills/clinton-seo/integrations/schema_hook.py`.
3. Set `command` to the Python that works in your terminal: `python` or `py` on Windows, `python3` on macOS and Linux.
4. Check it: edit a test page that has `"name":"[Business Name]"` in its JSON-LD. Claude should report the placeholder.

To remove it, delete the block. Files such as `templates/jsonld-snippets.html` hold placeholders on purpose, so expect them to be reported.

## Optional external tools

None are bundled. Installing software needs the owner's approval. Standardise on **Node 24 LTS** for the Node tools: Unlighthouse needs 24.13.1 or later, pa11y-ci 5 needs 22.13 or later, Lighthouse CI (main branch) needs 22.19 or later. Facts checked 2026-12-22.

| Tool | Licence | Install | Windows notes | What it adds | Guide or config |
|---|---|---|---|---|---|
| lychee | MIT or Apache-2.0 | `winget install --id lycheeverse.lychee` | Works from PowerShell; `--root-dir` needs an absolute path | Broken links and anchors in a local folder before upload | lychee.toml |
| Lighthouse CI | Apache-2.0 | `npm install -g @lhci/cli@0.18.x` | Needs Chrome; run from the folder that holds the config | SEO and crawlability gate with pass or fail | lighthouserc.example.json |
| Unlighthouse | MIT | `npx unlighthouse@beta --site URL` | Needs Node 24.13.1+ and Chrome | Lighthouse across many pages without PSI quota | unlighthouse.md |
| SiteOne Crawler | MIT | Download the Windows binary from its GitHub releases page | Self-contained, no runtime | Rendered crawl, Markdown export, quality gate | site-crawlers.md |
| LibreCrawl | MIT | Download the ZIP, run `start-librecrawl.bat` | Python 3.11+; first start downloads Chromium (about 200 MB) | Self-hosted JavaScript crawl with a web interface | site-crawlers.md |
| Screaming Frog SEO Spider | Proprietary | Download from screamingfrog.co.uk | Native Windows installer (unverified) | Desktop crawl; free mode stops at 500 URLs | site-crawlers.md |
| Screaming Frog MCP (official and community) | Proprietary; community server is MIT | See guide | The SEO Spider runs on the same PC | Crawl data inside Claude | screaming-frog-mcp.md |
| pa11y-ci (with axe-core runner) | pa11y-ci LGPL-3.0, axe-core MPL-2.0 (external use only) | `npm install -g pa11y-ci` | Node 22.13+ | Automated accessibility checks; they find only part of the problems | pa11y-ci.example.json |
| MDN HTTP Observatory | MPL-2.0 (external use only) | `npm install -g @mdn/mdn-http-observatory` | Project uses Node 24 | Security header grade. The old Mozilla Observatory is archived | `mdn-http-observatory-scan example.com.au` |
| Chrome DevTools MCP | BSD-3-Clause | See guide | Needs Google Chrome | Performance traces for slow interactions | chrome-devtools-mcp.md |

Do not use: OneGlanse or the Ryze-AI-Adgent repositories (vendor funnel, inflated stars), or cnych/seo-mcp (scrapes Ahrefs).

LHCI's `temporary-public-storage` target makes reports readable by anyone with the link. Use it only with the client's written OK; the example config writes to the local filesystem.
