#!/usr/bin/env python3
"""Save Microsoft Clarity data to a CSV that grows over time (the API only reaches back 3 days).
Usage: clarity_snapshot.py --project CODE --out clarity.csv [--days 1] [--dims URL Channel Device "Source,Medium"]
The token comes from the CLARITY_API_TOKEN environment variable (project Settings, Data Export; admins only).
CODE is your own short name for the project, used for the daily limit count. Set CLINTON_SEO_LEDGER to the
usage ledger file (outside the skill repo): Clarity allows 10 requests per project per day, and each run
makes at most 4. Each --dims item is one request with up to 3 comma-separated dimensions.
Limits from learn.microsoft.com/en-us/clarity (seen 2026-12-22): numOfDays 1 to 3, 3 dimensions, 1,000 rows,
no paging, times in UTC. A request already saved today is not repeated. With --days 1 run it daily; rows from
runs with --days above 1 overlap, so do not add them up.
Testing: CLARITY_ENDPOINT replaces the URL. Exit 0 ok, 1 an API call failed, 2 unusable input."""
import os, sys, re, csv, json, argparse, datetime, urllib.request, urllib.error, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import read_csv, ledger_check, ledger_append, LedgerError

ENDPOINT = "https://www.clarity.ms/export-data/api/v1/project-live-insights"
DIMENSIONS = ["Browser", "Device", "Country/Region", "OS", "Source", "Medium", "Campaign", "Channel", "URL"]
COLS = ["date", "days", "dimensions", "metric", "row", "field", "value"]
MAX_RUN, DAILY = 4, 10


def main():
    ap = argparse.ArgumentParser(description="Clarity Data Export snapshot. See the file header.")
    ap.add_argument("--project", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--days", type=int, choices=[1, 2, 3], default=1)
    ap.add_argument("--dims", nargs="+", default=["URL", "Channel", "Device", "Source,Medium"])
    a = ap.parse_args()
    groups = [[d.strip() for d in g.split(",") if d.strip()] for g in a.dims]
    if len(groups) > MAX_RUN or any(not g or len(g) > 3 or set(g) - set(DIMENSIONS) for g in groups):
        print(f"error: at most {MAX_RUN} --dims items, each 1 to 3 of: {', '.join(DIMENSIONS)}", file=sys.stderr); return 2
    if not re.fullmatch(r"[A-Za-z0-9_-]+", a.project):
        print("error: --project takes letters, digits, - or _", file=sys.stderr); return 2
    token = os.environ.get("CLARITY_API_TOKEN", "")
    if not token:
        print("error: set CLARITY_API_TOKEN", file=sys.stderr); return 2
    today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    saved = {(r["date"], r["days"], r["dimensions"]) for r in read_csv(a.out)} if os.path.exists(a.out) else set()
    groups = [g for g in groups if (today, str(a.days), "+".join(g)) not in saved]
    if not groups:
        print("already saved today: nothing to do"); return 0
    tool = "clarity:" + a.project   # the ledger's "month" column holds the day, because this limit is daily
    try:
        ledger_check(tool, len(groups), month=today, caps={tool: DAILY})
    except LedgerError as e:
        print("error:", e, file=sys.stderr); return 2
    failed = written = 0
    for g in groups:
        query = {"numOfDays": a.days}
        query.update({f"dimension{i}": d for i, d in enumerate(g, 1)})
        req = urllib.request.Request(os.environ.get("CLARITY_ENDPOINT", ENDPOINT) + "?" + urllib.parse.urlencode(query),
                                     headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"})
        ledger_append(tool, a.project, month=today)   # counted before the call: a failed call may still use quota
        label = "+".join(g)
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = json.loads(r.read().decode("utf-8-sig"))
            rows = [[today, a.days, label, m.get("metricName", ""), n, k, v]
                    for m in data for n, info in enumerate(m.get("information") or []) for k, v in info.items()]
        except urllib.error.HTTPError as e:
            print(f"{label}: HTTP {e.code}" + (" (daily limit reached)" if e.code == 429 else "")); failed += 1
            if e.code in (401, 403, 429):
                break
            continue
        except Exception as e:
            print(f"{label}: failed ({type(e).__name__})"); failed += 1; continue
        new = not os.path.exists(a.out)
        with open(a.out, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if new:
                w.writerow(COLS)
            w.writerows(rows)
        written += len(rows)
        print(f"{label}: {len(rows)} value(s)")
        if any(len(m.get("information") or []) >= 1000 for m in data):
            print(f"{label}: 1,000 rows reached, so this is probably cut off")
    print(f"{written} value(s) appended to {a.out}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
