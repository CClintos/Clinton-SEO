#!/usr/bin/env python3
"""Turn a Screaming Frog "Internal: All" CSV into the P0 to P3 triage list. Offline, no API.
Usage: sf_to_triage.py internal_all.csv [--out triage.csv]

Export recipe (Screaming Frog is proprietary; this script reads only your own export): crawl the site, open the
Internal tab, set the filter to All, choose Export, save as CSV. Only crawl sites you are authorised to audit.
Columns read: Address, Content Type, Status Code, Indexability Status, Title 1, Meta Description 1, H1-1, H1-2,
Meta Robots 1, X-Robots-Tag 1, Canonical Link Element 1, Word Count, Redirect URL. Column names are (unverified)
against the current release: a missing column is reported and its checks are skipped.
Finding IDs and priorities are the same as siteone_to_triage.py and crawl_audit.py."""
import argparse, csv, io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import read_text_any, num
from siteone_to_triage import page, findings, write

OPTIONAL = ["Title 1", "Meta Description 1", "H1-1", "Meta Robots 1", "Canonical Link Element 1", "Word Count", "Redirect URL"]


def load(path):
    lines = read_text_any(path).splitlines(keepends=True)
    start = next((i for i, l in enumerate(lines[:5]) if "Address" in l and "Status Code" in l), None)
    if start is None:
        raise ValueError("no 'Address' and 'Status Code' header row: export the Internal tab as CSV")
    reader = csv.DictReader(io.StringIO("".join(lines[start:])))
    rows = list(reader)
    have = set(reader.fieldnames or [])
    missing = [c for c in OPTIONAL if c not in have]
    if missing:
        print("note: columns not in this export, checks skipped:", ", ".join(missing))
    redirects = {r["Address"]: r.get("Redirect URL") for r in rows if r.get("Redirect URL")}
    pages = []
    for r in rows:
        url, st = (r.get("Address") or "").strip(), int(num(r.get("Status Code")))
        if not url:
            continue
        ctype = (r.get("Content Type") or "").lower()
        p = page(url, st, blocked="blocked by robots" in (r.get("Indexability Status") or "").lower())
        hop, seen = url, set()
        while hop in redirects and hop not in seen:
            seen.add(hop); hop = redirects[hop]; p["hops"] += 1
        p["loop"] = hop in seen
        if st == 200 and "html" in ctype:
            get = lambda c: (r.get(c) or "").strip() if c in have else None
            robots = ((r.get("Meta Robots 1") or "") + " " + (r.get("X-Robots-Tag 1") or "")).lower()
            p.update(html=True, title=get("Title 1"), description=get("Meta Description 1"), canonical=get("Canonical Link Element 1"),
                     noindex="noindex" in robots,
                     h1=None if get("H1-1") is None else bool(get("H1-1")) + bool((r.get("H1-2") or "").strip()),
                     words=int(num(r.get("Word Count"))) if (r.get("Word Count") or "").strip() else None)
        pages.append(p)
    return pages


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv"); ap.add_argument("--out", default="triage.csv")
    a = ap.parse_args()
    try:
        pages = load(a.csv)
    except (OSError, ValueError, csv.Error) as e:
        print("error:", e, file=sys.stderr); return 2
    write(findings(pages), a.out, "screamingfrog", len(pages))
    return 0


if __name__ == "__main__":
    sys.exit(main())
