#!/usr/bin/env python3
"""Reviews per month, reply rate and the gap to the top competitors, from a CSV you fill in by hand.
Usage: review_velocity.py reviews.csv [--client NAME] [--months 6] [--today YYYY-MM-DD] [--platform google]
Columns: date (YYYY-MM-DD or DD/MM/YYYY); business (blank or missing = the client, so templates/review-tracker.csv works as is);
rating (optional); replied_date or replied (yes/no); platform (optional). Record no reviewer names or other personal data.
The benchmark is the median reviews per month of the 3 competitors with the most reviews in the window.
The 18-day prompt is one agency's observation (Sterling Sky), a soft reminder only and never a client target. Exit 2 on bad input."""
import sys, os, argparse, datetime, statistics
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import read_csv, pick

DAYS_PER_MONTH = 30.44
CADENCE_DAYS = 18


def parse_date(text):
    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.datetime.strptime(text.strip(), fmt).date()
        except ValueError:
            pass
    raise ValueError(text)


def replied(row):
    """True, False, or None when nothing was recorded."""
    if (pick(row, "replied_date") or "").strip(): return True
    v = (pick(row, "replied") or "").strip().lower()
    return None if not v else v in ("yes", "y", "true", "1")


def summarise(rows, today, months, is_client):
    start = today - datetime.timedelta(days=round(months * DAYS_PER_MONTH))
    window = [r for r in rows if start < r["_date"] <= today]
    flags = [r["_replied"] for r in window]
    if is_client: flags = [bool(f) for f in flags]          # our own tracker: blank means not replied
    known = [f for f in flags if f is not None]
    last = max((r["_date"] for r in rows if r["_date"] <= today), default=None)
    ratings = [r["_rating"] for r in window if r["_rating"] is not None]
    return {"count": len(window), "per_month": len(window) / months, "reply": 100 * sum(known) / len(known) if known else None,
            "rating": sum(ratings) / len(ratings) if ratings else None, "days_since": (today - last).days if last else None}


def main():
    ap = argparse.ArgumentParser(description="Review velocity and reply rate from a hand-filled CSV.")
    ap.add_argument("csv"); ap.add_argument("--client", default="client"); ap.add_argument("--months", type=int, default=6)
    ap.add_argument("--today"); ap.add_argument("--platform")
    a = ap.parse_args()
    try:
        today = parse_date(a.today) if a.today else datetime.date.today()
        raw = read_csv(a.csv)
    except (OSError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr); return 2
    if a.months < 1:
        print("error: --months must be 1 or more", file=sys.stderr); return 2
    groups = {}
    for i, r in enumerate(raw, 2):
        if a.platform and (pick(r, "platform") or "").strip().lower() != a.platform.lower(): continue
        if not (pick(r, "date") or "").strip(): continue
        try:
            r["_date"] = parse_date(pick(r, "date"))
            rating = (pick(r, "rating") or "").strip()
            r["_rating"] = float(rating) if rating else None
        except ValueError:
            print(f"error: line {i}: bad date or rating", file=sys.stderr); return 2
        r["_replied"] = replied(r)
        name = (pick(r, "business") or "").strip()
        if name.lower() in ("", "client", a.client.lower()): name = a.client
        groups.setdefault(name, []).append(r)
    if not groups:
        print("error: no dated reviews found", file=sys.stderr); return 2
    stats = {n: summarise(rows, today, a.months, n == a.client) for n, rows in groups.items()}
    stats.setdefault(a.client, summarise([], today, a.months, True))
    print(f"Window: {a.months} month(s) to {today.isoformat()}" + (f", platform {a.platform}" if a.platform else ""))
    for name, s in sorted(stats.items(), key=lambda kv: (kv[0] != a.client, -kv[1]["count"])):
        reply = "not recorded" if s["reply"] is None else f"{s['reply']:.0f}%"
        rating = "" if s["rating"] is None else f", average rating {s['rating']:.1f}"
        since = "no reviews" if s["days_since"] is None else f"last {s['days_since']} day(s) ago"
        print(f"  {name}: {s['count']} review(s), {s['per_month']:.2f} a month, reply rate {reply}{rating}, {since}")
    rivals = sorted((s for n, s in stats.items() if n != a.client), key=lambda s: -s["count"])[:3]
    mine = stats[a.client]
    if rivals:
        median = statistics.median(s["per_month"] for s in rivals)
        gap = median - mine["per_month"]
        print(f"Median of the top {len(rivals)} competitor(s): {median:.2f} a month. Gap: " + (f"{gap:.2f} a month behind" if gap > 0 else "none (level or ahead)"))
        if len(rivals) < 3: print("Fewer than 3 competitors recorded, so treat the benchmark as weak.")
    else:
        print("No competitor rows, so there is no gap figure.")
    if mine["days_since"] is None or mine["days_since"] > CADENCE_DAYS:
        print(f"Soft prompt: no client review in the last {CADENCE_DAYS} days. Keep asking every customer the same way, without incentives or selecting who is asked "
              "(one agency's observation, not a rule or a target).")
    print("Counts are only as complete as the CSV.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
