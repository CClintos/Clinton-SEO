#!/usr/bin/env python3
"""Build a Google disavow file from a CSV a person has reviewed.
Usage: disavow_build.py reviewed.csv [--existing disavow.txt] --out disavow-new.txt [--date YYYY-MM-DD]
CSV columns: entry (or url or domain), decision, reason. Only rows whose decision is "disavow" are added.
An entry is domain:example.com (no path), a bare domain in a "domain" column, or a full http(s) URL.
Lines already in --existing are kept as they are, because a new upload replaces the old list.
Checks Google's file limits (support.google.com/webmasters/answer/2648487, seen 2026-12-22): 100,000 lines
including comments, under 2 MB, URLs up to 2,048 characters. Disavow is rarely needed: see the decision
tree in the links reference. This script never uploads anything.
Exit 0 written, 2 rejected (nothing is written)."""
import sys, os, re, argparse, datetime, urllib.parse, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import read_csv, read_text_any, pick

MAX_LINES, MAX_BYTES, MAX_URL = 100_000, 2_000_000, 2048
HOST = re.compile(r"^(?=.{1,253}$)([a-z0-9_]([a-z0-9_-]{0,61}[a-z0-9_])?\.)+[a-z0-9-]{2,}$")


def normalise(entry, from_domain_column=False):
    """Return the line to write, or raise ValueError."""
    e = entry.strip()
    if any(c.isspace() for c in e):
        raise ValueError("contains spaces")
    if from_domain_column and "://" not in e and not e.lower().startswith("domain:"):
        e = "domain:" + e
    if e.lower().startswith("domain:"):
        d = e[7:].lower().rstrip(".")
        if not HOST.match(d):
            raise ValueError("domain: entries take a host name only, with no scheme, port or path")
        return "domain:" + d
    p = urllib.parse.urlparse(e)
    if p.scheme not in ("http", "https") or not p.netloc:
        raise ValueError("not a full http(s) URL or a domain: entry")
    if len(e) > MAX_URL:
        raise ValueError(f"URL is {len(e)} characters, over the {MAX_URL} limit")
    return e


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv"); ap.add_argument("--existing"); ap.add_argument("--out", required=True)
    ap.add_argument("--date", default=datetime.date.today().isoformat())
    a = ap.parse_args()
    errors = []
    try:
        old = read_text_any(a.existing).lstrip("\ufeff").splitlines() if a.existing else []
        rows = read_csv(a.csv)
    except OSError as e:
        print("error:", e, file=sys.stderr); return 2
    have = set()
    for i, line in enumerate(old, 1):
        t = line.strip()
        if t and not t.startswith("#"):
            try:
                have.add(normalise(t))
            except ValueError as e:
                errors.append(f"existing line {i}: {e}")
    if rows and "decision" not in [k.strip().lower() for k in rows[0] if k]:
        print("error: the CSV needs a decision column, so that only reviewed rows are used", file=sys.stderr); return 2
    groups, added = collections.OrderedDict(), 0
    for i, r in enumerate(rows, 2):
        if pick(r, "decision").strip().lower() != "disavow":
            continue
        raw, is_domain = pick(r, "entry", "url"), False
        if not raw:
            raw, is_domain = pick(r, "domain"), True
        try:
            line = normalise(raw, is_domain)
        except ValueError as e:
            errors.append(f"CSV row {i}: {e}"); continue
        host = urllib.parse.urlparse(line).netloc.lower() if "://" in line else ""
        if line in have or (host and "domain:" + host in have):
            continue
        have.add(line); added += 1
        groups.setdefault(" ".join(pick(r, "reason").split()) or "reviewed", []).append(line)
    new = []
    for reason, lines in groups.items():
        new.append(f"# Added {a.date}: {reason}")
        new += lines
    out = old + new
    text = "".join(l + "\n" for l in out)
    if len(out) > MAX_LINES:
        errors.append(f"{len(out)} lines, over the {MAX_LINES} line limit")
    if len(text.encode("utf-8")) >= MAX_BYTES:
        errors.append("file would be 2 MB or more")
    if errors:
        for e in errors[:20]:
            print("REJECTED:", e, file=sys.stderr)
        print(f"{len(errors)} problem(s); nothing written.", file=sys.stderr); return 2
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(f"Wrote {a.out}: {added} new entr{'y' if added == 1 else 'ies'}, {len(out)} lines in total.")
    print("Get the owner's approval before uploading. The upload replaces the old list, and Domain properties are not supported.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
