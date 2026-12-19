#!/usr/bin/env python3
"""Turn a Search Console export (Queries.csv or Pages.csv) into a prioritised opportunity list.
Usage: gsc_opportunities.py export.csv [--brand "word1,word2"] [--top 15]
Columns are auto-detected: Query / Top queries / Page / Top pages, Clicks, Impressions, CTR, Position."""
import sys, os, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import read_csv, pick, num
ap = argparse.ArgumentParser(); ap.add_argument("csv"); ap.add_argument("--brand", default=""); ap.add_argument("--top", type=int, default=15); a = ap.parse_args()
brand = [b.strip().lower() for b in a.brand.split(",") if b.strip()]
rows = []
for r in read_csv(a.csv):
    k = pick(r, "Query", "Top queries", "Page", "Top pages", "Pages", "Queries")
    if not k: continue
    rows.append(dict(key=k, clicks=num(pick(r, "Clicks")), imp=num(pick(r, "Impressions")), ctr=num(pick(r, "CTR")), pos=num(pick(r, "Position", "Average position"))))
isb = lambda k: any(b in k.lower() for b in brand)
nb = [r for r in rows if not isb(r["key"])]
print(f"{len(rows)} rows; brand rows: {len(rows)-len(nb)}; non brand clicks {sum(r['clicks'] for r in nb):.0f} of {sum(r['clicks'] for r in rows):.0f}\n")
def show(title, items, note):
    print(f"== {title}\n   {note}")
    for r in items[:a.top]: print(f"   pos {r['pos']:5.1f}  imp {r['imp']:6.0f}  clicks {r['clicks']:4.0f}  ctr {r['ctr']:5.1f}%  {r['key'][:80]}")
    print()
show("Striking distance (position 8 to 20)", sorted([r for r in nb if 8 <= r["pos"] <= 20 and r["imp"] >= 10], key=lambda r: -r["imp"]), "Improve the page, add internal links and proof. Biggest lift for least work.")
show("Seen but not clicked (position 1 to 10, low CTR)", sorted([r for r in nb if r["pos"] <= 10 and r["imp"] >= 30 and r["ctr"] < 2.0], key=lambda r: -r["imp"]), "Rewrite title and description around the real offer. Check the results page for an intent mismatch.")
show("Impressions, no clicks", sorted([r for r in nb if r["clicks"] == 0 and r["imp"] >= 20], key=lambda r: -r["imp"]), "Either the page does not match the intent or a new page is needed.")
show("Deep (position over 20) with real demand", sorted([r for r in nb if r["pos"] > 20 and r["imp"] >= 20], key=lambda r: -r["imp"]), "Needs a dedicated page or a major upgrade. Check commercial value before building.")
print("Impressions are measured. Any extra leads from fixing these are an estimate, so label them as such.")
