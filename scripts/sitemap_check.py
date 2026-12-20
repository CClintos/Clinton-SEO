#!/usr/bin/env python3
"""Check every URL in a sitemap. Usage:
sitemap_check.py SITEMAP_URL | ROBOTS_URL | SITE_URL [--max 500] [--delay 0.3] [--no-pages]
Follows sitemap indexes (and .xml.gz), or the Sitemap: lines in robots.txt when given a robots or site URL.
Per URL: status, title, canonical, noindex. Flags: non-200, missing title or canonical, canonical pointing
elsewhere, noindex pages listed in the sitemap, and lastmod values that are not W3C dates.
Exit 0 all clean, 1 something flagged, 2 the sitemap itself could not be read (one-line message)."""
import sys, os, re, time, argparse, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import fetch_bytes, decode_bytes, parse

W3C = re.compile(r"^\d{4}(-\d{2}(-\d{2}(T\d{2}:\d{2}(:\d{2}(\.\d+)?)?(Z|[+-]\d{2}:\d{2}))?)?)?$")


def read_xml(url, errors):
    st, data = fetch_bytes(url)
    if st != 200 or not data:
        errors.append(f"{url}: HTTP {st or 'no response'}")
        return None
    return decode_bytes(data)


def collect(start, max_urls, errors):
    """Return list of (url, lastmod) from a sitemap or index, depth-limited and de-duplicated."""
    todo, seen, out = [start], set(), []
    while todo and len(out) < max_urls:
        sm = todo.pop(0)
        if sm in seen or len(seen) > 50:
            continue
        seen.add(sm)
        xml = read_xml(sm, errors)
        if xml is None:
            continue
        if re.search(r"<sitemapindex[\s>]", xml):
            children = re.findall(r"<sitemap>.*?<loc>\s*(.*?)\s*</loc>", xml, re.S)
            print(f"index {sm}: {len(children)} child sitemap(s)")
            todo += [c.strip() for c in children]
            continue
        for block in re.findall(r"<url>(.*?)</url>", xml, re.S):
            loc = re.search(r"<loc>\s*(.*?)\s*</loc>", block, re.S)
            lm = re.search(r"<lastmod>\s*(.*?)\s*</lastmod>", block, re.S)
            if loc:
                out.append((loc.group(1).strip(), lm.group(1).strip() if lm else ""))
    return out[:max_urls]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target"); ap.add_argument("--max", type=int, default=500)
    ap.add_argument("--delay", type=float, default=0.3); ap.add_argument("--no-pages", action="store_true")
    a = ap.parse_args()
    errors, starts = [], [a.target]
    path = urllib.parse.urlparse(a.target).path
    if path in ("", "/") or path.endswith("robots.txt"):
        robots = a.target if path.endswith("robots.txt") else urllib.parse.urljoin(a.target, "/robots.txt")
        txt = read_xml(robots, errors)
        starts = re.findall(r"(?im)^\s*sitemap:\s*(\S+)", txt or "") or [urllib.parse.urljoin(a.target, "/sitemap.xml")]
        print(f"robots.txt lists {len(starts)} sitemap(s)")
    urls = []
    for s in starts:
        urls += collect(s, a.max - len(urls), errors)
    if not urls and errors:
        print("error: could not read sitemap:", "; ".join(errors), file=sys.stderr)
        return 2
    print(len(urls), "urls")
    flagged = 0
    for e in errors:
        print("ERR", e); flagged += 1
    for u, lm in urls:
        if lm and not W3C.match(lm):
            print("LASTMOD", u, "|", repr(lm), "is not a W3C date (YYYY-MM-DD or full timestamp)"); flagged += 1
    if a.no_pages:
        return 1 if flagged else 0
    for u, _ in urls:
        st, data = fetch_bytes(u, follow=False)
        p = parse(decode_bytes(data)) if data else None
        title = (p.title.strip()[:60] if p and p.title else "")
        canon = (p.canonical if p else "") or ""
        robots = (p.meta.get("robots", "") if p else "").lower()
        issues = []
        if st != 200: issues.append(f"status {st or 'no response'}")
        if not title: issues.append("no title")
        if not canon: issues.append("no canonical")
        elif canon.rstrip("/") != u.rstrip("/"): issues.append("canonical points elsewhere")
        if "noindex" in robots: issues.append("noindex page listed in sitemap")
        flagged += bool(issues)
        print(st, u, "|", title or "NO TITLE", "|", canon or "NO CANONICAL", ("  <-- " + ", ".join(issues)) if issues else "")
        time.sleep(a.delay)
    return 1 if flagged else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)
