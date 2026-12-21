#!/usr/bin/env python3
"""List pages that mention a business but do not link to its website.
Usage: mentions_check.py --domain example.com.au --list mentions.txt [--brand "Example Plumbing"] [--out unlinked.csv]
       mentions_check.py --domain example.com.au URL [URL ...]
--list is a text file of URLs (for example copied from Google Alerts) or a CSV with a url column.
--brand (repeatable) checks that the name is really in the page text. One request a second per domain.
Raw HTML only. Outreach about an unlinked mention needs the owner's approval first.
Exit 0 when the check ran, 2 on unusable input."""
import sys, os, csv, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from link_verify import inspect, read_urls, Throttle


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("urls", nargs="*"); ap.add_argument("--domain", required=True); ap.add_argument("--list")
    ap.add_argument("--brand", action="append", default=[]); ap.add_argument("--out"); ap.add_argument("--delay", type=float, default=1.0)
    a = ap.parse_args()
    try:
        urls = a.urls + (read_urls(a.list) if a.list else [])
    except OSError as e:
        print("error:", e, file=sys.stderr); return 2
    if not urls:
        print("error: no mention URLs given", file=sys.stderr); return 2
    throttle, rows = Throttle(a.delay), []
    for u in urls:
        state, st, _, p = inspect(u, a.domain, throttle)
        if state == "found":
            result = "linked"
        elif state == "unreachable":
            result = "unreachable"
        else:
            text = " ".join(" ".join(p.text).split()).lower()
            result = "no mention found" if a.brand and not any(b.lower() in text for b in a.brand) else "unlinked"
        rows.append(dict(url=u, result=result, http=st))
    for label in ("unlinked", "unreachable", "no mention found", "linked"):
        group = [r for r in rows if r["result"] == label]
        print(f"{label.upper()}: {len(group)}")
        for r in group:
            print("  " + r["url"] + (f"  (HTTP {r['http'] or 'no response'})" if label == "unreachable" else ""))
    if a.out:
        with open(a.out, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, ["url", "result", "http"]); w.writeheader()
            w.writerows(r for r in rows if r["result"] == "unlinked")
    return 0


if __name__ == "__main__":
    sys.exit(main())
