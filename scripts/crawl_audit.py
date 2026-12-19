#!/usr/bin/env python3
"""Full-site crawl and indexability audit (free, no API).
Usage: crawl_audit.py https://example.com [--max 300] [--out crawl_out]
Writes <out>/crawl.csv (one row per page) and <out>/links.csv (src,dst,anchor), prints a summary.
Honours robots.txt. Run only on sites you are authorised to audit."""
import sys, os, csv, argparse, urllib.parse, urllib.robotparser, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import fetch, parse, norm_host

ap = argparse.ArgumentParser(); ap.add_argument("url"); ap.add_argument("--max", type=int, default=300); ap.add_argument("--out", default="crawl_out")
a = ap.parse_args()
root = a.url.rstrip("/") + "/"
host = norm_host(root)
rp = urllib.robotparser.RobotFileParser()
st0, _, _, robots_txt = fetch(urllib.parse.urljoin(root, "/robots.txt"))
rp.parse(robots_txt.splitlines() if st0 == 200 else [])

seen, queue, rows, links = set(), collections.deque([root]), [], []
# Seed from sitemap.xml so pages that nothing links to (orphans) are still found.
st1, _, _, sm = fetch(urllib.parse.urljoin(root, "/sitemap.xml"))
if st1 == 200:
    import re as _re
    for loc in _re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", sm):
        if norm_host(loc) == host and not loc.endswith(".xml"): queue.append(loc.strip())
SKIP = (".pdf", ".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".zip", ".css", ".js", ".ico", ".xml")
while queue and len(rows) < a.max:
    u = queue.popleft()
    if u in seen: continue
    seen.add(u)
    if not rp.can_fetch("*", u):
        rows.append({"url": u, "status": "blocked_by_robots"}); continue
    st, final, hdr, body = fetch(u)
    ctype = {k.lower(): v for k, v in hdr.items()}.get("content-type", "")
    xrobots = {k.lower(): v for k, v in hdr.items()}.get("x-robots-tag", "")
    row = {"url": u, "status": st, "final_url": final if final != u else ""}
    if st == 200 and "html" in ctype.lower():
        p = parse(body)
        robots = p.meta.get("robots", "").lower()
        row.update(title=p.title, title_len=len(p.title), description=p.meta.get("description", ""),
                   desc_len=len(p.meta.get("description", "")), h1_count=len(p.h1), h1=(p.h1[0] if p.h1 else ""),
                   canonical=p.canonical, noindex=("noindex" in robots or "noindex" in xrobots.lower()),
                   words=len(p.words()), imgs_no_alt=sum(1 for i in p.imgs if not (i.get("alt") or "").strip()),
                   jsonld_blocks=len(p.jsonld), forms=len(p.forms), tel_links=sum(1 for l in p.links if l["href"].startswith("tel:")))
        n = 0
        for l in p.links:
            h = l["href"].strip()
            if not h or h.startswith(("mailto:", "tel:", "javascript:", "#")): continue
            d, _ = urllib.parse.urldefrag(urllib.parse.urljoin(final, h))
            if not d.startswith("http") or norm_host(d) != host: continue
            links.append((u, d, " ".join(l["text"].split())[:80])); n += 1
            if d not in seen and not d.lower().split("?")[0].endswith(SKIP): queue.append(d)
        row["internal_links_out"] = n
    rows.append(row)

os.makedirs(a.out, exist_ok=True)
cols = ["url","status","final_url","title","title_len","description","desc_len","h1_count","h1","canonical","noindex","words","imgs_no_alt","jsonld_blocks","forms","tel_links","internal_links_out"]
with open(os.path.join(a.out, "crawl.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, cols, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
with open(os.path.join(a.out, "links.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["src", "dst", "anchor"]); w.writerows(links)

ok = [r for r in rows if r.get("status") == 200 and "title" in r]
print(f"Crawled {len(rows)} URLs, {len(ok)} HTML pages 200 OK")
bad = [r for r in rows if r.get("status") not in (200, "blocked_by_robots")]
print(f"Non-200: {len(bad)}")
for r in bad[:20]: print("  ", r["status"], r["url"])
for label, cond in [("Missing title", lambda r: not r["title"]), ("Missing meta description", lambda r: not r["description"]),
                    ("H1 count not 1", lambda r: r["h1_count"] != 1), ("Missing canonical", lambda r: not r["canonical"]),
                    ("Noindex pages (confirm intended)", lambda r: r["noindex"]), ("Thin (under 200 words)", lambda r: r["words"] < 200),
                    ("No tap-to-call link", lambda r: r["tel_links"] == 0)]:
    hits = [r["url"] for r in ok if cond(r)]
    print(f"{label}: {len(hits)}")
    for h in hits[:8]: print("  ", h)
for k in ("title", "description"):
    c = collections.Counter(r[k] for r in ok if r.get(k)); d = [x for x, n in c.items() if n > 1]
    print(f"Duplicate {k}s: {len(d)}")
    for x in d[:5]: print("  ", x[:90])
print("Title and description length are display guidelines, not ranking rules. Fix duplicates, blanks and intent mismatches first.")
