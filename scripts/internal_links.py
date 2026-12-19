#!/usr/bin/env python3
"""Find orphan and weakly linked pages and suggest internal links.
Usage: internal_links.py crawl_out [--min-inbound 2]
Needs crawl.csv and links.csv from crawl_audit.py. Suggestions are leads for a human to judge, not automatic edits."""
import sys, os, re, argparse, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import read_csv
ap = argparse.ArgumentParser(); ap.add_argument("dir"); ap.add_argument("--min-inbound", type=int, default=2); a = ap.parse_args()
pages = [r for r in read_csv(os.path.join(a.dir, "crawl.csv")) if r.get("status") == "200" and r.get("title")]
links = read_csv(os.path.join(a.dir, "links.csv"))
inb = collections.defaultdict(set); out = collections.defaultdict(set)
for l in links:
    if l["src"] != l["dst"]:
        inb[l["dst"]].add(l["src"]); out[l["src"]].add(l["dst"])
home = pages[0]["url"] if pages else ""
print("ORPHANS (no internal links in):")
for p in pages:
    if p["url"] != home and not inb[p["url"]]: print("  ", p["url"])
print(f"\nWEAK (fewer than {a.min_inbound} inbound links):")
for p in pages:
    if p["url"] != home and 0 < len(inb[p["url"]]) < a.min_inbound: print("  ", len(inb[p["url"]]), p["url"])
stop = set("the a an and or of for to in on with your our we you is are at by from how what why best services service near me".split())
tok = lambda s: {w for w in re.findall(r"[a-z]{3,}", (s or "").lower()) if w not in stop}
print("\nSUGGESTED LINKS (similar topic, not yet linked):")
shown = 0
for p in pages:
    tp = tok(p["title"] + " " + p["h1"])
    cands = []
    for q in pages:
        if q["url"] in (p["url"], home) or q["url"] in out[p["url"]]: continue
        tq = tok(q["title"] + " " + q["h1"]); sh = tp & tq
        if len(sh) >= 2: cands.append((len(sh) / max(1, len(tp | tq)), q, sh))
    for sc, q, sh in sorted(cands, key=lambda x: -x[0])[:2]:
        print(f"  from {p['url']}\n    to {q['url']}  (shared: {', '.join(sorted(sh))})"); shown += 1
if not shown: print("  none found")
