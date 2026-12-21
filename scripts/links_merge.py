#!/usr/bin/env python3
"""Merge backlink exports into one list of linking registrable domains.
Usage: links_merge.py gsc:links.csv bing:bing.csv ahrefs:ahrefs.csv moz:moz.csv olp:olp.csv --out merged.csv
                      [--brand "Example Plumbing"] [--money "emergency plumber sydney,cheap plumber"]
Each input is LABEL:FILE (the label goes in the sources column; without one the file name is used).
Columns are matched by common names; export headings change, so use --url-column or --anchor-column if needed.
Domain grouping knows the common two-part suffixes (com.au, co.nz, co.uk and similar), not the full public
suffix list, so check unusual ones by hand. Anchor flags are heuristics for a person to review, not a verdict:
money-anchor (contains a --money phrase and not the brand) and repeated-anchor (the same non-brand phrase of
two or more words from 5 or more domains). A flag alone is never a reason to disavow.
Exit 0 merged, 2 unusable input."""
import sys, os, csv, re, argparse, urllib.parse, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import read_text_any

SECOND = {"au": {"com", "net", "org", "edu", "gov", "asn", "id"}, "nz": {"co", "net", "org", "govt", "ac", "school"},
          "uk": {"co", "org", "ac", "gov", "ltd", "plc", "me", "net"}, "za": {"co", "org"}, "in": {"co", "org", "net"},
          "jp": {"co", "or", "ne"}, "br": {"com", "org", "net"}, "sg": {"com", "org"}, "hk": {"com", "org"}}
URL_COLS = ("source url", "sourceurl", "source_url", "referring page url", "linking page", "link url", "linking page url",
            "url", "referring domain", "linking domain", "source domain", "top linking sites", "linking site", "site", "domain")
ANCHOR_COLS = ("anchor text", "anchortext", "anchor_text", "anchor", "top linking text", "link text")


def registrable(value):
    """example.com.au from any URL or host; '' if it is not a host name."""
    v = value.strip().lower()
    if not v:
        return ""
    host = (urllib.parse.urlparse(v if "://" in v else "//" + v).hostname or "").strip(".")
    parts = host.split(".")
    if len(parts) < 2 or re.fullmatch(r"[\d.]+", host) or " " in host:
        return host if re.fullmatch(r"[\d.]+", host) else ""
    if len(parts) >= 3 and parts[-2] in SECOND.get(parts[-1], ()):
        return ".".join(parts[-3:])
    return ".".join(parts[-2:])


def find(headers, names, override):
    low = {(h or "").strip().lower(): h for h in headers}
    if override:
        return low.get(override.lower())
    return next((low[n] for n in names if n in low), None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs", nargs="+"); ap.add_argument("--out", default="links-merged.csv")
    ap.add_argument("--brand", default=""); ap.add_argument("--money", default="")
    ap.add_argument("--url-column"); ap.add_argument("--anchor-column")
    a = ap.parse_args()
    domains, anchors, skipped = {}, collections.defaultdict(set), 0
    for spec in a.inputs:
        m = re.match(r"^([A-Za-z0-9_-]{2,}):(.+)$", spec)
        label, path = (m.group(1), m.group(2)) if m else (os.path.splitext(os.path.basename(spec))[0], spec)
        try:
            rows = list(csv.DictReader(read_text_any(path).splitlines()))
        except OSError as e:
            print("error:", e, file=sys.stderr); return 2
        headers = list(rows[0]) if rows else []
        ucol = find(headers, URL_COLS, a.url_column)
        if not ucol:
            print(f"error: {path}: no link URL or domain column in {headers}; use --url-column", file=sys.stderr); return 2
        acol = find(headers, ANCHOR_COLS, a.anchor_column)
        for r in rows:
            url = (r.get(ucol) or "").strip()
            d = registrable(url)
            if not d:
                skipped += 1; continue
            e = domains.setdefault(d, dict(sources=set(), links=0, anchors=collections.Counter(), example=url))
            e["sources"].add(label); e["links"] += 1
            text = " ".join((r.get(acol) or "").split()) if acol else ""
            if text:
                e["anchors"][text] += 1; anchors[text.lower()].add(d)
    brand = a.brand.lower().strip()
    money = [t.strip().lower() for t in a.money.split(",") if t.strip()]

    def flags(e):
        out = set()
        for text in e["anchors"]:
            t = text.lower()
            if (brand and brand in t) or re.match(r"^(https?://|www\.)", t):
                continue
            if any(re.search(r"\b" + re.escape(k) + r"\b", t) for k in money):
                out.add("money-anchor")
            if len(t.split()) >= 2 and len(anchors[t]) >= 5:
                out.add("repeated-anchor")
        return " ".join(sorted(out))

    flagged = 0
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["domain", "sources", "links", "anchors", "flags", "example_url"])
        for d, e in sorted(domains.items(), key=lambda kv: (-kv[1]["links"], kv[0])):
            fl = flags(e); flagged += bool(fl)
            w.writerow([d, " ".join(sorted(e["sources"])), e["links"], " | ".join(t for t, _ in e["anchors"].most_common(5)), fl, e["example"]])
    print(f"{len(domains)} linking domain(s) written to {a.out}; {flagged} with anchor flags to review; {skipped} row(s) without a domain.")
    print("Counts depend on what each export includes: do not treat them as a complete link profile.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
