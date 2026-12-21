# Site crawlers (optional)

`scripts/crawl_audit.py` reads raw HTML and is enough for most small sites. Use one of these for JavaScript sites or sites over a few hundred pages. Crawl only sites you manage or have permission to crawl. Checked 2026-12-22.

## SiteOne Crawler
- Licence: MIT (janreges/siteone-crawler).
- Install: download the Windows binary from the project's GitHub releases page.
- Windows notes: self-contained. `--browser` needs Chrome, Edge, Chromium or Brave; point at one with `--browser-path=PATH`.
- What it adds: rendered crawl, Markdown export and a pass or fail gate.

```
siteone-crawler --url=https://example.com.au --browser
siteone-crawler --url=https://example.com.au --markdown-export-dir=export --markdown-export-single-file=site.md
siteone-crawler --url=https://staging.example.com.au --ci --ci-min-score=7 --ci-max-404=0 --ci-max-5xx=0
```
For a priority list, save the JSON report (`--output=json --output-json-file=report.json`) and run `python scripts/siteone_to_triage.py report.json --out triage.csv`.

`--ci` exits with code 10 when a threshold fails. The score thresholds are our example, not a standard.

## LibreCrawl
- Licence: MIT (PhialsBasement/LibreCrawl; single maintainer).
- Install: install Python 3.11+, download the repository ZIP, double-click `start-librecrawl.bat`, open http://localhost:5000. Docker is the other route.
- Windows notes: keep the window open while using it; the first start downloads about 200 MB.
- What it adds: JavaScript rendering, CSV, XLSX, JSON and XML export, n-gram analysis.

## Screaming Frog SEO Spider (free mode export)
- Licence: proprietary. Free mode stops at 500 URLs and has no JavaScript rendering, saved crawls, API connections or custom extraction.
- Install: download from screamingfrog.co.uk.
- Windows notes: desktop program; run it on the MSP's PC.
- What it adds: a familiar crawl table that exports to CSV.

Export recipe:
1. Enter the home page address and start the crawl.
2. Open the Internal tab, set the filter to All, then Export (file `internal_all.csv`). Whether every export works in free mode is (unverified).
3. Export the Response Codes tab filtered to Client Error (4xx) for broken links.
4. Save the files in the client working folder, not the skill repository.
5. Turn the export into a priority list: `python scripts/sf_to_triage.py internal_all.csv --out triage.csv`.
6. If the crawl stopped at 500 URLs, say so in the report: the results are partial.
