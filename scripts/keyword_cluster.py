#!/usr/bin/env python3
"""Group keywords by topic and classify buyer intent. Offline, no API.
Usage: keyword_cluster.py keywords.csv [--out clusters.csv]
       keyword_cluster.py keywords.csv --serps serps.csv [--depth 10] [--page-map map.csv] [--links links.csv]
Input columns: keyword[,volume]. Volume is optional and must come from a real source (GSC, Semrush, Keyword Planner); never invent it.
Output: cluster, intent, commercial_priority (rule of thumb), keyword, volume. Review by hand; confirm clusters against live results.

SERP-overlap mode (--serps keyword,rank,url): two keywords that show mostly the same results want the same page.
Overlap is the share of the top N URLs (N = --depth, default 10, or fewer if a keyword has fewer rows) that both
keywords return. Bands are fractions, so they scale with depth:
  70% or more   same page
  40% to 69%    same cluster (one page, or a hub with a spoke if the intent differs)
  30% to 39%    tie-break: same cluster only if the results share most domains, intent matches and volumes are within 5x; otherwise interlink
  20% to 29%    interlink only (separate pages that link to each other)
  under 20%     separate
Where SERPs come from (private AU search, SerpApi or Serper free tier, a trial) is the operator's choice; nothing is invented.
A keyword missing from the SERP file stays unclustered by SERP and is listed so you can fetch it."""
import sys, os, re, csv, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import read_csv, pick, num
ap = argparse.ArgumentParser(); ap.add_argument("csv"); ap.add_argument("--out", default="clusters.csv")
ap.add_argument("--serps"); ap.add_argument("--depth", type=int, default=10)
ap.add_argument("--page-map", dest="page_map"); ap.add_argument("--links"); a = ap.parse_args()
from _intent import intent
STOP = set("a an the in of for to and or with near me best top cheap how what why is are do does can i my your".split())
def stem(w): return re.sub(r"(ing|ers|er|es|s)$", "", w) if len(w) > 4 else w
def toks(k): return {stem(w) for w in re.findall(r"[a-z]+", k.lower()) if w not in STOP}
rows = [(pick(r, "keyword", "query"), num(pick(r, "volume", "impressions", "searches"))) for r in read_csv(a.csv)]
rows = [r for r in rows if r[0]]

def norm_url(u):
    u = u.strip().lower()
    u = re.sub(r"^https?://", "", u); u = re.sub(r"^www\.", "", u); u = u.split("#")[0]
    base, _, q = u.partition("?")
    q = "&".join(x for x in q.split("&") if x and not x.startswith(("utm_", "gclid", "fbclid")))
    return base.rstrip("/") + ("?" + q if q else "")
def host(u): return norm_url(u).split("/")[0]
def load_serps(path, depth):
    serps = {}
    for r in read_csv(path):
        k, rank, u = pick(r, "keyword", "query"), num(pick(r, "rank", "position")), pick(r, "url", "link")
        if k and u and rank:
            serps.setdefault(k.strip().lower(), []).append((rank, norm_url(u)))
    return {k: [u for _, u in sorted(v)[:depth]] for k, v in serps.items()}
def relation(k1, k2, serps, vol, depth):
    """Return (shared_fraction, relation) for two keywords, comparing the same depth for both."""
    a_, b_ = serps[k1], serps[k2]
    n = min(depth, len(a_), len(b_))
    if n == 0: return 0.0, "separate"
    sa, sb = set(a_[:n]), set(b_[:n]); frac = len(sa & sb) / n
    if frac >= 0.7: return frac, "same page"
    if frac >= 0.4: return frac, "same cluster"
    if frac >= 0.3:
        ha, hb = {host(u) for u in a_[:n]}, {host(u) for u in b_[:n]}
        dom = len(ha & hb) / max(1, min(len(ha), len(hb)))
        va, vb = vol.get(k1) or 0, vol.get(k2) or 0
        ratio_ok = (not va or not vb) or max(va, vb) / min(va, vb) <= 5
        if dom >= 0.6 and intent(k1)[0] == intent(k2)[0] and ratio_ok: return frac, "same cluster"
        return frac, "interlink"
    if frac >= 0.2: return frac, "interlink"
    return frac, "separate"

