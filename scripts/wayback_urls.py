#!/usr/bin/env python3
"""List every URL the Internet Archive has seen for a domain (Wayback CDX server). Usage:
wayback_urls.py example.com.au [--out wayback.csv] [--status 200] [--page-size 10000] [--max 150000]
                [--delay 1.5] [--from YYYY] [--cdx URL]

For migrations (old URLs that need a redirect) and hacked-site work (spam URLs and when they first showed).
Writes original,statuscode,timestamp (one row per URL, the earliest capture kept by collapse=urlkey).
Pages through results with the resume key, waits --delay seconds between requests and backs off on 429,
5xx or no answer. The server caps a single query at 150,000 rows by default. The archive is not complete:
a missing URL does not mean it never existed. Use it on your own or a client's domain."""
import sys, csv, json, time, argparse, urllib.parse
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from _common import fetch_bytes  # noqa: E402

CDX = "https://web.archive.org/cdx/search/cdx"


def query_url(domain, cdx=CDX, page_size=10000, status=None, since=None, resume=None):
    q = [("url", domain.rstrip("/*") + "/*"), ("output", "json"), ("fl", "original,statuscode,timestamp"),
         ("collapse", "urlkey"), ("showResumeKey", "true"), ("limit", str(page_size))]
    if status: q.append(("filter", f"statuscode:{status}"))
    if since: q.append(("from", str(since)))
    if resume: q.append(("resumeKey", resume))
    return cdx + "?" + urllib.parse.urlencode(q)


def split_page(data):
    """CDX JSON: header row, data rows, then [] and [resumeKey] when more remain. Returns (rows, key or None)."""
    if not data:
        return [], None
    header, rows, key = data[0], data[1:], None
    if len(rows) >= 2 and rows[-2] == [] and len(rows[-1]) == 1:
        key, rows = rows[-1][0], rows[:-2]
    return [dict(zip(header, r)) for r in rows if r], key


def get_json(url, fetch=fetch_bytes, retries=4, backoff=2.0, sleep=time.sleep):
    for attempt in range(retries):
        st, body = fetch(url, timeout=90, limit=60_000_000)[:2]
        if st == 200:
            try:
                return json.loads(body.decode("utf-8", "replace") or "[]")
            except ValueError:
                raise RuntimeError("the archive sent something that is not JSON (cut off or an error page)")
        if st not in (0, 429) and st < 500:
            raise RuntimeError(f"the archive answered {st}")
        if attempt < retries - 1:
            sleep(backoff * 2 ** attempt)
    raise RuntimeError(f"no usable answer after {retries} tries (last status {st})")


def collect(domain, cdx=CDX, page_size=10000, status=None, since=None, maximum=150000, delay=1.5,
            fetch=fetch_bytes, sleep=time.sleep, backoff=2.0):
    """Return (rows, complete). Rows are merged across pages, one per original URL."""
    seen, resume, keys = {}, None, set()
    while True:
        data = get_json(query_url(domain, cdx, page_size, status, since, resume), fetch, backoff=backoff, sleep=sleep)
        rows, resume = split_page(data)
        for r in rows:
            seen.setdefault(r.get("original", ""), r)
            if len(seen) >= maximum:
                return list(seen.values()), False
        if not resume or resume in keys:
            return list(seen.values()), True
        keys.add(resume)
        sleep(delay)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Wayback CDX URL history.")
    ap.add_argument("domain"); ap.add_argument("--out", default="wayback.csv"); ap.add_argument("--status")
    ap.add_argument("--page-size", type=int, default=10000); ap.add_argument("--max", type=int, default=150000)
    ap.add_argument("--delay", type=float, default=1.5); ap.add_argument("--from", dest="since"); ap.add_argument("--cdx", default=CDX)
    a = ap.parse_args(argv)
    domain = a.domain.split("://")[-1].strip("/")
    try:
        rows, complete = collect(domain, a.cdx, a.page_size, a.status, a.since, a.max, max(a.delay, 0))
    except RuntimeError as e:
        print("error:", e, file=sys.stderr); return 2
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, ["original", "statuscode", "timestamp"], extrasaction="ignore"); w.writeheader(); w.writerows(rows)
    print(f"{len(rows)} URL(s) written to {a.out}" + ("" if complete else f"  (stopped at --max {a.max}: the list is not complete)"))
    if not rows:
        print("Nothing found. Check the domain spelling; the archive may simply not have it.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
