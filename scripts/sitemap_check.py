#!/usr/bin/env python3
"""Check every URL in a sitemap. Usage:
sitemap_check.py SITEMAP_URL | ROBOTS_URL | SITE_URL [--max 500] [--delay 0.3] [--no-pages]
Follows sitemap indexes (and .xml.gz), or the Sitemap: lines in robots.txt when given a robots or site URL.
Per URL: status, title, canonical, noindex. Flags: non-200, missing title or canonical, canonical pointing
elsewhere, noindex pages listed in the sitemap, and lastmod values that are not W3C dates.
Exit 0 all clean, 1 something flagged, 2 the sitemap itself could not be read (one-line message).

Generate a sitemap from a crawl_audit.py crawl (offline):
sitemap_check.py CRAWL_CSV --generate [--out sitemap.xml] [--webroot DIR | --lastmod-csv FILE]
Lists only 200 HTML pages that are not noindex, redirected, soft 404 or canonicalised to another URL.
lastmod is written only when it is known: --lastmod-csv has url,lastmod columns from the CMS; --webroot is the local
copy of a static site and uses the modified time of the matching .html file (copying or re-uploading files can reset
that time, so check it). With neither, or no match, there is no lastmod. It is never made up.
A sitemap from a crawl only holds what the crawl reached: raise --max on the crawl if it stopped at the cap."""
import sys, os, re, time, argparse, datetime, urllib.parse, csv, collections
from xml.sax.saxutils import escape
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import fetch_bytes, decode_bytes, parse, read_csv, pick, norm_host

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


def file_lastmod(webroot, url):
    """Modified date of the .html file behind a URL, or "" when there is no such file inside webroot."""
    root = os.path.realpath(webroot)
    path = urllib.parse.unquote(urllib.parse.urlparse(url).path).lstrip("/")
    if path == "" or path.endswith("/"):
        cands = [path + "index.html", path + "index.htm"]
    elif path.lower().endswith((".html", ".htm")):
        cands = [path]
    else:
        cands = [path + ".html", path + "/index.html"]
    for c in cands:
        f = os.path.realpath(os.path.join(root, c))
        if f.startswith(root + os.sep) and os.path.isfile(f):
            return datetime.datetime.fromtimestamp(os.path.getmtime(f), datetime.timezone.utc).strftime("%Y-%m-%d")
    return ""


def generate(crawl_csv, out, webroot, lastmod_csv):
    try:
        rows = read_csv(crawl_csv)
        dates = {pick(r, "url", "loc").strip(): pick(r, "lastmod", "modified").strip() for r in read_csv(lastmod_csv)} if lastmod_csv else {}
    except (OSError, UnicodeError, csv.Error) as e:
        print("error:", e, file=sys.stderr); return 2
    if not rows or not {"url", "status", "canonical_kind", "noindex"} <= set(rows[0]):
        print("error: expected crawl.csv from crawl_audit.py (url, status, canonical_kind, noindex)", file=sys.stderr); return 2
    host = norm_host(rows[0]["url"])
    keep, dropped = {}, collections.Counter()
    for r in rows:
        u = r["url"]
        if norm_host(u) != host:
            why = "other host"
        elif r.get("redirect_hops"):
            why = "redirect"
        elif r["status"] != "200":
            why = "not 200"
        elif not r["canonical_kind"]:
            why = "not HTML"
        elif r["noindex"] == "True":
            why = "noindex"
        elif r["canonical_kind"] not in ("self", "none"):
            why = "canonicalised elsewhere"
        elif r.get("soft_404"):
            why = "soft 404"
        else:
            lm = dates.get(u) or (file_lastmod(webroot, u) if webroot else "")
            if lm and not W3C.match(lm):
                print(f"LASTMOD left out for {u}: {lm!r} is not a W3C date")
                lm = ""
            keep[u] = lm
            continue
        dropped[why] += 1
    if not keep:
        print("error: no indexable pages in the crawl, sitemap not written", file=sys.stderr); return 2
    if len(keep) > 50000:
        print("error: over 50,000 URLs: split into several sitemaps with an index", file=sys.stderr); return 2
    body = "".join("  <url><loc>" + escape(u) + "</loc>" + (f"<lastmod>{lm}</lastmod>" if lm else "") + "</url>\n" for u, lm in sorted(keep.items()))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + body + "</urlset>\n")
    print(f"wrote {out}: {len(keep)} URLs, {sum(1 for v in keep.values() if v)} with lastmod")
    if dropped:
        print("left out: " + ", ".join(f"{n} {w}" for w, n in sorted(dropped.items())))
    print("Check the list by eye before you upload it.")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target"); ap.add_argument("--max", type=int, default=500)
    ap.add_argument("--delay", type=float, default=0.3); ap.add_argument("--no-pages", action="store_true")
    ap.add_argument("--generate", action="store_true", help="target is crawl.csv; write a sitemap")
    ap.add_argument("--out", default="sitemap.xml")
    src = ap.add_mutually_exclusive_group()
    src.add_argument("--webroot"); src.add_argument("--lastmod-csv", dest="lastmod_csv")
    a = ap.parse_args()
    if a.generate:
        return generate(a.target, a.out, a.webroot, a.lastmod_csv)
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
