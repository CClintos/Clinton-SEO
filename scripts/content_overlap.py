#!/usr/bin/env python3
"""Find pages that may compete with each other (cannibalisation) or duplicate content.
Usage: content_overlap.py FOLDER_OF_HTML | urls.txt [--threshold 0.45]
Compares title/H1 topic overlap and body-text similarity. Candidates only: merge or differentiate after a human read."""
import sys, os, re, argparse, pathlib, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import fetch, parse, read_text_any
ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("--threshold", type=float, default=0.45); a = ap.parse_args()
src = pathlib.Path(a.src); docs = {}
if src.is_dir():
    for f in src.rglob("*.html"): docs[str(f)] = parse(read_text_any(f))
else:
    for u in read_text_any(src).split():
        st, _, _, b = fetch(u)
        if st == 200: docs[u] = parse(b)
STOP = set("the a an and or of for to in on with your our we you is are at by from how what why services service near me".split())
topic = lambda p: {w for w in re.findall(r"[a-z]{3,}", (p.title + " " + " ".join(p.h1)).lower()) if w not in STOP}
def shingles(p, n=5):
    w = [x.lower() for x in p.words()]
    return {" ".join(w[i:i + n]) for i in range(max(0, len(w) - n))}
jac = lambda x, y: len(x & y) / len(x | y) if x | y else 0
info = {k: (topic(p), shingles(p)) for k, p in docs.items()}; hits = 0
for (k1, (t1, s1)), (k2, (t2, s2)) in itertools.combinations(info.items(), 2):
    ts, bs = jac(t1, t2), jac(s1, s2)
    if ts >= a.threshold or bs >= 0.25:
        hits += 1
        print(f"topic overlap {ts:.0%}, text overlap {bs:.0%}\n   {k1}\n   {k2}\n   -> {'DUPLICATE TEXT: merge or rewrite' if bs >= 0.25 else 'same target intent? differentiate, or merge and 301'}")
print(f"{hits} candidate pair(s) among {len(docs)} pages.")
