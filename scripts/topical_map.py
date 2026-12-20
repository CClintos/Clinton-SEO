#!/usr/bin/env python3
"""Build an evidence-gated topical map: service x modifier x location, kept only where real demand evidence exists.
Usage: topical_map.py --services services.txt [--modifiers modifiers.txt] [--locations locations.txt]
                      --evidence evidence.csv [--out topical-map.csv] [--max-nodes 500]
Inputs (plain text, one per line): services (for example "blocked drain plumber"), modifiers (for example "emergency", "commercial"),
locations (for example suburbs the business really serves). Modifiers and locations are optional.
evidence.csv columns: keyword, source, value, method
  source: gsc, keyword_planner, bing, trends or other (where the number came from)
  value: the number (impressions, monthly searches, trends index); may be blank if the evidence is only "this query appears"
  method: what the value is, for example "GSC impressions 90 days", "Keyword Planner range midpoint", "Trends index 0-100"
A node (a generated keyword) is kept only if it has an evidence row. Nodes with no evidence are dropped and counted, never built,
so the map cannot grow into thin location or modifier pages (see references/14 and 20 on scaled content).
A number is never printed without its method label, and a row with a value but no method is refused (exit 2).
Output columns: page_type, keyword, intent, evidence_source, evidence (value with method), tier, note.
tier is relative to the highest value in the file ("top", "mid", "tail"); it is a sort aid, not a forecast.
Nothing here predicts traffic or leads."""
import sys, os, csv, argparse, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import read_csv, pick, num
from _intent import intent


def lines(path):
    if not path: return []
    with open(path, encoding="utf-8-sig") as f:
        return [x.strip() for x in f.read().splitlines() if x.strip() and not x.startswith("#")]


def page_type(kw, intent_name, has_loc):
    if intent_name == "informational": return "guide or article"
    if intent_name == "commercial": return "comparison or proof page"
    if intent_name == "transactional": return "location page" if has_loc else "service page"
    return "check live results first"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--services", required=True); ap.add_argument("--modifiers"); ap.add_argument("--locations")
    ap.add_argument("--evidence", required=True); ap.add_argument("--out", default="topical-map.csv"); ap.add_argument("--max-nodes", type=int, default=500)
    a = ap.parse_args()
    services, mods, locs = lines(a.services), [""] + lines(a.modifiers), [""] + lines(a.locations)
    if not services:
        print("error: --services file has no services", file=sys.stderr); return 2
    if len(services) * len(mods) * len(locs) > 20000:
        print("error: that matrix is over 20,000 combinations; trim the lists", file=sys.stderr); return 2
    ev = {}
    for r in read_csv(a.evidence):
        kw = " ".join((pick(r, "keyword", "query") or "").lower().split())
        if not kw: continue
        val, method, src = pick(r, "value", "volume", "impressions"), (pick(r, "method") or "").strip(), (pick(r, "source") or "other").strip().lower()
        if str(val).strip() and not method:
            print(f"error: evidence row for {kw!r} has a value but no method label; add what the number is (for example 'GSC impressions 90 days')", file=sys.stderr); return 2
        ev[kw] = (src, num(val) if str(val).strip() else None, method)
    nodes = []
    for svc, mod, loc in itertools.product(services, mods, locs):
        kw = " ".join(x for x in (mod, svc, loc) if x).lower()
        nodes.append((kw, bool(loc), bool(mod)))
    kept = [(kw, hl, hm) for kw, hl, hm in nodes if kw in ev]
    dropped = [kw for kw, _, _ in nodes if kw not in ev]
    top = max((ev[kw][1] or 0 for kw, _, _ in kept), default=0)
    def tier(v):
        if v is None or not top: return "no value"
        return "top" if v >= top * 0.5 else "mid" if v >= top * 0.15 else "tail"
    kept = kept[: a.max_nodes]
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["page_type", "keyword", "intent", "evidence_source", "evidence", "tier", "note"])
        for kw, hl, hm in sorted(kept, key=lambda x: -(ev[x[0]][1] or 0)):
            src, v, method = ev[kw]; it = intent(kw)[0]
            if it == "unclear": it = "transactional"  # generated from the owner's own service list, so a plain service term is a buyer search
            evid = f"{v:g} ({method})" if v is not None else f"seen in {src}, no number supplied"
            note = "check this is not a near duplicate of the service page: same results mean one page (keyword_cluster.py --serps)" if hl or hm else ""
            w.writerow([page_type(kw, it, hl), kw, it, src, evid, tier(v), note])
    print(f"{len(nodes)} combinations generated, {len(kept)} kept with evidence, {len(dropped)} dropped for no evidence. Saved {a.out}")
    if dropped: print("Dropped (not built), examples: " + "; ".join(dropped[:6]))
    print("A kept node is a candidate. Confirm one page per set of shared results, then check the commercial value (references/14).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
