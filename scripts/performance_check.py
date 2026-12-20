#!/usr/bin/env python3
"""Performance spot check with the free PageSpeed Insights API (optional key) on representative templates.
Usage: performance_check.py URL... [--strategy mobile] [--key API_KEY] [--save perf.json]
       performance_check.py --compare before.json after.json
Test one page per template (home, service, guide, contact) first; dig into individual pages only if they matter.
A high Lighthouse score does not guarantee rankings. Prefer field data (field_inp_ms) when the API returns it.
Testing: set PSI_ENDPOINT to call something other than the Google PageSpeed API."""
import sys, os, json, argparse, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import fetch, read_text_any
ap = argparse.ArgumentParser(); ap.add_argument("urls", nargs="*"); ap.add_argument("--strategy", default="mobile")
ap.add_argument("--key", default=os.environ.get("PSI_API_KEY", "")); ap.add_argument("--save"); ap.add_argument("--compare", nargs=2); a = ap.parse_args()
if a.compare:
    b, c = (json.loads(read_text_any(x)) for x in a.compare)
    for u in c:
        if u in b:
            for k, v in c[u].items():
                if isinstance(v, (int, float)) and b[u].get(k) is not None and v != b[u][k]: print(f"{u}\n   {k}: {b[u][k]} -> {v}")
    sys.exit(0)
if not a.urls:
    print(__doc__); sys.exit(1)
res = {}
for u in a.urls:
    q = [("url", u), ("strategy", a.strategy), ("category", "performance"), ("category", "seo"), ("category", "accessibility")]
    if a.key: q.append(("key", a.key))
    st, _, _, body = fetch(os.environ.get("PSI_ENDPOINT", "https://www.googleapis.com/pagespeedonline/v5/runPagespeed") + "?" + urllib.parse.urlencode(q), timeout=90)
    if st != 200:
        print(u, "-> API error", st, "(quota? add --key)"); continue
    j = json.loads(body); lh = j["lighthouseResult"]; au = lh["audits"]; cat = lh["categories"]
    r = dict(performance=round(cat["performance"]["score"] * 100), seo=round(cat["seo"]["score"] * 100), accessibility=round(cat["accessibility"]["score"] * 100),
             lcp_ms=round(au["largest-contentful-paint"]["numericValue"]), cls=round(au["cumulative-layout-shift"]["numericValue"], 3), tbt_ms=round(au["total-blocking-time"]["numericValue"]))
    f = j.get("loadingExperience", {}).get("metrics", {})
    if "INTERACTION_TO_NEXT_PAINT" in f: r["field_inp_ms"] = f["INTERACTION_TO_NEXT_PAINT"]["percentile"]
    res[u] = r; print(u, r)
if a.save: json.dump(res, open(a.save, "w", encoding="utf-8"), indent=1)
