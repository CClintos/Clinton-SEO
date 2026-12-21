#!/usr/bin/env python3
"""Submit new or changed URLs to IndexNow (Bing and other participating engines, not Google).
Usage: indexnow.py HOST KEY URL [URL ...]
       indexnow.py HOST KEY --urls-file urls.txt
       indexnow.py HOST KEY --sitemap https://HOST/sitemap.xml [--since 2026-12-01]
       indexnow.py HOST KEY --diff before.json after.json        (seo_diff.py snapshots; changed pages only)
KEY may be "-" to read the INDEXNOW_KEY environment variable. Add --dry-run to see the list without sending.

Key hosting: make a key of 8 to 128 letters, digits or dashes; save it as a UTF-8 text file named KEY.txt
containing only the key, in the site root, so that https://HOST/KEY.txt returns it. Up to 10,000 URLs go in
each POST. Source: indexnow.org/documentation, seen 2026-12-22.

URLs from --sitemap and --diff are fetched first and only those that are 200, indexable and self-canonical
are sent. Listed URLs are sent as given unless you add --check. Use --no-check to skip the fetching.
Submit only pages that changed: without --since a sitemap sends every URL, which is for first set-up only.
Testing: set INDEXNOW_ENDPOINT to post somewhere other than api.indexnow.org.
Exit 0 accepted, 1 refused or nothing to send, 2 unusable input."""
import os, sys, json, time, argparse, urllib.request, urllib.error, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import fetch_bytes, decode_bytes, parse, read_text_any
from sitemap_check import collect

BATCH = 10_000
CODES = {200: "accepted: URLs submitted",
         202: "received: key check still pending, so confirm the key file is reachable",
         400: "bad request: the format is invalid",
         403: "forbidden: the key file was not found or does not contain this key",
         422: "unprocessable: URLs do not belong to the host, or the key does not match the protocol rules",
         429: "too many requests: slow down and send only changed URLs"}


def indexable(url):
    """Return '' if the URL is 200, not noindex and canonical to itself, else the reason."""
    status, body, headers = fetch_bytes(url, follow=False, headers=True)
    if status != 200:
        return f"status {status or 'no response'}"
    p = parse(decode_bytes(body))
    xr = " ".join(v for k, v in headers.items() if k.lower() == "x-robots-tag").lower()
    if "noindex" in xr or "noindex" in p.meta.get("robots", "").lower():
        return "noindex"
    if p.canonical and urllib.parse.urljoin(url, p.canonical).rstrip("/") != url.rstrip("/"):
        return "canonical points elsewhere"
    return ""


def gather(a):
    urls = list(a.urls)
    if a.urls_file:
        urls += [l.strip() for l in read_text_any(a.urls_file).splitlines() if l.strip() and not l.startswith("#")]
    if a.sitemap:
        errors = []
        found = collect(a.sitemap, 1_000_000, errors)
        if errors:
            raise ValueError("could not read the sitemap: " + "; ".join(errors))
        if a.since:
            found = [(u, lm) for u, lm in found if lm[:10] >= a.since]
        urls += [u for u, _ in found]
    if a.diff:
        before, after = (json.loads(read_text_any(f)) for f in a.diff)
        urls += [u for u, v in after.items() if u.startswith("http") and before.get(u) != v]
    return list(dict.fromkeys(urls))


def main():
    ap = argparse.ArgumentParser(description="Submit URLs to IndexNow. See the file header.")
    ap.add_argument("host"); ap.add_argument("key"); ap.add_argument("urls", nargs="*")
    ap.add_argument("--urls-file"); ap.add_argument("--sitemap"); ap.add_argument("--since"); ap.add_argument("--diff", nargs=2, metavar=("BEFORE", "AFTER"))
    g = ap.add_mutually_exclusive_group(); g.add_argument("--check", action="store_true"); g.add_argument("--no-check", action="store_true")
    ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--delay", type=float, default=0.3)
    a = ap.parse_args()
    key = os.environ.get("INDEXNOW_KEY", "") if a.key == "-" else a.key
    if not key:
        print("error: no key (give it, or set INDEXNOW_KEY and use -)", file=sys.stderr); return 2
    hide = lambda s: s.replace(key, "[key]")
    try:
        urls = gather(a)
    except (OSError, ValueError) as e:
        print("error:", hide(str(e)), file=sys.stderr); return 2
    own = [u for u in urls if urllib.parse.urlparse(u).netloc.lower() == a.host.lower()]
    if len(own) < len(urls):
        print(f"skipped {len(urls) - len(own)} URL(s) not on {a.host} (they would be refused with 422)")
    if not a.no_check and (a.check or a.sitemap or a.diff):
        keep = []
        for u in own:
            why = indexable(u)
            if why:
                print(hide(f"skipped {u}: {why}"))
            else:
                keep.append(u)
            if urllib.parse.urlparse(u).hostname not in ("127.0.0.1", "localhost"):
                time.sleep(a.delay)
        own = keep
    if not own:
        print("nothing to submit"); return 1
    batches = [own[i:i + BATCH] for i in range(0, len(own), BATCH)]
    if a.dry_run:
        print(f"DRY RUN: {len(own)} URL(s) in {len(batches)} POST(s); nothing sent")
        for u in own[:50]:
            print(" ", hide(u))
        return 0
    endpoint = os.environ.get("INDEXNOW_ENDPOINT", "https://api.indexnow.org/indexnow")
    worst = 0
    for n, batch in enumerate(batches, 1):
        body = json.dumps({"host": a.host, "key": key, "keyLocation": f"https://{a.host}/{key}.txt", "urlList": batch}).encode()
        req = urllib.request.Request(endpoint, body, {"Content-Type": "application/json; charset=utf-8"})
        detail = ""
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                status = r.status
        except urllib.error.HTTPError as e:
            status, detail = e.code, e.read()[:200].decode("utf-8", "replace")
        except Exception as e:
            status, detail = 0, str(e)
        print(hide(f"POST {n}/{len(batches)}: {len(batch)} URL(s): HTTP {status or 'no response'}: {CODES.get(status, 'unexpected response')} {detail}").rstrip())
        if status not in (200, 202):
            worst = 1
            break
    return worst


if __name__ == "__main__":
    sys.exit(main())
