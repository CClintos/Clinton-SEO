#!/usr/bin/env python3
"""Compare page titles and meta descriptions with what a search results page showed.
Usage: title_rewrite_check.py CRAWL_CSV SERP_CSV [--out FILE]
CRAWL_CSV is crawl.csv from crawl_audit.py (url, title, description, h1). SERP_CSV needs url and title
columns; keyword and snippet are optional. Offline: it reads the two files only.
A SERP capture is a sample: titles and snippets change with the query, device and location."""
import argparse, csv, os, re, sys, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import read_csv, pick, norm_host

SEP = re.compile(r"\s+[|\-\u2013\u2014:\u00b7]\s+|\s*\|\s*|:\s+")
ELLIPSIS = re.compile(r"\s*(\.\.\.|\u2026)\s*$")
LONG_TITLE = 60  # display guideline only, not a Google rule


def fold(s):
    s = (s or "").replace("\u2019", "'").replace("\u2018", "'")
    return " ".join(s.lower().split())


def url_key(u):
    """Host without www, path without trailing slash, query without tracking parameters."""
    p = urllib.parse.urlparse(u.strip())
    q = [(k, v) for k, v in urllib.parse.parse_qsl(p.query, keep_blank_values=True)
         if not (k.lower().startswith("utm_") or k.lower() in ("srsltid", "gclid", "fbclid"))]
    return (norm_host(u), urllib.parse.unquote(p.path).rstrip("/"), urllib.parse.urlencode(sorted(q)))


def title_status(page, serp):
    """same, truncated, brand (only a site name part differs) or rewritten."""
    a, b = fold(page), fold(serp)
    if a == b:
        return "same"
    cut = ELLIPSIS.sub("", b)
    if cut != b and cut and a.startswith(cut):
        return "truncated"
    pa = [x for x in SEP.split(a) if x]
    pb = [x for x in SEP.split(ELLIPSIS.sub("", b)) if x]
    short, full = sorted((pa, pb), key=len)
    # one side is the other with a single leading or trailing part (the brand) added or removed
    if short and len(full) == len(short) + 1 and (full[:-1] == short or full[1:] == short):
        return "brand"
    return "rewritten"


def snippet_status(desc, snippet):
    """meta (Google used the description), other (taken from elsewhere), no-meta or not-captured."""
    s = re.sub(r"^\d{1,2} \w{3,9} \d{4}\s*[\u2013\u2014\-\u00b7]\s*", "", (snippet or "").strip())
    if not s:
        return "not-captured"
    if not (desc or "").strip():
        return "no-meta"
    d = fold(desc)
    parts = [fold(x) for x in re.split(r"\.\.\.|\u2026", s)]
    parts = [x.strip(" .") for x in parts if len(x.strip(" .")) >= 20] or [fold(s).strip(" .")]
    return "meta" if all(x in d for x in parts) else "other"


def hints(page, serp_title, duplicate):
    title, h1 = (page.get("title") or "").strip(), (page.get("h1") or "").strip()
    out = []
    if not title:
        out.append("page has no title")
    if duplicate:
        out.append("title is shared with other pages")
    if len(title) > LONG_TITLE:
        out.append(f"title is {len(title)} characters (display guideline about {LONG_TITLE})")
    if h1 and fold(ELLIPSIS.sub("", serp_title)) == fold(h1):
        out.append("search title matches the H1")
    return "; ".join(out)


def safe_cell(v):
    """Stop text from a results page running as a spreadsheet formula."""
    return "'" + v if v[:1] in ("=", "+", "-", "@") else v


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("crawl"); ap.add_argument("serp"); ap.add_argument("--out")
    a = ap.parse_args()
    try:
        crawl, serp = read_csv(a.crawl), read_csv(a.serp)
    except (OSError, UnicodeError, csv.Error) as e:
        print("error:", e, file=sys.stderr); return 2
    for name, rows, need in (("crawl", crawl, ("url", "title")), ("SERP", serp, ("url", "title"))):
        have = {(k or "").strip().lower() for k in rows[0]} if rows else set()
        if name == "SERP" and "link" in have:
            have.add("url")
        if not set(need) <= have:
            print(f"error: the {name} CSV is empty or lacks columns {', '.join(need)}", file=sys.stderr); return 2

    pages, counts = {}, {}
    for r in crawl:
        row = {k: pick(r, k) or "" for k in ("url", "final_url", "status", "title", "description", "h1")}
        if row["status"] not in ("", "200"):
            continue
        t = fold(row["title"])
        counts[t] = counts.get(t, 0) + 1
        for u in (row["url"], row["final_url"]):
            if u:
                pages.setdefault(url_key(u), row)

    found, missing, no_title = {}, set(), 0
    for r in serp:
        url, title = pick(r, "url", "link").strip(), pick(r, "title").strip()
        if not url:
            continue
        if not title:
            no_title += 1; continue
        page = pages.get(url_key(url))
        if page is None:
            missing.add(url); continue
        snippet = pick(r, "snippet", "description").strip()
        key = (url_key(url), fold(title), fold(snippet))
        if key not in found:
            found[key] = dict(url=url, keywords=[], page_title=page["title"], serp_title=title,
                              title_status=title_status(page["title"], title),
                              snippet_status=snippet_status(page["description"], snippet), serp_snippet=snippet,
                              hints=hints(page, title, bool(page["title"]) and counts.get(fold(page["title"]), 0) > 1))
        kw = pick(r, "keyword", "query").strip()
        if kw and kw not in found[key]["keywords"]:
            found[key]["keywords"].append(kw)

    rows = list(found.values())
    n = lambda f, v: sum(1 for r in rows if r[f] == v)
    print(f"Compared {len(rows)} results: title rewritten {n('title_status', 'rewritten')}, brand only {n('title_status', 'brand')}, "
          f"truncated {n('title_status', 'truncated')}, same {n('title_status', 'same')}")
    print(f"Snippets: meta description used {n('snippet_status', 'meta')}, other text {n('snippet_status', 'other')}, "
          f"no meta description {n('snippet_status', 'no-meta')}, not captured {n('snippet_status', 'not-captured')}")
    if missing:
        print(f"SERP URLs not in the crawl (not checked): {len(missing)}")
        for u in sorted(missing)[:10]:
            print("   ", u)
    if no_title:
        print(f"SERP rows with no title (skipped): {no_title}")
    for r in rows:
        if r["title_status"] == "rewritten":
            print(f"\nREWRITTEN {r['url']}" + (f"  [{', '.join(r['keywords'])}]" if r["keywords"] else ""))
            print(f"   page title:   {r['page_title']}")
            print(f"   search title: {r['serp_title']}")
            if r["hints"]:
                print(f"   check:        {r['hints']}")
    if any(r["title_status"] == "rewritten" for r in rows):
        print("\nFix list: references/34 (title links and snippets). A different snippet is normal and not a fault by itself.")
    if a.out:
        cols = ["url", "keywords", "title_status", "page_title", "serp_title", "snippet_status", "serp_snippet", "hints"]
        with open(a.out, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, cols); w.writeheader()
            for r in rows:
                w.writerow({c: safe_cell(", ".join(r[c]) if c == "keywords" else r[c]) for c in cols})
    return 0


if __name__ == "__main__":
    sys.exit(main())
