#!/usr/bin/env python3
"""Check redirect rules after adding them. Usage:
redirect_check.py BASE_URL RULES.csv [--delay 0] [--max-hops 10]
RULES.csv: old_path,new_path per line (a header row and # comments are skipped).
Each old path must redirect in ONE permanent hop (301 or 308) to the new path, and the new path must
return 200 itself (checked without following). Flags temporary redirects (302, 307), chains (reported
hop by hop, up to --max-hops), loops, relative Location headers resolved, and targets that redirect.
Exit 0 all OK, 1 any BAD, 2 the site could not be reached at all (one-line message)."""
import sys, os, csv, time, argparse, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import fetch_bytes

PERMANENT, TEMPORARY = (301, 308), (302, 303, 307)


def chain(url, max_hops):
    """Follow redirects by hand. Returns (hops, final_status, problem). hops: list of (status, from, to)."""
    hops, seen = [], {url}
    for _ in range(max_hops + 1):
        st, _, hdr = fetch_bytes(url, follow=False, headers=True)
        if not st:
            return hops, 0, "no response"
        loc = {k.lower(): v for k, v in hdr.items()}.get("location", "")
        if not (300 <= st < 400 and loc):
            return hops, st, ""
        nxt = urllib.parse.urljoin(url, loc)
        hops.append((st, url, nxt))
        if nxt in seen:
            return hops, st, "loop detected"
        seen.add(nxt); url = nxt
    return hops, 0, f"more than {max_hops} hops"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("base"); ap.add_argument("rules")
    ap.add_argument("--delay", type=float, default=0); ap.add_argument("--max-hops", type=int, default=10)
    a = ap.parse_args()
    base = a.base.rstrip("/")
    try:
        with open(a.rules, newline="", encoding="utf-8-sig") as f:
            rules = [r for r in csv.reader(f) if len(r) >= 2 and r[0].strip() and not r[0].lstrip().startswith("#")]
    except OSError as e:
        print("error: cannot read rules file:", e, file=sys.stderr); return 2
    if rules and rules[0][0].strip().lower() in ("old", "old_path", "from", "source"):
        rules = rules[1:]
    bad = unreachable = 0
    for old, new in ((r[0].strip(), r[1].strip()) for r in rules):
        src = urllib.parse.urljoin(base + "/", old)
        want = urllib.parse.urljoin(base + "/", new)
        hops, final, problem = chain(src, a.max_hops)
        if problem == "no response" and not hops:
            unreachable += 1; bad += 1
            print("ERR", old, "no response"); continue
        first = hops[0][0] if hops else final
        loc = hops[0][2] if hops else ""
        issues = []
        if problem: issues.append(problem)
        if not hops: issues.append(f"no redirect (status {final})")
        if any(s in TEMPORARY for s, _, _ in hops): issues.append("temporary redirect (use 301 or 308)")
        if len(hops) > 1: issues.append(f"chain of {len(hops)} hops: " + " -> ".join(f"{urllib.parse.urlparse(f).path} {s}" for s, f, _ in hops) + f" -> {urllib.parse.urlparse(hops[-1][2]).path}")
        if hops and hops[0][2].rstrip("/") != want.rstrip("/") and not problem: issues.append(f"first hop goes to {hops[0][2]}, not {want}")
        tst, _, _ = fetch_bytes(want, follow=False, headers=True)
        if tst != 200: issues.append(f"target returns {tst or 'no response'}" + (" (target redirects)" if 300 <= (tst or 0) < 400 else ""))
        ok = not issues and first in PERMANENT
        bad += not ok
        print("OK " if ok else "BAD", old, first, loc, "target", tst or "no response", ("| " + "; ".join(issues)) if issues else "")
        time.sleep(a.delay)
    if rules and unreachable == len(rules):
        print(f"error: {base} could not be reached", file=sys.stderr); return 2
    return 1 if bad else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)
