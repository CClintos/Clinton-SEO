#!/usr/bin/env python3
"""Turn a crawler export into one P0 to P3 triage list. Offline, no API.
Usage: siteone_to_triage.py REPORT.json [--out triage.csv]        (SiteOne Crawler JSON)
       siteone_to_triage.py --crawl-csv crawl.csv [--out FILE]    (crawl_audit.py output)

Make the SiteOne report (janreges/siteone-crawler, MIT):
  siteone-crawler --url=https://example.com.au --output=json --output-json-file=report.json
Only crawl sites you are authorised to audit.

All three sources (SiteOne, Screaming Frog through sf_to_triage.py, crawl_audit.py) use the same finding IDs (RULES below).
P0 site or home page cannot be found or indexed. P1 loses pages or leads. P2 fix in the next batch. P3 tidy up.
A source only reports what it holds. SiteOne JSON has no canonical and no word count, so canonical and thin findings
never come from it. SiteOne gives the first H1 only, so "multiple-h1" does not come from it either.
Priorities are a starting order. A person decides (references/11)."""
import argparse, collections, csv, json, os, sys, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import read_csv, num

# finding ID: (priority, text)
RULES = {
    "server-error": ("P0", "server error (5xx)"),
    "redirect-loop": ("P1", "redirect loop"),
    "client-error": ("P1", "broken page (4xx)"),
    "no-response": ("P1", "no response"),
    "blocked-by-robots": ("P1", "blocked by robots.txt: confirm it is intended"),
    "noindex": ("P1", "noindex: confirm it is intended"),
    "canonical-elsewhere": ("P1", "canonical points to another URL: confirm it is intended"),
    "soft-404": ("P1", "says not found but returns 200"),
    "missing-title": ("P1", "no title"),
    "redirect-chain": ("P2", "redirect chain of 2 or more hops"),
    "missing-description": ("P2", "no meta description"),
    "missing-canonical": ("P2", "no canonical"),
    "missing-h1": ("P2", "no H1"),
    "duplicate-title": ("P2", "title shared with other pages"),
    "duplicate-description": ("P3", "description shared with other pages"),
    "multiple-h1": ("P3", "more than one H1"),
    "long-title": ("P3", "title over 60 characters (display guideline only)"),
    "thin-content": ("P3", "under 200 words"),
}
HOME_P0 = {"client-error", "no-response", "noindex", "blocked-by-robots", "redirect-loop"}


def page(url, status, **kw):
    """One page. None means the source does not say, so no finding is made from it."""
    p = dict(url=url, status=status, html=False, title=None, description=None, h1=None, canonical=None, noindex=False,
             blocked=False, soft404=False, words=None, hops=0, loop=False)
    p.update(kw)
    return p


def _canon_key(u):
    p = urllib.parse.urlparse(u)
    host = p.netloc.lower()
    return (host[4:] if host.startswith("www.") else host) + p.path.rstrip("/") + ("?" + p.query if p.query else "")


def findings(pages):
    """Return a list of dicts: priority, id, url, detail. Same logic for every source."""
    out = []

    def add(fid, p, detail=""):
        pri, text = RULES[fid]
        if fid in HOME_P0 and urllib.parse.urlparse(p["url"]).path in ("", "/"):
            pri = "P0"
        out.append({"priority": pri, "id": fid, "url": p["url"], "detail": detail or text})

    indexable = []
    for p in pages:
        st = p["status"]
        if p["blocked"]:
            add("blocked-by-robots", p); continue
        if p["loop"]:
            add("redirect-loop", p); continue
        if p["hops"] >= 2:
            add("redirect-chain", p, f"{p['hops']} hops")
        if p["hops"] or 300 <= st < 400:
            continue
        if st >= 500:
            add("server-error", p, f"status {st}"); continue
        if st >= 400:
            add("client-error", p, f"status {st}"); continue
        if st <= 0:
            add("no-response", p); continue
        if not p["html"]:
            continue
        if p["soft404"]:
            add("soft-404", p); continue
        if p["noindex"]:
            add("noindex", p); continue
        if p["canonical"]:
            target = urllib.parse.urljoin(p["url"], p["canonical"])
            if _canon_key(target) != _canon_key(p["url"]):
                add("canonical-elsewhere", p, f"canonical is {target}"); continue
        indexable.append(p)
        if p["title"] == "":
            add("missing-title", p)
        elif p["title"] and len(p["title"]) > 60:
            add("long-title", p, f"{len(p['title'])} characters")
        if p["description"] == "":
            add("missing-description", p)
        if p["canonical"] == "":
            add("missing-canonical", p)
        if p["h1"] == 0:
            add("missing-h1", p)
        elif p["h1"] and p["h1"] > 1:
            add("multiple-h1", p, f"{p['h1']} H1s")
        if p["words"] is not None and p["words"] < 200:
            add("thin-content", p, f"{p['words']} words")
    for field, fid in (("title", "duplicate-title"), ("description", "duplicate-description")):
        seen = collections.Counter(p[field] for p in indexable if p[field])
        for p in indexable:
            if p[field] and seen[p[field]] > 1:
                add(fid, p, f"{seen[p[field]]} pages use: {p[field][:80]}")
    return sorted(out, key=lambda r: (r["priority"], r["id"], r["url"]))


