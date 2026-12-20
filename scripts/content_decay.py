#!/usr/bin/env python3
"""Flag pages or queries losing traffic. Compare two Search Console exports of EQUAL length.
Usage: content_decay.py previous.csv|json current.csv|json [--drop 30] [--min-clicks 5]
Accepts UI CSV exports (English or localised) or Search Analytics API / MCP JSON.
A page missing from the current export is listed as "not in export", not as zero clicks: the UI export
stops at 1,000 rows, so absence can mean "below the cut-off" rather than "lost everything".
For seasonal businesses compare the same period a year earlier (see references/21)."""
import sys, os, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _gsc import load, GscError, fail

ap = argparse.ArgumentParser(); ap.add_argument("prev"); ap.add_argument("cur")
ap.add_argument("--drop", type=float, default=30); ap.add_argument("--min-clicks", type=float, default=5); a = ap.parse_args()


def keyed(path):
    try:
        rows, info = load(path, need_ctr=False)
    except (GscError, OSError) as e:
        fail(f"{path}: {e}")
    for w in info["warnings"]:
        print(f"WARNING ({os.path.basename(path)}):", w)
    out = {}
    for r in rows:
        c = out.setdefault(r["key"], [0.0, 0.0, r["pos"]]); c[0] += r["clicks"]; c[1] += r["imp"]
    return out


old, new = keyed(a.prev), keyed(a.cur)
dec, gone = [], []
for k, (c0, i0, p0) in old.items():
    if c0 < a.min_clicks:
        continue
    if k not in new:
        gone.append((c0, k)); continue
    c1, i1, p1 = new[k]; pct = (c1 - c0) / c0 * 100
    if pct <= -a.drop:
        dec.append((pct, k, c0, c1, p0, p1))
print(f"Losing at least {a.drop:.0f}% of clicks (previously {a.min_clicks:.0f}+ clicks): {len(dec)}\n")
for pct, k, c0, c1, p0, p1 in sorted(dec)[:30]:
    print(f"{pct:6.0f}%  clicks {c0:.0f} -> {c1:.0f}  pos {p0:.1f} -> {p1:.1f}  {k[:80]}")
if gone:
    print(f"\nNot in export (in the previous file with {a.min_clicks:.0f}+ clicks, missing from the current one): {len(gone)}")
    for c0, k in sorted(gone, reverse=True)[:30]:
        print(f"   clicks {c0:.0f} -> not in export  {k[:80]}")
    print("   Check these in Search Console directly: a missing row can mean below the export cut-off, a URL change or deindexing.")
print("\nBefore acting rule out: seasonality, tracking changes, a new competitor, fewer searches (impressions) vs lost ranking (position), and a technical fault (indexing, redirects).")
