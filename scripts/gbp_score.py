#!/usr/bin/env python3
"""Score a Google Business Profile from a filled-in scorecard (templates/gbp-scorecard.md).
Usage: gbp_score.py scorecard.csv [--type storefront|sab|hybrid]
CSV columns: number,field,score   (25 rows; score is 2 optimised, 1 present, 0 missing, or NA)
Each applicable field is worth 2 points. The score is points earned divided by the points possible over the APPLICABLE fields only,
times 100, so a field marked NA (for example Q&A, which Google replaced with an AI "Ask" feature) never counts against the profile.
--type sab marks field 4 (physical address) NA, because a service-area business should hide its address; --type storefront marks
field 15 (service areas) NA. A hybrid keeps both. The number is a checklist of completeness, an upstream heuristic, not a Google score
and not a ranking prediction. Exit 2 on a malformed file."""
import sys, os, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import read_csv

BANDS = [("Critical (fields 1-8)", range(1, 9)), ("Important (fields 9-16)", range(9, 17)), ("Supporting (fields 17-25)", range(17, 26))]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("csv"); ap.add_argument("--type", choices=["storefront", "sab", "hybrid"], default="hybrid")
    a = ap.parse_args()
    rows = read_csv(a.csv)
    fields = {}
    for r in rows:
        try:
            n = int(float(r.get("number", "")))
        except ValueError:
            print(f"error: bad field number {r.get('number')!r}", file=sys.stderr); return 2
        s = (r.get("score") or "").strip().upper()
        if s not in ("0", "1", "2", "NA", "N/A"):
            print(f"error: field {n} score {r.get('score')!r} must be 0, 1, 2 or NA", file=sys.stderr); return 2
        fields[n] = (r.get("field", ""), None if s in ("NA", "N/A") else int(s))
    if not 1 <= len(fields) <= 25 or any(not 1 <= n <= 25 for n in fields):
        print("error: expected field numbers 1 to 25", file=sys.stderr); return 2
    forced = {"sab": 4, "storefront": 15}.get(a.type)
    if forced in fields:
        fields[forced] = (fields[forced][0], None)
    got = sum(v for _, v in fields.values() if v is not None); applicable = sum(1 for _, v in fields.values() if v is not None)
    if not applicable:
        print("error: no applicable fields", file=sys.stderr); return 2
    print(f"Profile score: {got / (2 * applicable) * 100:.1f} / 100  ({got} of {2 * applicable} points over {applicable} applicable field(s); {len(fields) - applicable} marked N/A; type {a.type})")
    for label, rng in BANDS:
        have = [fields[n][1] for n in rng if n in fields and fields[n][1] is not None]
        if have: print(f"  {label}: {sum(have)} of {2 * len(have)}")
    fix = [(n, f) for n, (f, v) in sorted(fields.items()) if v == 0]
    soft = [(n, f) for n, (f, v) in sorted(fields.items()) if v == 1]
    if fix: print("Missing, fix first (critical fields come first): " + "; ".join(f"{n} {f}" for n, f in fix))
    if soft: print("Present but not optimised: " + "; ".join(f"{n} {f}" for n, f in soft))
    print("Upstream completeness checklist, not a Google score. Fixing a field is an owner-approved profile edit (references/17).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
