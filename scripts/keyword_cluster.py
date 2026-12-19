#!/usr/bin/env python3
"""Group keywords by topic and classify buyer intent. Offline, no API.
Usage: keyword_cluster.py keywords.csv [--out clusters.csv]
Input columns: keyword[,volume]. Volume is optional and must come from a real source (GSC, Semrush, Keyword Planner); never invent it.
Output: cluster, intent, commercial_priority (rule of thumb), keyword, volume. Review by hand; confirm clusters against live results."""
import sys, os, re, csv, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import read_csv, pick, num
ap = argparse.ArgumentParser(); ap.add_argument("csv"); ap.add_argument("--out", default="clusters.csv"); a = ap.parse_args()
HIGH = r"\b(price|prices|pricing|cost|costs|how much|quote|quotes|hire|book|near me|emergency|contractors?|installers?|company|companies|specialists?|appointment|reserve|rates?)\b"
INFO = r"\b(what is|what are|how to|how do|why|guide|tips|ideas|meaning|diy|can i|should i|checklist|template)\b"
COMM = r"\b(best|top|vs|versus|review|reviews|compare|comparison|alternatives?|affordable|reliable|trusted|recommended)\b"
def intent(k):
    k = k.lower()
    if re.search(HIGH, k): return "transactional", "high"
    if re.search(INFO, k): return "informational", "low"
    if re.search(COMM, k): return "commercial", "medium"
    return "unclear", "check live results"
STOP = set("a an the in of for to and or with near me best top cheap how what why is are do does can i my your".split())
def stem(w): return re.sub(r"(ing|ers|er|es|s)$", "", w) if len(w) > 4 else w
def toks(k): return {stem(w) for w in re.findall(r"[a-z]+", k.lower()) if w not in STOP}
rows = [(pick(r, "keyword", "query"), num(pick(r, "volume", "impressions", "searches"))) for r in read_csv(a.csv)]
rows = [r for r in rows if r[0]]
clusters = []
for k, v in sorted(rows, key=lambda x: -x[1]):
    t = toks(k)
    for c in clusters:
        if t and len(t & c["t"]) / max(1, min(len(t), len(c["t"]))) >= 0.6:
            c["items"].append((k, v)); c["t"] |= t; break
    else:
        clusters.append({"t": t, "head": k, "items": [(k, v)]})
with open(a.out, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["cluster", "intent", "commercial_priority", "keyword", "volume"])
    for c in clusters:
        for k, v in c["items"]:
            i, p = intent(k); w.writerow([c["head"], i, p, k, v or ""])
print(f"{len(rows)} keywords -> {len(clusters)} clusters, saved {a.out}")
for c in clusters[:15]: print(f"  {c['head'][:50]:50} {len(c['items'])} kw  ({intent(c['head'])[0]})")
print("Rule: one primary page per cluster. Two clusters with the same intent usually mean one page, not two.")
