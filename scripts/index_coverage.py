#!/usr/bin/env python3
"""Flag index problems from saved URL Inspection API results.
Usage: index_coverage.py RESULTS.json [--sitemap-urls FILE] [--money FILE] [--stale-days 90]
RESULTS.json: a list of {"url": ..., "inspectionResult": {"indexStatusResult": {...}}} (or {"inspectionUrl"/"url"} plus the same
nested object), as returned by the Search Console URL Inspection API or the local GSC MCP batch_url_inspection tool. --sitemap-urls is
a text file of URLs from the sitemap (one per line) and --money a text file of the pages that earn leads. This reports Google's
INDEXED version of each page, not the live page. The API allows 2,000 inspections a day and 600 a minute per property, so inspect
money pages first and spread a large sitemap over several days. Exit 2 on unusable input."""
import sys, os, json, argparse, datetime

FIELDS = ("verdict", "coverageState", "robotsTxtState", "indexingState", "pageFetchState", "googleCanonical", "userCanonical", "lastCrawlTime")


def lines(path):
    with open(path, encoding="utf-8-sig") as f:
        return [l.strip() for l in f if l.strip() and not l.startswith("#")]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("results"); ap.add_argument("--sitemap-urls"); ap.add_argument("--money")
    ap.add_argument("--stale-days", type=int, default=90)
    a = ap.parse_args()
    try:
        with open(a.results, encoding="utf-8-sig") as f:
            data = json.load(f)
        items = data.get("results", data.get("rows", [])) if isinstance(data, dict) else data
        sitemap = lines(a.sitemap_urls) if a.sitemap_urls else []
        money = set(lines(a.money)) if a.money else set()
    except (OSError, json.JSONDecodeError) as e:
        print(f"error: {e}", file=sys.stderr); return 2
    recs = {}
    for it in items:
        if not isinstance(it, dict):
            continue
        url = it.get("url") or it.get("inspectionUrl") or it.get("inspectedUrl") or ""
        st = (it.get("inspectionResult") or it).get("indexStatusResult") or it.get("indexStatusResult") or {}
        if url and st:
            recs[url] = st
    if not recs:
        print("error: no inspection results found (expected url plus inspectionResult.indexStatusResult)", file=sys.stderr); return 2
    now = datetime.datetime.now(datetime.timezone.utc)
    problems = []
    for url, st in recs.items():
        why = []
        v, cs = st.get("verdict", ""), st.get("coverageState", "")
        if v and v != "PASS":
            why.append(f"verdict {v}" + (f" ({cs})" if cs else ""))
        if "currently not indexed" in cs.lower() and v == "PASS":
            why.append(cs)
        gc, uc = st.get("googleCanonical"), st.get("userCanonical")
        if gc and uc and gc.rstrip("/") != uc.rstrip("/"):
            why.append(f"Google chose a different canonical: {gc} (declared {uc})")
        if st.get("robotsTxtState") == "DISALLOWED":
            why.append("blocked by robots.txt")
        if st.get("indexingState") and st["indexingState"] not in ("INDEXING_ALLOWED", "INDEXING_STATE_UNSPECIFIED"):
            why.append(f"indexing {st['indexingState']}")
        if st.get("pageFetchState") and st["pageFetchState"] not in ("SUCCESSFUL", "PAGE_FETCH_STATE_UNSPECIFIED"):
            why.append(f"fetch {st['pageFetchState']}")
        lc = st.get("lastCrawlTime")
        if lc:
            try:
                age = (now - datetime.datetime.fromisoformat(lc.replace("Z", "+00:00"))).days
                if age > a.stale_days:
                    why.append(f"last crawled {age} days ago")
            except ValueError:
                pass
        if why:
            problems.append((url in money, url, why))
    inspected = set(recs)
    print(f"Coverage: {len(recs)} URL(s) inspected" + (f" of {len(sitemap)} in the sitemap list ({len(set(sitemap) - inspected)} not inspected)" if sitemap else "") + (f"; {len(money & inspected)} of {len(money)} money page(s) inspected" if money else "") + ". Results are Google's indexed version, not the live page.")
    ok = len(recs) - len(problems)
    print(f"{ok} look fine, {len(problems)} with a finding.\n")
    for is_money, url, why in sorted(problems, key=lambda t: (not t[0], t[1])):
        print(("MONEY PAGE  " if is_money else "            ") + url)
        for w in why:
            print("    - " + w)
    if money - inspected:
        print(f"\nMoney pages not yet inspected: {len(money - inspected)} (inspect these first; the quota is 2,000 a day and 600 a minute per property).")
    print("\n'Crawled, currently not indexed' on a page that earns leads is a content or quality question, not a technical switch: improve or consolidate the page. Do not rely on Request Indexing for it.")
    return 1 if any(m for m, _, _ in problems) else 0


if __name__ == "__main__":
    sys.exit(main())
