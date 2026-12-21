#!/usr/bin/env python3
"""Read Bing Webmaster Tools data for sites you have verified.
Usage: bing_wmt.py sites
       bing_wmt.py links   https://www.example.com.au/ [--url PAGE] [--pages 5] [--out links.csv]
       bing_wmt.py queries https://www.example.com.au/ [--out queries.csv]
       bing_wmt.py crawl   https://www.example.com.au/ [--out crawl.csv]
       bing_wmt.py quota   https://www.example.com.au/
The API key comes from the BING_WEBMASTER_API_KEY environment variable (Bing Webmaster Tools, Settings,
API access: one key per user, covering all that user's verified sites). It is never printed.
links without --url lists your pages that have inbound links; with --url it lists the links to that page.
The API gives data for verified sites only: the backlink comparison with other sites is a manual step in the
web screen. Endpoint and JSON shape follow learn.microsoft.com/en-us/bingwebmaster (seen 2026-12-22); not
tested against the live service. If CLINTON_SEO_LEDGER is set, calls are recorded there.
Testing: BING_WMT_ENDPOINT replaces the base URL. Exit 0 ok, 1 the API refused, 2 unusable input."""
import os, sys, csv, json, time, argparse, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import fetch_bytes, decode_bytes, ledger_append

BASE = "https://ssl.bing.com/webmaster/api.svc/json/"


class ApiError(Exception):
    pass


def call(method, key, client, **params):
    base = os.environ.get("BING_WMT_ENDPOINT", BASE).rstrip("/") + "/"
    query = urllib.parse.urlencode(dict(params, apikey=key))
    status, body = fetch_bytes(base + method + "?" + query)
    if os.environ.get("CLINTON_SEO_LEDGER"):
        ledger_append("bing_wmt", client)
    text = decode_bytes(body)
    try:
        data = json.loads(text)
    except ValueError:
        data = None
    if status != 200 or not isinstance(data, dict) or "d" not in data:
        msg = data.get("Message", "") if isinstance(data, dict) else ""
        raise ApiError(f"{method}: HTTP {status or 'no response'} {msg}".replace(key, "[key]").strip())
    return data["d"]


def clean(row):
    return {k: v for k, v in row.items() if k != "__type"}


def paged(method, field, key, client, pages, **params):
    rows, total = [], 1
    page = 0
    while page < min(total, pages):
        d = call(method, key, client, page=page, **params)
        rows += [clean(r) for r in d.get(field) or []]
        total = int(d.get("TotalPages") or 0)
        page += 1
        if page < min(total, pages):
            time.sleep(0.5)
    if total > pages:
        print(f"note: {total} pages available, {pages} read (raise --pages for more)")
    return rows


def main():
    ap = argparse.ArgumentParser(description="Bing Webmaster Tools data. See the file header.")
    ap.add_argument("command", choices=["sites", "links", "queries", "crawl", "quota"]); ap.add_argument("site", nargs="?")
    ap.add_argument("--url"); ap.add_argument("--pages", type=int, default=5); ap.add_argument("--out"); ap.add_argument("--client", default="unnamed")
    a = ap.parse_args()
    key = os.environ.get("BING_WEBMASTER_API_KEY", "")
    if not key:
        print("error: set BING_WEBMASTER_API_KEY", file=sys.stderr); return 2
    if a.command != "sites" and not a.site:
        print("error: give the verified site URL", file=sys.stderr); return 2
    try:
        if a.command == "sites":
            rows = [clean(r) for r in call("GetUserSites", key, a.client)]
        elif a.command == "links" and a.url:
            # Microsoft's JSON sample passes the link parameter as a quoted string.
            rows = [dict(target=a.url, **r) for r in paged("GetUrlLinks", "Details", key, a.client, a.pages, siteUrl=a.site, link=json.dumps(a.url))]
        elif a.command == "links":
            rows = paged("GetLinkCounts", "Links", key, a.client, a.pages, siteUrl=a.site)
        elif a.command == "queries":
            rows = [clean(r) for r in call("GetQueryStats", key, a.client, siteUrl=a.site)]
        elif a.command == "crawl":
            rows = [clean(r) for r in call("GetCrawlIssues", key, a.client, siteUrl=a.site)]
        else:
            rows = [clean(call("GetUrlSubmissionQuota", key, a.client, siteUrl=a.site))]
    except ApiError as e:
        print("error:", e, file=sys.stderr); return 1
    cols = list(dict.fromkeys(k for r in rows for k in r))
    if a.out and rows:
        with open(a.out, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, cols); w.writeheader(); w.writerows(rows)
        print(f"{len(rows)} row(s) written to {a.out}")
    else:
        print(f"{len(rows)} row(s)")
        for r in rows[:50]:
            print("  " + "  ".join(f"{k}={r.get(k)}" for k in cols))
    return 0


if __name__ == "__main__":
    sys.exit(main())
