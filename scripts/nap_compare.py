#!/usr/bin/env python3
"""Compare name, address and phone across listings, allowing for Australian formatting differences.
Usage: nap_compare.py matrix.csv [--out filled.csv]
matrix.csv follows templates/nap-matrix.csv: columns source,name,address,phone,website; the row whose source starts with "canonical"
is the reference. Severity: name mismatch Critical, address High, phone Medium (grading from claude-seo seo-maps, MIT).
Treated as the same: St/Street, Rd/Road and other street types; "Unit 2, 10" / "Shop 2, 10" / "Suite 2, 10" and "2/10"; +61 and 0;
spacing in phone numbers; "&" and "and"; a trailing "Pty Ltd". A blank or "hidden" field is not compared (service-area businesses
hide the address). Nothing is changed on any listing; fixes need owner approval. Exit 2 on a malformed file."""
import sys, os, argparse, csv, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import read_csv, pick

SHORT = {"street": "st", "saint": "st", "road": "rd", "avenue": "ave", "av": "ave", "drive": "dr", "lane": "ln", "place": "pl",
         "court": "ct", "crescent": "cres", "cr": "cres", "parade": "pde", "highway": "hwy", "boulevard": "blvd", "bvd": "blvd",
         "terrace": "tce", "circuit": "cct", "close": "cl", "esplanade": "esp", "square": "sq", "parkway": "pkwy", "grove": "gr",
         "mount": "mt", "level": "lvl"}
STATES = {"new south wales": "nsw", "victoria": "vic", "queensland": "qld", "south australia": "sa", "western australia": "wa",
          "tasmania": "tas", "northern territory": "nt", "australian capital territory": "act"}
FIELDS = [("name", "Critical"), ("address", "High"), ("phone", "Medium")]
RANK = {"Critical": 3, "High": 2, "Medium": 1}


def norm_name(s):
    s = s.lower().replace("&", " and ").replace("'", "").replace("\u2019", "")
    s = " ".join(re.sub(r"[^\w]+", " ", s).split())
    return re.sub(r"\s+(pty\s+)?(ltd|limited)$", "", s)


def norm_address(s):
    s = s.lower().replace("'", "").replace("\u2019", "")
    s = re.sub(r"\b(?:unit|u|shop|suite|ste|apartment|apt|flat)\.?\s*(\d+[a-z]?)\s*[,/ ]\s*(?=\d)", r"\1/", s)
    s = " ".join(re.sub(r"[^\w/\-]+", " ", s).split())
    s = re.sub(r"\s*/\s*", "/", s)
    for long, short in STATES.items():
        # only where a state sits (before a postcode or at the end), so "Victoria Rd" keeps its name
        s = re.sub(rf"\b{long}(?=(\s+\d{{4}})?(\s+australia)?$)", short, s)
    s = re.sub(r"\s+australia$", "", s)
    return " ".join(SHORT.get(w, w) for w in s.split())


def norm_phone(s):
    d = re.sub(r"\D", "", s)
    if d.startswith("0061"): d = d[4:]
    elif d.startswith("61") and (s.strip().startswith(("+", "(+")) or len(d) >= 11): d = d[2:]
    else: return d
    d = d.lstrip("0")
    return d if d.startswith("1") else "0" + d      # 13 and 1300/1800 numbers take no leading 0


NORM = {"name": norm_name, "address": norm_address, "phone": norm_phone}


def compare(canonical, row):
    """[(field, severity, listed, expected)] for one listing."""
    out = []
    for field, sev in FIELDS:
        have, want = pick(row, field) or "", pick(canonical, field) or ""
        if have.strip().lower() in ("", "hidden") or want.strip().lower() in ("", "hidden"): continue
        if NORM[field](have) != NORM[field](want): out.append((field, sev, have, want))
    return out


def main():
    ap = argparse.ArgumentParser(description="Compare listing name, address and phone against the canonical row.")
    ap.add_argument("csv"); ap.add_argument("--out", help="write the matrix with matches_canonical and mismatch_severity filled in")
    a = ap.parse_args()
    try:
        rows = read_csv(a.csv)
    except OSError as e:
        print(f"error: {e}", file=sys.stderr); return 2
    canon = [r for r in rows if (pick(r, "source") or "").lower().startswith("canonical")]
    if len(canon) != 1 or not all((pick(canon[0], f) or "").strip() for f in ("name", "phone")):
        print("error: need exactly one row whose source starts with 'canonical', with at least name and phone filled in", file=sys.stderr); return 2
    counts, compared = {}, 0
    for r in rows:
        if r is canon[0]: continue
        source = pick(r, "source") or "(no source)"
        blank = [f for f, _ in FIELDS if (pick(r, f) or "").strip().lower() in ("", "hidden")]
        if len(blank) == len(FIELDS):
            print(f"{source}: not recorded"); continue
        compared += 1
        diffs = compare(canon[0], r)
        worst = max((d[1] for d in diffs), key=RANK.get, default="")
        r["matches_canonical"], r["mismatch_severity"] = ("no" if diffs else "yes"), worst or "none"
        print(f"{source}: " + (f"MISMATCH ({worst})" if diffs else "matches") + (f"  [not compared: {', '.join(blank)}]" if blank else ""))
        for field, sev, have, want in diffs:
            counts[sev] = counts.get(sev, 0) + 1
            print(f"  {sev}: {field} is {have!r}, expected {want!r}")
    print(f"\nCompared {compared} listing(s). Critical {counts.get('Critical', 0)}, High {counts.get('High', 0)}, Medium {counts.get('Medium', 0)}.")
    print("Check each mismatch by eye; listing edits are owner approved.")
    if a.out and rows:
        cols = list(rows[0]) + [c for c in ("matches_canonical", "mismatch_severity") if c not in rows[0]]
        with open(a.out, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, cols, lineterminator="\n", extrasaction="ignore"); w.writeheader(); w.writerows(rows)
    return 0


if __name__ == "__main__":
    sys.exit(main())
