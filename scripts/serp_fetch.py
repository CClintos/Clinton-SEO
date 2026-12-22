#!/usr/bin/env python3
"""Fetch Google organic results through a licensed SERP API (Serper or SerpApi), inside the shared usage ledger.
Usage: serp_fetch.py --keywords kw.txt --client ABC [--backend serper|serpapi] [--out serps.csv]
       [--depth 10] [--gl au] [--hl en] [--location "Sydney, New South Wales, Australia"] [--clients N]
The CSV (keyword,rank,url,title,snippet,depth_checked) works with keyword_cluster.py --serps and title_rewrite_check.py.
Keys: SERPER_API_KEY or SERPAPI_API_KEY. Ledger: CLINTON_SEO_LEDGER. Test hosts: SERPER_BASE, SERPAPI_BASE.
Each page of 10 results counts as one search, so --depth 20 uses two per keyword.
The whole run is refused when it would pass the ledger cap (SerpApi free: 250 a month across all clients, 25 held back,
50 an hour; Serper: 2,500 once). Paging parameters are (unverified) against Serper's own documentation.
Results past position 30 may be missing: trade press reports that from about 16 December 2026 Google asks signed-out
desktop searches to sign in after three pages (no Google documentation). depth_checked is the deepest position returned for
that keyword; a site missing from the CSV was not checked beyond it.
Exit: 0 done (even if a result set was short), 1 a keyword failed, 2 bad input, no key or refused by the ledger."""
import argparse, csv, math, os, sys, time, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import LEDGER_CAPS, LedgerError, ledger_check, ledger_append
from dfs_client import base_url, api_json, safe_cell, read_keywords

SURE_DEPTH = 30  # three pages of 10; deeper pages may come back empty


def search(backend, base, key, kw, page, a):
    """Return (status, results or None) for one page of 10."""
    if backend == "serper":
        body = {"q": kw, "gl": a.gl, "hl": a.hl, "page": page + 1}
        if a.location:
            body["location"] = a.location
        st, js = api_json(base + "/search", {"X-API-KEY": key}, body)
        key_name = "organic"
    else:
        q = {"engine": "google", "q": kw, "gl": a.gl, "hl": a.hl, "start": page * 10, "api_key": key}
        if a.gl == "au":
            q["google_domain"] = "google.com.au"
        if a.location:
            q["location"] = a.location
        st, js = api_json(base + "/search.json?" + urllib.parse.urlencode(q))
        key_name = "organic_results"
    if st == 200 and isinstance(js, dict) and "hasn't returned any results" in str(js.get("error")):
        return st, []  # SerpApi's wording for an empty page: nothing there, not a failure
    if st != 200 or not isinstance(js, dict) or (js.get("error") and key_name not in js):
        return st, None
    return st, js.get(key_name) or []


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--keywords"); ap.add_argument("--keyword", action="append")
    ap.add_argument("--backend", choices=["serper", "serpapi"], default="serpapi")
    ap.add_argument("--client", required=True, help="client code, not the client name")
    ap.add_argument("--clients", type=int, default=0); ap.add_argument("--cap", type=int, help="override the ledger cap")
    ap.add_argument("--depth", type=int, default=10); ap.add_argument("--gl", default="au"); ap.add_argument("--hl", default="en")
    ap.add_argument("--location"); ap.add_argument("--out", default="serps.csv"); ap.add_argument("--delay", type=float, default=1.0)
    a = ap.parse_args()

    def fail(msg):
        print("error:", msg, file=sys.stderr); return 2

    try:
        if a.depth < 1:
            return fail("--depth must be 1 or more")
        words = read_keywords(a.keywords, a.keyword)
        if not words:
            return fail("give --keywords FILE or --keyword TEXT")
        pages = max(1, math.ceil(a.depth / 10))
        calls = len(words) * pages
        if a.depth > SURE_DEPTH:
            print(f"warning: depth {a.depth} goes past position {SURE_DEPTH}. Results there may be missing, so up to "
                  f"{len(words) * (pages - SURE_DEPTH // 10)} of these {calls} search(es) may return nothing")
        caps = dict(LEDGER_CAPS, **({a.backend: a.cap} if a.cap is not None else {}))
        left = ledger_check(a.backend, calls, client=a.client, clients=a.clients, caps=caps)
        key = os.environ.get("SERPER_API_KEY" if a.backend == "serper" else "SERPAPI_API_KEY")
        if not key:
            return fail(f"set {a.backend.upper()}_API_KEY")
        base = base_url(*(("SERPER_BASE", "https://google.serper.dev") if a.backend == "serper" else ("SERPAPI_BASE", "https://serpapi.com")))
        print(f"{a.backend}: {calls} search(es) for {len(words)} keyword(s); {left} left under the cap afterwards")
        rows, failed, stop = [], 0, False
        reached = dict.fromkeys(words, 0)  # deepest position returned, per keyword
        for kw in words:
            start = len(rows)
            for page in range(pages):
                st, res = search(a.backend, base, key, kw, page, a)
                if st == 200 or st == 0:  # no reply may still have been counted by the vendor
                    ledger_append(a.backend, a.client, 1, 0.0)
                if res is None:
                    failed += 1
                    print(f"error: {kw}: HTTP {st or 'no response'}", file=sys.stderr)
                    stop = st in (0, 401, 402, 403, 429)
                    break
                for i, r in enumerate(res[:10], 1):
                    rank = page * 10 + i
                    if rank <= a.depth:
                        rows.append([safe_cell(kw), rank, safe_cell(r.get("link")), safe_cell(r.get("title")), safe_cell(r.get("snippet"))])
                        reached[kw] = max(reached[kw], rank)
                time.sleep(a.delay)
                if not res:
                    break
            for row in rows[start:]:
                row.append(reached[kw])
            if stop:
                break
        with open(a.out, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f); w.writerow(["keyword", "rank", "url", "title", "snippet", "depth_checked"]); w.writerows(rows)
        print(f"saved {len(rows)} rows to {a.out}" + (f"; {failed} keyword(s) failed" if failed else ""))
        if rows:
            print("note: one signed-out snapshot. Results differ by person, place and time, so repeat a check before calling a move real, "
                  "and use Search Console for the site's own positions.")
        short = {kw: n for kw, n in reached.items() if n < a.depth}
        for kw, n in short.items():
            print(f"note: {kw}: asked for {a.depth}, not checked beyond position {n}")
        if short:
            print("A site missing from these results was only checked that far. Look in Search Console before calling it a drop.")
        return 1 if failed else 0
    except (LedgerError, OSError, ValueError) as e:
        return fail(e)


if __name__ == "__main__":
    sys.exit(main())
