# SerpBear: free rank tracking

SerpBear (github.com/towfiqi/serpbear, MIT) is a self-hosted rank tracker. About 2.2k stars and last push 2026-10-30 (GitHub API, checked 2026-12-22). It stores positions, sends email alerts and can show real clicks from Search Console beside each tracked keyword.

## Where it runs
- Docker: Docker Desktop on Windows, or a small VPS the MSP controls. Image `towfiqi/serpbear`; the repo has a `docker-compose.yml`.
- Set your own `USER`, `PASSWORD`, `SECRET` and `APIKEY` before first start (see the repo's `.env.example`). Keep them in a password manager, not in any repo.
- The app listens on port 3000 by default. Do not put it on the open internet without HTTPS and access control.
- The database and settings live in the MSP environment, never in this skill's repo. Client domains in it are covered by the data handling disclosure (references/36): get the client's written OK first.
- Search Console integration is optional and uses a service account. Follow docs.serpbear.com and give read access only.

## Rules
1. Use a licensed SERP API only: Serper, SerpApi, SearchApi or ValueSERP (all listed as working in the SerpBear README).
2. **Never use proxy mode** or any direct scraping of Google. It breaks Google's terms.
3. Track the top 5 to 10 money keywords per client. Set Scrape Frequency to **Weekly** (other choices: Daily, Every Other Day, Monthly, Never; restart the container after a change).
4. Organic positions only. Map pack visibility stays with geo grids (scripts/geo_grid.py).

## Budget maths
- 10 keywords checked weekly is about 43 searches a month per client (10 x 4.33).
- SerpApi free plan: 250 searches a month and 50 an hour, shared by all clients. That is about 5 clients at most, with nothing left for clustering.
- Serper gives 2,500 free queries once. Use them to bridge, then stop.
- A check that reads more than the first page can use more than one search per keyword (unverified for SerpBear). Read the vendor's usage page after the first week.
- When the cap is reached two months running, move to pay-per-use (scripts/dfs_client.py) or a paid tracker (references/31).

## The usage ledger
SerpBear does not write to the skill's usage ledger (templates/api-usage-ledger.csv, path in `CLINTON_SEO_LEDGER`). Its searches still come out of the same free quota. At the start of each month, read the figure from the SERP vendor's dashboard and add one row, so scripts/serp_fetch.py does not overspend:

```
month,tool,client_code,calls,cost_aud
2026-12,serpapi,ABC,43,0.00
```

Use the client code, never the client name.
