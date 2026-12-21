# Free keyword research: the ladder

Work down the ladder and stop when you have enough to map pages. Never scrape Google: its spam policies treat automated queries, including rank checking, as machine-generated traffic. Volumes are always a range, a tier (high, medium, low) or "unknown", never a made-up number. Limits were seen 2026-12-22 (or as marked). Checklist: templates/keyword-ladder-checklist.md.

1. **Intake:** services x locations x customer types (templates/business-profile.md). Free, no limit.
2. **Search Console:** exports with the regex presets (`gsc_opportunities.py --regex-preset`); use archived monthly snapshots (`gsc_snapshot.py`) for older data. Limit: the UI export stops at 1,000 rows; the API returns up to 25,000 rows per request.
3. **Ahrefs Free** for the verified site: organic keywords and backlinks limited to the top 1,000.
4. **Google Ads Keyword Planner** "Start with a website" for the client and two or three competitors, location set to the service area. Free with an Ads account that has billing details completed; no campaign stated as required. Low-spend accounts are reported to see broad ranges (third-party, unverified). Record the range and top-of-page bid; use the MSP's own account, never a client card.
5. **Microsoft Advertising Keyword Planner:** free with a Microsoft Advertising account (MSP's own). Bing and partner network data: record separately and never merge with Google ranges.
6. **Bing Webmaster keyword research:** free; a relative signal only.
7. **Autocomplete and People Also Ask by hand,** private window, Australian location. Free; automate only through a licensed SERP API (SerpApi free plan: 250 searches a month) within the usage budget. Keyword Surfer (free extension) shows third-party estimates: label them so.
8. **Semrush free plan:** 10 reports a day, 1 demo project; keyword limits not published.
9. **Google Trends:** Australia (or state where offered), a long time range for seasonality. Free.
10. **Voice of customer by hand:** reviews (own and competitors'), Whirlpool, ProductReview, Reddit (read in the browser; Reddit's Data API needs approval for commercial use per secondary sources, unverified, so no script).
11. **Dedupe, cluster and score:** `keyword_cluster.py` (with `--serps` overlap) and references/14. Confirm exact volumes only during a trial (references/31).

## Volume tiers without paid data
Anchor on Search Console or Bing impressions, scale other terms by their Google Trends ratio to the anchor, and report a tier (high, medium, low) with the method and confidence. It is never Keyword Planner volume. (Anchor idea from free-seo-mcp, MIT, idea only.)

## Optional paid
AlsoAsked Basic USD 12 a month; Keywords Everywhere USD 84 a year (seen 2026-12-22). Verdicts: references/31.
