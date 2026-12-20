#!/usr/bin/env python3
"""Find orphan and weakly linked pages and suggest internal links.
Usage: internal_links.py crawl_out [--min-inbound 2]
Needs crawl.csv and links.csv from crawl_audit.py. Suggestions are leads for a human to judge, not automatic edits.
A link to a URL that redirects counts as a link to the page it lands on (redirects are resolved before orphans and weak pages are judged),
and a trailing slash or www difference does not make a page look unlinked."""
import sys, os, re, argparse, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import read_csv
ap = argparse.ArgumentParser(); ap.add_argument("dir"); ap.add_argument("--min-inbound", type=int, default=2); a = ap.parse_args()
allrows = read_csv(os.path.join(a.dir, "crawl.csv"))
pages = [r for r in allrows if r.get("status") == "200" and r.get("title")]
links = read_csv(os.path.join(a.dir, "links.csv"))
def k(u):
    u = re.sub(r"^https?://(www\.)?", "", (u or "").strip().lower())
    return u.rstrip("/")
final_of = {k(r["url"]): k(r["final_url"]) for r in allrows if r.get("final_url")}
def resolve(u):
    u = k(u)
    for _ in range(8):
        if u not in final_of or final_of[u] == u: break
        u = final_of[u]
    return u
canon = {k(r["url"]): r["url"] for r in pages}
inb = collections.defaultdict(set); out = collections.defaultdict(set)
for l in links:
    s_, d_ = resolve(l["src"]), resolve(l["dst"])
    if s_ != d_ and d_ in canon:
        inb[canon[d_]].add(canon.get(s_, l["src"])); out[canon.get(s_, l["src"])].add(canon[d_])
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
