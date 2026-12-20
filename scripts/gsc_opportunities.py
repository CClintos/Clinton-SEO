#!/usr/bin/env python3
"""Turn Search Console data into a prioritised opportunity list.
Usage: gsc_opportunities.py EXPORT [--brand "word1,word2"] [--brand-regex REGEX] [--top 15]
                            [--ctr-format percent|fraction] [--mode opportunities|page-query|ai-share]
                            [--regex-preset questions|commercial|long-tail] [--regex RE] [--exclude-regex RE] [--ai AI_EXPORT]
EXPORT is a UI export (Queries.csv or Pages.csv, English or localised column names) or Search Analytics
API / MCP JSON. CTR scale comes from the format: "%" in a CSV means percent, JSON means fraction, and a
CSV with plain numbers needs --ctr-format. Brand terms match whole words only.
--regex-preset / --regex keep only queries that match; --exclude-regex drops matches (use it for brand terms, since RE2 has no
lookaheads). Patterns are written to work in both Python and Google's RE2, and Search Console limits a filter to 4,096 characters.
--mode ai-share --ai FILE compares an AI-scope export (Search Analytics scope=generativeAi, or the UI CSV) with the default-scope
EXPORT. AI rows are a subset of default rows, so AI share = AI / default and the two are never added together.
--mode page-query needs query and page per row (API or MCP JSON with dimensions query,page) and lists
queries where two or more URLs have impressions: cannibalisation candidates from real data."""
import sys, os, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _gsc import load, brand_matcher, GscError, fail
import re

PRESETS = {
    "questions": r"(?i)^(who|what|where|when|why|how|which|can|does|is|are|should|do)\b",
    "commercial": r"(?i)\b(how (much|long|to|do)|what is|cost|price|near me|vs|versus|best|cheap|emergency)\b",
    "long-tail": r"^(\S+\s){4,}\S+$",
}
FILTER_LIMIT = 4096

ap = argparse.ArgumentParser()
ap.add_argument("export"); ap.add_argument("--brand", default=""); ap.add_argument("--brand-regex", default="")
ap.add_argument("--top", type=int, default=15); ap.add_argument("--ctr-format", choices=["percent", "fraction"])
ap.add_argument("--mode", choices=["opportunities", "page-query", "ai-share"], default="opportunities")
ap.add_argument("--regex-preset", choices=sorted(PRESETS)); ap.add_argument("--regex", default=""); ap.add_argument("--exclude-regex", default="")
ap.add_argument("--ai")
a = ap.parse_args()
try:
    rows, info = load(a.export, a.ctr_format, need_ctr=a.mode == "opportunities")
except (GscError, OSError) as e:
    fail(e)
for w in info["warnings"]:
    print("WARNING:", w)
isb = brand_matcher(a.brand, a.brand_regex)
inc = a.regex or (PRESETS[a.regex_preset] if a.regex_preset else "")
filters = []
for label, rx in (("include", inc), ("exclude", a.exclude_regex)):
    if not rx:
        continue
    if len(rx) > FILTER_LIMIT:
        fail(f"the {label} pattern is {len(rx)} characters; Search Console filters are limited to {FILTER_LIMIT:,}")
    try:
        re.compile(rx)
    except re.error as e:
        fail(f"bad {label} pattern: {e}")
    filters.append(f"{label} /{rx}/")
n_before = len(rows)
if inc:
    rows = [r for r in rows if re.search(inc, r["query"] or r["key"])]
if a.exclude_regex:
    rows = [r for r in rows if not re.search(a.exclude_regex, r["query"] or r["key"])]
envelope = f"Coverage: {n_before} rows read ({info['source']}, dimensions {','.join(info['dims'])}); {len(rows)} after filters" + (f" [{'; '.join(filters)}]" if filters else " [no filters]") + (". POSSIBLY TRUNCATED, see warning above." if info["warnings"] else ".")
print(envelope + "\n")

if a.mode == "ai-share":
    if not a.ai:
        fail("--mode ai-share needs --ai FILE (the generativeAi-scope export)")
    try:
        ai_rows, ai_info = load(a.ai, a.ctr_format, need_ctr=False)
    except (GscError, OSError) as e:
        fail(e)
    for w in ai_info["warnings"]:
        print("WARNING (AI file):", w)
    if inc:
        ai_rows = [r for r in ai_rows if re.search(inc, r["query"] or r["key"])]
    if a.exclude_regex:
        ai_rows = [r for r in ai_rows if not re.search(a.exclude_regex, r["query"] or r["key"])]
    d_imp, d_clk = sum(r["imp"] for r in rows), sum(r["clicks"] for r in rows)
    a_imp, a_clk = sum(r["imp"] for r in ai_rows), sum(r["clicks"] for r in ai_rows)
    if not d_imp:
        fail("the default-scope export has no impressions")
    if a_imp > d_imp:
        print("WARNING: AI impressions exceed default impressions. Check that the two exports cover the same dates, dimensions and filters; AI rows should be a subset.")
    print(f"AI-scope rows: {len(ai_rows)} ({ai_info['source']}). AI rows are a subset of the default rows, so they are never added to the default totals.")
    print(f"AI share of impressions: {a_imp / d_imp * 100:.1f}%  ({a_imp:.0f} of {d_imp:.0f})")
    print(f"AI share of clicks: {(a_clk / d_clk * 100) if d_clk else 0:.1f}%  ({a_clk:.0f} of {d_clk:.0f})")
    d_ctr, a_ctr = d_clk / d_imp * 100, (a_clk / a_imp * 100 if a_imp else 0)
    print(f"CTR: AI {a_ctr:.2f}% vs overall {d_ctr:.2f}%")
    zero = sorted([r for r in ai_rows if r["imp"] > 0 and r["clicks"] == 0], key=lambda r: -r["imp"])
    print(f"\nAI-visible with zero AI clicks: {len(zero)}")
    for r in zero[:a.top]:
        print(f"   imp {r['imp']:6.0f}  {r['key'][:90]}")
    print("\nAI Overviews and AI Mode cannot be separated in this data, and position is not reported for AI rows. Appearing is not the same as being clicked: use this as a visibility signal, not a ranking.")
    sys.exit(0)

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
