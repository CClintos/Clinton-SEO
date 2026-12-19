#!/usr/bin/env python3
"""Summarise leads, qualification and revenue by channel and landing page.
Usage: lead_report.py templates/lead-register.csv [--month 2026-12] [--visits 1500] [--impressions 25000]
Register columns: date,channel,landing_page,type,qualified,won,value,notes   (qualified/won: yes/no/blank)
Keep personal details OUT of the register; use a lead ID or initials."""
import sys, os, argparse, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import read_csv, num
ap = argparse.ArgumentParser(); ap.add_argument("csv"); ap.add_argument("--month", default=""); ap.add_argument("--visits", type=float, default=0); ap.add_argument("--impressions", type=float, default=0); a = ap.parse_args()
yes = lambda v: str(v or "").strip().lower() in ("y", "yes", "true", "1")
rows = [r for r in read_csv(a.csv) if (not a.month or (r.get("date") or "").startswith(a.month))]
def summ(items):
    n = len(items); q = sum(yes(r.get("qualified")) for r in items); w = sum(yes(r.get("won")) for r in items)
    v = sum(num(r.get("value")) for r in items if yes(r.get("won")))
    return n, q, w, v
n, q, w, v = summ(rows)
print(f"Period: {a.month or 'all'}\nFUNNEL")
if a.impressions: print(f"  Organic impressions : {a.impressions:,.0f}")
if a.visits: print(f"  Website visits      : {a.visits:,.0f}")
print(f"  Enquiries           : {n}\n  Qualified leads     : {q}  ({q/n*100 if n else 0:.0f}% of enquiries)\n  New customers       : {w}  ({w/q*100 if q else 0:.0f}% of qualified)\n  Revenue won         : ${v:,.0f}")
if a.visits and n: print(f"  Visit to enquiry    : {n/a.visits*100:.1f}%")
for field, label in (("channel", "BY CHANNEL"), ("landing_page", "BY LANDING PAGE"), ("type", "BY ENQUIRY TYPE")):
    g = collections.defaultdict(list)
    for r in rows: g[(r.get(field) or "").strip() or "unknown"].append(r)
    print("\n" + label)
    for k, items in sorted(g.items(), key=lambda kv: -len(kv[1]))[:12]:
        a1, b1, c1, d1 = summ(items); print(f"  {k[:45]:45} enq {a1:3}  qual {b1:3}  won {c1:3}  ${d1:,.0f}")
unk = sum(1 for r in rows if (r.get("channel") or "").strip().lower() in ("", "unknown"))
if unk: print(f"\nWARNING: {unk} lead(s) have no channel recorded. Ask 'how did you find us?' on every enquiry and fix tracking.")
print("\nMeasured = rows in the register. A phone tap is not a call and a form fill is not a qualified lead; keep those separate.")
