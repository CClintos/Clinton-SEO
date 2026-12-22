#!/usr/bin/env python3
"""List confirmed Google Search updates that overlap a date range, for traffic-drop triage.
Usage: updates_check.py START END [--kind core,spam] [--tz sydney] [--data data/google-updates.json]
       updates_check.py --around 2026-11-12 [--days 14]
       updates_check.py --baseline            (pre-update checklist; also works with dates)
Dates are YYYY-MM-DD. An update overlaps when its announcement date (or rollout, if end_date is
recorded) falls inside the range. Where the log has a time, both Google's date and the local date in
--tz (sydney, brisbane, perth, adelaide or utc) count. A preannounced update is listed separately
under "Announced, not started" and is never an overlap. A warning is printed when two rollouts
overlap inside the range. Prints only entries that cite a Google-owned URL. Unverified
third-party claims in the data file are never used for advice.
Exit 0 always for a valid query (no overlap is a result, not an error); exit 2 for bad input.
A date match is a lead, not proof: Google has never published per-industry traffic changes, and
a rollout can take weeks. Rule out tracking breaks, site changes and seasonality first (references/21)."""
import sys, os, json, argparse, datetime, itertools, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import TZ_ZONES, parse_when, to_local

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT = os.path.join(HERE, "..", "data", "google-updates.json")
GOOGLE_HOSTS = ("developers.google.com", "status.search.google.com", "blog.google", "support.google.com",
                "search.google.com", "web.dev", "developer.chrome.com", "static.googleusercontent.com", "research.google")
ROLLOUT_KINDS = ("core", "spam", "core+spam", "discover")
TIME_FIELDS = (("preannounced_at", "preannounced"), ("started_at", "started"), ("disclosed_at", "posted by Google"),
               ("completed_at", "completed"))
BASELINE = """Pre-update checklist (do this before the rollout starts)
[ ] Export Search Console performance (pages and queries) for the last 28 days.
[ ] Export the same 28 days from last year.
[ ] Archive the exports: python scripts/gsc_snapshot.py FILE --site NAME --month YYYY-MM --kind page|query --out DIR
    (give last year's export its own month so it does not replace this year's)
[ ] Snapshot key pages: python scripts/seo_diff.py snap URL... --history DIR
[ ] Note current leads (calls, forms, bookings) for the same 28 days.
[ ] If the owner agrees, hold large site changes until the rollout finishes."""


def day(s):
    try:
        return datetime.date.fromisoformat(s)
    except (TypeError, ValueError):
        print(f"error: {s!r} is not a YYYY-MM-DD date", file=sys.stderr)
        sys.exit(2)


def load(path):
    try:
        with open(path, encoding="utf-8-sig") as f:
            data = json.load(f)
    except (OSError, ValueError) as e:   # ValueError covers bad JSON and bytes that are not UTF-8
        print(f"error: cannot read {path}: {e}", file=sys.stderr)
        sys.exit(2)
    ups = data.get("updates") if isinstance(data, dict) else None
    if not isinstance(ups, list) or not all(isinstance(u, dict) and u.get("name") for u in ups):
        print(f'error: {path}: expected {{"updates": [...]}} with a name on every entry', file=sys.stderr)
        sys.exit(2)
    return data


def not_started(u):
    """Preannounced with nothing to show it began. status is optional, so preannounced_at alone also counts."""
    if any(u.get(f) for f in ("started_at", "completed_at", "end_date")):
        return False
    return u.get("status") == "preannounced" or bool(u.get("preannounced_at") and not u.get("status"))


def google_owned(url):
    p = urllib.parse.urlparse(url or "")
    return p.scheme == "https" and p.hostname in GOOGLE_HOSTS


def when(u, field):
    """A time field as date or UTC datetime, or None when absent."""
    if not u.get(field):
        return None
    try:
        return parse_when(u[field])
    except (TypeError, ValueError):
        print(f"error: {u.get('name')}: {field} {u[field]!r} is not an ISO 8601 date or time", file=sys.stderr)
        sys.exit(2)


def local_date(v, tz):
    return to_local(v, tz).date() if isinstance(v, datetime.datetime) else v