def write(rows, out, source, total):
    safe = lambda v: "'" + v if v[:1] in ("=", "+", "-", "@") else v
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["priority", "id", "url", "detail", "source"])
        for r in rows:
            w.writerow([r["priority"], r["id"], safe(r["url"]), safe(r["detail"]), source])
    pri = collections.Counter(r["priority"] for r in rows)
    print(f"{total} URLs from {source}: {len(rows)} findings (" + ", ".join(f"{p} {pri[p]}" for p in ("P0", "P1", "P2", "P3")) + f"), saved {out}")
    for (p, i), n in sorted(collections.Counter((r["priority"], r["id"]) for r in rows).items()):
        first = next(r["url"] for r in rows if r["id"] == i and r["priority"] == p)
        print(f"  {p} {i}: {n}  e.g. {first}")


def from_crawl_csv(path):
    pages = []
    for r in read_csv(path):
        raw = (r.get("status") or "").strip()
        kind = (r.get("canonical_kind") or "").strip()
        p = page(r.get("url", ""), int(num(raw)), blocked=raw == "blocked_by_robots",
                 hops=int(num(r.get("redirect_hops"))), loop="(LOOP)" in (r.get("redirect_chain") or ""))
        if kind and not p["hops"]:
            p.update(html=True, title=r.get("title") or "", description=r.get("description") or "",
                     h1=int(num(r.get("h1_count"))), canonical=r.get("canonical") or "", noindex=r.get("noindex") == "True",
                     soft404=r.get("soft_404") == "yes", words=int(num(r.get("words"))))
        pages.append(p)
    return pages


def from_siteone(data):
    results = data.get("results") if isinstance(data, dict) else None
    if not results:
        raise ValueError("no 'results' list: is this a SiteOne JSON report?")
    tables = data.get("tables") or {}
    tables = list(tables.values()) if isinstance(tables, dict) else tables
    rows = {t.get("aplCode"): t.get("rows") or [] for t in tables}
    root = results[0].get("url", "")
    host = urllib.parse.urlparse(root).netloc
    full = lambda u: urllib.parse.urljoin(root, u or "")
    seo = {full(r.get("urlPathAndQuery")): r for r in rows.get("seo", [])}
    redirects = {full(r.get("url")): full(r.get("targetUrl")) for r in rows.get("redirects", []) if r.get("url")}
    pages = []
    for r in results:
        url = full(r.get("url"))
        if urllib.parse.urlparse(url).netloc != host:
            continue
        p = page(url, int(num(r.get("status"))))
        if url in redirects:
            hop, seen = url, set()
            while hop in redirects and hop not in seen:
                seen.add(hop); hop = redirects[hop]; p["hops"] += 1
            p["loop"] = hop in seen
        s = seo.get(url)
        if s is not None and p["status"] == 200:
            denied = str(s.get("deniedByRobotsTxt", "")).lower() in ("true", "1")
            p.update(html=True, title=(s.get("title") or "").strip(), description=(s.get("description") or "").strip(),
                     h1=1 if (s.get("h1") or "").strip() else 0, blocked=denied,
                     noindex=str(s.get("robotsIndex", "")) == "0")
        pages.append(p)
    return pages


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("report"); ap.add_argument("--out", default="triage.csv")
    ap.add_argument("--crawl-csv", action="store_true", help="the input is crawl.csv from crawl_audit.py")
    a = ap.parse_args()
    try:
        if a.crawl_csv:
            pages, source = from_crawl_csv(a.report), "crawl_audit"
        else:
            with open(a.report, encoding="utf-8-sig", errors="replace") as f:
                pages, source = from_siteone(json.load(f)), "siteone"
    except (OSError, ValueError, AttributeError, csv.Error) as e:
        print("error:", e, file=sys.stderr); return 2
    write(findings(pages), a.out, source, len(pages))
    return 0


if __name__ == "__main__":
    sys.exit(main())
