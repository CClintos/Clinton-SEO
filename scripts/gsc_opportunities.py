#!/usr/bin/env python3
"""Turn Search Console data into a prioritised opportunity list.
Usage: gsc_opportunities.py EXPORT [--brand "word1,word2"] [--brand-regex REGEX] [--top 15]
                            [--ctr-format percent|fraction] [--mode opportunities|page-query]
EXPORT is a UI export (Queries.csv or Pages.csv, English or localised column names) or Search Analytics
API / MCP JSON. CTR scale comes from the format: "%" in a CSV means percent, JSON means fraction, and a
CSV with plain numbers needs --ctr-format. Brand terms match whole words only.
--mode page-query needs query and page per row (API or MCP JSON with dimensions query,page) and lists
queries where two or more URLs have impressions: cannibalisation candidates from real data."""
import sys, os, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _gsc import load, brand_matcher, GscError, fail

ap = argparse.ArgumentParser()
ap.add_argument("export"); ap.add_argument("--brand", default=""); ap.add_argument("--brand-regex", default="")
ap.add_argument("--top", type=int, default=15); ap.add_argument("--ctr-format", choices=["percent", "fraction"])
ap.add_argument("--mode", choices=["opportunities", "page-query"], default="opportunities")
a = ap.parse_args()
try:
    rows, info = load(a.export, a.ctr_format, need_ctr=a.mode == "opportunities")
except (GscError, OSError) as e:
    fail(e)
for w in info["warnings"]:
    print("WARNING:", w)
isb = brand_matcher(a.brand, a.brand_regex)

if a.mode == "page-query":
    if not all(d in info["dims"] for d in ("query", "page")) or not any(r["query"] and r["page"] for r in rows):
        fail("page-query mode needs rows with both query and page (API or MCP JSON with dimensions query,page)")
    by_q = {}
    for r in rows:
        if r["imp"] > 0 and r["query"] and r["page"]:
            by_q.setdefault(r["query"], {}).setdefault(r["page"], [0, 0, 0])
            agg = by_q[r["query"]][r["page"]]; agg[0] += r["imp"]; agg[1] += r["clicks"]; agg[2] = r["pos"]
    multi = {q: p for q, p in by_q.items() if len(p) >= 2 and not isb(q)}
    print(f"{len(multi)} non-brand quer{'y' if len(multi) == 1 else 'ies'} with 2 or more URLs getting impressions\n")
    for q, pages in sorted(multi.items(), key=lambda kv: -sum(v[0] for v in kv[1].values()))[:a.top]:
        print(f"== {q}")
        for p, (imp, clk, pos) in sorted(pages.items(), key=lambda kv: -kv[1][0]):
            print(f"   imp {imp:6.0f}  clicks {clk:4.0f}  pos {pos:5.1f}  {p[:90]}")
    print("\nCandidates only. Two URLs can rightly share a query (a service page and a guide). Merge or differentiate after a human read.")
    sys.exit(0)

nb = [r for r in rows if not isb(r["key"])]
print(f"{len(rows)} rows ({info['source']}); brand rows: {len(rows)-len(nb)}; non brand clicks {sum(r['clicks'] for r in nb):.0f} of {sum(r['clicks'] for r in rows):.0f}\n")


def show(title, items, note):
    print(f"== {title}\n   {note}")
    for r in items[:a.top]:
        print(f"   pos {r['pos']:5.1f}  imp {r['imp']:6.0f}  clicks {r['clicks']:4.0f}  ctr {r['ctr']:5.1f}%  {r['key'][:80]}")
    print()


show("Striking distance (position 8 to 20)", sorted([r for r in nb if 8 <= r["pos"] <= 20 and r["imp"] >= 10], key=lambda r: -r["imp"]), "Improve the page, add internal links and proof. Biggest lift for least work.")
show("Seen but not clicked (position 1 to 10, low CTR)", sorted([r for r in nb if r["pos"] <= 10 and r["imp"] >= 30 and r["ctr"] < 2.0], key=lambda r: -r["imp"]), "Rewrite title and description around the real offer. Check the results page for an intent mismatch.")
show("Impressions, no clicks", sorted([r for r in nb if r["clicks"] == 0 and r["imp"] >= 20], key=lambda r: -r["imp"]), "Either the page does not match the intent or a new page is needed.")
show("Deep (position over 20) with real demand", sorted([r for r in nb if r["pos"] > 20 and r["imp"] >= 20], key=lambda r: -r["imp"]), "Needs a dedicated page or a major upgrade. Check commercial value before building.")
print("Impressions are measured. Any extra leads from fixing these are an estimate, so label them as such.")
