#!/usr/bin/env python3
"""List confirmed Google Search updates that overlap a date range, for traffic-drop triage.
Usage: updates_check.py START END [--kind core,spam] [--data data/google-updates.json]
       updates_check.py --around 2026-11-12 [--days 14]
Dates are YYYY-MM-DD. An update overlaps when its announcement date (or rollout, if end_date is
recorded) falls inside the range. Prints only entries that cite a Google-owned URL. Unverified
third-party claims in the data file are never used for advice.
Exit 0 always for a valid query (no overlap is a result, not an error); exit 2 for bad input.
A date match is a lead, not proof: Google has never published per-industry traffic changes, and
a rollout can take weeks. Rule out tracking breaks, site changes and seasonality first (references/21)."""
import sys, os, json, argparse, datetime, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT = os.path.join(HERE, "..", "data", "google-updates.json")
GOOGLE_HOSTS = ("developers.google.com", "status.search.google.com", "blog.google", "support.google.com",
                "search.google.com", "web.dev", "developer.chrome.com", "static.googleusercontent.com", "research.google")


def day(s):
    try:
        return datetime.date.fromisoformat(s)
    except (TypeError, ValueError):
        print(f"error: {s!r} is not a YYYY-MM-DD date", file=sys.stderr)
        sys.exit(2)


def load(path):
    try:
        with open(path, encoding="utf-8-sig") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        print(f"error: cannot read {path}: {e}", file=sys.stderr)
        sys.exit(2)


def google_owned(url):
    p = urllib.parse.urlparse(url or "")
    return p.scheme == "https" and p.hostname in GOOGLE_HOSTS


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("start", nargs="?"); ap.add_argument("end", nargs="?")
    ap.add_argument("--around"); ap.add_argument("--days", type=int, default=14)
    ap.add_argument("--kind", default=""); ap.add_argument("--data", default=DEFAULT)
    a = ap.parse_args()
    if a.around:
        c = day(a.around); lo, hi = c - datetime.timedelta(days=a.days), c + datetime.timedelta(days=a.days)
    elif a.start and a.end:
        lo, hi = day(a.start), day(a.end)
    else:
        print(__doc__); return 2
    if hi < lo:
        print("error: END is before START", file=sys.stderr); return 2
    data = load(a.data)
    kinds = {k.strip() for k in a.kind.split(",") if k.strip()}
    hits = []
    for u in data.get("updates", []):
        if not google_owned(u.get("source")):
            continue
        s = day(u["date"]); e = day(u["end_date"]) if u.get("end_date") else s
        if e >= lo and s <= hi and (not kinds or u.get("kind") in kinds):
            hits.append((s, u))
    print(f"{len(hits)} confirmed update(s) between {lo} and {hi} (log last verified {data.get('last_verified', 'unknown')})")
    for s, u in sorted(hits, key=lambda x: x[0]):
        span = f"{u['date']} to {u['end_date']}" if u.get("end_date") else u["date"]
        print(f"- {span}  [{u.get('kind')}]  {u['name']}\n    {u['source']}" + (f"\n    {u['notes']}" if u.get("notes") else ""))
    if data.get("last_verified") and hi > day(data["last_verified"]):
        print(f"NOTE: the range runs past the log's last check ({data['last_verified']}). Look at https://status.search.google.com/products/rGHU1u87FJnkP6W2GwMi/history for newer updates.")
    print("A date match is a lead, not proof. Google publishes no per-industry drop figures; rule out tracking, site changes and seasonality first.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
