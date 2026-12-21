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