if a.serps:
    import sys as _s
    serps = load_serps(a.serps, a.depth)
    vol = {k.lower(): v for k, v in rows}
    have = [(k, v) for k, v in sorted(rows, key=lambda x: -x[1]) if k.lower() in serps]
    missing = [k for k, _ in rows if k.lower() not in serps]
    clusters = []
    for k, v in have:
        for c in clusters:
            frac, rel = relation(c["head"].lower(), k.lower(), serps, vol, a.depth)
            if rel in ("same page", "same cluster"):
                c["items"].append((k, v, frac, rel)); break
        else:
            clusters.append({"head": k, "items": [(k, v, 1.0, "head")]})
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["cluster", "intent", "commercial_priority", "keyword", "volume", "overlap_with_head", "relation", "note"])
        for c in clusters:
            for k, v, frac, rel in c["items"]:
                i, p = intent(k)
                note = "intent differs from the head: build as a spoke page or a clear section, check the live results" if rel == "same cluster" and i != intent(c["head"])[0] else ""
                w.writerow([c["head"], i, p, k, v or "", f"{frac:.0%}", rel, note])
    # page map: one primary page per cluster; the page type comes from intent
    ptype = {"transactional": "service or location page", "commercial": "comparison or proof page", "informational": "guide or article", "unclear": "check live results first"}
    pages = []
    for n, c in enumerate(clusters, 1):
        kws = [k for k, *_ in c["items"]]; same = [k for k, _, _, rel in c["items"] if rel == "same page"]
        pages.append({"id": f"P{n}", "head": c["head"], "type": ptype[intent(c["head"])[0]], "keywords": kws, "variants": same,
                      "volume": sum(v or 0 for _, v, *_ in c["items"])})
    if a.page_map:
        with open(a.page_map, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f); w.writerow(["page_id", "target_search", "page_type", "also_covers", "out_of_scope", "volume_method"])
            for pg in pages:
                other = "; ".join(x["head"] for x in pages if x is not pg)[:300]
                w.writerow([pg["id"], pg["head"], pg["type"], "; ".join(pg["keywords"][1:]), "leave to other pages: " + other,
                            "sum of supplied volumes (source: your keyword file)" if pg["volume"] else "no volume supplied"])
    # link matrix: hub and spokes. Hub = highest volume cluster; clusters in the interlink band link both ways.
    links = []
    for i, p1 in enumerate(pages):
        for p2 in pages[i + 1:]:
            frac, rel = relation(p1["head"].lower(), p2["head"].lower(), serps, vol, a.depth)
            if rel == "interlink": links += [(p1["id"], p2["id"], f"{frac:.0%} shared results"), (p2["id"], p1["id"], f"{frac:.0%} shared results")]
    if a.links:
        with open(a.links, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f); w.writerow(["from_page", "to_page", "reason"]); w.writerows(links)
    # spot check: a fixed 20% sample (every 5th) of pairs the intent/head-term pre-group would skip
    def group(k): return (intent(k)[0], sorted(toks(k))[:1] and sorted(toks(k))[0] or "")
    skipped = [(x, y) for i, (x, _) in enumerate(have) for y, _ in have[i + 1:] if group(x) != group(y)]
    sample = skipped[::5]; bad = []
    for x, y in sample:
        frac, rel = relation(x.lower(), y.lower(), serps, vol, a.depth)
        if rel in ("same page", "same cluster"): bad.append((x, y, frac))
    print(f"{len(rows)} keywords -> {len(clusters)} SERP clusters at top {a.depth}, saved {a.out}")
    for pg in pages[:15]: print(f"  {pg['id']:4} {pg['head'][:44]:44} {len(pg['keywords'])} kw  ({pg['type']})")
    if missing: print(f"No SERP rows for {len(missing)} keyword(s), not clustered: " + ", ".join(missing[:10]))
    print(f"Spot check: {len(sample)} of {len(skipped)} pairs from different intent or head-term groups compared; {len(bad)} overlap 40% or more" + ("" if not bad else " (review the intent rules): " + "; ".join(f"{x} / {y} {f:.0%}" for x, y, f in bad[:5])))
    print("One cluster = one primary page. Overlap bands scale with the depth compared. Volumes shown are only what your file supplied.")
    raise SystemExit(0)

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
