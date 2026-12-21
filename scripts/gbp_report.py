#!/usr/bin/env python3
"""Monthly totals of Google Business Profile performance: calls, directions, website clicks and views.
Usage: gbp_report.py export.csv [export2.csv ...] [--month 2026-12] [--out gbp-monthly.csv]
       gbp_report.py --api --location 1234567890 --start 2026-12-01 --end 2026-12-31 [--out ...]
The normal route is the CSV downloaded from the Business Profile performance screen. Column headings are
matched loosely because the export layout is not documented; check the totals against the screen. A file
with no date column needs --month.
--api needs approved Business Profile API access (Google application; 300 queries a minute once approved,
developers.google.com/my-business, seen 2026-12-22) and an OAuth token with the business.manage scope in
GBP_ACCESS_TOKEN. The token is never printed. It has not been tested against the live service.
"Calls" are clicks on the call button, not answered calls. Exit 0 ok, 1 API refused, 2 unusable input."""
import os, sys, re, csv, json, argparse, datetime, urllib.request, urllib.error, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import read_text_any, ledger_append

METRICS = ["calls", "directions", "website_clicks", "views"]
API = {"CALL_CLICKS": "calls", "BUSINESS_DIRECTION_REQUESTS": "directions", "WEBSITE_CLICKS": "website_clicks",
       "BUSINESS_IMPRESSIONS_DESKTOP_MAPS": "views", "BUSINESS_IMPRESSIONS_DESKTOP_SEARCH": "views",
       "BUSINESS_IMPRESSIONS_MOBILE_MAPS": "views", "BUSINESS_IMPRESSIONS_MOBILE_SEARCH": "views"}


def metric_of(header):
    h = header.lower()
    if "call" in h:
        return "calls"
    if "direction" in h:
        return "directions"
    if "website" in h:
        return "website_clicks"
    if "view" in h or "impression" in h or "people who viewed" in h:
        return "views"
    return None


def month_of(value):
    v = value.strip()
    m = re.match(r"^(\d{4})-(\d{1,2})", v)
    if m:
        return f"{m.group(1)}-{int(m.group(2)):02d}"
    for fmt in ("%d/%m/%Y", "%b %Y", "%B %Y", "%d %b %Y"):
        try:
            return datetime.datetime.strptime(v, fmt).strftime("%Y-%m")
        except ValueError:
            pass
    return ""


def load_csv(path, month=""):
    """Return {month: {metric: total}}."""
    rows = list(csv.DictReader(read_text_any(path).lstrip("\ufeff").splitlines()))
    if not rows:
        raise ValueError(f"{path}: empty file")
    headers = [h for h in rows[0] if h]
    datecol = next((h for h in headers if h.strip().lower() in ("date", "month", "day")), None)
    cols = {h: metric_of(h) for h in headers if h != datecol and metric_of(h)}
    if not cols:
        raise ValueError(f"{path}: no call, direction, website or view columns in {headers}")
    if not datecol and not month:
        raise ValueError(f"{path}: no date column, so give --month YYYY-MM")
    out = {}
    for r in rows:
        key = month_of(r.get(datecol) or "") if datecol else month
        values = {h: (r.get(h) or "").replace(",", "").strip() for h in cols}
        if not key or not any(v.isdigit() for v in values.values()):
            continue    # description and total rows
        for h, v in values.items():
            if v.isdigit():
                bucket = out.setdefault(key, {})
                bucket[cols[h]] = bucket.get(cols[h], 0) + int(v)
    return out


def load_api(location, start, end, token, client):
    params = [("dailyMetrics", m) for m in API]
    for label, d in (("start_date", start), ("end_date", end)):
        params += [(f"dailyRange.{label}.year", d.year), (f"dailyRange.{label}.month", d.month), (f"dailyRange.{label}.day", d.day)]
    base = os.environ.get("GBP_API_ENDPOINT", "https://businessprofileperformance.googleapis.com")
    url = f"{base}/v1/locations/{location}:fetchMultiDailyMetricsTimeSeries?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + token})
    if os.environ.get("CLINTON_SEO_LEDGER"):
        ledger_append("gbp_api", client)
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.loads(r.read().decode("utf-8"))
    out = {}
    for group in data.get("multiDailyMetricTimeSeries") or []:
        for series in group.get("dailyMetricTimeSeries") or []:
            metric = API.get(series.get("dailyMetric"))
            for dv in (series.get("timeSeries") or {}).get("datedValues") or []:
                if metric:
                    key = f"{dv['date']['year']}-{dv['date']['month']:02d}"
                    bucket = out.setdefault(key, {})
                    bucket[metric] = bucket.get(metric, 0) + int(dv.get("value") or 0)
    return out


def main():
    ap = argparse.ArgumentParser(description="Business Profile performance totals. See the file header.")
    ap.add_argument("files", nargs="*"); ap.add_argument("--month", default=""); ap.add_argument("--out")
    ap.add_argument("--api", action="store_true"); ap.add_argument("--location"); ap.add_argument("--client", default="unnamed")
    ap.add_argument("--start", type=datetime.date.fromisoformat); ap.add_argument("--end", type=datetime.date.fromisoformat)
    a = ap.parse_args()
    totals = {}
    if a.api:
        token = os.environ.get("GBP_ACCESS_TOKEN", "")
        if not (token and a.location and a.location.isdigit() and a.start and a.end):
            print("error: --api needs GBP_ACCESS_TOKEN, a numeric --location, --start and --end", file=sys.stderr); return 2
        try:
            totals = load_api(a.location, a.start, a.end, token, a.client)
        except urllib.error.HTTPError as e:
            print(f"error: HTTP {e.code}. A zero quota or 403 usually means API access is not approved yet: use the CSV export.", file=sys.stderr); return 1
        except Exception as e:
            print(f"error: API call failed ({type(e).__name__})", file=sys.stderr); return 1
    else:
        if not a.files:
            print("error: give a CSV export, or use --api", file=sys.stderr); return 2
        try:
            for path in a.files:
                for month, values in load_csv(path, a.month).items():
                    bucket = totals.setdefault(month, {})
                    for k, v in values.items():
                        bucket[k] = bucket.get(k, 0) + v
        except (OSError, ValueError) as e:
            print("error:", e, file=sys.stderr); return 2
    print(f"{'month':8} " + " ".join(f"{m:>14}" for m in METRICS))
    for month in sorted(totals):
        print(f"{month:8} " + " ".join(f"{totals[month].get(m, 'not given'):>14}" for m in METRICS))
    print("Calls are call-button clicks, not answered calls. Include each period once: overlapping files double count.")
    if a.out:
        with open(a.out, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f); w.writerow(["month"] + METRICS)
            w.writerows([m] + [totals[m].get(k, "") for k in METRICS] for m in sorted(totals))
    return 0


if __name__ == "__main__":
    sys.exit(main())
