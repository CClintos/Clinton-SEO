#!/usr/bin/env python3
"""Flag pages or queries losing traffic. Compare two Search Console exports of EQUAL length.
Usage: content_decay.py previous.csv current.csv [--drop 30] [--min-clicks 5]
For seasonal businesses compare the same period a year earlier (see references/21)."""
import sys, os, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import read_csv, pick, num
ap = argparse.ArgumentParser(); ap.add_argument("prev"); ap.add_argument("cur"); ap.add_argument("--drop", type=float, default=30); ap.add_argument("--min-clicks", type=float, default=5); a = ap.parse_args()
def load(p): return {pick(r, "Page", "Top pages", "Query", "Top queries"): (num(pick(r, "Clicks")), num(pick(r, "Impressions")), num(pick(r, "Position", "Average position"))) for r in read_csv(p)}
old, new = load(a.prev), load(a.cur)
dec = []
for k, (c0, i0, p0) in old.items():
    if c0 < a.min_clicks: continue
    c1, i1, p1 = new.get(k, (0, 0, 0)); pct = (c1 - c0) / c0 * 100
    if pct <= -a.drop: dec.append((pct, k, c0, c1, p0, p1))
print(f"Losing at least {a.drop:.0f}% of clicks (previously {a.min_clicks:.0f}+ clicks): {len(dec)}\n")
for pct, k, c0, c1, p0, p1 in sorted(dec)[:30]:
    print(f"{pct:6.0f}%  clicks {c0:.0f} -> {c1:.0f}  pos {p0:.1f} -> {p1:.1f}  {k[:80]}")
print("\nBefore acting rule out: seasonality, tracking changes, a new competitor, fewer searches (impressions) vs lost ranking (position), and a technical fault (indexing, redirects).")
