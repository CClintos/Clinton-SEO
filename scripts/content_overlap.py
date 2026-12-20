#!/usr/bin/env python3
"""Find pages that may compete with each other (cannibalisation) or duplicate content.
Usage: content_overlap.py FOLDER_OF_HTML | urls.txt [--threshold 0.45] [--all-pairs] [--ngrams N] [--min-pages K]
Compares title/H1 topic overlap and body-text similarity. Candidates only: merge or differentiate after a human read.
Each pair prints a uniqueness figure for both pages: the share of that page's 5-word phrases that do not appear on the other page.
A page below about 60% unique against a sibling is mostly repeated text. --all-pairs prints every pair, not only candidates.
--ngrams N lists the N-word phrases found on the most pages (boilerplate, stock phrases, copied blocks); --min-pages K sets the least pages a phrase must appear on (default 3)."""
import sys, os, re, argparse, pathlib, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import fetch, parse, read_text_any
ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("--threshold", type=float, default=0.45)
ap.add_argument("--all-pairs", dest="all_pairs", action="store_true"); ap.add_argument("--ngrams", type=int, default=0); ap.add_argument("--min-pages", dest="min_pages", type=int, default=3); a = ap.parse_args()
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
    cand = ts >= a.threshold or bs >= 0.25
    if cand or a.all_pairs:
        hits += cand
        u1 = 1 - len(s1 & s2) / len(s1) if s1 else 1.0
        u2 = 1 - len(s1 & s2) / len(s2) if s2 else 1.0
        verdict = ("DUPLICATE TEXT: merge or rewrite" if bs >= 0.25 else "same target intent? differentiate, or merge and 301") if cand else "no action"
        print(f"topic overlap {ts:.0%}, text overlap {bs:.0%}, uniqueness {u1:.0%} / {u2:.0%}\n   {k1}\n   {k2}\n   -> {verdict}")
print(f"{hits} candidate pair(s) among {len(docs)} pages.")
if a.ngrams:
    n = a.ngrams; counts = {}
    for k, p in docs.items():
        w = [x.lower() for x in p.words()]
        for g in {" ".join(w[i:i + n]) for i in range(max(0, len(w) - n + 1))}: counts.setdefault(g, set()).add(k)
    common = sorted(((len(v), g) for g, v in counts.items() if len(v) >= a.min_pages), reverse=True)[:15]
    print(f"{n}-word phrases on {a.min_pages}+ pages (top 15):" if common else f"No {n}-word phrase appears on {a.min_pages}+ pages.")
    for c, g in common: print(f"  {c:3} pages  {g}")
    if common: print("Repeated phrases are normal in menus and footers; copied body blocks and stock phrases are the ones to rewrite.")