def span(u, tz):
    """First and last day of an entry: Google's dates, widened by the local dates of any logged times."""
    start = day(u.get("date"))
    end = day(u["end_date"]) if u.get("end_date") else start
    began, done = when(u, "started_at"), when(u, "completed_at")
    if began:
        start = min(start, local_date(began, tz))
    if done:
        end = max(end, local_date(done, tz))
    if u.get("status") == "rolling_out":
        end = datetime.date.max
    return start, end


def show(v, tz):
    if isinstance(v, datetime.datetime):
        return f"{to_local(v, tz):%Y-%m-%d %H:%M %Z}"
    return f"{v} (date only)"


def entry(u, tz, title):
    lines = [f"- {title}  [{u.get('kind')}]  {u['name']}", f"    {u['source']}"]
    times = [f"{label} {show(when(u, f), tz)}" for f, label in TIME_FIELDS if u.get(f)]
    if times:
        lines.append("    " + "; ".join(times))
    if u.get("notes"):
        lines.append(f"    {u['notes']}")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("start", nargs="?"); ap.add_argument("end", nargs="?")
    ap.add_argument("--around"); ap.add_argument("--days", type=int, default=14)
    ap.add_argument("--kind", default=""); ap.add_argument("--data", default=DEFAULT)
    ap.add_argument("--tz", choices=sorted(TZ_ZONES), default="sydney"); ap.add_argument("--baseline", action="store_true")
    a = ap.parse_args()
    if a.around:
        c = day(a.around)
        try:
            if a.days < 0:
                raise OverflowError
            lo, hi = c - datetime.timedelta(days=a.days), c + datetime.timedelta(days=a.days)
        except OverflowError:
            print("error: --days must be zero or more and stay within the calendar", file=sys.stderr); return 2
    elif a.start and a.end:
        lo, hi = day(a.start), day(a.end)
    elif a.baseline and not a.start:
        print(BASELINE); return 0
    else:
        print(__doc__); return 2
    if hi < lo:
        print("error: END is before START", file=sys.stderr); return 2
    data = load(a.data)
    kinds = {k.strip() for k in a.kind.split(",") if k.strip()}
    hits, announced, rollouts = [], [], []
    for u in data.get("updates", []):
        if not google_owned(u.get("source")):
            continue
        wanted = not kinds or u.get("kind") in kinds
        if not_started(u):
            said = local_date(when(u, "preannounced_at"), a.tz) if u.get("preannounced_at") else day(u.get("date"))
            if wanted and min(said, day(u.get("date"))) <= hi:
                announced.append(u)
            continue
        s, e = span(u, a.tz)
        if e < lo or s > hi:
            continue
        if wanted:
            hits.append((s, u))
        # --kind does not hide a clash: the other rollout still affected the traffic.
        if u.get("kind") in ROLLOUT_KINDS:
            rollouts.append((s, e, u["name"]))
    print(f"{len(hits)} confirmed update(s) between {lo} and {hi} (log last verified {data.get('last_verified', 'unknown')}; times in {TZ_ZONES[a.tz]})")
    for s, u in sorted(hits, key=lambda x: x[0]):
        end = "still rolling out at the last check" if u.get("status") == "rolling_out" else u.get("end_date")
        print(entry(u, a.tz, f"{u['date']} to {end}" if end else u["date"]))
    for (s1, e1, n1), (s2, e2, n2) in itertools.combinations(sorted(rollouts), 2):
        first, last = max(s1, s2, lo), min(e1, e2, hi)
        if first <= last:
            print(f"WARNING: {n1} and {n2} overlap ({first} to {last}). Their effects cannot be separated.")
    if announced:
        print("\nAnnounced, not started (not counted above; no start posted at the log's last check):")
        for u in announced:
            print(entry(u, a.tz, u["date"]))
    if data.get("last_verified") and hi > day(data["last_verified"]):
        print(f"NOTE: the range runs past the log's last check ({data['last_verified']}). Look at https://status.search.google.com/products/rGHU1u87FJnkP6W2GwMi/history for newer updates.")
    print("A date match is a lead, not proof. Google publishes no per-industry drop figures; rule out tracking, site changes and seasonality first.")
    if a.baseline:
        print("\n" + BASELINE)
    return 0

if __name__ == "__main__":
    sys.exit(main())
